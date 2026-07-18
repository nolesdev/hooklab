import sqlite3
import json
import os
import uuid
import time

DB_PATH = os.path.expanduser('~/.hooklab.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS webhooks (
            id TEXT PRIMARY KEY,
            method TEXT,
            path TEXT,
            headers TEXT,
            body TEXT,
            query_params TEXT,
            timestamp REAL,
            source_ip TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_webhook(method, path, headers, body, query_params, source_ip):
    conn = get_db()
    webhook_id = str(uuid.uuid4())
    timestamp = time.time()
    
    conn.execute(
        'INSERT INTO webhooks (id, method, path, headers, body, query_params, timestamp, source_ip) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
        (webhook_id, method, path, json.dumps(dict(headers)), body, json.dumps(dict(query_params)), timestamp, source_ip)
    )
    conn.commit()
    
    webhook = get_webhook(webhook_id)
    conn.close()
    return webhook

def get_webhooks(limit=100):
    conn = get_db()
    cursor = conn.execute('SELECT * FROM webhooks ORDER BY timestamp DESC LIMIT ?', (limit,))
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_webhook(webhook_id):
    conn = get_db()
    cursor = conn.execute('SELECT * FROM webhooks WHERE id = ?', (webhook_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None

def clear_webhooks():
    conn = get_db()
    conn.execute('DELETE FROM webhooks')
    conn.commit()
    conn.close()
