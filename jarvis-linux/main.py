
"""
Punto de entrada de Jarvis Linux.
Programa principal.
Integra wake word, captura de voz, STT, Nanobot y TTS.
"""

import asyncio
from queue import Empty, Queue
from threading import Event

from audio.microphone import Microphone
from audio.wakeword import WakeWordDetector
from audio.voice_capture import VoiceCapture
from audio.stt import SpeechToText
from audio.tts import TextToSpeech
from audio.sound_effects import SoundEffects

from agent.nanobot_bridge import NanobotBridge

from hardware.respeaker_leds import ReSpeakerLEDs
from core.states import StateController


def clear_queue(audio_queue):
    """Descarta todos los bloques pendientes de audio."""
    while True:
        try:
            audio_queue.get_nowait()
        except Empty:
            break


async def main():
    print("[JARVIS] Inicializando...")

    detector = WakeWordDetector(
        threshold=0.30,
        cooldown=0.0,
        consecutive_hits=1,
    )

    capture = VoiceCapture()
    stt = SpeechToText(model_size="small")
    tts = TextToSpeech()
    sounds = SoundEffects()

    agent = NanobotBridge(model_preset="gemini-3.8-flash")

    leds = ReSpeakerLEDs().connect()
    states = StateController(leds)

    wake_queue = Queue()
    audio_queue = Queue()

    wake_detected = Event()
    listening_enabled = Event()
    speaking_enabled = Event()
    wakeword_enabled = Event()

    def process_audio(audio):
        # No procesar audio mientras Jarvis habla.
        if speaking_enabled.is_set():
            return

        # Durante la escucha, enviar bloques a VoiceCapture.
        if listening_enabled.is_set():
            audio_queue.put(audio)
            return

        # No detectar wake word si está deshabilitada.
        if not wakeword_enabled.is_set():
            return

        if wake_detected.is_set():
            return

        detected = detector.process(audio)

        if detected:
            wakeword_enabled.clear()
            wake_detected.set()
            wake_queue.put(True)

    microphone = Microphone(callback=process_audio)

    try:
        # Conectar Nanobot antes de activar el sistema de voz.
        await agent.start()

        states.idle()
        microphone.start()
        wakeword_enabled.set()

        print("[JARVIS] Sistema preparado")
        print("[JARVIS] Di 'Hey Jarvis' para activarlo")

        while True:
            # Esperar la palabra de activación sin bloquear
            # el bucle de eventos de Nanobot.
            try:
                await asyncio.to_thread(
                    wake_queue.get,
                    True,
                    0.2,
                )
            except Empty:
                continue

            print("\n[JARVIS] Palabra de activación reconocida")
            states.wake_word()

            capture.reset()
            clear_queue(audio_queue)

            states.listening()
            print("[JARVIS] Te escucho...")

            # Señal acústica de inicio de escucha.
            await asyncio.to_thread(sounds.listening)

            # Evitar capturar el sonido residual del efecto.
            await asyncio.sleep(0.5)
            clear_queue(audio_queue)

            listening_enabled.set()


            phrase = None
            listen_timeout = 5.0
            listen_started = asyncio.get_running_loop().time()

            while phrase is None:
                # Si todavía no ha comenzado a hablar, aplicar timeout.
                if (
                    not capture.recording
                    and asyncio.get_running_loop().time() - listen_started
                    >= listen_timeout
                ):
                    print("[JARVIS] Tiempo de escucha agotado")
                    break

                try:
                    audio = await asyncio.to_thread(
                        audio_queue.get,
                        True,
                        0.2,
                    )
                except Empty:
                    continue

                phrase = capture.process(audio)

            listening_enabled.clear()

            # Si no ha habido voz, volver a IDLE sin procesar nada.
            if phrase is None:
                capture.reset()
                clear_queue(audio_queue)
                wake_detected.clear()
                states.idle()
                detector.reset()
                wakeword_enabled.set()
                continue


            print("[JARVIS] Fin de la captura")
            states.thinking()

            print("[STT] Transcribiendo...")

            text = await asyncio.to_thread(
                stt.transcribe,
                phrase,
            )

            if text:
                print(f"\n[JARVIS] Has dicho: {text}")

                try:
                    # Consultar al agente.
                    print("[AGENT] Procesando petición...")

                    response = await agent.ask(text)

                    if response:
                        print(f"\n[JARVIS] Respuesta:\n{response}")

                        states.speaking()
                        speaking_enabled.set()

                        try:
                            await asyncio.to_thread(
                                tts.speak,
                                response,
                            )
                        finally:
                            speaking_enabled.clear()

                    else:
                        print("[JARVIS] Nanobot ha devuelto una respuesta vacía")

                except Exception as exc:
                    print(f"[AGENT] Error: {exc}")
                    states.error()
                    await asyncio.sleep(1)

            else:
                print("\n[JARVIS] No he podido reconocer la petición")

            # Descartar audio acumulado durante el procesamiento.
            clear_queue(audio_queue)

            capture.reset()
            wake_detected.clear()

            states.idle()

            print("\n[JARVIS] Di 'Hey Jarvis' para continuar")

            # Evitar reactivaciones por residuos acústicos.
            await asyncio.sleep(1.0)

            clear_queue(wake_queue)

            # Reiniciar el contexto acústico de openWakeWord.
            detector.reset()

            wakeword_enabled.set()

    except KeyboardInterrupt:
        print("\n[JARVIS] Cerrando sistema...")

    finally:
        listening_enabled.clear()
        speaking_enabled.clear()
        wakeword_enabled.clear()

        microphone.close()
        states.close()
        leds.close()

        await agent.close()

        print("[JARVIS] Sistema detenido")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
