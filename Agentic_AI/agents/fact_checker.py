# from langchain.agents import Tool, AgentExecutor, create_react_agent
# from Agentic_AI.llm import llm
# from Agentic_AI.tools.search_tool import run_search
# from Agentic_AI.prompts.fact_check_prompt import fact_check_prompt



# tools = [
#     Tool(
#         name="Search",
#         func=run_search,
#         description="Useful for answering factual questions or news verification."
#     )
# ]

# agent = create_react_agent(llm, tools=tools, prompt=fact_check_prompt)

# fact_check_executor = AgentExecutor(
#     agent=agent,
#     tools=tools,
#     verbose=False,
#     handle_parsing_errors=True,
#     return_intermediate_steps=False,
#     max_execution_time=30,
#     max_iterations=5
# )

# def fact_check_text(text: str):
#     return fact_check_executor.invoke({"input": text})


# new approach: simpler fact-checking chain with context support
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from Agentic_AI.llm import llm  # your Gemini LLM

fact_check_template = """
You are a fact-checking assistant.  
Your job: verify if the claim below is REAL, FAKE, or PARTIALLY TRUE.  
You may use this context (from search and image analysis):  
{context}

Claim: {claim}

Final Output (JSON only):
{{
  "verdict": "REAL | FAKE | PARTIALLY TRUE",
  "reasoning": "short reasoning"
}}
"""

fact_check_prompt = PromptTemplate(
    input_variables=["claim", "context"],
    template=fact_check_template
)

fact_check_chain = LLMChain(llm=llm, prompt=fact_check_prompt)

def fact_check_text(claim: str, context: str = ""):
    return fact_check_chain.run({"claim": claim, "context": context})
