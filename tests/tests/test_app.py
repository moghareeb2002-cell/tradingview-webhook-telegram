import app as app_module
from fastapi.testclient import TestClient

client = TestClient(app_module.app)
GOOD = {"secret": "s3cret", "symbol": "EURUSD", "action": "buy", "price": 1.0842, "note": "demo"}


def setup_function():
    app_module.WEBHOOK_SECRET = "s3cret"
    app_module.send_telegram = lambda text: True


def test_rejects_bad_secret():
    r = client.post("/webhook", json={**GOOD, "secret": "nope"})
    assert r.status_code == 401


def test_rejects_unknown_action():
    r = client.post("/webhook", json={**GOOD, "action": "hold"})
    assert r.status_code == 422


def test_accepts_valid_alert():
    r = client.post("/webhook", json=GOOD)
    assert r.status_code == 200 and r.json() == {"ok": True, "sent": True}


def test_message_format():
    msg = app_module.format_message(app_module.Alert(**GOOD))
    assert msg == "BUY EURUSD\nPrice: 1.0842\ndemo"
