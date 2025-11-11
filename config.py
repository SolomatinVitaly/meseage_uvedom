import os
from dotenv import load_dotenv

load_dotenv()

# General
DB_PATH = os.getenv("DB_PATH", "notifications.db")
MAX_PROVIDER_RETRIES = int(os.getenv("MAX_PROVIDER_RETRIES", "3"))
PROVIDER_RETRY_BACKOFF_SECONDS = float(os.getenv("PROVIDER_RETRY_BACKOFF_SECONDS", "1.0"))


# Email (SMTP)
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.example.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "user@example.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "secret")
SMTP_FROM = os.getenv("SMTP_FROM", "noreply@example.com")

# SMS (Twilio-like REST API)
SMS_API_URL = os.getenv("SMS_API_URL", "https://api.twilio.com/2010-04-01/Accounts/ACxxx/Messages.json")
SMS_ACCOUNT_SID = os.getenv("SMS_ACCOUNT_SID", "")
SMS_AUTH_TOKEN = os.getenv("SMS_AUTH_TOKEN", "")
SMS_FROM = os.getenv("SMS_FROM", "+10000000000")

# Telegram Bot
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_API_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
