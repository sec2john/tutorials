import time

from audio.microphone import Microphone
from audio.wakeword import WakeWordDetector
from audio.tts import TextToSpeech

detector = WakeWordDetector(threshold=0.30, cooldown=0)
tts = TextToSpeech()

def process_audio(audio):
    detector.process(audio)

    if detector.last_score >= 0.05:
        print(f"[SCORE] {detector.last_score:.3f}")

microphone = Microphone(callback=process_audio)

try:
    microphone.start()

    print("\nFASE 1: SILENCIO (5 segundos)")
    time.sleep(5)

    print("\nFASE 2: TTS")
    tts.speak(
        "Hola, buenas. Soy Jarvis, tu asistente personal."
    )

    print("\nFASE 3: SILENCIO TRAS TTS (10 segundos)")
    time.sleep(10)

finally:
    microphone.close()
