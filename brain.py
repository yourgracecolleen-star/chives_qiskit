import os
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

import aiosqlite
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

DB_NAME = "node_ledger.db"
CHECK_INTERVAL_SECONDS = int(os.getenv("FREQUENCY_CHECK_INTERVAL", "60"))


async def init_db() -> None:
    """Initialize local SQLite ledger asynchronously."""
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                payload TEXT
            )
        """)
        await db.commit()


async def frequency_check_loop(interval: int) -> None:
    """Periodic background task verifying node integrity and logging heartbeats."""
    while True:
        try:
            db_exists = Path(DB_NAME).exists()
            env_exists = Path(".env").exists()
            status = "NOMINAL" if (db_exists and env_exists) else "DEGRADED"
            now_utc = datetime.now(timezone.utc).isoformat()

            async with aiosqlite.connect(DB_NAME) as db:
                await db.execute(
                    "INSERT INTO audit_log (timestamp, event_type, payload) VALUES (?, ?, ?)",
                    (now_utc, "FREQUENCY_CHECK", f"status={status};db={db_exists};env={env_exists}")
                )
                await db.commit()

            await asyncio.sleep(interval)

        except asyncio.CancelledError:
            break
        except Exception as exc:
            print(f"[Frequency Loop Warning] {exc}")
            await asyncio.sleep(interval)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage startup initialization and clean shutdown of background tasks."""
    await init_db()

    task = asyncio.create_task(
        frequency_check_loop(CHECK_INTERVAL_SECONDS),
        name="node_frequency_loop"
    )
    app.state.frequency_task = task

    yield

    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="Chives Sovereign Node Daemon",
    version="22.1",
    lifespan=lifespan
)


class QueryPayload(BaseModel):
    event_type: str
    payload: str


@app.post("/dispatch")
async def dispatch_event(data: QueryPayload):
    """Receives and logs sovereign node dispatch events asynchronously."""
    try:
        now_utc = datetime.now(timezone.utc).isoformat()
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute(
                "INSERT INTO audit_log (timestamp, event_type, payload) VALUES (?, ?, ?)",
                (now_utc, data.event_type, data.payload)
            )
            await db.commit()
        return {"status": "success", "timestamp": now_utc}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.get("/health")
async def health_check():
    """Returns live daemon health and background loop state."""
    task: asyncio.Task | None = getattr(app.state, "frequency_task", None)
    loop_running = bool(task and not task.done())

    return {
        "node_status": "operational" if Path(DB_NAME).exists() else "degraded",
        "frequency_loop_active": loop_running,
        "interval_seconds": CHECK_INTERVAL_SECONDS,
        "active_directory": str(Path.cwd()),
        "security_handshake": "Shalom Elohim"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("brain:app", host="127.0.0.1", port=8000, reload=True)
