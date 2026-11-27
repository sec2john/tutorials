import time

from audio.microphone import Microphone
from audio.wakeword import WakeWordDetector

detector = WakeWordDetector(threshold=0.30, cooldown=0)

def process_audio(audio):
    detector.process(audio)

    if detector.last_score >= 0.05:
        print(f"[SCORE] {detector.last_score:.3f}")

microphone = Microphone(callback=process_audio)

try:
    microphone.start()

    print("\nFASE 1: SILENCIO (10 segundos)")
    time.sleep(10)

    print("\nFASE 2: HABLA NORMAL (10 segundos)")
    print("Habla normalmente, sin decir Hey Jarvis.")
    time.sleep(10)

    print("\nFASE 3: SILENCIO (10 segundos)")
    time.sleep(10)

finally:
    microphone.close()
