from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.routers import chat, database
from app.services.database_service import DatabaseService
from app.services.llm_service import LLMService
from app.services.session_service import SessionService
from app.utils.errors import ChatbotException, chatbot_exception_handler


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.llm = LLMService()
    app.state.sessions = SessionService()
    app.state.db = DatabaseService()
    yield
    await app.state.db.close_all()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_exception_handler(ChatbotException, chatbot_exception_handler)

app.include_router(chat.router)
app.include_router(database.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
