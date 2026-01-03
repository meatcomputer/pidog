import time
import base64
import logging
import requests
import cv2
import numpy as np

# Mock Vilib if not available (for development on non-Pi)
try:
    from vilib import Vilib
    HAS_VILIB = True
except ImportError:
    HAS_VILIB = False
    logging.warning("Vilib not found. Using Mock Vision.")

class VisionSystem:
    def __init__(self, ollama_url="http://localhost:11434", model="llama3.2-vision", use_mock=False):
        self.ollama_url = ollama_url
        self.model = model
        self.use_mock = use_mock or not HAS_VILIB

        if not self.use_mock:
            try:
                # Initialize Vilib
                Vilib.camera_start(vflip=False, hflip=False)
                # We need to wait a bit for camera to start
                time.sleep(1)
            except Exception as e:
                logging.error(f"Failed to start Vilib: {e}")
                self.use_mock = True

    def capture_image(self):
        if self.use_mock:
            # Generate a dummy image (black square)
            img = np.zeros((480, 640, 3), dtype=np.uint8)
            # Draw something?
            cv2.putText(img, "Mock Vision", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            ret, buffer = cv2.imencode('.jpg', img)
            return base64.b64encode(buffer).decode('utf-8')
        else:
            # Vilib runs a thread updating Vilib.img
            # We assume Vilib.img contains the numpy array of the image
            if hasattr(Vilib, 'img') and Vilib.img is not None:
                ret, buffer = cv2.imencode('.jpg', Vilib.img)
                return base64.b64encode(buffer).decode('utf-8')
            else:
                logging.warning("Vilib.img is None")
                return None

    def analyze_image(self, base64_image):
        if not base64_image:
            return "No image captured."

        try:
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": "Describe what you see in this image in one sentence.",
                        "images": [base64_image]
                    }
                ],
                "stream": False
            }

            response = requests.post(f"{self.ollama_url}/api/chat", json=payload)
            response.raise_for_status()
            result = response.json()
            return result.get("message", {}).get("content", "No description generated.")

        except Exception as e:
            logging.error(f"Ollama error: {e}")
            return f"Error analyzing image: {e}"

    def close(self):
        if not self.use_mock:
            Vilib.camera_close()
