"""Kora Assist API: a reference implementation over SQLite.

    app = create_app("kora.db")
    app.handle({"method": "POST", "path": "/conversations", "headers": {"Authorization": "Bearer kora-ada-7f2c"}, "json": {}})

The handler takes and returns plain dicts shaped like HTTP requests and responses, so it can be tested without a
server. A real deployment would put the same handler behind a web framework.
"""
import hashlib
import json
import re
import sqlite3
import uuid

from kora_data import API_KEYS, SEED_DOCS, cosine, embed, fake_model

MAX_CONTENT = 4000
TOP_K = 3
MIN_SCORE = 0.2

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, embedding TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS documents_tenant ON documents (tenant_id);
CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, user_id TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS messages (
    id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, conversation_id TEXT NOT NULL REFERENCES conversations (id),
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')), content TEXT NOT NULL, sources TEXT NOT NULL DEFAULT '[]',
    seq INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS messages_conversation ON messages (tenant_id, conversation_id, seq);
CREATE TABLE IF NOT EXISTS feedback (
    id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, message_id TEXT NOT NULL REFERENCES messages (id),
    rating TEXT NOT NULL CHECK (rating IN ('up', 'down')), comment TEXT);
CREATE TABLE IF NOT EXISTS idempotency (
    tenant_id TEXT NOT NULL, user_id TEXT NOT NULL, key TEXT NOT NULL, request_hash TEXT NOT NULL,
    status INTEGER NOT NULL, body TEXT NOT NULL, PRIMARY KEY (tenant_id, user_id, key));
"""

ROUTES = [
    ("GET", re.compile(r"^/health$"), "health"),
    ("POST", re.compile(r"^/conversations$"), "create_conversation"),
    ("GET", re.compile(r"^/conversations/([\w-]+)$"), "get_conversation"),
    ("POST", re.compile(r"^/conversations/([\w-]+)/messages$"), "post_message"),
    ("POST", re.compile(r"^/feedback$"), "post_feedback"),
    ("POST", re.compile(r"^/documents$"), "add_document"),
    ("GET", re.compile(r"^/search$"), "search"),
]


def response(status, body):
    return {"status": status, "headers": {"Content-Type": "application/json"}, "json": body}


def new_id():
    return uuid.uuid4().hex


class App:
    def __init__(self, db_path):
        self.db = sqlite3.connect(db_path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        if not self.db.execute("SELECT 1 FROM documents LIMIT 1").fetchone():
            for tenant, docs in SEED_DOCS.items():
                for title, body in docs:
                    self._insert_doc(tenant, title, body)
        self.db.commit()

    # --- plumbing -------------------------------------------------------------------------------
    def handle(self, request):
        path, _, query = request.get("path", "").partition("?")
        method = request.get("method", "GET").upper()
        matched = [(m, rx, name) for m, rx, name in ROUTES if rx.match(path)]
        if not matched:
            return response(404, {"error": "not found"})
        hit = next(((rx, name) for m, rx, name in matched if m == method), None)
        if hit is None:
            return response(405, {"error": "method not allowed"})
        rx, name = hit
        if name == "health":
            return response(200, {"ok": True})
        caller = self._caller(request)
        if caller is None:
            return response(401, {"error": "missing or invalid API key"})
        args = rx.match(path).groups()
        body = request.get("json") or {}
        params = dict(p.split("=", 1) for p in query.split("&") if "=" in p)
        try:
            return getattr(self, name)(caller, *args, body=body, params=params, headers=request.get("headers") or {})
        except sqlite3.Error:
            self.db.rollback()
            return response(500, {"error": "internal error"})

    def _caller(self, request):
        auth = (request.get("headers") or {}).get("Authorization", "")
        return API_KEYS.get(auth[7:]) if auth.startswith("Bearer ") else None

    def _insert_doc(self, tenant, title, body):
        doc_id = new_id()
        self.db.execute("INSERT INTO documents VALUES (?, ?, ?, ?, ?)",
                        (doc_id, tenant, title, body, json.dumps(embed(title + " " + body))))
        return doc_id

    def _retrieve(self, tenant, query):
        q = embed(query)
        rows = self.db.execute("SELECT id, title, body, embedding FROM documents WHERE tenant_id = ?", (tenant,)).fetchall()
        scored = sorted(((cosine(q, json.loads(r["embedding"])), r["id"], r["title"], r["body"]) for r in rows), reverse=True)
        return [{"id": i, "title": t, "body": b, "score": round(s, 4)} for s, i, t, b in scored[:TOP_K]]

    def _own_conversation(self, caller, conv_id):
        return self.db.execute("SELECT id FROM conversations WHERE id = ? AND tenant_id = ? AND user_id = ?",
                               (conv_id, caller["tenant"], caller["user"])).fetchone()

    # --- endpoints ------------------------------------------------------------------------------
    def create_conversation(self, caller, body, params, headers):
        conv_id = new_id()
        self.db.execute("INSERT INTO conversations (id, tenant_id, user_id) VALUES (?, ?, ?)",
                        (conv_id, caller["tenant"], caller["user"]))
        self.db.commit()
        return response(201, {"id": conv_id})

    def get_conversation(self, caller, conv_id, body, params, headers):
        if not self._own_conversation(caller, conv_id):
            return response(404, {"error": "not found"})
        rows = self.db.execute("SELECT id, role, content, sources FROM messages WHERE tenant_id = ? AND conversation_id = ? "
                               "ORDER BY seq", (caller["tenant"], conv_id)).fetchall()
        return response(200, {"id": conv_id, "messages": [
            {"id": r["id"], "role": r["role"], "content": r["content"], "sources": json.loads(r["sources"])} for r in rows]})

    def post_message(self, caller, conv_id, body, params, headers):
        key = headers.get("Idempotency-Key")
        request_hash = hashlib.sha256(json.dumps([conv_id, body], sort_keys=True).encode()).hexdigest()
        if key:
            seen = self.db.execute("SELECT request_hash, status, body FROM idempotency WHERE tenant_id = ? AND user_id = ? AND key = ?",
                                   (caller["tenant"], caller["user"], key)).fetchone()
            if seen:
                if seen["request_hash"] != request_hash:
                    return response(409, {"error": "Idempotency-Key reused with a different request"})
                return response(seen["status"], json.loads(seen["body"]))
        if not self._own_conversation(caller, conv_id):
            return response(404, {"error": "not found"})
        content = body.get("content")
        if not isinstance(content, str) or not content.strip():
            return response(422, {"error": "content must be a non-empty string"})
        if len(content) > MAX_CONTENT:
            return response(413, {"error": f"content is longer than {MAX_CONTENT} characters"})

        sources = [d for d in self._retrieve(caller["tenant"], content) if d["score"] >= MIN_SCORE]
        reply = fake_model(content, sources)
        seq = self.db.execute("SELECT COALESCE(MAX(seq), 0) FROM messages WHERE conversation_id = ?", (conv_id,)).fetchone()[0]
        user_msg, bot_msg = new_id(), new_id()
        source_ids = [d["id"] for d in sources]
        self.db.execute("INSERT INTO messages VALUES (?, ?, ?, 'user', ?, '[]', ?)", (user_msg, caller["tenant"], conv_id, content, seq + 1))
        self.db.execute("INSERT INTO messages VALUES (?, ?, ?, 'assistant', ?, ?, ?)",
                        (bot_msg, caller["tenant"], conv_id, reply, json.dumps(source_ids), seq + 2))
        result = {"message_id": bot_msg, "reply": reply, "sources": source_ids}
        if key:
            self.db.execute("INSERT INTO idempotency VALUES (?, ?, ?, ?, ?, ?)",
                            (caller["tenant"], caller["user"], key, request_hash, 201, json.dumps(result)))
        self.db.commit()                       # messages and the idempotency record land together, or not at all
        return response(201, result)

    def post_feedback(self, caller, body, params, headers):
        if body.get("rating") not in ("up", "down"):
            return response(422, {"error": "rating must be 'up' or 'down'"})
        msg = self.db.execute("SELECT m.id FROM messages m JOIN conversations c ON c.id = m.conversation_id "
                              "WHERE m.id = ? AND m.tenant_id = ? AND c.user_id = ? AND m.role = 'assistant'",
                              (body.get("message_id"), caller["tenant"], caller["user"])).fetchone()
        if not msg:
            return response(404, {"error": "not found"})
        fb_id = new_id()
        self.db.execute("INSERT INTO feedback VALUES (?, ?, ?, ?, ?)",
                        (fb_id, caller["tenant"], msg["id"], body["rating"], str(body.get("comment", ""))[:1000]))
        self.db.commit()
        return response(201, {"id": fb_id})

    def add_document(self, caller, body, params, headers):
        if not caller["admin"]:
            return response(403, {"error": "only admins can add documents"})
        title, text = body.get("title"), body.get("body")
        if not all(isinstance(x, str) and x.strip() for x in (title, text)):
            return response(422, {"error": "title and body are required"})
        doc_id = self._insert_doc(caller["tenant"], title, text)
        self.db.commit()
        return response(201, {"id": doc_id})

    def search(self, caller, body, params, headers):
        q = params.get("q", "").replace("+", " ")
        if not q.strip():
            return response(422, {"error": "q is required"})
        hits = self._retrieve(caller["tenant"], q)
        return response(200, {"results": [{"id": h["id"], "title": h["title"], "score": h["score"]} for h in hits]})


def create_app(db_path):
    return App(db_path)
