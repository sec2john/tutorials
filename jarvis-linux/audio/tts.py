"""
Síntesis de voz local para Jarvis.
Utiliza Piper con la voz Davefx Medium (es_ES).
Reproduce el audio por los altavoces (Los míos son Logitech USB.)
"""

import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd
from scipy.signal import resample_poly


class TextToSpeech:
    OUTPUT_DEVICE = 9
    OUTPUT_RATE = 44100

    def __init__(self):
        project_dir = Path(__file__).resolve().parent.parent

        self.piper = (
            project_dir / ".venv-wakeword" / "bin" / "piper"
        )

        self.model = (
            project_dir / "models" / "piper"
            / "es_ES-davefx-medium.onnx"
        )

        self.model_config = Path(
            str(self.model) + ".json"
        )

        for path in (self.piper, self.model, self.model_config):
            if not path.is_file():
                raise FileNotFoundError(
                    f"No se encuentra el archivo: {path}"
                )

        print("[TTS] Piper inicializado")
        print("[TTS] Voz: Davefx Medium (es_ES)")

    def speak(self, text):
        """
        Genera y reproduce una respuesta hablada.
        """

        text = text.strip()

        if not text:
            return

        with tempfile.TemporaryDirectory(prefix="jarvis-tts-") as tmp:
            wav_path = Path(tmp) / "speech.wav"

            command = [
                str(self.piper),
                "-m", str(self.model),
                "-c", str(self.model_config),
                "-f", str(wav_path),
            ]

            subprocess.run(
                command,
                input=text,
                text=True,
                capture_output=True,
                check=True,
            )

            audio, input_rate = self._read_wav(wav_path)

            if input_rate != self.OUTPUT_RATE:
                divisor = math.gcd(input_rate, self.OUTPUT_RATE)

                audio = resample_poly(
                    audio,
                    self.OUTPUT_RATE // divisor,
                    input_rate // divisor,
                    axis=0,
                )

            sd.play(
                audio,
                samplerate=self.OUTPUT_RATE,
                device=self.OUTPUT_DEVICE,
            )
            sd.wait()

    @staticmethod
    def _read_wav(path):
        """Lee un WAV PCM de 16 bits."""

        with wave.open(str(path), "rb") as wav:
            channels = wav.getnchannels()
            sample_rate = wav.getframerate()
            sample_width = wav.getsampwidth()
            frames = wav.getnframes()

            if sample_width != 2:
                raise ValueError(
                    f"Formato PCM no compatible: {sample_width * 8} bits"
                )

            raw_audio = wav.readframes(frames)

        audio = np.frombuffer(raw_audio, dtype=np.int16)

        if channels > 1:
            audio = audio.reshape(-1, channels)

        audio = audio.astype(np.float32) / 32768.0

        return audio, sample_rate

