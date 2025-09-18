# import requests
# import base64
# from PIL import Image
# from io import BytesIO

# from langchain.chains import LLMChain
# from Agentic_AI.llm import llm
# from Agentic_AI.prompts.image_prompt import image_analysis_prompt
# from Agentic_AI.tools.image_tools import reverse_image_search
# from Agentic_AI.agents.fact_checker import fact_check_text


# def load_image_as_base64(image_input: str) -> str:
#     """Loads image from URL or local path and converts to base64 string."""
#     if image_input.startswith("http://") or image_input.startswith("https://"):
#         response = requests.get(image_input)
#         image = Image.open(BytesIO(response.content))
#     else:
#         image = Image.open(image_input)

#     buffered = BytesIO()
#     image.save(buffered, format="JPEG")
#     return base64.b64encode(buffered.getvalue()).decode("utf-8")


# def analyze_image(image_input: str, claim: str):
#     """
#     Full workflow:
#     1. Reverse image search
#     2. Gemini forensic analysis
#     3. Combine with claim
#     4. Send to fact-checker
#     """
#     # Step 1: Reverse search
#     search_results = reverse_image_search(image_input)

#     # Step 2: Gemini image analysis
#     image_b64 = load_image_as_base64(image_input)
#     chain = LLMChain(llm=llm, prompt=image_analysis_prompt)
#     gemini_result = chain.run({"image_input": f"data:image/jpeg;base64,{image_b64}", "claim": claim})

#     # Step 3: Combine evidence
#     combined_context = f"""
#     CLAIM: {claim}

#     Reverse Search Results:
#     {search_results}

#     Gemini Analysis:
#     {gemini_result}
#     """

#     # Step 4: Fact-check with combined context
#     final_verdict = fact_check_text(combined_context)
#     return final_verdict




# Agentic_AI/agents/image_analyzer.py
# Agentic_AI/agents/image_analyzer.py

import base64
from io import BytesIO
from PIL import Image

from langchain.chains import LLMChain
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
    chain = LLMChain(llm=llm, prompt=image_analysis_prompt)
    gemini_result = chain.run({"image_base64": image_b64, "claim": claim})

    # Step 3: Combine results
    combined_context = f"""
Claim: {claim}

Reverse Image Search Results:
{search_results}

Gemini Analysis:
{gemini_result}
"""

    # Step 4: Fact-check
    final_verdict = fact_check_text(combined_context)
    return final_verdict

