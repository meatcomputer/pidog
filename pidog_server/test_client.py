import time
import json
from pidog_server.database import add_command, get_db_connection

def test_flow():
    print("Adding command: action -> bark")
    add_command("action", {"name": "bark", "step_count": 2})

    print("Waiting for execution...")
    time.sleep(2)

    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM commands ORDER BY id DESC LIMIT 1")
    cmd = c.fetchone()
    print(f"Command status: {cmd['status']}")
    print(f"Command result: {cmd['result']}")

    print("Reading latest sensor data...")
    c.execute("SELECT * FROM sensor_data ORDER BY id DESC LIMIT 1")
    sensor = c.fetchone()
    if sensor:
        print(f"Sensor Data ({sensor['sensor_type']}): {sensor['value']}")

    print("Reading latest vision log...")
    c.execute("SELECT * FROM vision_logs ORDER BY id DESC LIMIT 1")
    vision = c.fetchone()
    if vision:
        print(f"Vision: {vision['description']}")

    conn.close()

if __name__ == "__main__":
    test_flow()
