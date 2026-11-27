
import time

from audio.microphone import Microphone
from audio.sound_effects import SoundEffects
from audio.tts import TextToSpeech

from hardware.respeaker_leds import ReSpeakerLEDs
from core.states import StateController


leds = ReSpeakerLEDs().connect()
states = StateController(leds)

microphone = Microphone()
sounds = SoundEffects()
tts = TextToSpeech()

try:
    states.idle()
    microphone.start()

    print("[TEST] Sistema preparado")
    time.sleep(3)

    print("[TEST] WAKE_WORD")
    states.wake_word()

    print("[TEST] LISTENING")
    states.listening()

    sounds.listening()
    time.sleep(0.5)

    print("[TEST] THINKING")
    states.thinking()
    time.sleep(2)

    print("[TEST] SPEAKING")
    states.speaking()
    tts.speak("Prueba de reproducción de Jarvis.")

    print("[TEST] Regreso a IDLE")
    states.idle()

    time.sleep(2)

    print("[TEST] Segunda activación")
    states.wake_word()
    states.listening()

    sounds.listening()

    print("[TEST] Secuencia completada")

finally:
    microphone.close()
    states.close()
    leds.close()
