from fastapi import Request
from fastapi.responses import JSONResponse


class ChatbotException(Exception):
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code


class SessionNotFoundError(ChatbotException):
    def __init__(self, session_id: str):
        super().__init__(f"Session '{session_id}' not found", 404)


class DatabaseNotFoundError(ChatbotException):
    def __init__(self, db_name: str):
        super().__init__(f"Database '{db_name}' not configured", 404)


class LLMConnectionError(ChatbotException):
    def __init__(self):
        super().__init__("Cannot connect to Ollama. Is it running?", 503)


async def chatbot_exception_handler(request: Request, exc: ChatbotException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message},
    )
