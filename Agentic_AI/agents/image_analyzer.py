#Updated code # Agentic AI - Image Analyzer Module

import base64
from io import BytesIO
from PIL import Image

from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from Agentic_AI.llm import llm
from Agentic_AI.prompts.image_prompt import image_analysis_prompt
from Agentic_AI.tools.image_tools import reverse_image_search
from Agentic_AI.agents.fact_checker import fact_check_text


def load_image_as_base64(image_input: str) -> str:
    """
    Convert image (URL or local) to base64 string for Gemini LLM.
    """
    if image_input.startswith("http://") or image_input.startswith("https://"):
        import requests
        response = requests.get(image_input)
        image = Image.open(BytesIO(response.content))
    else:
        image = Image.open(image_input)

    buffered = BytesIO()
    image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


# Define chain once at module level
image_analysis_chain = image_analysis_prompt | llm | StrOutputParser()


def analyze_image(image_input: str, claim: str):
    """
    Full workflow:
    1. Reverse image search
    2. Gemini analysis
    3. Combine context with claim
    4. Fact-check the combined info
    """
    # Step 1: Reverse search
    search_results = reverse_image_search(image_input)

    # Step 2: Gemini analysis
    image_b64 = load_image_as_base64(image_input)
    gemini_result = image_analysis_chain.invoke({"image_base64": image_b64, "claim": claim})

    # Step 3: Combine results
    combined_context = f"""
Claim: {claim}

Reverse Image Search Results:
{search_results}

Gemini Analysis:
{gemini_result}
"""

    # Step 4: Fact-check
    final_verdict = fact_check_text(claim, combined_context)  # pass claim + context
    return final_verdict
