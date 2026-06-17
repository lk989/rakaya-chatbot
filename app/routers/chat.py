from fastapi import APIRouter, Request

from app.models.chat import ChatRequest, ChatResponse
from app.utils.errors import SessionNotFoundError

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def send_message(req: ChatRequest, request: Request):
    sessions = request.app.state.sessions
    llm = request.app.state.llm
    db = request.app.state.db

    # Get or create session
    if req.session_id:
        session = sessions.get_session(req.session_id)
        if not session:
            raise SessionNotFoundError(req.session_id)
        session_id = req.session_id
    else:
        session_id = sessions.create_session(database=req.database)

    # Update database if provided on existing session
    if req.database:
        session = sessions.get_session(session_id)
        session["database"] = req.database

    # Add user message to history
    sessions.add_message(session_id, "user", req.message)

    # Build system prompt with DB context if a database is selected
    system_prompt = None
    session = sessions.get_session(session_id)
    if session["database"]:
        try:
            schema = await db.get_schema_info(session["database"])
            tables = {}
            for col in schema:
                table = col["TABLE_NAME"]
                if table not in tables:
                    tables[table] = []
                tables[table].append(f"{col['COLUMN_NAME']} ({col['DATA_TYPE']})")

            schema_text = "\n".join(
                f"- {table}: {', '.join(cols)}" for table, cols in tables.items()
            )
            system_prompt = (
                f"You have access to a MySQL database '{session['database']}' "
                f"with the following schema:\n{schema_text}\n\n"
                "Help the user with questions about this database."
            )
        except Exception:
            system_prompt = None

    # Send to LLM with full history
    messages = sessions.get_messages(session_id)
    result = await llm.chat(messages, system_prompt=system_prompt)

    # Save assistant response
    sessions.add_message(session_id, "assistant", result["content"])

    return ChatResponse(
        session_id=session_id,
        response=result["content"],
        model=result["model"],
    )


@router.get("/{session_id}/history")
async def get_history(session_id: str, request: Request):
    sessions = request.app.state.sessions
    session = sessions.get_session(session_id)
    if not session:
        raise SessionNotFoundError(session_id)

    return {
        "session_id": session_id,
        "database": session["database"],
        "messages": session["messages"],
    }


@router.get("/sessions")
async def list_sessions(request: Request):
    sessions = request.app.state.sessions
    return {"sessions": sessions.list_sessions()}
