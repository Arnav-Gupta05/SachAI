from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import uvicorn

# I am creating placeholder functions for your agents.
# In your actual project, you would import them from your 'agents' directory.
from agents.fact_checker import fact_check_text
from agents.image_analyzer import analyze_image


# Initialize the FastAPI application
app = FastAPI()


# --- Pydantic Model for Request Body ---
# This defines the expected structure and data types of the incoming JSON.
class ChatRequest(BaseModel):
    message: str
    image: Optional[str] = None # 'image' is optional and can be a string or None


# --- API Endpoint ---
@app.post("/api/chat")
async def chat_handler(request: ChatRequest):
    """
    API endpoint to handle fact-checking requests from the frontend.
    It determines which agent to call based on the presence of an image URL.
    """
    text_claim = request.message
    image_path = request.image

    if not text_claim:
        raise HTTPException(status_code=400, detail="A 'message' (text_claim) is required.")

    # --- Agent Execution Logic ---
    if image_path:
        # If an image_path is provided, call the image analyzer agent.
        result = analyze_image(image_path, text_claim)
    else:
        # If only a text_claim is provided, call the text-only fact-checker.
        result = fact_check_text(text_claim)

    # Return the agent's result to the frontend
    return result

# --- Server Startup Logic ---
if __name__ == "__main__":
    # This block allows you to run the server directly by executing the script.
    uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)
