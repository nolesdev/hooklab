import os
import json
from flask import Flask, request, jsonify, render_template
from flask_socketio import SocketIO
from .db import init_db, save_webhook, get_webhooks, get_webhook, clear_webhooks

app = Flask(__name__, template_folder='web/templates', static_folder='web/static')
app.config['SECRET_KEY'] = 'hooklab_secret'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Initialize DB on startup
init_db()

@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'HEAD'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS', 'HEAD'])
def catch_all(path):
    # Don't intercept static UI routes if they exist
    if request.path.startswith('/_ui'):
        return render_ui(request.path)

    # Save incoming webhook
    headers = dict(request.headers)
    body = request.get_data().decode('utf-8', errors='ignore')
    query_params = dict(request.args)
    source_ip = request.remote_addr
    method = request.method

    webhook = save_webhook(
        method=method,
        path='/' + path,
        headers=headers,
        body=body,
        query_params=query_params,
        source_ip=source_ip
    )

    # Parse headers and query_params back to dict for emission
    webhook['headers'] = json.loads(webhook['headers']) if webhook.get('headers') else {}
    webhook['query_params'] = json.loads(webhook['query_params']) if webhook.get('query_params') else {}

    # Broadcast to connected clients
    socketio.emit('new_webhook', webhook)

    return jsonify({"status": "received", "id": webhook['id']}), 200

def render_ui(path):
    if path == '/_ui/api/webhooks':
        hooks = get_webhooks()
        for h in hooks:
            h['headers'] = json.loads(h['headers']) if h.get('headers') else {}
            h['query_params'] = json.loads(h['query_params']) if h.get('query_params') else {}
        return jsonify(hooks)
    elif path == '/_ui/api/clear':
        clear_webhooks()
        socketio.emit('cleared')
        return jsonify({"status": "cleared"})
    elif path == '/_ui' or path == '/_ui/':
        return render_template('index.html')
    else:
        return "Not found", 404

def start_server(port):
    print(f"🚀 Starting Hooklab receiver on http://localhost:{port}")
    print(f"👉 View Dashboard: http://localhost:{port}/_ui/")
    socketio.run(app, host='0.0.0.0', port=port, log_output=False, quiet=True)
