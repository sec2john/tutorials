
import time
import numpy as np

from audio.microphone import Microphone
from audio.voice_capture import VoiceCapture
from audio.stt import SpeechToText


capture = VoiceCapture()
stt = SpeechToText(model_size="small")

microphone = Microphone()
audio_queue = []


def on_audio(audio):
    result = capture.process(audio)

    if result is not None:
        audio_queue.append(result)


microphone.callback = on_audio

try:
    print("\n[TEST] Habla después de la activación.")
    print("[TEST] Deja de hablar para finalizar la captura.")
    print("[TEST] Ctrl+C para salir.\n")

    microphone.start()

    while True:
        if audio_queue:
            audio = audio_queue.pop(0)

            duration = len(audio) / capture.SAMPLE_RATE
            print(f"\n[TEST] Audio capturado: {duration:.2f} s")
            print("[STT] Transcribiendo...")

            text = stt.transcribe(audio)

            print(f"\n[JARVIS] Has dicho: {text}\n")

        time.sleep(0.05)

except KeyboardInterrupt:
    print("\n[TEST] Finalizando...")

finally:
    microphone.close()
