# # Agentic AI Fact Checker Agent the one which was working and was simple
# from langchain.chains import LLMChain
# from Agentic_AI.llm import llm  # your Gemini LLM
# from Agentic_AI.prompts.fact_check_prompt import fact_check_prompt  # import prompt

# # Build the LLMChain using the prompt from the prompt file
# fact_check_chain = LLMChain(llm=llm, prompt=fact_check_prompt)

# def fact_check_text(claim: str, context: str = ""):
#     """
#     Run fact-checking on a claim using optional context.
#     Returns JSON-formatted output with verdict and reasoning.
#     """
#     return fact_check_chain.run({"claim": claim, "context": context})










#3rd version
from langchain.chains import LLMChain
from Agentic_AI.llm import llm  # your Gemini LLM
from Agentic_AI.prompts.fact_check_prompt import fact_check_prompt
from Agentic_AI.tools.search_tool import run_search

def fact_check_text(claim: str, context: str = ""):
    """
    Fact checks a claim.
    If context is not provided, searches Google for top 3 results.
    """
    if not context:
        search_results = run_search(claim)
        # Convert search results to readable string
        context = "\n".join(
            [f"{r['title']} - {r['snippet']} ({r['link']})" for r in search_results]
        )

    # Run LLMChain with prompt
    fact_check_chain = LLMChain(llm=llm, prompt=fact_check_prompt)
    result = fact_check_chain.run({"claim": claim, "context": context})
    return result
