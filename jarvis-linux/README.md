# Jarvis Linux

**Asistente de voz personal para Linux, desarrollado en Python e integrado con Nanobot y modelos de inteligencia artificial.**

Jarvis permite interactuar con el sistema mediante la voz. Detecta la palabra de activación «Hey Jarvis», reconoce las peticiones, las procesa mediante un agente de IA y responde utilizando síntesis de voz.

El proyecto combina reconocimiento de voz local, procesamiento mediante un modelo de lenguaje, ejecución de herramientas y control de hardware.

---

## Arquitectura

El flujo principal de Jarvis es el siguiente:

1. **Detección de activación:** [openWakeWord](https://github.com/dscripka/openWakeWord) detecta la palabra de activación «Hey Jarvis».
2. **Captura de audio:** se recoge la petición mediante el micrófono ReSpeaker XVF3800.
3. **Reconocimiento de voz (STT):** [Faster-Whisper](https://github.com/SYSTRAN/faster-whisper) convierte el audio en texto.
4. **Procesamiento:** Nanobot recibe la petición y la envía al modelo de lenguaje configurado.
5. **Ejecución de herramientas:** el agente puede utilizar las herramientas disponibles en Nanobot, como ejecución de comandos, gestión de archivos y búsquedas web.
6. **Síntesis de voz (TTS):** [Piper](https://github.com/OHF-Voice/piper1-gpl) genera la respuesta hablada.
7. **Indicadores visuales:** los doce LED del ReSpeaker muestran el estado de Jarvis.

La comunicación entre Jarvis y Nanobot se realiza mediante una conexión WebSocket persistente.

### Diagrama del flujo

```text
                 ┌──────────────────────┐
                 │ ReSpeaker XVF3800    │
                 │ Micrófono            │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │    openWakeWord      │
                 │  «Hey Jarvis»        │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │   Captura de audio   │
                 │   VoiceCapture       │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │   Faster-Whisper     │
                 │        STT           │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │    Nanobot Bridge    │
                 │      WebSocket       │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │   Nanobot Gateway    │
                 │   Modelo de IA       │
                 │   Herramientas       │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │       Piper          │
                 │        TTS           │
                 └──────────┬───────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │   Altavoces USB      │
                 └──────────────────────┘

        ReSpeaker LED ◄── Control USB de estados
```

---

## Tecnologías

| Componente | Tecnología |
|---|---|
| Lenguaje principal | Python |
| Detección de palabra de activación | openWakeWord |
| Reconocimiento de voz (STT) | Faster-Whisper |
| Agente y herramientas | Nanobot |
| Modelo de lenguaje | Gemini |
| Síntesis de voz (TTS) | Piper |
| Comunicación | WebSocket |
| Captura y reproducción de audio | SoundDevice |
| Procesamiento de audio | NumPy y SciPy |
| Control USB del hardware | PyUSB |

### Modelos utilizados

- **Wake Word:** modelo Hey Jarvis de openWakeWord.
- **STT:** Whisper Small mediante Faster-Whisper.
- **TTS:** Piper, voz `es_ES-davefx-medium`.
- **LLM:** modelo Gemini configurado en Nanobot.

Los modelos locales necesarios se encuentran en el directorio `models/`.

---

## Hardware

Configuración utilizada durante el desarrollo:

- Equipo con Linux.
- Micrófono ReSpeaker XVF3800.
- Altavoces USB Logitech.
- GPU NVIDIA GTX 1660 SUPER.

El ReSpeaker XVF3800 proporciona la entrada de audio y permite controlar sus doce LED mediante USB.

La GPU NVIDIA forma parte del equipo de desarrollo, pero no debe considerarse un requisito obligatorio para ejecutar todos los componentes.

---

## Estructura del proyecto

```text
jarvis-linux/
├── agent/
│   ├── __init__.py
│   └── nanobot_bridge.py
├── audio/
│   ├── microphone.py
│   ├── sound_effects.py
│   ├── stt.py
│   ├── tts.py
│   ├── voice_capture.py
│   └── wakeword.py
├── core/
│   ├── __init__.py
│   └── states.py
├── firmware-backup/
│   └── respeaker_xvf3800_usb_dfu_firmware_v2.0.6.bin
├── hardware/
│   ├── __init__.py
│   └── respeaker_leds.py
├── models/
│   ├── openwakeword/
│   │   ├── embedding_model.onnx
│   │   ├── hey_jarvis_v0.1.onnx
│   │   └── melspectrogram.onnx
│   └── piper/
│       ├── es_ES-davefx-medium.onnx
│       └── es_ES-davefx-medium.onnx.json
├── tests/
│   └── ...
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

### Descripción de los módulos

| Directorio o archivo | Función |
|---|---|
| `agent/` | Comunicación con Nanobot mediante WebSocket. |
| `audio/` | Captura de audio, detección de activación, STT, TTS y efectos sonoros. |
| `core/` | Gestión de los estados de Jarvis. |
| `hardware/` | Control del hardware ReSpeaker. |
| `models/` | Modelos locales de reconocimiento y síntesis de voz. |
| `tests/` | Pruebas individuales y de integración. |
| `firmware-backup/` | Copia de seguridad del firmware del dispositivo. |
| `main.py` | Punto de entrada y coordinación del asistente. |

---

## Estados de Jarvis

El controlador de estados utiliza los LED del ReSpeaker para indicar la actividad del asistente.

| Estado | Significado |
|---|---|
| `IDLE` | Espera de la palabra de activación. |
| `WAKE_WORD` | Palabra de activación detectada. |
| `LISTENING` | Captura de la petición. |
| `THINKING` | Procesamiento de la petición. |
| `SPEAKING` | Reproducción de la respuesta. |
| `ERROR` | Indicación de error. |

---

## Requisitos

El proyecto se ha desarrollado y probado en **Fedora Linux 45**.

### Software

- Linux.
- Python 3.12.
- `pip`.
- PortAudio y los componentes de audio necesarios para SoundDevice.
- Acceso USB al ReSpeaker XVF3800.
- Nanobot instalado y configurado en un entorno Python independiente.
- Un proveedor y modelo de lenguaje configurados en Nanobot.
- Gateway de Nanobot habilitado para conexiones WebSocket.

### Hardware

- Dispositivo de entrada de audio compatible.
- Dispositivo de salida de audio.
- ReSpeaker XVF3800 para la configuración de hardware y los indicadores LED.

---

## Instalación

### 1. Clonar el repositorio

```bash
git clone <URL_DEL_REPOSITORIO>
cd jarvis-linux
```

### 2. Crear el entorno virtual

Se recomienda utilizar Python 3.12.

```bash
python3.12 -m venv .venv-wakeword
```

### 3. Activar el entorno

```bash
source .venv-wakeword/bin/activate
```

### 4. Instalar las dependencias

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Las dependencias Python del proyecto están recogidas en `requirements.txt`.

### 5. Comprobar los modelos

El repositorio incluye los modelos locales necesarios:

- `models/openwakeword/`
- `models/piper/`

No es necesario descargarlos de nuevo si se han obtenido correctamente al clonar el repositorio.

### 6. Configurar el acceso USB

El controlador del ReSpeaker utiliza PyUSB para comunicarse directamente con el dispositivo.

En el sistema de desarrollo se utiliza la siguiente regla udev para permitir el acceso al dispositivo sin ejecutar Jarvis como administrador:

```udev
SUBSYSTEM=="usb", ATTR{idVendor}=="2886", ATTR{idProduct}=="001a", MODE="0660", GROUP="wheel"
```

La regla debe instalarse en `/etc/udev/rules.d/` y las reglas de udev deben recargarse para que tenga efecto.

Es necesario adaptar el grupo si la distribución utiliza uno diferente.

---

## Configuración de Nanobot

Nanobot funciona como un servicio independiente de Jarvis.

Es responsable de:

- Recibir las peticiones procedentes de Jarvis.
- Comunicarse con el modelo de lenguaje configurado.
- Decidir cuándo utilizar herramientas.
- Ejecutar las herramientas disponibles.
- Devolver las respuestas al asistente.

La configuración de Nanobot, las credenciales del proveedor de IA y los parámetros del Gateway se mantienen fuera de este repositorio.

Jarvis utiliza el módulo `agent/nanobot_bridge.py` para conectarse al Gateway mediante WebSocket.

**Importante:** es necesario tener el Gateway de Nanobot configurado y en funcionamiento antes de iniciar Jarvis.

No se deben incluir claves API, tokens ni archivos de configuración privados en Git.

---

## Ejecución

El arranque requiere dos procesos independientes.

### 1. Iniciar Nanobot Gateway

Desde el directorio de instalación de Nanobot, activar su entorno virtual e iniciar el Gateway utilizando su configuración:

```bash
nanobot gateway
```

### 2. Iniciar Jarvis

Desde el directorio del proyecto:

```bash
cd jarvis-linux
source .venv-wakeword/bin/activate
python main.py
```

Jarvis establecerá la conexión con Nanobot y comenzará a esperar la palabra de activación.

No se recomienda ejecutar el asistente como `root` ni utilizar `sudo` para arrancarlo.

---

## Funcionamiento

La implementación actual utiliza un esquema **half-duplex**:

- Jarvis escucha la palabra de activación.
- Captura y procesa la petición.
- Genera una respuesta.
- Reproduce la respuesta mediante Piper.
- Cuando termina la reproducción, vuelve a activar la escucha.

Por tanto, no captura nuevas peticiones mientras está hablando.

La detección de la palabra de activación, el reconocimiento de voz, la comunicación con el agente, la síntesis de voz y el control de los LED están integrados en un flujo principal asíncrono.

---

## Pruebas

Los scripts de prueba se encuentran en `tests/`.

Permiten comprobar individualmente distintos componentes:

- Captura y reproducción de audio.
- Funcionamiento del micrófono.
- Control de los LED.
- Reconocimiento de voz.
- Síntesis de voz.
- Detección de la palabra de activación.
- Comunicación con Nanobot.
- Integración de los componentes.

Los scripts son herramientas de desarrollo y diagnóstico. No forman parte del flujo normal de ejecución de Jarvis.

---

## Seguridad

Algunas de las herramientas disponibles a través de Nanobot pueden ejecutar comandos y operar sobre el sistema.

Por ello:

- No se deben incluir credenciales en el repositorio.
- No se debe ejecutar Jarvis como administrador.
- El acceso al sistema debe limitarse mediante la configuración de seguridad de Nanobot.
- La configuración del Gateway debe mantenerse protegida.
- La ejecución de herramientas debe respetar los permisos y restricciones establecidos en Nanobot.

Jarvis y Nanobot son componentes independientes y sus respectivos entornos Python deben mantenerse separados.

---

## Estado del proyecto

Jarvis Linux es un proyecto personal y experimental en desarrollo.

La arquitectura principal y el flujo completo de interacción por voz han sido probados en el hardware indicado.

El proyecto constituye una implementación práctica de un asistente de voz local en Linux, combinando procesamiento de audio, modelos de IA, automatización y control de hardware.
