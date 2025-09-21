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








# #new prompt code
# from langchain.prompts import PromptTemplate

# image_analysis_template = """
# You are an advanced forensic image analyst and misinformation detector. 
# Your task is to analyze the given image and claim, and provide a structured judgment. 

# Image Context (summarized from Vision API / metadata): 
# {image_context}

# Claim: 
# {claim}

# Analysis Framework (follow step by step):
# 1. **Visual Features**: Describe the main content of the image (objects, scenes, text, people, places).
# 2. **Authenticity Check**: Look for signs of manipulation, anomalies, AI generation, or editing artifacts.
# 3. **Contextual Verification**: Compare the claim with the extracted image content and check if the context (event, location, objects) matches.
# 4. **Cross-Evidence**: Use web search results or prior knowledge (if provided) to see if the same/similar image has been published before with a different context.
# 5. **Final Reasoning**: Decide whether the image truly supports the claim, is out-of-context, manipulated, AI-generated, or authentic.

# Return ONLY a concise JSON object in this exact format:
# {{
#   "verdict": "REAL | FAKE | OUT-OF-CONTEXT | MANIPULATED | AI-GENERATED",
#   "confidence": "HIGH | MEDIUM | LOW",
#   "reasoning": "brief but clear explanation of how you reached this conclusion"
# }}
# """

# image_analysis_prompt = PromptTemplate(
#     input_variables=["image_context", "claim"],
#     template=image_analysis_template
# )
