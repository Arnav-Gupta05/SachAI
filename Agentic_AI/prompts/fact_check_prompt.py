# #New fact check prompt with simple llm chain 
# from langchain.prompts import PromptTemplate

# fact_check_template = """
# You are a fact-checking assistant.  
# Your job: verify if the claim below is REAL, FAKE, or PARTIALLY TRUE.  
# You may use this context (from search results and image analysis):  
# {context}

# Claim: {claim}

# Final Output (JSON only):
# {{
#   "verdict": "REAL | FAKE | PARTIALLY TRUE",
#   "reasoning": "short reasoning"
# }}
# """

# # Export a PromptTemplate
# fact_check_prompt = PromptTemplate(
#     input_variables=["claim", "context"],
#     template=fact_check_template
# )


# Agentic_AI/prompts/fact_check_prompt.py

from langchain.prompts import PromptTemplate

fact_check_template = """
You are a fact-checking assistant.
Your job is to determine if a given claim is TRUE, FAKE, MANIPULATED, or OUT-OF-CONTEXT.

Claim:
{claim}

Search Results & Evidence:
{context}

Instructions:
1. Carefully read the claim.
2. Use the provided search results and evidence (not empty).
3. If credible sources confirm the claim → verdict = REAL.
4. If credible sources contradict the claim → verdict = FAKE.
5. If the image/text is taken out of context → verdict = OUT-OF-CONTEXT.
6. If the information is altered/manipulated → verdict = MANIPULATED.

Return ONLY a JSON object:
{{
  "verdict": "REAL | FAKE | OUT-OF-CONTEXT | MANIPULATED",
  "reasoning": "short explanation citing the evidence"
}}
"""

fact_check_prompt = PromptTemplate(
    input_variables=["claim", "context"],
    template=fact_check_template
)
