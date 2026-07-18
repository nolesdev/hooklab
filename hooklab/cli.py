import click
import requests
import hmac
import hashlib
import json
from .server import start_server
from .db import get_webhook, init_db

@click.group()
def cli():
    """Hooklab: Local webhook inspector, tester and replayer."""
    pass

@cli.command()
@click.option('--port', default=9000, help='Port to run the local receiver on.')
def listen(port):
    """Starts a local HTTP server that receives webhooks and logs them."""
    init_db()
    start_server(port)

@cli.command()
@click.argument('webhook_id')
@click.argument('target_url')
def replay(webhook_id, target_url):
    """Replay any received webhook to any URL."""
    init_db()
    webhook = get_webhook(webhook_id)
    if not webhook:
        click.echo(f"Webhook {webhook_id} not found.")
        return
    
    headers = json.loads(webhook['headers']) if webhook.get('headers') else {}
    # Remove host header to avoid conflicts
    headers.pop('Host', None)
    
    method = webhook['method']
    body = webhook['body']
    
    click.echo(f"Replaying {method} to {target_url}...")
    try:
        response = requests.request(
            method=method,
            url=target_url,
            headers=headers,
            data=body.encode('utf-8') if body else None,
            timeout=10
        )
        click.echo(f"Response: {response.status_code}")
        click.echo(response.text)
    except Exception as e:
        click.echo(f"Error: {e}")

@cli.command()
@click.argument('provider')
@click.argument('event')
def template(provider, event):
    """Pre-built payload templates for webhook providers."""
    templates = {
        'github': {
            'push': '{"ref": "refs/heads/main", "commits": [{"id": "123", "message": "hello"}]}'
        },
        'stripe': {
            'payment_intent.succeeded': '{"id": "evt_123", "type": "payment_intent.succeeded", "data": {"object": {"id": "pi_123"}}}'
        },
        'slack': {
            'message': '{"type": "message", "channel": "C123", "user": "U123", "text": "Hello world"}'
        }
    }
    
    if provider in templates and event in templates[provider]:
        click.echo(templates[provider][event])
    else:
        click.echo(f"Template not found for {provider} {event}")
        click.echo("Available templates: github push, stripe payment_intent.succeeded, slack message")

@cli.command()
@click.option('--secret', required=True, help='Secret key')
@click.option('--algo', default='sha256', help='Hash algorithm (e.g., sha256)')
@click.option('--payload', default='{}', help='Payload body to sign/verify')
def verify(secret, algo, payload):
    """Test HMAC signature verification."""
    try:
        hash_func = getattr(hashlib, algo)
        signature = hmac.new(secret.encode('utf-8'), payload.encode('utf-8'), hash_func).hexdigest()
        click.echo(f"Generated Signature ({algo}): {signature}")
    except AttributeError:
        click.echo(f"Unsupported algorithm: {algo}")

if __name__ == '__main__':
    cli()
