import asyncio
import aiosmtplib
import aiohttp
import base64
import json
from config import (
    SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM,
    SMS_API_URL, SMS_ACCOUNT_SID, SMS_AUTH_TOKEN, SMS_FROM,
    TELEGRAM_API_URL
)

class ProviderError(Exception):
    pass

class EmailProvider:
    name = "email"

    def __init__(self):
        pass

    async def send(self, to_email: str, subject: str, body: str):
        # using aiosmtplib
        message = f"From: {SMTP_FROM}\r\nTo: {to_email}\r\nSubject: {subject}\r\n\r\n{body}"
        try:
            await aiosmtplib.send(message, hostname=SMTP_HOST, port=SMTP_PORT,
                                  username=SMTP_USERNAME, password=SMTP_PASSWORD, start_tls=True)
            return True
        except Exception as e:
            raise ProviderError(f"Email error: {e}")

class SMSProvider:
    name = "sms"

    def __init__(self):
        pass

    async def send(self, to_phone: str, body: str):
        # basic HTTP POST to Twilio-like API
        auth = (SMS_ACCOUNT_SID, SMS_AUTH_TOKEN)
        data = {
            "From": SMS_FROM,
            "To": to_phone,
            "Body": body
        }
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(SMS_API_URL, data=data, auth=aiohttp.BasicAuth(*auth)) as resp:
                    text = await resp.text()
                    if resp.status in (200,201):
                        return True
                    else:
                        raise ProviderError(f"SMS provider returned {resp.status}: {text}")
        except Exception as e:
            raise ProviderError(f"SMS error: {e}")

class TelegramProvider:
    name = "telegram"

    def __init__(self):
        pass

    async def send(self, chat_id: str, body: str):
        url = f"{TELEGRAM_API_URL}/sendMessage"
        payload = {"chat_id": chat_id, "text": body}
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as resp:
                    d = await resp.json()
                    if resp.status == 200 and d.get("ok"):
                        return True
                    else:
                        raise ProviderError(f"Telegram error: {d}")
        except Exception as e:
            raise ProviderError(f"Telegram error: {e}")
