#!/usr/bin/env python3
"""Cat Court: a gloriously tacky personal agent for Fly.io Hack-mas.

Runs on a Sprite (stdlib only, port 8080).
Connector: Sprites managed OpenRouter connector via the gateway.
  Inside the Sprite run:  sprite-env connectors find openrouter
  then set OPENROUTER_GATEWAY_URL to the returned gateway_base_url
  (e.g. http://sprite.internal/v1/gateway/openrouter/<connection_id>)
  The Sprite never holds a provider key; the gateway attaches it.
Without the connector env var, a local rule-based judge still works,
so the demo never dies on stage.
"""
import json, os, random, re, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
CASES = ROOT / "cases.json"
GATEWAY = os.environ.get("OPENROUTER_GATEWAY_URL", "").rstrip("/")
FLY_GATEWAY = os.environ.get(
    "FLY_GATEWAY_URL",
    "http://sprite.internal/v1/gateway/custom_api/i8tr4T7VMQoD64ZP0WO3qQ").rstrip("/")
MODEL = os.environ.get("CAT_COURT_MODEL", "openrouter/free")

VERDICTS = [
    ("GUILTY (of being Da Ju)", "Da Ju pleads 'the chicken leg started it'. Xiao Hui slow-blinks. Case closed."),
    ("GUILTY, with snacks", "Evidence: crumbs. Motive: crumbs. Da Ju is sentenced to look cute near the fridge."),
    ("XIAO HUI DID IT, DA JU PAYS", "Xiao Hui framed him again. Da Ju still gets carried away. Tradition is tradition."),
]
TINY_ACTIONS = [
    "Open the thing. Just open it. Xiao Hui is watching.",
    "Set a 5-minute timer and do the ugliest first step.",
    "Write the first line badly on purpose. Da Ju approves of bad first drafts.",
    "Put the phone in another room until the timer rings.",
]

def local_judge(excuse: str) -> dict:
    seed = sum(excuse.encode()) % len(VERDICTS)
    verdict, story = VERDICTS[seed]
    return {"verdict": verdict, "story": story,
            "tiny_action": random.choice(TINY_ACTIONS), "via": "local cat law"}

def connector_judge(excuse: str) -> dict | None:
    if not GATEWAY:
        return None
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content":
             "You are Xiao Hui, a grey-white tabby cat judge (IQ 180). "
             "Da Ju, an orange cat (IQ: chicken leg), is always the defendant. "
             "Reply ONLY as JSON: {\"verdict\": str, \"story\": str (<=40 words, funny), "
             "\"tiny_action\": str (one 5-minute action for the human)}"},
            {"role": "user", "content": f"The human's excuse / missing food / undone task: {excuse}"},
        ],
        "temperature": 0.9,
    }).encode()
    req = urllib.request.Request(
        f"{GATEWAY}/chat/completions", data=body,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read())
        text = data["choices"][0]["message"]["content"]
        out = json.loads(re.search(r"\{.*\}", text, re.S).group())
        out["via"] = "Sprites OpenRouter connector"
        return out
    except Exception as e:  # demo must survive
        print("connector failed, falling back:", e)
        return None

def court_status() -> str:
    """Use the Sprites Fly.io Machines connector (read-only) via the gateway.
    The Sprite never holds the Fly token; the gateway attaches it."""
    try:
        req = urllib.request.Request(
            f"{FLY_GATEWAY}/v1/apps?org_slug=yuesheng-li")
        with urllib.request.urlopen(req, timeout=10) as r:
            apps = json.loads(r.read())
        n = len(apps) if isinstance(apps, list) else 0
        return f"Court infrastructure verified via Sprites connector: {n} Fly app(s) on record. The courtroom stands."
    except Exception as e:
        print("fly connector failed:", e)
        return "Court infrastructure check unavailable; Xiao Hui proceeds anyway."

def judge(excuse: str) -> dict:
    excuse = (excuse or "nothing, Your Honor").strip()[:500]
    result = connector_judge(excuse) or local_judge(excuse)
    result["court_status"] = court_status()
    cases = json.loads(CASES.read_text()) if CASES.exists() else []
    cases.append({"excuse": excuse, **result})
    CASES.write_text(json.dumps(cases, ensure_ascii=False, indent=2))
    result["case_no"] = len(cases)
    return result

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            data = (ROOT / "index.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data))); self.end_headers()
            self.wfile.write(data)
        elif self.path == "/health":
            self._json({"ok": True, "connector": True,
                        "connector_name": "Fly.io Machines (Sprites connector, read-only)"})
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        if self.path != "/judge":
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(n) or b"{}")
        self._json(judge(payload.get("excuse", "")))
    def _json(self, obj):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data))); self.end_headers()
        self.wfile.write(data)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"Cat Court in session on :{port} connector={'on' if GATEWAY else 'local fallback'}")
    HTTPServer(("0.0.0.0", port), H).serve_forever()
