# urirun-connector-slack

Secret-safe Slack Incoming Webhook adapter for `urirun`.

Routes:

- `slack://host/message/command/send` — sends `text` and optional Block Kit `blocks`.
- `slack://host/doctor/query/report` — reports whether the webhook is configured.

Set `SLACK_WEBHOOK_URL` in the node environment. The URL is never accepted in a URI-process payload and never returned in logs or results.
