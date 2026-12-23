"""Rebuild a run's raw file from Bolna's own logs. Usage: python3 sim/recover.py TAG START_UTC   then: run_live.py --tag TAG --regrade"""
import os, re, sys, json, datetime as dt, concurrent.futures as cf
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..", "scripts")]
import common
from cases import CASES
aid = common.read("agent", "agent_id.txt").strip(); ex = []
for p in range(1, 5):
    d = common.bolna(f"/v2/agent/{aid}/executions?page_size=50&page_number={p}")["data"]; ex += [x for x in d if x["created_at"] >= sys.argv[2]]
    if d[-1]["created_at"] < sys.argv[2]: break
ms = lambda s: int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp() * 1000)
users = {x["id"]: re.findall(r"^user: (.*)$", x.get("transcript") or "", re.M) for x in ex}
out = []; used = set(); missing = []
for c in CASES:
    if c.get("fault"): continue
    m = [x for x in ex if x["id"] not in used and users[x["id"]] and users[x["id"]] == c["say"][:len(users[x["id"]])]]
    m.sort(key=lambda x: -len(users[x["id"]]))
    if not m: missing.append(c["id"]); continue
    used.add(m[0]["id"]); out.append((c, m[0]))
def spoken(t):                                         # Bolna's log drops digit formatting: put it back as she said it
    t = re.sub(r"\b(\d)(\d)(\d)(\d)(\d)(\d)\b", r"\1 \2 \3, \4 \5 \6", t)
    return re.sub(r"\b(\d{1,2})(\d{3})(?= ?rupees| ?रुप)", r"\1,\2", t)
def rebuild(z):
    c, x = z; log = [{"who": "A", "text": common.read("agent", "welcome.txt"), "ms": ms(x["created_at"])}]
    for l in common.bolna(f"/executions/{x['id']}/log")["data"]:
        if l["component"] == "chat_message" and l["type"] == "request": log.append({"who": "U", "text": l["data"], "ms": ms(l["created_at"])})
        elif l["component"] == "llm" and l["type"] == "response" and l["data"] and not l["data"].strip().startswith("{"): log.append({"who": "A", "text": spoken(l["data"].strip()), "ms": ms(l["created_at"])})
    return dict(c, n=0, start=ms(x["created_at"]), log=log)
r = list(cf.ThreadPoolExecutor(8).map(rebuild, out)); o = os.path.join(common.ROOT, "sim", "runs", sys.argv[1]); os.makedirs(o, exist_ok=True)
json.dump(r, open(os.path.join(o, "_raw_1of1.json"), "w"), ensure_ascii=False); print(len(r), "rebuilt, missing:", missing)
for c in r:
    n = sum(l["who"] == "U" for l in c["log"])
    if n < len(c["say"]): print("  stopped early", c["id"], f"{n}/{len(c['say'])}")
