
"""
Detección de la palabra de activación Hey Jarvis.
Utiliza openWakeWord con modelos ONNX.
"""

import time
from pathlib import Path

from openwakeword.model import Model


class WakeWordDetector:
    SAMPLE_RATE = 16000
    BLOCK_SIZE = 1280
    MODEL_NAME = "hey_jarvis_v0.1"

    def __init__(
        self,
        threshold=0.30,
        cooldown=2.0,
        consecutive_hits=2,
    ):
        project_dir = Path(__file__).resolve().parent.parent
        models_dir = project_dir / "models" / "openwakeword"

        self.detector = Model(
            wakeword_models=[
                str(models_dir / f"{self.MODEL_NAME}.onnx")
            ],
            inference_framework="onnx",
            enable_speex_noise_suppression=False,
            melspec_model_path=str(
                models_dir / "melspectrogram.onnx"
            ),
            embedding_model_path=str(
                models_dir / "embedding_model.onnx"
            ),
        )

        self.threshold = threshold
        self.cooldown = cooldown
        self.consecutive_hits = consecutive_hits

        self.last_score = 0.0
        self.last_detection = 0.0
        self._consecutive_count = 0

    def process(self, audio):
        """
        Procesa un bloque PCM.
        Devuelve True cuando confirma Hey Jarvis.
        """

        if len(audio) != self.BLOCK_SIZE:
            raise ValueError(
                f"Se esperaban {self.BLOCK_SIZE} muestras; "
                f"se recibieron {len(audio)}"
            )

        scores = self.detector.predict(audio)
        self.last_score = float(scores[self.MODEL_NAME])

        now = time.monotonic()

        if self.last_score >= self.threshold:
            self._consecutive_count += 1
        else:
            self._consecutive_count = 0

        if self._consecutive_count >= self.consecutive_hits:
            self._consecutive_count = 0

            if now - self.last_detection >= self.cooldown:
                self.last_detection = now
                return True

        return False

    def reset(self):
        """Reinicia el contexto acústico y las predicciones."""
        self.detector.reset()
        self.last_score = 0.0
        self._consecutive_count = 0
