# Pidog Server

A database-centered control system for the Pidog robot.

## Features

- **Database-Driven Architecture**: Uses SQLite to manage commands and sensor data.
- **Single Initialization**: Initializes robot hardware once and listens for commands.
- **Sensor Polling**: Continuously updates sensor status (IMU, Battery, Distance, Touch) in the database.
- **Vision Pipeline**: periodically captures images, sends them to a remote Ollama instance for analysis, and logs the description.

## Installation

1.  Clone the repository to your Pidog (Raspberry Pi).
2.  Install dependencies:
    ```bash
    pip3 install -r requirements.txt
    ```
    (Note: `pidog`, `vilib`, and `robot_hat` are expected to be pre-installed on the Pidog system).

3.  Install the package (optional):
    ```bash
    pip3 install -e .
    ```

## Usage

Start the server:

```bash
python3 pidog_server/main.py --ollama http://<YOUR_OLLAMA_IP>:11434
```

Arguments:
- `--db`: Path to the SQLite database file (default: `pidog.db`).
- `--ollama`: URL of the Ollama server (default: `http://localhost:11434`).
- `--mock`: Run in mock mode (no hardware required).

## Architecture

### Database Schema

- **commands**: Stores commands to be executed.
    - `command`: Action name (e.g., `action`, `speak`).
    - `args`: JSON arguments.
    - `status`: `pending`, `processing`, `completed`, `failed`.
- **sensor_data**: Stores the latest sensor readings.
- **vision_logs**: Stores descriptions returned by the vision model.

### Client Example

See `pidog_server/test_client.py` for an example of how to insert commands and read data.

```python
from pidog_server.database import add_command

# Make the dog bark
add_command("action", {"name": "bark"})
```
