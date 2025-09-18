
# from Agentic_AI.llm import llm
# from Agentic_AI.tools.search_tool import run_search
# # from tools.search_tool import run_search


# def reverse_image_search(image_path: str):
#     """
#     Placeholder for reverse image search.
#     Ideally you would upload image -> get description/hash -> query search.
#     For now, simulate by querying Google with a filename or caption.    
#     """
#     query = f"Reverse image search for: {image_path}"
#     results = run_search(query)
#     return results

# def analyze_image_with_gemini(image_path: str, context: str = ""):
#     """
#     Send image + optional context to Gemini for manipulation/deepfake detection.
#     """
#     prompt = f"""
#     You are an image forensics expert.
#     Analyze this image ({image_path}).
#     Context: {context}
#     Tell if the image looks manipulated, deepfake, or real.
#     """
#     response = llm.invoke(prompt)
#         # Handle both string and AIMessage cases
#     if hasattr(response, "content"):
#         return response.content.strip()
#     elif isinstance(response, str):
#         return response.strip()
#     else:
#         return str(response).strip()

#     # return response.content













# Agentic_AI/tools/image_tools.py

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
