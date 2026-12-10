try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO
from automatic_access_gate_error import AutomaticAccessGateError


class AutomaticAccessGate:
    PIR_PIN = 11

    def __init__(self):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(self.PIR_PIN, GPIO.IN)

    def is_person_detected(self) -> bool:
        reading = GPIO.input(self.PIR_PIN)
        if reading == GPIO.HIGH:
            return True
        if reading == GPIO.LOW:
            return False
        raise AutomaticAccessGateError(f"Invalid PIR sensor reading: {reading}")

    def set_gate_angle(self, angle: float) -> None:
        pass

    def update_gate(self) -> None:
        pass

    def close_gate_override(self) -> None:
        pass

    def cleanup(self) -> None:
        GPIO.cleanup()