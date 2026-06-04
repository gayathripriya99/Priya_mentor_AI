from fastapi import APIRouter
from pydantic import BaseModel
import requests
import os

router = APIRouter()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL")

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

@router.post("/chat")
def chat(request: ChatRequest):
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "prompt": request.message,
                "stream": False
            }
        )
        data = response.json()
        answer = data.get("response", "No response")

        return {
            "message": request.message,
            "response": answer,
            "model": OLLAMA_MODEL
        }
    except Exception as e:
        return {"error": str(e)}