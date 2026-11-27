
import time

from audio.microphone import Microphone
from audio.sound_effects import SoundEffects

from hardware.respeaker_leds import ReSpeakerLEDs
from core.states import StateController


leds = ReSpeakerLEDs().connect()
states = StateController(leds)

microphone = Microphone()
sounds = SoundEffects()

try:
    states.idle()
    microphone.start()

    print("[TEST] Micrófono y animación IDLE activos")
    time.sleep(3)

    states.wake_word()
    states.listening()

    print("[TEST] Reproduciendo BLUP con LED LISTENING")
    sounds.listening()

    print("[TEST] BLUP reproducido correctamente")
    time.sleep(2)

finally:
    microphone.close()
    states.close()
    leds.close()
