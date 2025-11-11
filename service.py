import asyncio
import time
import math
import json
from typing import Dict, Any, List
from providers import EmailProvider, SMSProvider, TelegramProvider, ProviderError
from config import MAX_PROVIDER_RETRIES, PROVIDER_RETRY_BACKOFF_SECONDS
from models import Notification
from db import insert_notification, update_notification, delete_notification

# map channel name to provider instance and required meta key
PROVIDERS = {
    "email": (EmailProvider(), "email"),
    "sms": (SMSProvider(), "phone"),
    "telegram": (TelegramProvider(), "telegram_chat_id"),
}

class NotificationService:
    def __init__(self):
        pass

    async def _attempt_provider(self, provider_name: str, meta_value: str, message: str):
        provider, _ = PROVIDERS[provider_name]
        # per-provider simple retry loop
        for attempt in range(1, MAX_PROVIDER_RETRIES + 1):
            try:
                if provider_name == "email":
                    # subject derived
                    await provider.send(meta_value, "Notification", message)
                elif provider_name == "sms":
                    await provider.send(meta_value, message)
                elif provider_name == "telegram":
                    await provider.send(meta_value, message)
                return True
            except ProviderError as e:
                # exponential backoff
                sleep_for = PROVIDER_RETRY_BACKOFF_SECONDS * (2 ** (attempt - 1))
                await asyncio.sleep(sleep_for)
                last_error = str(e)
        # after retries failed:
        raise ProviderError(f"{provider_name} failed after {MAX_PROVIDER_RETRIES} attempts. last error: {last_error}")

    async def send_notification(self, user_id: str, message: str, channels: List[str], meta: Dict[str, Any], persist_on_failure=True):
        """
        channels: ordered list, e.g. ["email","telegram","sms"] — tried in order until success.
        meta: dict with required contact details, e.g. {"email":"a@b.com","phone":"+7...","telegram_chat_id":"12345"}
        If all channels fail, optionally persist into DB for later retry.
        Returns: dict with result info
        """
        last_error = None
        for ch in channels:
            if ch not in PROVIDERS:
                last_error = f"Unknown channel: {ch}"
                continue
            provider, required_meta_key = PROVIDERS[ch]
            if required_meta_key not in meta:
                last_error = f"Missing contact for {ch}"
                continue
            try:
                await self._attempt_provider(ch, meta[required_meta_key], message)
                # success
                return {"status":"sent", "channel":ch}
            except ProviderError as e:
                last_error = str(e)
                # try next channel
                continue

        # if here — nothing succeeded
        if persist_on_failure:
            notif = Notification(id=None, user_id=user_id, message=message, channels=channels, meta=meta, attempts=0, last_error=last_error)
            notif_id = await insert_notification(notif)
            return {"status":"queued", "id": notif_id, "error": last_error}
        else:
            return {"status":"failed", "error": last_error}
