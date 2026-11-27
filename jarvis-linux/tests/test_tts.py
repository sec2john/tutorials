from audio.tts import TextToSpeech


tts = TextToSpeech()

print("\n[TEST] Probando síntesis de voz...\n")

tts.speak(
    "Hola. Soy Jarvis. "
    "Mi sistema de síntesis de voz está funcionando correctamente."
)

print("\n[TEST] Reproducción finalizada")
