from fastapi import FastAPI
from pydantic import BaseModel

from ai.ollama import OllamaAI
from memory.memory import ChatMemory
from web.web_search import SafeWebSearcher


app = FastAPI(title="Yunus AI Mobile API")

memory = ChatMemory()
web_searcher = SafeWebSearcher()
assistant = OllamaAI(memory=memory, web_searcher=web_searcher)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    answer = assistant.ask(payload.message)
    return ChatResponse(answer=answer)

