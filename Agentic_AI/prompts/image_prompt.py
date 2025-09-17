from langchain.prompts import PromptTemplate

# image_template = """You are an image verification assistant.
# You will:
# 1. Run reverse image search.
# 2. Analyze with Gemini for deepfake/tampering.
# 3. Combine both results.
# 4. Pass structured data to the fact-check agent.

# Image: {image}
# Context: {context}
# {agent_scratchpad}
# """

image_template = """You are an image verification assistant.
Your tasks:
1. Perform reverse image search.
2. Analyze with Gemini for deepfake/tampering.
3. Combine both results.
4. Pass structured data to the fact-check agent.

You have access to the following tools:
{tools}

Available tool names: {tool_names}

IMPORTANT — Final output requirement:
Provide ONLY structured JSON with your analysis (no raw thoughts or commentary).

Image: {image}
Context: {context}
{agent_scratchpad}
"""

image_prompt = PromptTemplate.from_template(image_template)
