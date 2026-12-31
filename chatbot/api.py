from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from chatbot.engine import MODEL, answer, warm_up

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the server starts, before the first request.
    warm_up()
    yield


app = FastAPI(title="Polytech Dijon international relations chatbot", lifespan=lifespan)

# Serves the files of the chat page (HTML, CSS, JavaScript) under /static/...
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=1, max_length=500)
    profile: Optional[Literal["incoming", "outgoing_study", "outgoing_internship"]] = None


class Source(BaseModel):
    number: int
    source: str
    date: Optional[str]
    url: Optional[str]


class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    language: str


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "model": MODEL}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    return answer(request.question, profile=request.profile)