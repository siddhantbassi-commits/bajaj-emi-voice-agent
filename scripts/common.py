"""Shared helpers: load .env, render tool templates with secrets. Stdlib only."""
import json, os, string
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = ["verify_loan", "record_promise_to_pay", "send_payment_link", "transfer_call", "transfer_call_hardship"]

def env():
    out = {}
    with open(os.path.join(ROOT, ".env")) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip().strip("\"'")
    return out

def read(*p):
    return open(os.path.join(ROOT, *p), encoding="utf-8").read()

def tool(name, e):
    raw = read("agent", "tools", name + ".json")
    return json.loads(string.Template(raw).safe_substitute(CLASS_KEY=e.get("CLASS_KEY", ""), TRANSFER_NUMBER=e.get("TRANSFER_NUMBER", "")))

def bolna(path, method="GET", body=None):
    import urllib.request
    req = urllib.request.Request("https://api.bolna.ai" + path, json.dumps(body).encode() if body else None,
                                 {"Authorization": "Bearer " + env()["BOLNA_API_KEY"], "Content-Type": "application/json"}, method=method)
    return json.load(urllib.request.urlopen(req, timeout=40))

def prompt(lang):
    """agent/prompt.md holds both languages. Build the English ("en") or Hinglish ("hi") prompt from it."""
    import re
    keep, drop = ("[EN] ", "[HI] ") if lang == "en" else ("[HI] ", "[EN] ")
    s = "\n".join(l.replace(keep, "", 1) if l.startswith(keep) else l for l in read("agent", "prompt.md").split("\n") if not l.startswith(drop))
    return re.sub(r'EN ("[^"]*") HI ("[^"]*")', r"\1" if lang == "en" else r"\2", s)
