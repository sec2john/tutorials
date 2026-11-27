import time

from audio.microphone import Microphone
from audio.wakeword import WakeWordDetector

detector = WakeWordDetector(
    threshold=0.30,
    cooldown=2.0,
)

def process_audio(audio):
    detector.process(audio)

    if detector.last_score >= 0.10:
        print(f"[SCORE] {detector.last_score:.3f}")

microphone = Microphone(callback=process_audio)

try:
    print("[TEST] Micrófono abierto.")
    print("[TEST] No pronuncies la palabra de activación.")
    print("[TEST] Medición durante 30 segundos.")

    microphone.start()
    time.sleep(30)

finally:
    microphone.close()
    print("[TEST] Finalizado.")
