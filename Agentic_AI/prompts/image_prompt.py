# from langchain.prompts import PromptTemplate

# image_analysis_template = """
# You are an expert image analyst.
# Your job is to analyze the given image and help determine if it is:
# - AI-generated
# - Real but misused (out of context / old event)
# - Edited / Manipulated
# - Or authentic to the claim

# Image: {image_input}
# Claim: {claim}

# Think step by step about:
# 1. Image content
# 2. Quality, artifacts, or signs of AI-generation
# 3. Whether the image matches the claim
# 4. Reverse search or similar matches (if available)

# Finally, provide JSON output only:
# {{
#   "verdict": "REAL | FAKE | OUT-OF-CONTEXT | MANIPULATED",
#   "reasoning": "short explanation"
# }}
# """

# image_analysis_prompt = PromptTemplate(
#     input_variables=["image_input", "claim"],
#     template=image_analysis_template
# )




# Agentic_AI/prompts/image_prompt.py
# Agentic_AI/prompts/image_prompt.py

from langchain.prompts import PromptTemplate

image_analysis_template = """
You are an expert image analyst.
Analyze this image and determine if it is:
- AI-generated
- Real but misused (out of context / old event)
- Edited / Manipulated
- Or authentic to the claim

Image: {image_base64}
Claim: {claim}

Think step by step:
1. Image content
2. Artifacts or signs of manipulation
3. Whether the image matches the claim
4. Any supporting info from web search

Return a short JSON object only:
{{
  "verdict": "REAL | FAKE | OUT-OF-CONTEXT | MANIPULATED",
  "reasoning": "brief explanation"
}}
"""

image_analysis_prompt = PromptTemplate(
    input_variables=["image_base64", "claim"],
    template=image_analysis_template
)
