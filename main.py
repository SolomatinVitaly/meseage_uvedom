import asyncio
from service import NotificationService
from db import init_db
from worker import worker_loop
import os

async def example_send():
    svc = NotificationService()
    user_id = "user123"
    message = "Hello! This is a test notification."
    channels = ["email", "telegram", "sms"]
    meta = {
        "email": os.getenv("TEST_EMAIL", "recipient@example.com"),
        "telegram_chat_id": os.getenv("TEST_TG_CHAT_ID", ""),
        "phone": os.getenv("TEST_PHONE", "")
    }
    res = await svc.send_notification(user_id, message, channels, meta, persist_on_failure=True)
    print("Send result:", res)

async def main():
    # init db
    await init_db()
    # run example send
    await example_send()
    # optionally start background worker (in real deployment run worker in separate process)
    print("Starting worker (press Ctrl-C to exit)...")
    try:
        await worker_loop()
    except KeyboardInterrupt:
        print("Worker stopped.")

if __name__ == "__main__":
    asyncio.run(main())
