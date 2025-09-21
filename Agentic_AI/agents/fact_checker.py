#Updated code
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from Agentic_AI.llm import llm
from Agentic_AI.tools.search_tool import run_search
from Agentic_AI.prompts.fact_check_prompt import fact_check_prompt  # same prompt as before

# Build chain once (instead of inside the function)
fact_check_chain = fact_check_prompt | llm | StrOutputParser()

def fact_check_text(claim: str, context: str = "") -> str:
    """
    Fact checks a claim.
    If context is not provided, searches Google for top 3 results.
    """
    if not context:
        search_results = run_search(claim)
        context = "\n".join(
            [f"{r['title']} - {r['snippet']} ({r['link']})" for r in search_results]
        )

    # Run chain using .invoke instead of .run()
    result = fact_check_chain.invoke({"claim": claim, "context": context})
    return result
