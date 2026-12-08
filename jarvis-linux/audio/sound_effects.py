
"""
Efectos de sonido de Jarvis. BUUP!
"""

import numpy as np
import sounddevice as sd


class SoundEffects:
    OUTPUT_DEVICE = 9
    SAMPLE_RATE = 44100

    def listening(self):
        """BLUP electrónico al activar la escucha."""

        rate = self.SAMPLE_RATE
        duration = 0.11

        t = np.arange(
            int(duration * rate),
            dtype=np.float32
        ) / rate

        # Caída rápida de tono: sonido redondo tipo BLUP.
        frequency = 720 - 390 * (t / duration)
        phase = 2 * np.pi * np.cumsum(frequency) / rate

        # Fundamental y armónico para darle cuerpo.
        tone = (
            np.sin(phase)
            + 0.30 * np.sin(2 * phase)
        )

        # Ataque inmediato y caída suave.
        envelope = (
            (1 - np.exp(-t * 900))
            * np.exp(-t * 32)
        )

        audio = 0.65 * tone * envelope
        audio = audio.astype(np.float32)

        sd.play(
            audio,
            samplerate=rate,
            device=self.OUTPUT_DEVICE,
        )
        sd.wait()
