import time
import threading
from pathlib import Path

import sounddevice as sd
from openwakeword.model import Model

BASE = Path(__file__).parent
MODELS = BASE / "models" / "openwakeword"

detector = Model(
    wakeword_models=[str(MODELS / "hey_jarvis_v0.1.onnx")],
    inference_framework="onnx",
    enable_speex_noise_suppression=False,
    melspec_model_path=str(MODELS / "melspectrogram.onnx"),
    embedding_model_path=str(MODELS / "embedding_model.onnx"),
)

scores_window = []
lock = threading.Lock()

def audio_callback(indata, frames, time_info, status):
    if status:
        print("[AUDIO]", status)

    audio = indata[:, 0].copy()
    scores = detector.predict(audio)

    with lock:
        scores_window.append(scores["hey_jarvis_v0.1"])

print("[JARVIS] Detector iniciado")
print("Prueba cada frase por separado. Ctrl+C para terminar.")

try:
    with sd.InputStream(
        device=10,
        samplerate=16000,
        channels=6,
        dtype="int16",
        blocksize=1280,
        callback=audio_callback,
    ):
        while True:
            time.sleep(2)

            with lock:
                values = scores_window.copy()
                scores_window.clear()

            if values:
                print(
                    f"Máxima: {max(values):.4f} | "
                    f"Media: {sum(values) / len(values):.4f}"
                )

except KeyboardInterrupt:
    print("\n[JARVIS] Prueba finalizada")
