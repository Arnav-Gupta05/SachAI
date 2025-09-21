# Agentic_AI/tools/image_tools.py

import requests
import base64

from PIL import Image
from io import BytesIO

from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("GOOGLE_VISION_API_KEY")  # from .env

def load_image_bytes(image_input: str) -> bytes:
    """Loads image from URL or local path as bytes."""
    if image_input.startswith("http://") or image_input.startswith("https://"):
        response = requests.get(image_input)
        return response.content
    else:
        with open(image_input, "rb") as f:
            return f.read()

def reverse_image_search(image_input: str):
    """Uses Vision API Web Detection to find matches for an image."""
    image_bytes = load_image_bytes(image_input)
    image_base64 = base64.b64encode(image_bytes).decode()

    url = f"https://vision.googleapis.com/v1/images:annotate?key={API_KEY}"
    payload = {
        "requests": [
            {
                "image": {"content": image_base64},
                "features": [{"type": "WEB_DETECTION", "maxResults": 10}]
            }
        ]
    }

    response = requests.post(url, json=payload).json()

    web = response["responses"][0].get("webDetection", {})

    results = {
        "best_guess_labels": [label.get("label") for label in web.get("bestGuessLabels", [])],
        "full_matching_images": [img.get("url") for img in web.get("fullMatchingImages", [])],
        "pages_with_matching_images": [page.get("url") for page in web.get("pagesWithMatchingImages", [])],
        "visually_similar_images": [img.get("url") for img in web.get("visuallySimilarImages", [])]
    }

    return results
