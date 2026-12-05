"""HTTP API of the chatbot: the web page sends questions here and gets answers back."""

from typing import Literal, Optional

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

from chatbot.engine import MODEL, answer

app = FastAPI(title="Polytech Dijon international relations chatbot")


class ChatRequest(BaseModel):
    """What the web page must send. Anything else is refused with an error 422."""

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=1, max_length=500)
    profile: Optional[Literal["incoming", "outgoing_study", "outgoing_internship"]] = None


class Source(BaseModel):
    number: int
    source: str
    date: Optional[str]
    url: Optional[str]


class ChatResponse(BaseModel):
    """What the API sends back to the web page."""

    answer: str
    sources: list[Source]
    language: str


@app.get("/api/health")
def health():
    """Check that the API is running."""
    return {"status": "ok", "model": MODEL}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Receive a question, return the answer and its sources."""
    return answer(request.question, profile=request.profile)