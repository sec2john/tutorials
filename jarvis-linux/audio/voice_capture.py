
"""
Captura de frases de voz mediante detección de silencio.
Recibe bloques PCM mono int16 del ReSpeaker XVF3800.
"""

from collections import deque

import numpy as np


class VoiceCapture:
    SAMPLE_RATE = 16000
    BLOCK_SIZE = 1280

    def __init__(
        self,
        speech_threshold=500,
        silence_threshold=300,
        silence_duration=0.8,
        min_speech_duration=0.3,
        max_duration=15.0,
        pre_roll_duration=0.32,
    ):
        self.speech_threshold = speech_threshold
        self.silence_threshold = silence_threshold

        self.silence_blocks = int(
            silence_duration * self.SAMPLE_RATE / self.BLOCK_SIZE
        )
        self.min_speech_samples = int(
            min_speech_duration * self.SAMPLE_RATE
        )
        self.max_samples = int(max_duration * self.SAMPLE_RATE)
        self.pre_roll_blocks = max(
            1,
            int(pre_roll_duration * self.SAMPLE_RATE / self.BLOCK_SIZE),
        )

        self.pre_roll = deque(maxlen=self.pre_roll_blocks)

        self.recording = False
        self.audio_buffer = []
        self.silent_blocks = 0

    def process(self, audio):
        """
        Procesa un bloque de audio.

        Devuelve un ndarray int16 cuando termina una frase.
        Devuelve None mientras sigue escuchando.
        """

        audio = np.asarray(audio, dtype=np.int16)

        if audio.ndim != 1 or len(audio) != self.BLOCK_SIZE:
            raise ValueError(
                f"Se esperaba un bloque mono de {self.BLOCK_SIZE} muestras"
            )

        rms = float(np.sqrt(np.mean(audio.astype(np.float32) ** 2)))

        if not self.recording:
            self.pre_roll.append(audio.copy())

            if rms >= self.speech_threshold:
                self.recording = True
                self.audio_buffer = list(self.pre_roll)
                self.silent_blocks = 0
                self.pre_roll.clear()

            return None

        self.audio_buffer.append(audio.copy())

        if rms < self.silence_threshold:
            self.silent_blocks += 1
        else:
            self.silent_blocks = 0

        total_samples = sum(len(block) for block in self.audio_buffer)

        finished = (
            self.silent_blocks >= self.silence_blocks
            or total_samples >= self.max_samples
        )

        if not finished:
            return None

        result = np.concatenate(self.audio_buffer)

        self.reset()

        if len(result) < self.min_speech_samples:
            return None

        return result

    def reset(self):
        """Restablece el detector para capturar otra frase."""

        self.recording = False
        self.audio_buffer = []
        self.silent_blocks = 0
        self.pre_roll.clear()
