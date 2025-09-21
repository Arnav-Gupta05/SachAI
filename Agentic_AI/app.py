from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import uvicorn
import os
import shutil
import json
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import pathlib

# --- Serve static files ---
frontend_path = pathlib.Path(__file__).parent / "frontend"  # folder containing index.html, css/, js/, etc.

# Import your agents
from agents.fact_checker import fact_check_text
from agents.image_analyzer import analyze_image


app = FastAPI(
    title="Agentic AI API",
    description="Handles message + (image URL/base64 OR uploaded file)",
    version="1.2.0"
)
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# --- Enable CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # restrict in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return index_file.read_text(encoding="utf-8")
    else:
        return HTMLResponse("<h1>Frontend not found</h1>", status_code=404)

@app.post("/api/analyze")
async def analyze_handler(
    message: Optional[str] = Form(None),
    image: Optional[str] = Form(None),       # URL or base64 string
    file: Optional[UploadFile] = File(None)  # uploaded file
):
    """
    Handles three inputs:
    - message (string, required for context)
    - image (string: URL or base64)
    - file (UploadFile: actual image)
    """

    if not message and not image and not file:
        raise HTTPException(status_code=400, detail="Provide at least one of: message, image, or file.")

    result = None

    # --- Case 1: Uploaded file ---
    if file:
        temp_path = f"temp_{file.filename}"
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        try:
            result = analyze_image(temp_path, message)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    # --- Case 2: Image string (URL/base64) ---
    elif image:
        result = analyze_image(image, message)

    # --- Case 3: Only message ---
    elif message:
        result = fact_check_text(message)

    # --- Normalize response ---
    if isinstance(result, dict):
        result = "```json\n" + json.dumps(result, indent=2) + "\n```"

    return {"result": result}


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=3000, reload=True)
