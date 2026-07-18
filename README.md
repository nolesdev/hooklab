# Hooklab 🪝

> Local webhook inspector, tester and replayer - debug webhooks like a pro.

Hooklab is a powerful developer tool for receiving, inspecting, and replaying webhooks during local development. Stop guessing what Stripe, GitHub, or Slack are sending to your app.

![Hooklab Dashboard](https://via.placeholder.com/800x400.png?text=Hooklab+Dashboard+Preview)

## Features

- **Local Receiver:** Start an HTTP server to catch all webhooks locally.
- **Real-time Dashboard:** A beautiful web UI to inspect headers, query params, and JSON payloads.
- **Webhook Replay:** Replay any received webhook to another URL (like your local dev server).
- **Payload Templates:** Generate mock webhook payloads for 20+ providers.
- **Signature Verification:** Test your HMAC signature verification logic locally.

## Installation

You can install Hooklab directly via pip:

```bash
pip install -e .
```

## Usage

### 1. Start the Local Receiver

Listen for incoming webhooks on port 9000 (and view the dashboard):

```bash
hooklab listen --port 9000
```
Then open `http://localhost:9000/_ui/` in your browser.

*Pro tip: Use a tool like `ngrok` or `localtunnel` to expose this port to the internet:*
```bash
ngrok http 9000
```

### 2. Inspect Requests

Send a test request to `http://localhost:9000/webhook` and watch it appear in the dashboard in real-time.

### 3. Replay Webhooks

Easily replay a webhook by copying its ID from the dashboard:

```bash
hooklab replay <webhook-id> http://localhost:8080/my-app-endpoint
```

### 4. Payload Templates

Need a quick mock payload? Hooklab includes templates for popular providers:

```bash
hooklab template github push
hooklab template stripe payment_intent.succeeded
hooklab template slack message
```

### 5. Signature Verification

Test HMAC signatures to ensure your app validates them correctly:

```bash
hooklab verify --secret "my_super_secret" --algo sha256 --payload '{"test": true}'
```

## Compatibility

Hooklab includes templates and documentation for:
- 💳 Stripe
- 🐙 GitHub
- 💬 Slack
- 📞 Twilio
- 🛒 Shopify
- *and more coming soon!*

## License

MIT License
