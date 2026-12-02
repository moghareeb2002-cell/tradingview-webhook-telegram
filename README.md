# tradingview-webhook-telegram

A small Python service that receives a TradingView alert as a JSON webhook, checks a shared secret, and posts a formatted message to a Telegram chat.

I run a larger version of this idea in production (Pine Script indicators sending JSON alerts to Telegram channels). This repo is a clean, minimal example with dummy data only.

## How it works

```mermaid
flowchart LR
    A[TradingView alert] -->|JSON webhook| B[FastAPI /webhook]
    B -->|check secret, validate fields| C{valid?}
    C -- no --> D[401 / 422]
    C -- yes --> E[format message]
    E --> F[Telegram Bot API]
    F --> G[Telegram chat]
```

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env        # set WEBHOOK_SECRET, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
export $(cat .env | xargs)
uvicorn app:app --port 8000
```

Without a bot token and chat id the service runs in dry-run mode and prints the message instead of sending it.

## TradingView alert message

TradingView cannot set custom headers, so the secret goes in the body:

```json
{
  "secret": "change-me",
  "symbol": "{{ticker}}",
  "action": "buy",
  "price": {{close}},
  "note": "example alert"
}
```

`action` must be `buy`, `sell` or `close`.

## Test

```bash
pytest
```

## Notes

- The secret is compared with `hmac.compare_digest`.
- Input is validated with pydantic (symbol length, allowed actions).
- Keep real tokens in `.env` only. `.env` is in `.gitignore`.
- Put the service behind HTTPS (for example a reverse proxy) before pointing TradingView at it.
