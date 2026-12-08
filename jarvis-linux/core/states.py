import math
import time
from enum import Enum, auto
from threading import Event, Lock, Thread


class JarvisState(Enum):
    IDLE = auto()
    WAKE_WORD = auto()
    LISTENING = auto()
    THINKING = auto()
    SPEAKING = auto()
    ERROR = auto()

#Clase para controlar los estados del reSpekaer (colores)
class StateController:
    PROFILES = {
        JarvisState.WAKE_WORD: {
            "color": 0xFFFF00,
            "brightness": 200,
            "effect": "solid",
        },
        JarvisState.SPEAKING: {
            "color": 0x00FFFF,
            "brightness": 120,
            "effect": "solid",
        },
    }

    IDLE_COLOR = 0x0000FF
    IDLE_PERIOD = 6.0
    IDLE_MIN_BRIGHTNESS = 35
    IDLE_MAX_BRIGHTNESS = 120

    LISTENING_COLOR = 0xFFFF00
    LISTENING_PERIOD = 1.8
    LISTENING_MIN_BRIGHTNESS = 65
    LISTENING_MAX_BRIGHTNESS = 200

    THINKING_COLOR = 0x00BFFF
    THINKING_TAIL = (1.0, 0.65, 0.40, 0.25, 0.14, 0.07, 0.03)

    FRAME_DELAY = 0.04
    ERROR_INTERVAL = 0.5

    def __init__(self, leds):
        self.leds = leds
        self.current_state = None
        self._animation_thread = None
        self._animation_stop = None
        self._state_lock = Lock()

    @staticmethod
    def _scale_color(color, factor):
        r = (color >> 16) & 0xFF
        g = (color >> 8) & 0xFF
        b = color & 0xFF

        return (
            (int(r * factor) << 16)
            | (int(g * factor) << 8)
            | int(b * factor)
        )
    #efecto respiración
    def _animate_breathing(
        self, stop_event, color, period, min_brightness, max_brightness
    ):
        start = time.monotonic()

        try:
            while not stop_event.is_set():
                elapsed = time.monotonic() - start

                wave = (
                    1 - math.cos(2 * math.pi * elapsed / period)
                ) / 2

                brightness = min_brightness + (
                    max_brightness - min_brightness
                ) * wave

                scaled_color = self._scale_color(
                    color, brightness / 255
                )

                self.leds.set_ring_colors(
                    [scaled_color] * 12
                )

                if stop_event.wait(self.FRAME_DELAY):
                    break

        except Exception as exc:
            print(f"[JARVIS] Error en animación: {exc}")

    def _animate_idle(self, stop_event):
        self._animate_breathing(
            stop_event,
            self.IDLE_COLOR,
            self.IDLE_PERIOD,
            self.IDLE_MIN_BRIGHTNESS,
            self.IDLE_MAX_BRIGHTNESS,
        )

    def _animate_listening(self, stop_event):
        self._animate_breathing(
            stop_event,
            self.LISTENING_COLOR,
            self.LISTENING_PERIOD,
            self.LISTENING_MIN_BRIGHTNESS,
            self.LISTENING_MAX_BRIGHTNESS,
        )

    def _animate_thinking(self, stop_event):
        head = 0

        try:
            while not stop_event.is_set():
                colors = [0] * 12

                for offset, intensity in enumerate(self.THINKING_TAIL):
                    index = (head - offset) % 12
                    colors[index] = self._scale_color(
                        self.THINKING_COLOR, intensity
                    )

                self.leds.set_ring_colors(colors)
                head = (head + 1) % 12

                if stop_event.wait(self.FRAME_DELAY):
                    break

        except Exception as exc:
            print(f"[JARVIS] Error en animación THINKING: {exc}")

    def _animate_error(self, stop_event):
        illuminated = True

        try:
            while not stop_event.is_set():
                color = 0xFF0000 if illuminated else 0

                self.leds.set_ring_colors([color] * 12)
                illuminated = not illuminated

                if stop_event.wait(self.ERROR_INTERVAL):
                    break

        except Exception as exc:
            print(f"[JARVIS] Error en animación ERROR: {exc}")

    def _start_animation(self, target):
        self._animation_stop = Event()

        self._animation_thread = Thread(
            target=target,
            args=(self._animation_stop,),
            name="JarvisLEDAnimation",
            daemon=True,
        )

        self._animation_thread.start()

    def _stop_animation(self):
        if self._animation_stop is not None:
            self._animation_stop.set()

        if self._animation_thread is not None:
            self._animation_thread.join()

        self._animation_thread = None
        self._animation_stop = None

    def set_state(self, state):
        if not isinstance(state, JarvisState):
            raise ValueError(f"Estado no válido: {state!r}")

        with self._state_lock:
            if state == self.current_state:
                return

            # Detener cualquier animación antes de cambiar los LEDs.
            self._stop_animation()

            if state in (JarvisState.IDLE, JarvisState.LISTENING,
                         JarvisState.THINKING, JarvisState.ERROR):

                self.leds.set_brightness(255)
                self.leds.set_effect("ring")

                animations = {
                    JarvisState.IDLE: self._animate_idle,
                    JarvisState.LISTENING: self._animate_listening,
                    JarvisState.THINKING: self._animate_thinking,
                    JarvisState.ERROR: self._animate_error,
                }

                self._start_animation(animations[state])

            else:
                profile = self.PROFILES[state]

                self.leds.set_brightness(profile["brightness"])
                self.leds.set_color(profile["color"])
                self.leds.set_effect(profile["effect"])

            self.current_state = state
            print(f"[JARVIS] Estado: {state.name}")

    def idle(self):
        self.set_state(JarvisState.IDLE)

    def wake_word(self):
        self.set_state(JarvisState.WAKE_WORD)

    def listening(self):
        self.set_state(JarvisState.LISTENING)

    def thinking(self):
        self.set_state(JarvisState.THINKING)

    def speaking(self):
        self.set_state(JarvisState.SPEAKING)

    def error(self):
        self.set_state(JarvisState.ERROR)

    def close(self):
        with self._state_lock:
            self._stop_animation()
            self.current_state = None
