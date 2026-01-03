import time
import json
import logging
import threading

# Mock Pidog if not available
try:
    from pidog import Pidog
    HAS_PIDOG = True
except ImportError:
    HAS_PIDOG = False
    logging.warning("Pidog package not found. Using Mock Pidog.")

class MockPidog:
    def __init__(self):
        self.legs_action_buffer = []
        self.head_action_buffer = []
        self.tail_action_buffer = []
        self.pitch = 0
        self.roll = 0
        self.accData = [0, 0, 0]
        self.gyroData = [0, 0, 0]
        self.distance = MockValue()
        self.dual_touch = MockTouch()
        self.rgb_strip = MockRGB()
        logging.info("Mock Pidog initialized")

    def do_action(self, action_name, step_count=1, speed=50):
        logging.info(f"Mock Pidog doing action: {action_name}")
        time.sleep(0.5)

    def speak(self, text):
        logging.info(f"Mock Pidog speaking: {text}")

    def read_distance(self):
        return 100.0

    def get_battery_voltage(self):
        return 7.4

    def close(self):
        logging.info("Mock Pidog closed")

class MockValue:
    value = 100.0

class MockTouch:
    def read(self):
        return 'N'

class MockRGB:
    def set_mode(self, mode, color, brightness=1):
        pass
    def close(self):
        pass

class RobotController:
    def __init__(self, use_mock=False):
        self.use_mock = use_mock or not HAS_PIDOG
        if self.use_mock:
            self.dog = MockPidog()
        else:
            self.dog = Pidog()
            # Wait for init
            time.sleep(1)

    def execute_command(self, command, args):
        logging.info(f"Executing command: {command} with args: {args}")
        try:
            if command == "action":
                name = args.get("name")
                step_count = args.get("step_count", 1)
                speed = args.get("speed", 50)
                self.dog.do_action(name, step_count=step_count, speed=speed)
            elif command == "speak":
                text = args.get("text")
                self.dog.speak(text)
            elif command == "stop":
                self.dog.close() # Or specialized stop method
                if not self.use_mock:
                    # Re-init might be needed if close kills everything?
                    # Pidog.close() seems to stop threads.
                    # Maybe we just want 'stop_and_lie'?
                    self.dog.stop_and_lie()
            else:
                return f"Unknown command: {command}"
            return "Success"
        except Exception as e:
            logging.error(f"Error executing command: {e}")
            return f"Error: {str(e)}"

    def get_sensor_data(self):
        data = {
            "battery": self.dog.get_battery_voltage(),
            "distance": self.dog.read_distance(),
            "imu": {
                "pitch": getattr(self.dog, 'pitch', 0),
                "roll": getattr(self.dog, 'roll', 0),
                "acc": getattr(self.dog, 'accData', [0,0,0]),
                "gyro": getattr(self.dog, 'gyroData', [0,0,0])
            }
        }
        # Add touch if available
        if hasattr(self.dog, 'dual_touch'):
             data["touch"] = self.dog.dual_touch.read()

        return data

    def close(self):
        self.dog.close()
