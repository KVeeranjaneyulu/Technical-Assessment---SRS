import json
from pathlib import Path

import aiosqlite

from app.core.config import settings


class ReviewQueueRepository:
    async def initialize(self) -> None:
        Path(settings.review_queue_db_path).parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(settings.review_queue_db_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS review_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    batch_id TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            await db.commit()

    async def enqueue(self, batch_id: str, reason: str, confidence: float, payload: dict) -> None:
        async with aiosqlite.connect(settings.review_queue_db_path) as db:
            await db.execute(
                "INSERT INTO review_queue (batch_id, reason, confidence, payload_json) VALUES (?, ?, ?, ?)",
                (batch_id, reason, confidence, json.dumps(payload, default=str)),
            )
            await db.commit()
