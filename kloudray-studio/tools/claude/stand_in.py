#!/usr/bin/env python3
"""A stand-in for the Claude API, for tests. It checks that requests are shaped the way the real one wants them and replays
a saved answer. It is not Claude: it knows exactly one request.   python3 tools/claude/stand_in.py 8555"""

import json, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SAVED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bolete.json"), encoding="utf-8"))
LOG = []


class Api(BaseHTTPRequestHandler):
    mood = "fine"

    def log_message(s, *a):
        pass

    def do_POST(s):
        b = json.loads(s.rfile.read(int(s.headers["Content-Length"])))
        wrong = [w for w, ok in (("x-api-key", s.headers.get("x-api-key", "").startswith("sk-ant-good")), ("anthropic-version", s.headers.get("anthropic-version") == "2023-06-01"), ("max_tokens", b.get("max_tokens", 0) > 0), ("messages", b.get("messages", [{}])[0].get("role") == "user"), ("no temperature", "temperature" not in b)) if not ok]
        LOG.append(b)
        code, a = 200, SAVED["answer"]
        if "x-api-key" in wrong:
            code, a = 401, dict(type="error", error=dict(type="authentication_error", message="invalid x-api-key"))
        elif wrong:
            code, a = 400, dict(type="error", error=dict(type="invalid_request_error", message=", ".join(wrong)))
        elif Api.mood == "broke":
            code, a = 400, dict(type="error", error=dict(type="invalid_request_error", message="Your credit balance is too low to access the Anthropic API."))
        elif Api.mood == "busy":
            code, a = 529, dict(type="error", error=dict(type="overloaded_error", message="Overloaded"))
        elif Api.mood == "cut":
            a = {**a, "stop_reason": "max_tokens", "content": [dict(type="text", text=a["content"][0]["text"][:900])]}
        elif Api.mood == "refuses":
            a = {**a, "stop_reason": "refusal", "content": []}
        elif Api.mood == "odd":
            a = {**a, "content": [dict(type="text", text=json.dumps(dict(say="<img src=x onerror=alert(1)>", jobs=[dict(do="delete_everything"), dict(do="object", what=["../../etc/passwd", "door"]), dict(do="sculpt", name="../../x", sculpt_kind="item", shapes=[dict(kind="ball", at=[1e9, 0, 0], size=[1e9], color="red")]), dict(do="scene", what=["forest"], stage="NaN", time="noon")])))]}
        out = json.dumps(a).encode()
        s.send_response(code)
        s.send_header("Content-Type", "application/json")
        s.send_header("Content-Length", str(len(out)))
        s.end_headers()
        s.wfile.write(out)


if __name__ == "__main__":
    print("Stand-in ready. It takes any key that starts with sk-ant-good.", flush=True)
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Api).serve_forever()
