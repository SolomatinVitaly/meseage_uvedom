from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import json
import time

@dataclass
class Notification:
    id: Optional[int]  # None for new
    user_id: str
    message: str
    channels: List[str]  # e.g. ["email", "telegram", "sms"] in preferred order
    meta: Dict[str, Any]  # e.g. {"email":"a@b.com", "phone":"+7123", "telegram_chat_id":"1234"}
    attempts: int = 0
    last_error: Optional[str] = None
    created_at: float = None
    next_try_at: float = None

    def __post_init__(self):
        now = time.time()
        if self.created_at is None:
            self.created_at = now
        if self.next_try_at is None:
            self.next_try_at = now

    def to_row(self):
        return (self.id, self.user_id, self.message, json.dumps(self.channels),
                json.dumps(self.meta), self.attempts, self.last_error or "", self.created_at, self.next_try_at)

    @staticmethod
    def from_row(row):
        # row: (id, user_id, message, channels_json, meta_json, attempts, last_error, created_at, next_try_at)
        import json
        return Notification(
            id=row[0],
            user_id=row[1],
            message=row[2],
            channels=json.loads(row[3]),
            meta=json.loads(row[4]),
            attempts=row[5],
            last_error=row[6] or None,
            created_at=row[7],
            next_try_at=row[8],
        )
