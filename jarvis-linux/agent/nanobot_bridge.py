"""
Puente entre Jarvis Linux y Nanobot.
Utiliza una conexión WebSocket persistente con Nanobot Gateway. Necesario iniciar nanobot primero!
"""

import asyncio
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import websockets


class NanobotBridge:

    def __init__(
        self,
        model_preset="jarvis-local",
        client_id="jarvis",
        response_timeout=180,
    ):
        self.model_preset = model_preset
        self.client_id = client_id
        self.response_timeout = response_timeout

        #confioguracion local de nanobot
        self.config_path = (
            Path.home() / ".nanobot" / "config.json"
        )

        self.websocket = None
        self.chat_id = None
        self._request_lock = asyncio.Lock()

    def _get_token(self, config):
        """Obtiene un token temporal para conectar al gateway."""

        ws_config = config["channels"]["websocket"]

        host = ws_config["host"]
        port = ws_config["port"]
        token_path = ws_config["tokenIssuePath"]
        secret = ws_config["tokenIssueSecret"]

        url = f"http://{host}:{port}{token_path}"

        request = Request(
            url,
            headers={
                "Authorization": f"Bearer {secret}"
            },
        )

        with urlopen(request, timeout=10) as response:
            data = json.load(response)

        return data["token"]

    async def _receive_event(self, timeout):
        """Recibe y decodifica un evento del gateway."""

        raw = await asyncio.wait_for(
            self.websocket.recv(),
            timeout=timeout,
        )

        event = json.loads(raw)

        if not isinstance(event, dict):
            raise RuntimeError(
                "Evento WebSocket no válido"
            )

        if event.get("event") == "error":
            raise RuntimeError(
                f"Error de Nanobot: {event}"
            )

        return event

    async def start(self):
        """Conecta al gateway y selecciona el modelo de Jarvis."""

        if self.websocket is not None:
            return

        print("[AGENT] Conectando con Nanobot...")

        try:
            with self.config_path.open() as f:
                config = json.load(f)

            ws_config = config["channels"]["websocket"]

            if not ws_config.get("enabled"):
                raise RuntimeError(
                    "WebSocket está desactivado en Nanobot"
                )

            token = self._get_token(config)

            query = urlencode({
                "client_id": self.client_id,
                "token": token,
            })

            uri = (
                f"ws://{ws_config['host']}:"
                f"{ws_config['port']}"
                f"{ws_config['path']}?{query}"
            )
            #conexion
            self.websocket = await websockets.connect(
                uri,
                open_timeout=10,
                close_timeout=5,
                ping_interval=20,
                ping_timeout=20,
            )

            ready = await self._receive_event(timeout=10)

            if ready.get("event") != "ready":
                raise RuntimeError(
                    f"Handshake inesperado: {ready}"
                )

            self.chat_id = ready.get("chat_id")

            if not self.chat_id:
                raise RuntimeError(
                    "Nanobot no ha proporcionado un chat_id"
                )

            print(
                f"[AGENT] Sesión conectada: {self.chat_id}"
            )

            # Seleccionar el modelo para esta sesión.
            await self.websocket.send(
                json.dumps({
                    "content": f"/model {self.model_preset}"
                })
            )

            event = await self._receive_event(timeout=20)

            if event.get("event") != "message":
                raise RuntimeError(
                    f"Respuesta inesperada al seleccionar "
                    f"el modelo: {event}"
                )

            confirmation = event.get("text", "")

            if self.model_preset not in confirmation:
                raise RuntimeError(
                    f"No se ha confirmado el preset: {confirmation}"
                )

            print(
                f"[AGENT] Modelo seleccionado: "
                f"{self.model_preset}"
            )

            print("[AGENT] Nanobot conectado")

        except Exception:
            await self.close()
            raise

    #funcion principal para pedirle cosas a nanobot
    async def ask(self, message):
        """Envía una petición y devuelve la respuesta completa."""

        if self.websocket is None:
            raise RuntimeError(
                "Nanobot no está conectado"
            )

        message = message.strip()

        if not message:
            return ""

        async with self._request_lock:
            #instruccion base
            await self.websocket.send(
                json.dumps({
                    "content": (
                        "Responde siempre en español de España. "
                        "Esto incluye explicaciones, resultados de herramientas, "
                        "diagnósticos y cualquier mensaje dirigido al usuario. "
                        "Puedes conservar literalmente los comandos, rutas, "
                        "nombres técnicos y nombres de servicios. "
                        "No respondas en inglés salvo que te lo solicite.\n\n"
                        f"Petición del usuario: {message}"
                    ),
                }, ensure_ascii=False)
            )

            response_parts = []

            while True:
                event = await self._receive_event(
                    timeout=self.response_timeout
                )

                event_type = event.get("event")

                if event_type == "delta":
                    text = event.get("text", "")

                    if text:
                        response_parts.append(text)

                elif event_type == "stream_end":
                    final_text = event.get("text", "")

                    if final_text and not response_parts:
                        response_parts.append(final_text)

                    # Un segmento puede terminar antes de que
                    # Nanobot continúe con herramientas u otra respuesta.
                    if response_parts:
                        return "".join(response_parts).strip()

                    continue

                elif event_type == "message":
                    kind = event.get("kind")
                    text = event.get("text", "").strip()

                    # Los mensajes de actividad no son respuestas.
                    if kind in ("progress", "tool_hint"):
                        continue

                    # No devolver mensajes vacíos: pueden ser
                    # notificaciones de ejecución de herramientas.
                    if not text:
                        continue

                    if response_parts:
                        response_parts.append(text)
                        return "".join(response_parts).strip()

                    return text

                # Ignorar eventos que no contienen respuesta textual.


    async def close(self):
        """Cierra la conexión con Nanobot."""

        if self.websocket is not None:
            await self.websocket.close()
            self.websocket = None
            self.chat_id = None

            print("[AGENT] Nanobot desconectado")
