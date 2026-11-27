
"""
Control de los LEDs del reSpeaker XVF3800 mediante USB.
Protocolo basado en la implementación oficial de Seeed.
"""

import struct

import usb.core
import usb.util


class ReSpeakerLEDs:
    VID = 0x2886
    PID = 0x001A
    TIMEOUT = 100000

    RESID = 20
    LED_COUNT = 12

    EFFECTS = {
        "off": 0,
        "breath": 1,
        "rainbow": 2,
        "solid": 3,
        "doa": 4,
        "ring": 5,
    }

    def __init__(self):
        self.device = None

    def connect(self):
        """Localiza el dispositivo y abre la conexión USB."""
        self.device = usb.core.find(
            idVendor=self.VID,
            idProduct=self.PID,
        )

        if self.device is None:
            raise RuntimeError("No se encuentra el reSpeaker XVF3800")

        return self

    def _write(self, command_id, payload):
        """Escribe un parámetro mediante USB vendor control."""
        if self.device is None:
            raise RuntimeError("Dispositivo no conectado")

        return self.device.ctrl_transfer(
            usb.util.CTRL_OUT
            | usb.util.CTRL_TYPE_VENDOR
            | usb.util.CTRL_RECIPIENT_DEVICE,
            0,
            command_id,
            self.RESID,
            payload,
            self.TIMEOUT,
        )

    def set_effect(self, effect):
        if isinstance(effect, str):
            effect = self.EFFECTS[effect.lower()]

        if not 0 <= effect <= 5:
            raise ValueError("Efecto fuera de rango (0-5)")

        self._write(12, bytes([effect]))

    def set_brightness(self, brightness):
        if not 0 <= brightness <= 255:
            raise ValueError("Brillo fuera de rango (0-255)")

        self._write(13, bytes([brightness]))

    def set_gammify(self, enabled):
        self._write(14, bytes([int(bool(enabled))]))

    def set_speed(self, speed):
        if not 0 <= speed <= 255:
            raise ValueError("Velocidad fuera de rango (0-255)")

        self._write(15, bytes([speed]))

    def set_color(self, color):
        """Recibe RGB como entero, por ejemplo 0x0000FF = azul."""
        if not 0 <= color <= 0xFFFFFF:
            raise ValueError("Color RGB fuera de rango")

        self._write(16, struct.pack("<I", color))

    def set_ring_colors(self, colors):
        """
        Establece el color individual de los 12 LEDs.

        colors: lista de 12 enteros RGB (0xRRGGBB).
        El índice 0 corresponde a las 18:00.
        Los índices avanzan en sentido horario.
        """
        if len(colors) != self.LED_COUNT:
            raise ValueError("Se necesitan exactamente 12 colores")

        for color in colors:
            if not isinstance(color, int) or not 0 <= color <= 0xFFFFFF:
                raise ValueError("Cada color debe ser un entero RGB de 24 bits")

        payload = struct.pack("<12I", *colors)
        self._write(19, payload)

    def close(self):
        if self.device is not None:
            usb.util.dispose_resources(self.device)
            self.device = None

    def __enter__(self):
        return self.connect()

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
