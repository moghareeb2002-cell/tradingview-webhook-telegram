"""Minimal TradingView webhook -> Telegram relay.

TradingView alerts cannot set custom HTTP headers, so the shared secret
travels inside the JSON body. All values here are dummy examples.
"""
import hmac
import os
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="tradingview-webhook-telegram")

WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")


class Alert(BaseModel):
    secret: str
    symbol: str = Field(..., max_length=32)
    action: str = Field(..., pattern="^(buy|sell|close)$")
    price: Optional[float] = None
    note: Optional[str] = Field(None, max_length=200)


def format_message(alert: Alert) -> str:
    icon = {"buy": "BUY", "sell": "SELL", "close": "CLOSE"}[alert.action]
    lines = [f"{icon} {alert.symbol}"]
    if alert.price is not None:
        lines.append(f"Price: {alert.price}")
    if alert.note:
        lines.append(alert.note)
    return "\n".join(lines)


def send_telegram(text: str) -> bool:
    """Post a message to Telegram. Without a token it only prints (dry run)."""
    if not BOT_TOKEN or not CHAT_ID:
        print(f"[dry run] {text}")
        return False
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = httpx.post(url, json={"chat_id": CHAT_ID, "text": text}, timeout=10)
    response.raise_for_status()
    return True


@app.post("/webhook")
def webhook(alert: Alert):
    if not WEBHOOK_SECRET or not hmac.compare_digest(alert.secret, WEBHOOK_SECRET):
        raise HTTPException(status_code=401, detail="bad secret")
    sent = send_telegram(format_message(alert))
    return {"ok": True, "sent": sent}


@app.get("/health")
def health():
    return {"status": "ok"}
