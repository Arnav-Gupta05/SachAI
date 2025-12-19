"""
agents/image_analyzer.py - CORRECTED VERSION
Analyzes ONLY the image itself. Does NOT fact-check claims.
"""

import base64
from io import BytesIO
from PIL import Image
import requests
import json

from langchain_core.output_parsers import StrOutputParser
from llm import llm
from prompts.image_prompt import image_analysis_prompt
from tools.image_tools import reverse_image_search


def load_image_as_base64(image_input: str) -> str:
    """Convert image (URL or local path) to base64 for Gemini."""
    if image_input.startswith("http://") or image_input.startswith("https://"):
        response = requests.get(image_input)
        image = Image.open(BytesIO(response.content))
    else:
        image = Image.open(image_input)

    buffered = BytesIO()
    image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


# Chain definition
image_analysis_chain = image_analysis_prompt | llm | StrOutputParser()


def analyze_image_only(image_input: str, claim: str = None) -> dict:
    """
    Analyzes ONLY the image for authenticity.
    Does NOT verify if the claim is true.
    
    Returns:
        dict with keys: verdict, reasoning, reverse_search_summary
    """
    
    # Step 1: Reverse image search (for provenance)
    try:
        reverse_results = reverse_image_search(image_input)
        reverse_summary = {
            "best_guess": reverse_results.get("best_guess_labels", []),
            "full_matches_count": len(reverse_results.get("full_matching_images", [])),
            "pages_with_matches_count": len(reverse_results.get("pages_with_matching_images", []))
        }
    except Exception as e:
        reverse_summary = {"error": str(e)}
    
    # Step 2: Load image for Gemini
    try:
        image_b64 = load_image_as_base64(image_input)
    except Exception as e:
        return {
            "verdict": "ERROR",
            "reasoning": f"Failed to load image: {str(e)}",
            "reverse_search_summary": reverse_summary
        }
    
    # Step 3: Gemini visual analysis
    # NOTE: We pass claim for context, but prompt explicitly says
    # "do NOT verify the claim, only analyze the image"
    claim_text = claim if claim else "No claim provided"
    
    try:
        gemini_result = image_analysis_chain.invoke({
            "image_base64": image_b64,
            "claim": claim_text,
            "reverse_search_info": json.dumps(reverse_summary)
        })
        
        # Parse JSON response
        # Remove markdown code blocks if present
        gemini_result = gemini_result.strip()
        if gemini_result.startswith("```json"):
            gemini_result = gemini_result[7:]
        if gemini_result.startswith("```"):
            gemini_result = gemini_result[3:]
        if gemini_result.endswith("```"):
            gemini_result = gemini_result[:-3]
        gemini_result = gemini_result.strip()
        
        result = json.loads(gemini_result)
        result["reverse_search_summary"] = reverse_summary
        return result
        
    except json.JSONDecodeError as e:
        return {
            "verdict": "ERROR",
            "reasoning": f"LLM returned invalid JSON: {str(e)}",
            "raw_output": gemini_result,
            "reverse_search_summary": reverse_summary
        }
    except Exception as e:
        return {
            "verdict": "ERROR",
            "reasoning": f"Image analysis failed: {str(e)}",
            "reverse_search_summary": reverse_summary
        }