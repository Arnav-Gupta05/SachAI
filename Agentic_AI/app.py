# """
# app.py - CORRECTED ORCHESTRATOR
# Properly coordinates independent agents.
# """

# from fastapi import FastAPI, File, Form, UploadFile, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from fastapi.responses import HTMLResponse
# from typing import Optional
# import uvicorn
# import os
# import shutil
# import json
# import pathlib

# from agents.fact_checker import fact_check_text
# from agents.image_analyzer import analyze_image_only

# # Frontend setup
# frontend_path = pathlib.Path(__file__).parent / "frontend"

# app = FastAPI(
#     title="SachAI - Agentic Misinformation Verification",
#     description="Evidence-first fact-checking system",
#     version="2.0.0"
# )

# app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )


# @app.get("/", response_class=HTMLResponse)
# async def serve_frontend():
#     index_file = frontend_path / "index.html"
#     if index_file.exists():
#         return index_file.read_text(encoding="utf-8")
#     return HTMLResponse("<h1>Frontend not found</h1>", status_code=404)


# def parse_agent_response(response: str) -> dict:
#     """Safely parse agent responses that might contain JSON."""
#     if isinstance(response, dict):
#         return response
    
#     # Remove markdown code blocks
#     response = response.strip()
#     if response.startswith("```json"):
#         response = response[7:]
#     elif response.startswith("```"):
#         response = response[3:]
#     if response.endswith("```"):
#         response = response[:-3]
#     response = response.strip()
    
#     try:
#         return json.loads(response)
#     except json.JSONDecodeError:
#         return {
#             "verdict": "ERROR",
#             "reasoning": "Failed to parse agent response",
#             "raw_output": response
#         }


# @app.post("/api/analyze")
# async def analyze_handler(
#     message: Optional[str] = Form(None),
#     image: Optional[str] = Form(None),
#     file: Optional[UploadFile] = File(None)
# ):
#     """
#     ORCHESTRATOR: Routes inputs to appropriate agents.
    
#     Logic:
#     - Text only → Fact-checker
#     - Image only → Image analyzer
#     - Text + Image → BOTH agents independently, then combine
#     """
    
#     if not message and not image and not file:
#         raise HTTPException(
#             status_code=400,
#             detail="Provide at least one of: message, image, or file."
#         )
    
#     # Determine image path
#     image_path = None
#     temp_file_created = False
    
#     if file:
#         temp_file_created = True
#         image_path = f"temp_{file.filename}"
#         with open(image_path, "wb") as buffer:
#             shutil.copyfileobj(file.file, buffer)
#     elif image:
#         image_path = image
    
#     try:
#         # --- CASE 1: Text only (no image) ---
#         if not image_path and message:
#             fact_result = fact_check_text(message)
#             fact_parsed = parse_agent_response(fact_result)
            
#             return {
#                 "mode": "text_only",
#                 "claim_analysis": fact_parsed
#             }
        
#         # --- CASE 2: Image only (no text claim) ---
#         if image_path and not message:
#             image_result = analyze_image_only(image_path, claim=None)
            
#             return {
#                 "mode": "image_only",
#                 "image_analysis": image_result,
#                 "note": "No textual claim provided. Only image was analyzed."
#             }
        
#         # --- CASE 3: Both image and text (CRITICAL CASE) ---
#         if image_path and message:
#             # Run BOTH agents INDEPENDENTLY
            
#             # Agent 1: Fact-checker (searches web, ignores image)
#             fact_result = fact_check_text(message)
#             fact_parsed = parse_agent_response(fact_result)
            
#             # Agent 2: Image analyzer (checks image, doesn't verify claim)
#             image_result = analyze_image_only(image_path, claim=message)
            
#             # Combine verdicts with clear separation
#             return {
#                 "mode": "image_and_text",
#                 "claim_analysis": {
#                     "verdict": fact_parsed.get("verdict", "ERROR"),
#                     "reasoning": fact_parsed.get("reasoning", ""),
#                     "education": fact_parsed.get("education", ""),
#                     "note": "Based on web search and credible sources"
#                 },
#                 "image_analysis": {
#                     "verdict": image_result.get("verdict", "ERROR"),
#                     "reasoning": image_result.get("reasoning", ""),
#                     "education": image_result.get("education", ""),
#                     "reverse_search_summary": image_result.get("reverse_search_summary", {}),
#                     "note": "Based on visual analysis and image provenance"
#                 },
#                 "combined_assessment": generate_combined_assessment(
#                     fact_parsed, image_result
#                 )
#             }
    
#     finally:
#         # Cleanup temp files
#         if temp_file_created and image_path and os.path.exists(image_path):
#             os.remove(image_path)


# def generate_combined_assessment(fact_result: dict, image_result: dict) -> dict:
#     """
#     Generates a human-readable combined verdict.
    
#     Logic examples:
#     - Claim: REAL, Image: AUTHENTIC → "Verified and authentic"
#     - Claim: REAL, Image: REUSED → "Claim is true, but image is old/reused"
#     - Claim: FAKE, Image: MANIPULATED → "Both claim and image are misleading"
#     - Claim: UNVERIFIED, Image: REUSED → "Cannot verify claim, image is reused"
#     """
    
#     claim_verdict = fact_result.get("verdict", "ERROR")
#     image_verdict = image_result.get("verdict", "ERROR")
    
