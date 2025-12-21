"""
agents/decision_agent.py
Pure reasoning layer that fuses outputs from specialized agents.
Does NOT perform fact-checking or image analysis.
"""

import json
from typing import Optional, Dict, Any
from langchain_core.output_parsers import StrOutputParser
from llm import llm
from prompts.decision_prompt import decision_prompt


# Build chain
decision_chain = decision_prompt | llm | StrOutputParser()


def make_decision(
    text_analysis: Optional[Dict[str, Any]] = None,
    image_analysis: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Decision Agent: Fuses outputs from specialized agents.
    
    Args:
        text_analysis: Output from fact_check_text() or None
        image_analysis: Output from analyze_image_only() or None
    
    Returns:
        Dict with keys: final_verdict, confidence_score, reasoning, education, contributing_agents
    
    Raises:
        ValueError: If both inputs are None
    """
    
    # Validate inputs
    if text_analysis is None and image_analysis is None:
        raise ValueError("Decision Agent requires at least one agent output")
    
    # Handle error states from upstream agents
    if text_analysis and text_analysis.get("verdict") == "ERROR":
        return {
            "final_verdict": "ERROR",
            "confidence_score": 0.0,
            "reasoning": f"Fact-checker error: {text_analysis.get('reasoning', 'Unknown error')}",
            "education": "The system encountered an error during fact-checking. Please try again or verify manually through trusted sources.",
            "contributing_agents": ["fact_checker"]
        }
    
    if image_analysis and image_analysis.get("verdict") == "ERROR":
        return {
            "final_verdict": "ERROR",
            "confidence_score": 0.0,
            "reasoning": f"Image analyzer error: {image_analysis.get('reasoning', 'Unknown error')}",
            "education": "The system encountered an error during image analysis. Please try again.",
            "contributing_agents": ["image_analyzer"]
        }
    
    # Prepare input data for LLM
    input_data = _format_input_data(text_analysis, image_analysis)
    
    # Invoke decision chain
    try:
        result = decision_chain.invoke({"input_data": input_data})
        
        # Parse JSON response
        result = _clean_json_response(result)
        parsed_result = json.loads(result)
        
        # Validate required fields
        required_fields = ["final_verdict", "confidence_score", "reasoning", "education"]
        if not all(field in parsed_result for field in required_fields):
            return _fallback_decision(text_analysis, image_analysis, 
                                     f"Missing required fields in LLM output")
        
        # Validate confidence score range
        confidence = parsed_result.get("confidence_score", 0.5)
        if not isinstance(confidence, (int, float)) or not (0.0 <= confidence <= 1.0):
            parsed_result["confidence_score"] = 0.5
        
        # Ensure contributing_agents is set
        if "contributing_agents" not in parsed_result:
            parsed_result["contributing_agents"] = _determine_contributors(text_analysis, image_analysis)
        
        return parsed_result
        
    except json.JSONDecodeError as e:
        return _fallback_decision(text_analysis, image_analysis, 
                                 f"LLM returned invalid JSON: {str(e)}")
    except Exception as e:
        return _fallback_decision(text_analysis, image_analysis, 
                                 f"Decision agent error: {str(e)}")


def _format_input_data(text_analysis: Optional[Dict], image_analysis: Optional[Dict]) -> str:
    """Formats agent outputs into a structured input for the Decision Agent."""
    
    sections = []
    
    if text_analysis:
        sections.append("**FACT-CHECKER OUTPUT:**")
        sections.append(f"Verdict: {text_analysis.get('verdict', 'UNKNOWN')}")
        sections.append(f"Reasoning: {text_analysis.get('reasoning', 'No reasoning provided')}")
        sections.append(f"Education: {text_analysis.get('education', 'No education provided')}")
        sections.append("")
    
    if image_analysis:
        sections.append("**IMAGE ANALYZER OUTPUT:**")
        sections.append(f"Verdict: {image_analysis.get('verdict', 'UNKNOWN')}")
        sections.append(f"Reasoning: {image_analysis.get('reasoning', 'No reasoning provided')}")
        sections.append(f"Education: {image_analysis.get('education', 'No education provided')}")
        
        # Include reverse search summary if available
        if "reverse_search_summary" in image_analysis:
            summary = image_analysis["reverse_search_summary"]
            sections.append(f"Reverse Search: {json.dumps(summary)}")
        sections.append("")
    
    return "\n".join(sections)


def _clean_json_response(response: str) -> str:
    """Removes markdown code blocks and extra whitespace from LLM output."""
    response = response.strip()
    
    if response.startswith("```json"):
        response = response[7:]
    elif response.startswith("```"):
        response = response[3:]
    
    if response.endswith("```"):
        response = response[:-3]
    
    return response.strip()


def _determine_contributors(text_analysis: Optional[Dict], image_analysis: Optional[Dict]) -> list:
    """Determines which agents contributed to the decision."""
    contributors = []
    if text_analysis:
        contributors.append("fact_checker")
    if image_analysis:
        contributors.append("image_analyzer")
    return contributors


def _fallback_decision(
    text_analysis: Optional[Dict],
    image_analysis: Optional[Dict],
    error_msg: str
) -> Dict[str, Any]:
    """
    Deterministic fallback logic when LLM fails.
    Uses rule-based decision making without LLM.
    """
    
    # Case 1: Both agents available
    if text_analysis and image_analysis:
        text_verdict = text_analysis.get("verdict", "UNVERIFIED")
        image_verdict = image_analysis.get("verdict", "UNVERIFIABLE")
        
        # Apply decision matrix
        if text_verdict == "REAL" and image_verdict == "AUTHENTIC":
            return {
                "final_verdict": "REAL",
                "confidence_score": 0.85,
                "reasoning": "Both fact-checker and image analyzer confirm authenticity.",
                "education": f"{text_analysis.get('education', '')} {image_analysis.get('education', '')}",
                "contributing_agents": ["fact_checker", "image_analyzer"],
                "fallback_mode": True
            }
        
        elif text_verdict == "REAL" and image_verdict == "REUSED":
            return {
                "final_verdict": "REAL",
                "confidence_score": 0.65,
                "reasoning": "Claim verified by fact-checker, but image is reused from another context.",
                "education": f"{text_analysis.get('education', '')} Note: Always verify images separately using reverse image search.",
                "contributing_agents": ["fact_checker", "image_analyzer"],
                "fallback_mode": True
            }
        
        elif text_verdict == "FAKE":
            return {
                "final_verdict": "FAKE",
                "confidence_score": 0.80,
                "reasoning": "Claim contradicted by fact-checker.",
                "education": text_analysis.get('education', ''),
                "contributing_agents": ["fact_checker", "image_analyzer"],
                "fallback_mode": True
            }
        
        else:
            return {
                "final_verdict": "UNVERIFIED",
                "confidence_score": 0.40,
                "reasoning": f"Insufficient evidence to verify. Text: {text_verdict}, Image: {image_verdict}",
                "education": "Unable to verify this claim conclusively. Cross-check with multiple trusted sources.",
                "contributing_agents": ["fact_checker", "image_analyzer"],
                "fallback_mode": True
            }
    
    # Case 2: Only text analysis
    elif text_analysis:
        text_verdict = text_analysis.get("verdict", "UNVERIFIED")
        confidence_map = {
            "REAL": 0.75,
            "FAKE": 0.75,
            "MANIPULATED": 0.70,
            "OUT-OF-CONTEXT": 0.70,
            "UNVERIFIED": 0.30
        }
        
        return {
            "final_verdict": text_verdict,
            "confidence_score": confidence_map.get(text_verdict, 0.50),
            "reasoning": text_analysis.get("reasoning", "Based on fact-checker analysis."),
            "education": text_analysis.get("education", "Verify claims through trusted sources."),
            "contributing_agents": ["fact_checker"],
            "fallback_mode": True
        }
    
    # Case 3: Only image analysis
    elif image_analysis:
        image_verdict = image_analysis.get("verdict", "UNVERIFIABLE")
        
        # Map image verdicts to final verdicts
        verdict_map = {
            "AUTHENTIC": "REAL",
            "MANIPULATED": "FAKE",
            "REUSED": "OUT-OF-CONTEXT",
            "UNVERIFIABLE": "UNVERIFIED"
        }
        
        return {
            "final_verdict": verdict_map.get(image_verdict, "UNVERIFIED"),
            "confidence_score": 0.60,  # Medium confidence for image-only
            "reasoning": f"Based on image analysis: {image_analysis.get('reasoning', '')}. Note: Factual claims require text verification.",
            "education": image_analysis.get("education", "Use reverse image search and verify through credible sources."),
            "contributing_agents": ["image_analyzer"],
            "fallback_mode": True
        }
    
    # Should never reach here due to validation
    return {
        "final_verdict": "ERROR",
        "confidence_score": 0.0,
        "reasoning": f"Decision agent error: {error_msg}",
        "education": "The system encountered an error. Please try again.",
        "contributing_agents": [],
        "fallback_mode": True
    }