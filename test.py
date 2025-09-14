import os
import io
import requests
from dotenv import load_dotenv

# --- New Imports for Image Analysis ---
from PIL import Image
from PIL.ExifTags import TAGS

# --- Google & Vertex AI Imports ---
import vertexai 
from google.oauth2 import service_account
from vertexai.generative_models import GenerativeModel

# --- LangChain Imports ---
from langchain_google_vertexai import ChatVertexAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain_google_community import GoogleSearchAPIWrapper
from langchain.prompts import PromptTemplate
from langchain.tools import Tool, tool # Use the decorator for custom tools

# --- Load Environment Variables ---
load_dotenv()

SERVICE_ACCOUNT_KEY_FILE=os.getenv("SERVICE_ACCOUNT_KEY_FILE")
project_id=os.getenv("PROJECT_ID")
location=os.getenv("LOCATION")

# --- Initialize Vertex AI ---
credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_KEY_FILE, scopes=["https://www.googleapis.com/auth/cloud-platform"])
vertexai.init(project=project_id, location=location, credentials=credentials)


# ==============================================================================
# AGENT 2: IMAGE FORENSIC AGENT (The New Specialist Agent)
# ==============================================================================

# --- LLM for the Image Agent (Must be a multimodal model) ---
image_llm = ChatVertexAI(
    model_name="gemini-2.5-pro", # Gemini 2.5 Pro is excellent for this
    project_id=project_id,
    location=location,
    credentials=credentials,
)

# --- Tools for the Image Agent ---

# Tool 1: Reverse Image Search
image_search_wrapper = GoogleSearchAPIWrapper(
    google_api_key=os.getenv("GOOGLE_CSE_API_KEY"),
    google_cse_id=os.getenv("GOOGLE_CSE_ID")
)

def run_image_search(query: str):
    """Performs a reverse image search on the provided image URL to find its origin."""
    params = {
        "q": f"search for image source of {query}",
        "searchType": "image",
    }
    results = image_search_wrapper.results(query, 10, search_kwargs=params)
    return results

reverse_image_search_tool = Tool(
    name="ReverseImageSearch",
    func=run_image_search,
    description="Use this to find the origin of an image. The input must be a direct URL to an image."
)

# Tool 2: Image Metadata Analysis
@tool
def analyze_image_metadata(image_url: str) -> str:
    """
    Downloads an image from a URL and extracts its EXIF metadata to find clues about
    its origin, the device used, and potential editing software.
    """
    try:
        response = requests.get(image_url, stream=True, timeout=15)
        response.raise_for_status()
        image = Image.open(io.BytesIO(response.content))
        
        exif_data = image.getexif()
        
        if not exif_data:
            return "No EXIF metadata found. The data might have been scrubbed, which is common on social media platforms."

        decoded_exif = {}
        for tag_id, value in exif_data.items():
            tag = TAGS.get(tag_id, tag_id)
            if isinstance(value, bytes):
                try:
                    value = value.decode('utf-8', errors='ignore')
                except:
                    value = repr(value)
            decoded_exif[tag] = value
            
        if "Software" in decoded_exif:
            return f"Potential editing detected. Software: {decoded_exif['Software']}. Full metadata: {str(decoded_exif)}"
        
        return f"EXIF Metadata found: {str(decoded_exif)}"
    except Exception as e:
        return f"Could not analyze image metadata. Error: {e}. The URL might be invalid or the image has no standard metadata."

# --- List of tools for the Image Agent ---
image_agent_tools = [reverse_image_search_tool, analyze_image_metadata]


# --- Prompt for the Image Agent ---
image_forensic_template = """You are a specialist Image Forensic Analyst. Your mission is to examine an image and determine its authenticity, origin, and context.

You have access to the following tools: {tools}
The available tool names are: {tool_names}

Use this reasoning process:
1.  **Objective Description:** First, describe exactly what you see in the image. Be neutral and detailed.
2.  **Visual Anomaly Check:** Look for signs of digital manipulation (inconsistent shadows, strange proportions, AI artifacts like weird hands).
3.  **Tool Selection:** Decide if you need to find the image's origin (use ReverseImageSearch) or check its internal data (use analyze_image_metadata).
4.  **Synthesize Findings:** Combine your visual analysis with the tool's output to build a complete picture.
5.  **Final Verdict:** Conclude with a clear verdict about the image: **AUTHENTIC**, **MISLEADING CONTEXT**, or **MANIPULATED/FAKE**. Provide a brief, clear explanation.

Begin!

User's Claim & Image URL: {input}
{agent_scratchpad}
"""
image_prompt = PromptTemplate.from_template(image_forensic_template)


