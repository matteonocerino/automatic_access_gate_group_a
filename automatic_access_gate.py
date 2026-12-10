import math

try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    from mock import GPIO
from automatic_access_gate_error import AutomaticAccessGateError


class AutomaticAccessGate:
    PIR_PIN = 11    # pin fisico (BOARD) collegato all'OUT del PIR
    SERVO_PIN = 12  # pin fisico (BOARD) collegato al segnale del servo
    BUTTON_PIN = 13  # pin fisico (BOARD) collegato al pulsante
    SERVO_FREQ = 50  # Hz

    def __init__(self):
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(self.PIR_PIN, GPIO.IN)
        GPIO.setup(self.BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

        GPIO.setup(self.SERVO_PIN, GPIO.OUT)
        self.servo = GPIO.PWM(self.SERVO_PIN, self.SERVO_FREQ)
        self.servo.start(self._angle_to_duty(0.0))
        self.gate_angle = 0.0
        self.gate_open = False

    @staticmethod
    def _angle_to_duty(angle: float) -> float:
        # 0° -> 2.5% (0.5 ms), 180° -> 12.5% (2.5 ms) su un periodo di 20 ms
        return 2.5 + angle / 18.0

    def is_person_detected(self) -> bool:
        reading = GPIO.input(self.PIR_PIN)
        if reading == GPIO.HIGH:
            return True
        if reading == GPIO.LOW:
            return False
        raise AutomaticAccessGateError(f"Invalid PIR sensor reading: {reading}")

    def set_gate_angle(self, angle: float) -> None:
        if (isinstance(angle, bool)
                or not isinstance(angle, (int, float))
                or not math.isfinite(angle)
                or not 0.0 <= angle <= 180.0):
            raise AutomaticAccessGateError(f"Invalid gate angle: {angle!r}")

        self.servo.ChangeDutyCycle(self._angle_to_duty(angle))
        self.gate_angle = float(angle)
        self.gate_open = angle > 0.0

    def update_gate(self) -> None:
        if self.is_person_detected():
            self.set_gate_angle(90.0)
        else:
            self.set_gate_angle(0.0)

    def close_gate_override(self) -> None:
        if GPIO.input(self.BUTTON_PIN) == GPIO.HIGH:
            self.set_gate_angle(0.0)

    def cleanup(self) -> None:
        self.servo.stop()
        GPIO.cleanup()