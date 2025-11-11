import aiosqlite
from config import DB_PATH
import asyncio

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    message TEXT NOT NULL,
    channels TEXT NOT NULL,
    meta TEXT NOT NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    created_at REAL,
    next_try_at REAL
);
"""

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_SQL)
        await db.commit()

async def insert_notification(notification):
    # returns inserted id
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute(
            "INSERT INTO notifications (user_id, message, channels, meta, attempts, last_error, created_at, next_try_at) VALUES (?,?,?,?,?,?,?,?)",
            (notification.user_id, notification.message,
             json.dumps(notification.channels), json.dumps(notification.meta),
             notification.attempts, notification.last_error or "", notification.created_at, notification.next_try_at)
        )
        await db.commit()
        return cur.lastrowid

import json
async def fetch_due_notifications(limit=10):
    now = asyncio.get_event_loop().time() if False else __import__("time").time()
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT * FROM notifications WHERE next_try_at <= ? ORDER BY next_try_at ASC LIMIT ?", (now, limit))
        rows = await cur.fetchall()
        return [Notification.from_row(row) for row in rows]

async def update_notification(notification):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE notifications SET attempts=?, last_error=?, next_try_at=? WHERE id=?",
            (notification.attempts, notification.last_error or "", notification.next_try_at, notification.id)
        )
        await db.commit()

async def delete_notification(notification_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM notifications WHERE id=?", (notification_id,))
        await db.commit()
