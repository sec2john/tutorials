
import wave

from audio.stt import SpeechToText

AUDIO_FILE = "/tmp/respeaker-test-voice.wav"

with wave.open(AUDIO_FILE, "rb") as wav:
    channels = wav.getnchannels()
    sample_rate = wav.getframerate()
    sample_width = wav.getsampwidth()
    frames = wav.readframes(wav.getnframes())

print(f"[TEST] Canales: {channels}")
print(f"[TEST] Frecuencia: {sample_rate} Hz")
print(f"[TEST] Bytes por muestra: {sample_width}")

if sample_rate != 16000 or sample_width != 2:
    raise ValueError("Formato de audio no compatible")

import numpy as np

audio = np.frombuffer(frames, dtype=np.int16)

# Seleccionar el canal 1 (índice 0).
if channels == 6:
    audio = audio.reshape(-1, 6)[:, 0].copy()
elif channels != 1:
    raise ValueError(f"Número de canales no esperado: {channels}")

stt = SpeechToText(model_size="small")

print("\n[STT] Transcribiendo...")

result = stt.transcribe(audio)

print("\n[RESULTADO]")
print(result)