# --- Assemble the Image Agent ---
image_forensic_agent = create_react_agent(llm=image_llm, tools=image_agent_tools, prompt=image_prompt)
image_agent_executor = AgentExecutor(
    agent=image_forensic_agent,
    tools=image_agent_tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=10
)


# ==============================================================================
# AGENT 1: FACT-CHECKING AGENT (Your Upgraded Original Agent)
# ==============================================================================

# --- LLM for the Fact-Checker ---
# This can be a standard model, but using a powerful one is still a good idea.
fact_checker_llm = ChatVertexAI(
    model_name="gemini-1.5-pro-preview-0514",
    project_id=project_id,
    location=location,
    credentials=credentials,
)

# --- Tools for the Fact-Checker ---

# Tool 1: Standard Web Search (Your original tool)
search = Tool(
    name="Search",
    func=GoogleSearchAPIWrapper(
        google_api_key=os.getenv("GOOGLE_CSE_API_KEY"),
        google_cse_id=os.getenv("GOOGLE_CSE_ID")
    ).run,
    description="Useful for general web searches to find news articles, facts, or context about a text-based claim."
)

# Tool 2: The Image Forensic Agent (Agent-as-a-Tool)
image_forensic_tool = Tool(
    name="ImageForensicAnalysis",
    func=image_agent_executor.invoke, # This calls the entire image agent
    description="""
    Use this tool when a user's claim includes an image URL. This tool conducts a full
    forensic analysis of the image to check for manipulation and find its origin.
    The input MUST be the user's original query containing both the claim and the URL.
    """
)

# --- List of tools for the main agent ---
fact_checker_tools = [search, image_forensic_tool]


# --- Prompt for the Fact-Checker ---
fact_checker_template = """You are a master fact-checking assistant. Your job is to determine if a claim, which may include text and images, is real or fake.

You have access to the following tools:
{tools}

Use the following reasoning process:
1.  **Analyze Input:** First, analyze the user's input. Does it contain both a text claim AND an image URL?
2.  **Delegate or Search:**
    * If an image URL is present, your **first and primary action** should be to use the 'ImageForensicAnalysis' tool. Pass the user's full, original input to it.
    * If the input is only text, use the 'Search' tool to find information.
3.  **Synthesize and Verify:** Analyze the results from your tool. If the image analysis provides a clear answer, use it. If more context is needed, you can use the 'Search' tool to find news articles related to the image's content or the claim.
4.  **Final Verdict:** Provide a clear final verdict: **REAL**, **FAKE**, or **PARTIALLY TRUE**. Explain your reasoning by combining the findings from both text and image analysis.

Begin!

Question: {input}
{agent_scratchpad}
"""
fact_checker_prompt = PromptTemplate.from_template(fact_checker_template)


# --- Assemble the Main Agent ---
main_agent = create_react_agent(llm=fact_checker_llm, tools=fact_checker_tools, prompt=fact_checker_prompt)
main_agent_executor = AgentExecutor(
    agent=main_agent,
    tools=fact_checker_tools, # Use the new, expanded tool list
    verbose=True,
    handle_parsing_errors="Something went wrong. Please try again.", # Provide a helpful error message
    return_intermediate_steps=True,
    max_iterations=25
)


# ==============================================================================
#                                  EXECUTION
# ==============================================================================

# --- Test Case 1: The original text-only question ---
# print("\n--- Running Text-Only Fact-Check ---")
# original_question = "URGENT NEWS!! Please share with all family members. The Indian Medical Association has issued a RED ALERT for a new, highly contagious virus spreading through poultry farms in Punjab and Haryana..."
# response = main_agent_executor.invoke({"input": original_question})
# print("\n--- Final Answer ---")
# print(response.get('output'))


# --- Test Case 2: A new question with text and an image ---
print("\n\n--- Running Text + Image Fact-Check ---")
# This URL points to a well-known photoshopped image of a shark on a highway
complex_question = (
    "Is this real? My uncle sent me this photo saying a shark was found swimming on a "
    "flooded highway in Lucknow after the monsoon rains!"
    "Image URL: https://i.insider.com/5d54272718778f353c2d4310"
)

response_with_image = main_agent_executor.invoke({
    "input": complex_question
})

print("\n--- Final Answer ---")
print(response_with_image.get('output'))