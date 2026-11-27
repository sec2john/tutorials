import time

from audio.microphone import Microphone
from audio.wakeword import WakeWordDetector

detector = WakeWordDetector(threshold=0.30, cooldown=2.0)

blocks = 0
max_score = 0.0
last_report = time.monotonic()


def process_audio(audio):
    global blocks, max_score, last_report

    detected = detector.process(audio)
    blocks += 1

    score = detector.last_score
    max_score = max(max_score, score)

    if detected:
        print("\n[JARVIS] ¡HEY JARVIS DETECTADO!")

    now = time.monotonic()

    if now - last_report >= 2:
        print(
            f"\rBloques: {blocks:4d} | "
            f"Puntuación máxima: {max_score:.4f}",
            end="",
            flush=True,
        )
        max_score = 0.0
        last_report = now


microphone = Microphone(callback=process_audio)

try:
    microphone.start()
    print("[JARVIS] Di Hey Jarvis para activar la detección")

    while True:
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\n[JARVIS] Prueba finalizada")

finally:
    microphone.close()
