from langchain_google_vertexai import ChatVertexAI

# from Agentic_AI.config import PROJECT_ID, LOCATION, credentials
from config import PROJECT_ID, LOCATION, credentials


llm = ChatVertexAI(
    model="gemini-2.5-pro",
    project=PROJECT_ID,
    location=LOCATION,
    credentials=credentials,
     temperature=0.7,
     #max_output_tokens=1024
)
