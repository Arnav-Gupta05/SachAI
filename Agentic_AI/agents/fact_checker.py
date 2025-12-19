# #Updated code
# from langchain.prompts import PromptTemplate
# from langchain_core.output_parsers import StrOutputParser
# from llm import llm
# from tools.search_tool import run_search
# from prompts.fact_check_prompt import fact_check_prompt

# # Build chain once (instead of inside the function)
# fact_check_chain = fact_check_prompt | llm | StrOutputParser()

# def fact_check_text(claim: str, context: str = "") -> str:
#     """
#     Fact checks a claim.
#     If context is not provided, searches Google for top 3 results.
#     """
#     if not context:
#         search_results = run_search(claim)
#         context = "\n".join(
#             [f"{r['title']} - {r['snippet']} ({r['link']})" for r in search_results]
#         )

#     # Run chain using .invoke instead of .run()
#     result = fact_check_chain.invoke({"claim": claim, "context": context})
#     return result
"""
agents/fact_checker.py - ENHANCED VERSION
Adds better error handling and evidence validation.
"""

from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from llm import llm
from tools.search_tool import run_search
from prompts.fact_check_prompt import fact_check_prompt
import json

# Build chain once
fact_check_chain = fact_check_prompt | llm | StrOutputParser()


def fact_check_text(claim: str, context: str = "") -> str:
    """
    Fact checks a claim using web search.
    
    Args:
        claim: The textual claim to verify
        context: Optional pre-fetched evidence (NOT image analysis)
    
    Returns:
        JSON string with verdict, reasoning, education
    """
    
    # If no context provided, search the web
    if not context:
        try:
            search_results = run_search(claim)
            
            # Check if search returned results
            if not search_results or len(search_results) == 0:
                return json.dumps({
                    "verdict": "UNVERIFIED",
                    "reasoning": "No credible sources found to verify this claim. This could mean it's very recent, obscure, or false.",
                    "education": "When information cannot be found through web search, be skeptical. Check if the claim comes from a trustworthy source, look for original documentation, and avoid sharing unverified information."
                })
            
            # Format search results as context
            context = "\n".join([
                f"Source: {r['title']}\nSnippet: {r['snippet']}\nURL: {r['link']}\n"
                for r in search_results
            ])
            
        except Exception as e:
            return json.dumps({
                "verdict": "ERROR",
                "reasoning": f"Search failed: {str(e)}",
                "education": "The verification system encountered an error. Try again or verify manually through credible news sources."
            })
    
    # Run LLM chain
    try:
        result = fact_check_chain.invoke({"claim": claim, "context": context})
        
        # Validate JSON response
        result = result.strip()
        if result.startswith("```json"):
            result = result[7:]
        if result.startswith("```"):
            result = result[3:]
        if result.endswith("```"):
            result = result[:-3]
        result = result.strip()
        
        # Test if valid JSON
        json.loads(result)
        return result
        
    except json.JSONDecodeError as e:
        return json.dumps({
            "verdict": "ERROR",
            "reasoning": f"LLM returned invalid JSON: {str(e)}",
            "raw_output": result[:500]  # Truncate for safety
        })
    except Exception as e:
        return json.dumps({
            "verdict": "ERROR",
            "reasoning": f"Fact-checking failed: {str(e)}",
            "education": "The verification system encountered an error. Try verifying manually."
        })