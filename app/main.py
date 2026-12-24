

from fastapi import FastAPI
from httpcore2 import request
from pydantic import BaseModel, Field
from app.llm_client import generate_response
from app.prompts import SHOPASSIST_PROMPT
from app.orchestrator import handle_message

app = FastAPI(
    title="My FastAPI Application",
    description="This is a sample FastAPI application.",
    version="1.0.0",
)


@app.get(
    "/health",
    summary="Health Check",
    description="Check the health status of the application.",
)
def health_check():
    return {"application": "ShopAssist AI", "status": "UP"}


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@app.post(
    "/chat",
    summary="Chat",
    description="Send a message to the AI assistant.",
)
async def chat(chat_request: ChatRequest):
    result = await handle_message(chat_request.message)
    return {
        "answer": result["answer"],
        "intent": result["intent"],
    }