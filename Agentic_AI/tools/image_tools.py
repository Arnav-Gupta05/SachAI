# from llm import llm
from Agentic_AI.llm import llm
from Agentic_AI.tools.search_tool import run_search
# from tools.search_tool import run_search


def reverse_image_search(image_path: str):
    """
    Placeholder for reverse image search.
    Ideally you would upload image -> get description/hash -> query search.
    For now, simulate by querying Google with a filename or caption.    
    """
    query = f"Reverse image search for: {image_path}"
    results = run_search(query)
    return results

def analyze_image_with_gemini(image_path: str, context: str = ""):
    """
    Send image + optional context to Gemini for manipulation/deepfake detection.
    """
    prompt = f"""
    You are an image forensics expert.
    Analyze this image ({image_path}).
    Context: {context}
    Tell if the image looks manipulated, deepfake, or real.
    """
    response = llm.invoke(prompt)
        # Handle both string and AIMessage cases
    if hasattr(response, "content"):
        return response.content.strip()
    elif isinstance(response, str):
        return response.strip()
    else:
        return str(response).strip()

    # return response.content
