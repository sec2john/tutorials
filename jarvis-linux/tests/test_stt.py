
from faster_whisper import WhisperModel

print("[STT] Cargando modelo small...")

model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8",
)

print("[STT] Modelo cargado")

segments, info = model.transcribe(
    "/tmp/respeaker-test-voice.wav",
    language="es",
    beam_size=5,
    vad_filter=True,
)

print(f"\nIdioma: {info.language}")
print(f"Probabilidad: {info.language_probability:.2f}")
print("\nTranscripción:")

for segment in segments:
    print(segment.text)
