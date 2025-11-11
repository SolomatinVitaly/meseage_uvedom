import asyncio
import time
import math
from db import fetch_due_notifications, update_notification, delete_notification
from service import NotificationService
from models import Notification

RETRY_LIMIT = 10  # max total attempts before giving up
BASE_BACKOFF = 30  # seconds base backoff for queue retries

async def process_notification(notif: Notification, svc: NotificationService):
    # Try to send using same logic; update notif.attempts and next_try_at accordingly
    notif.attempts += 1
    result = await svc.send_notification(notif.user_id, notif.message, notif.channels, notif.meta, persist_on_failure=False)
    if result.get("status") == "sent":
        # delete from DB
        await delete_notification(notif.id)
        return
    else:
        # schedule next try with exponential backoff
        # next_try_at = now + BASE_BACKOFF * 2^(attempts-1)
        backoff = BASE_BACKOFF * (2 ** (notif.attempts - 1))
        notif.next_try_at = time.time() + backoff
        notif.last_error = result.get("error", "unknown")
        if notif.attempts >= RETRY_LIMIT:
            # give up: delete or move to dead-letter (here: delete)
            await delete_notification(notif.id)
        else:
            await update_notification(notif)

async def worker_loop(poll_interval=10):
    svc = NotificationService()
    while True:
        due = await fetch_due_notifications(limit=20)
        if not due:
            await asyncio.sleep(poll_interval)
            continue
        tasks = [process_notification(n, svc) for n in due]
        await asyncio.gather(*tasks)
