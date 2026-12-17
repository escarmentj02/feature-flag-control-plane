import hashlib
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

FLAGS = {"recommendations": {"enabled": True, "rollout": 35}, "new-checkout": {"enabled": False, "rollout": 0}}


def validate_flag(payload):
    if not isinstance(payload, dict):
        raise ValueError("flag update must be a JSON object")
    enabled = payload.get("enabled")
    rollout = payload.get("rollout")
    if not isinstance(enabled, bool) or type(rollout) is not int or not 0 <= rollout <= 100:
        raise ValueError("enabled (bool) and rollout (0-100) required")
    return {"enabled": payload["enabled"], "rollout": payload["rollout"]}


def evaluate(key, user_id):
    flag = FLAGS.get(key)
    if not flag:
        return None
    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("user_id is required")
    user_id = user_id.strip()
    bucket = int(hashlib.sha256(f"{key}:{user_id}".encode()).hexdigest()[:8], 16) % 100
    return {"key": key, "enabled": bool(flag["enabled"] and bucket < flag["rollout"]), "bucket": bucket, "rollout": flag["rollout"]}


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            return self.send_json(200, {"status": "ok"})
        parts = parsed.path.strip("/").split("/")
        if len(parts) == 2 and parts[0] == "flags":
            user_id = parse_qs(parsed.query).get("user_id", [""])[0]
            try:
                result = evaluate(parts[1], user_id)
            except ValueError as error:
                return self.send_json(400, {"error": str(error)})
            return self.send_json(200, result) if result else self.send_json(404, {"error": "flag not found"})
        self.send_json(404, {"error": "not found"})

    def do_POST(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "flags" or not parts[1]:
            return self.send_json(404, {"error": "not found"})
        key = parts[1]
        try:
            size = int(self.headers.get("Content-Length", 0))
            if size < 0:
                raise ValueError("Content-Length must be nonnegative")
            payload = validate_flag(json.loads(self.rfile.read(size) or "{}"))
        except (json.JSONDecodeError, ValueError) as error:
            return self.send_json(400, {"error": str(error)})
        FLAGS[key] = payload
        self.send_json(200, {"key": key, **payload})


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