#     # Define assessment matrix
#     if claim_verdict == "REAL" and image_verdict == "AUTHENTIC":
#         summary = "✅ VERIFIED: Claim is supported by evidence and image is authentic."
#         trust_level = "HIGH"
    
#     elif claim_verdict == "REAL" and image_verdict == "REUSED":
#         summary = "⚠️ PARTIALLY VERIFIED: Claim is true based on credible sources, but the image is old or reused from another context."
#         trust_level = "MEDIUM"
    
#     elif claim_verdict == "FAKE" and image_verdict in ["MANIPULATED", "REUSED"]:
#         summary = "❌ MISLEADING: Claim is contradicted by evidence and image is not authentic or misused."
#         trust_level = "LOW"
    
#     elif claim_verdict == "UNVERIFIED":
#         summary = "❓ UNVERIFIED: Not enough credible evidence found to confirm or deny the claim. Exercise caution."
#         trust_level = "LOW"
    
#     elif image_verdict == "MANIPULATED":
#         summary = "🚨 IMAGE MANIPULATED: Visual analysis shows signs of editing or AI generation. Verify claim independently."
#         trust_level = "LOW"
    
#     else:
#         summary = f"Analysis complete. Claim: {claim_verdict}, Image: {image_verdict}"
#         trust_level = "UNKNOWN"
    
#     return {
#         "summary": summary,
#         "trust_level": trust_level,
#         "claim_verdict": claim_verdict,
#         "image_verdict": image_verdict
#     }


# if __name__ == "__main__":
#     uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)






"""
app.py - ORCHESTRATOR WITH DECISION AGENT
Coordinates specialized agents and produces unified verdicts.
"""

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from typing import Optional
import uvicorn
import os
import shutil
import json
import pathlib

from agents.fact_checker import fact_check_text
from agents.image_analyzer import analyze_image_only
from agents.decision_agent import make_decision

# Frontend setup
frontend_path = pathlib.Path(__file__).parent / "frontend"

app = FastAPI(
    title="SachAI - Agentic Misinformation Verification",
    description="Evidence-first fact-checking with decision fusion",
    version="3.0.0"
)

app.mount("/static", StaticFiles(directory=frontend_path), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return index_file.read_text(encoding="utf-8")
    return HTMLResponse("<h1>Frontend not found</h1>", status_code=404)


def parse_agent_response(response: str) -> dict:
    """Safely parse agent responses that might contain JSON."""
    if isinstance(response, dict):
        return response
    
    # Remove markdown code blocks
    response = response.strip()
    if response.startswith("```json"):
        response = response[7:]
    elif response.startswith("```"):
        response = response[3:]
    if response.endswith("```"):
        response = response[:-3]
    response = response.strip()
    
    try:
        return json.loads(response)
    except json.JSONDecodeError:
        return {
            "verdict": "ERROR",
            "reasoning": "Failed to parse agent response",
            "raw_output": response
        }


@app.post("/api/analyze")
async def analyze_handler(
    message: Optional[str] = Form(None),
    image: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None)
):
    """
    ORCHESTRATOR WITH DECISION AGENT
    
    Flow:
    1. Route inputs to specialized agents
    2. Collect agent outputs
    3. Pass to Decision Agent for fusion
    4. Return unified verdict with detailed breakdown
    """
    
    if not message and not image and not file:
        raise HTTPException(
            status_code=400,
            detail="Provide at least one of: message, image, or file."
        )
    
    # Determine image path
    image_path = None
    temp_file_created = False
    
    if file:
        temp_file_created = True
        image_path = f"temp_{file.filename}"
        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    elif image:
        image_path = image
    
    try:
        text_analysis = None
        image_analysis = None
        
        # --- STEP 1: Run specialized agents ---
        
        # Text analysis (if claim provided)
        if message:
            fact_result = fact_check_text(message)
            text_analysis = parse_agent_response(fact_result)
        
        # Image analysis (if image provided)
        if image_path:
            image_analysis = analyze_image_only(image_path, claim=message)
        
        # --- STEP 2: Decision Agent fusion ---
        decision = make_decision(
            text_analysis=text_analysis,
            image_analysis=image_analysis
        )
        
        # --- STEP 3: Build comprehensive response ---
        response = {
            "final_decision": decision,
            "detailed_analysis": {}
        }
        
        # Include agent details for transparency
        if text_analysis:
            response["detailed_analysis"]["fact_checker"] = {
                "verdict": text_analysis.get("verdict"),
                "reasoning": text_analysis.get("reasoning"),
                "education": text_analysis.get("education")
            }
        
        if image_analysis:
            response["detailed_analysis"]["image_analyzer"] = {
                "verdict": image_analysis.get("verdict"),
                "reasoning": image_analysis.get("reasoning"),
                "education": image_analysis.get("education"),
                "reverse_search_summary": image_analysis.get("reverse_search_summary", {})
            }
        
        # Add mode indicator
        if text_analysis and image_analysis:
            response["mode"] = "multimodal"
        elif text_analysis:
            response["mode"] = "text_only"
        else:
            response["mode"] = "image_only"
        
        return response
    
    finally:
        # Cleanup temp files
        if temp_file_created and image_path and os.path.exists(image_path):
            os.remove(image_path)


@app.get("/api/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "version": "3.0.0",
        "agents": ["fact_checker", "image_analyzer", "decision_agent"]
    }


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)