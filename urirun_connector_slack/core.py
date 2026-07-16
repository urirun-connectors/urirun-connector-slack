"""Slack Incoming Webhook connector for the urirun process runtime."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import urirun

CONNECTOR_ID = "slack"
conn = urirun.connector(CONNECTOR_ID, scheme="slack")


def _post(payload: dict[str, Any], timeout_seconds: float) -> dict[str, Any]:
    webhook = os.environ.get("SLACK_WEBHOOK_URL", "").strip()
    if not webhook:
        return urirun.fail("SLACK_WEBHOOK_URL is not configured", connector=CONNECTOR_ID)
    request = Request(
        webhook,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json", "user-agent": "urirun-connector-slack/0.1"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            body = response.read(4096).decode("utf-8", errors="replace")
            return urirun.ok(connector=CONNECTOR_ID, delivered=True, status=response.status, response=body)
    except HTTPError as exc:
        return urirun.fail("Slack webhook rejected the message", connector=CONNECTOR_ID, status=exc.code)
    except (URLError, TimeoutError, ValueError) as exc:
        return urirun.fail("Slack webhook is unavailable", connector=CONNECTOR_ID, error_type=type(exc).__name__)


@conn.handler("message/command/send", isolated=True, external=True, meta={"label": "Send Slack message"})
def send_message(text: str, blocks: list[dict[str, Any]] | None = None, timeout_seconds: float = 10.0) -> dict[str, Any]:
    """Send text and optional Block Kit blocks; the webhook URL comes only from env."""
    if not text.strip() and not blocks:
        return urirun.fail("text or blocks is required", connector=CONNECTOR_ID)
    payload: dict[str, Any] = {"text": text}
    if blocks:
        payload["blocks"] = blocks
    return _post(payload, max(0.1, min(float(timeout_seconds), 30.0)))


@conn.handler("doctor/query/report", isolated=True, meta={"label": "Slack connector readiness"})
def doctor() -> dict[str, Any]:
    return urirun.ok(connector=CONNECTOR_ID, configured=bool(os.environ.get("SLACK_WEBHOOK_URL")), status="ready")


def bindings() -> dict[str, Any]:
    return conn.bindings()


def urirun_bindings() -> dict[str, Any]:
    return bindings()


def manifest() -> dict[str, Any]:
    return conn.manifest(urirun.load_manifest(__package__))


def main(argv: list[str] | None = None) -> int:
    return conn.cli(argv, manifest_prose=urirun.load_manifest(__package__))


if __name__ == "__main__":
    raise SystemExit(main())
