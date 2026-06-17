from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    database: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    response: str
    model: str
