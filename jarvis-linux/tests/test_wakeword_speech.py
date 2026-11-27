
import time

import numpy as np

from audio.microphone import Microphone
from audio.wakeword import WakeWordDetector


detector = WakeWordDetector(
    threshold=0.30,
    cooldown=2.0,
    consecutive_hits=2,
)

microphone = Microphone()

last_report = time.monotonic()
max_score = 0.0
last_rms = 0


def process_audio(audio):
    global last_report, max_score, last_rms

    detector.process(audio)

    max_score = max(max_score, detector.last_score)

    last_rms = int(
        np.sqrt(np.mean(audio.astype(np.float32) ** 2))
    )

    now = time.monotonic()

    if now - last_report >= 1.0:
        print(
            f"[AUDIO] RMS: {last_rms:5d} "
            f"| Score máximo: {max_score:.4f}"
        )

        max_score = 0.0
        last_report = now


try:
    microphone.callback = process_audio
    microphone.start()

    print("[TEST] Habla normalmente durante 15 segundos.")
    print("[TEST] Después di Hey Jarvis tres veces.")
    print("[TEST] Finalmente permanece en silencio.")
    print("[TEST] Duración: 60 segundos.")

    time.sleep(60)

finally:
    microphone.close()
