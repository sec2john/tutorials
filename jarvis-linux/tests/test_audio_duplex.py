
import time

from audio.microphone import Microphone
from audio.sound_effects import SoundEffects


microphone = Microphone()
sounds = SoundEffects()

try:
    microphone.start()

    print("[TEST] Micrófono abierto")
    time.sleep(3)

    print("[TEST] Reproduciendo BLUP")
    sounds.listening()

    print("[TEST] BLUP reproducido correctamente")
    time.sleep(2)

finally:
    microphone.close()
