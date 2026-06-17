import aiomysql

from app.config import settings
from app.utils.errors import DatabaseNotFoundError


class DatabaseService:
    def __init__(self):
        self._pools: dict[str, aiomysql.Pool] = {}

    def get_database_names(self) -> list[str]:
        return [db["name"] for db in settings.databases]

    def get_database_config(self, name: str) -> dict | None:
        for db in settings.databases:
            if db["name"] == name:
                return db
        return None

    async def get_pool(self, db_name: str) -> aiomysql.Pool:
        if db_name not in self._pools:
            config = self.get_database_config(db_name)
            if not config:
                raise DatabaseNotFoundError(db_name)
            self._pools[db_name] = await aiomysql.create_pool(
                host=config["host"],
                port=config["port"],
                db=config["db"],
                user=config["user"],
                password=config["password"],
                minsize=1,
                maxsize=5,
                autocommit=True,
            )
        return self._pools[db_name]

    async def execute_query(self, db_name: str, query: str) -> list[dict]:
        pool = await self.get_pool(db_name)
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query)
                return await cur.fetchall()

    async def get_schema_info(self, db_name: str) -> list[dict]:
        return await self.execute_query(
            db_name,
            "SELECT TABLE_NAME, COLUMN_NAME, DATA_TYPE "
            "FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA = DATABASE() "
            "ORDER BY TABLE_NAME, ORDINAL_POSITION",
        )

    async def close_all(self):
        for pool in self._pools.values():
            pool.close()
            await pool.wait_closed()
