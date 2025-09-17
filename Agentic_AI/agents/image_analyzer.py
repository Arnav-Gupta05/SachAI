# from tools.image_tools import reverse_image_search, analyze_image_with_gemini


from Agentic_AI.tools.image_tools import reverse_image_search, analyze_image_with_gemini
from Agentic_AI.agents.fact_checker import fact_check_text

def analyze_image(image_path: str, context_text: str = ""):
    # Step 1: Reverse image search
    search_results = reverse_image_search(image_path)

    # Step 2: Analyze with Gemini
    gemini_analysis = analyze_image_with_gemini(image_path, context=context_text)

    # Step 3: Combine results
    combined_context = f"""
    Reverse Search Results: {search_results}
    Gemini Analysis: {gemini_analysis}
    """
    #new approach: Always fact-check with combined context
    if context_text:
        fact_check_input = f"""
        CLAIM: {context_text}

        SUPPORTING IMAGE ANALYSIS:
        {combined_context}

        Please verify the claim considering both the text and the image evidence.
        """
        final_result = fact_check_text(fact_check_input)
        return final_result
    else:
        return {
            "search_results": search_results,
            "gemini_analysis": gemini_analysis
        }
    
    #``
    
    # # Step 4: Send to Fact Checker if context provided
    # if context_text:
    #     final_result = fact_check_text(context_text + "\n" + combined_context)
    #     return final_result
    # else:
    #     return {
    #         "search_results": search_results,
    #         "gemini_analysis": gemini_analysis
    #     }
