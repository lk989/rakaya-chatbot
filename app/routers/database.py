from fastapi import APIRouter, Request

from app.utils.errors import DatabaseNotFoundError

router = APIRouter(prefix="/databases", tags=["databases"])


@router.get("/")
async def list_databases(request: Request):
    db = request.app.state.db
    return {"databases": db.get_database_names()}


@router.get("/{db_name}/schema")
async def get_schema(db_name: str, request: Request):
    db = request.app.state.db
    if not db.get_database_config(db_name):
        raise DatabaseNotFoundError(db_name)

    schema = await db.get_schema_info(db_name)

    # Group by table
    tables = {}
    for col in schema:
        table = col["TABLE_NAME"]
        if table not in tables:
            tables[table] = []
        tables[table].append({
            "column": col["COLUMN_NAME"],
            "type": col["DATA_TYPE"],
        })

    return {"database": db_name, "tables": tables}
