import time
import logging
import threading
import argparse
import json
import sys
import os

# Add parent directory to path to allow imports if running from pidog_server
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pidog_server.database import init_db, get_pending_commands, update_command_status, log_sensor_data, log_vision
from pidog_server.controller import RobotController
from pidog_server.vision import VisionSystem

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def control_loop(controller, db_file):
    logging.info("Starting Control Loop")
    while True:
        try:
            # 1. Check for commands
            commands = get_pending_commands(db_file)
            for cmd in commands:
                logging.info(f"Processing command ID {cmd['id']}: {cmd['command']}")
                update_command_status(cmd['id'], 'processing', db_file=db_file)

                args = json.loads(cmd['args']) if cmd['args'] else {}
                result = controller.execute_command(cmd['command'], args)

                status = 'completed' if not result.startswith('Error') else 'failed'
                update_command_status(cmd['id'], status, result, db_file=db_file)

            # 2. Poll Sensors
            data = controller.get_sensor_data()
            # Log specific sensors individually or as a blob?
            # Let's log important ones individually for querying, or one big JSON
            log_sensor_data("status", json.dumps(data), db_file=db_file)

            time.sleep(0.1) # 10Hz control loop

        except Exception as e:
            logging.error(f"Error in control loop: {e}")
            time.sleep(1)

def vision_loop(vision, db_file):
    logging.info("Starting Vision Loop")
    while True:
        try:
            # Capture
            img_b64 = vision.capture_image()
            if img_b64:
                # Analyze
                description = vision.analyze_image(img_b64)
                logging.info(f"Vision saw: {description}")
                log_vision(description, db_file=db_file)

            time.sleep(5) # Run vision every 5 seconds (Ollama is slow)

        except Exception as e:
            logging.error(f"Error in vision loop: {e}")
            time.sleep(5)

def main():
    parser = argparse.ArgumentParser(description='Pidog Database Centered Server')
    parser.add_argument('--db', default='pidog.db', help='Path to SQLite database')
    parser.add_argument('--ollama', default='http://localhost:11434', help='Ollama URL')
    parser.add_argument('--mock', action='store_true', help='Use mock robot and vision')
    args = parser.parse_args()

    # Init DB
    init_db(args.db)

    # Init Controller
    controller = RobotController(use_mock=args.mock)

    # Init Vision
    vision = VisionSystem(ollama_url=args.ollama, use_mock=args.mock)

    # Threads
    control_thread = threading.Thread(target=control_loop, args=(controller, args.db), daemon=True)
    vision_thread = threading.Thread(target=vision_loop, args=(vision, args.db), daemon=True)

    control_thread.start()
    vision_thread.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Shutting down...")
        controller.close()
        vision.close()

if __name__ == "__main__":
    main()
