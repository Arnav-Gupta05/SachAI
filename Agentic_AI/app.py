from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

# Import your agents (placeholders here, replace with actual logic)
from agents.fact_checker import fact_check_text
from agents.image_analyzer import analyze_image


# --- Initialize FastAPI ---
app = FastAPI(
    title="Agentic AI API",
    description="API for Fact Checking & Image Analysis using AI Agents",
    version="1.0.0"
)

# --- Enable CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # change ["*"] → ["http://localhost:3000"] for frontend only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Pydantic Request Model ---
class ChatRequest(BaseModel):
    message: str
    image: Optional[str] = None  # optional image path/base64 string


# --- API Endpoint ---
@app.post("/api/chat")
async def chat_handler(request: ChatRequest):
    """
    API endpoint to handle chat requests.
    Calls the fact checker for text-only input,
    or the image analyzer if an image is provided.
    """
    text_claim = request.message
    image_path = request.image

    if not text_claim:
        raise HTTPException(status_code=400, detail="A 'message' (text_claim) is required.")

    # --- Agent Logic ---
    if image_path:
        result = analyze_image(image_path, text_claim)
    else:
        result = fact_check_text(text_claim)

    return {"result": result}


# --- Run Server ---
if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)
