
"""
Reconocimiento de voz local para Jarvis.
Utiliza faster-whisper con ejecución en CPU. (Importante CPU, asi no ocupamos VRAM)
"""

import numpy as np
from faster_whisper import WhisperModel


class SpeechToText:
    SAMPLE_RATE = 16000

    def __init__(self, model_size="small"):
        print(f"[STT] Cargando modelo {model_size}...")

        self.model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
        )

        print("[STT] Modelo cargado")

    def transcribe(self, audio):
        """
        Recibe audio PCM mono int16.
        Devuelve el texto transcrito.
        """

        audio = np.asarray(audio, dtype=np.int16)

        if audio.size == 0:
            return ""

        # Whisper espera audio float32 normalizado entre -1 y 1.
        audio_float = audio.astype(np.float32) / 32768.0

        segments, info = self.model.transcribe(
            audio_float,
            language="es",
            beam_size=5,
            vad_filter=True,
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        return text
