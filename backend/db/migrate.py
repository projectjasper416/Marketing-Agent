import asyncio
import os
from pathlib import Path

import asyncpg

DEFAULT_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/marketingagent"
MIGRATIONS_DIR = Path(__file__).parent / "migrations"


async def run_migrations(database_url: str) -> None:
    connection = await asyncpg.connect(database_url)
    try:
        for migration in sorted(MIGRATIONS_DIR.glob("*.sql")):
            sql = migration.read_text(encoding="utf-8")
            await connection.execute(sql)
            print(f"applied {migration.name}")
    finally:
        await connection.close()


def main() -> None:
    database_url = os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    asyncio.run(run_migrations(database_url))


if __name__ == "__main__":
    main()
