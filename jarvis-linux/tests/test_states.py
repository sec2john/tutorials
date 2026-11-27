import time

from hardware.respeaker_leds import ReSpeakerLEDs
from core.states import StateController


def main():
    with ReSpeakerLEDs() as leds:
        states = StateController(leds)

        tests = [
            ("IDLE", states.idle),
            ("WAKE_WORD", states.wake_word),
            ("LISTENING", states.listening),
            ("THINKING", states.thinking),
            ("SPEAKING", states.speaking),
            ("ERROR", states.error),
        ]

        try:
            for name, activate in tests:
                print(f"\n[JARVIS] Probando {name} (5 segundos)")
                activate()
                time.sleep(5)

        except KeyboardInterrupt:
            print("\n[JARVIS] Prueba interrumpida")

        finally:
            states.close()
            leds.set_ring_colors([0] * 12)
            leds.set_effect("off")
            print("[JARVIS] Prueba finalizada. LEDs apagados.")


if __name__ == "__main__":
    main()
