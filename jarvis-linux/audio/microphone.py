"""
Captura de audio del reSpeaker XVF3800 para Jarvis.
"""

import sounddevice as sd


class Microphone:
    DEVICE = 10
    SAMPLE_RATE = 16000
    CHANNELS = 6
    SELECTED_CHANNEL = 0
    BLOCK_SIZE = 1280

    def __init__(self, callback=None):
        self.callback = callback
        self.stream = None

    def start(self):
        if self.stream is not None:
            raise RuntimeError("El micrófono ya está iniciado")

        self.stream = sd.InputStream(
            device=self.DEVICE,
            samplerate=self.SAMPLE_RATE,
            channels=self.CHANNELS,
            dtype="int16",
            blocksize=self.BLOCK_SIZE,
            callback=self._audio_callback,
        )

        self.stream.start()
        print("[JARVIS] Micrófono iniciado")

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"[AUDIO] {status}")

        if self.callback is not None:
            audio = indata[:, self.SELECTED_CHANNEL].copy()
            self.callback(audio)

    def stop(self):
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None
            print("[JARVIS] Micrófono detenido")

    def close(self):
        self.stop()
