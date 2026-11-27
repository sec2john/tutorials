import time
import numpy as np

from audio.microphone import Microphone


def process_audio(audio):
    rms = np.sqrt(np.mean(audio.astype(np.float32) ** 2))
    peak = np.max(np.abs(audio.astype(np.int32)))

    print(f"Bloque recibido: RMS={rms:.1f} | Pico={peak}")


def main():
    mic = Microphone(callback=process_audio)

    try:
        mic.start()
        time.sleep(5)
    except KeyboardInterrupt:
        pass
    finally:
        mic.stop()


if __name__ == "__main__":
    main()
