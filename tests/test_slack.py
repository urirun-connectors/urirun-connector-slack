import json

from urirun_connector_slack import core


class Response:
    status = 200
    def __enter__(self): return self
    def __exit__(self, *_): return None
    def read(self, _limit): return b"ok"


def test_message_requires_configuration(monkeypatch):
    monkeypatch.delenv("SLACK_WEBHOOK_URL", raising=False)
    assert core.send_message("hello")["ok"] is False


def test_message_posts_without_leaking_webhook(monkeypatch):
    calls = []
    monkeypatch.setenv("SLACK_WEBHOOK_URL", "https://hooks.invalid/secret")
    monkeypatch.setattr(core, "urlopen", lambda request, timeout: calls.append((request, timeout)) or Response())
    result = core.send_message("hello")
    assert result["ok"] and result["delivered"]
    assert json.loads(calls[0][0].data) == {"text": "hello"}
    assert "secret" not in json.dumps(result)


def test_bindings_expose_canonical_routes():
    assert "slack://host/message/command/send" in core.bindings()["bindings"]
