"""Voice response time from Bolna's logs: end of the person's words (final transcript) to the start of Asha's audio."""
import json, sys, statistics as st, common, datetime as dt
aid = common.read("agent", "agent_id.txt").strip(); ts = lambda s: dt.datetime.fromisoformat(s).timestamp()
turns, api = [], []
v = [x for x in [y for p in range(1, 9) for y in common.bolna(f"/v2/agent/{aid}/executions?page_size=50&page_number={p}")["data"]] if x["provider"] != "websocket" and x["status"] == "completed"]
if len(sys.argv) > 1: v = [x for x in v if x["id"] in sys.argv[1:]]
from concurrent.futures import ThreadPoolExecutor
logs = list(ThreadPoolExecutor(6).map(lambda x: common.bolna(f"/executions/{x['id']}/log")["data"], v))
for log in logs:
    heard = req = None
    for l in log:
        if not l["created_at"]: continue
        t = ts(l["created_at"])
        if l["component"] == "transcriber": heard = t
        elif l["component"] == "synthesizer" and l["type"] == "response" and heard: turns.append(t - heard); heard = None
        elif l["component"] == "function_call" and (l.get("tool_name") or "").startswith("custom"):
            if l["type"] == "request": req = t
            elif req: api.append(t - req); req = None
f = lambda a: f"n={len(a)} median={st.median(a):.2f}s p95={sorted(a)[int(.95*(len(a)-1))]:.2f}s worst={max(a):.2f}s" if a else "none"
print(len(v), "voice calls | reply:", f(turns), "| loan API:", f(api))
