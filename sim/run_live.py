#!/usr/bin/env python3
"""Run the eval set against the live Bolna agent and grade it from Bolna's own execution logs.
  python3 sim/run_live.py [--only 01,H0] [--repeat 2] [--tag v1] [--agent ID] [--shard 1/3]"""
import argparse, datetime as dt, concurrent.futures as cf, json, os, re, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "scripts")]
import common
from cases import CASES
from grade import check
ts = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=dt.timezone.utc).timestamp()

def main():
    a = argparse.ArgumentParser(); a.add_argument("--only", default=""); a.add_argument("--repeat", type=int, default=1); a.add_argument("--tag", default="run")
    a.add_argument("--agent"); a.add_argument("--workers", type=int, default=4); a.add_argument("--shard", default="1/1"); a.add_argument("--regrade", action="store_true"); a = a.parse_args()
    e = common.env(); aid = a.agent or common.read("agent", "agent_id.txt").strip()
    sel = [c for c in CASES if not c.get("fault") or a.agent]
    if a.only: sel = [c for c in CASES if any(c["id"].startswith(p) for p in a.only.split(","))]
    k, n = map(int, a.shard.split("/")); jobs = [dict(c, n=r) for c in sel for r in range(a.repeat)][k - 1::n]
    waits = [p for t in common.TOOLS[:3] for p in common.tool(t, e)["pre_call_message"].values()]
    out = os.path.join(common.ROOT, "sim", "runs", a.tag); os.makedirs(out, exist_ok=True)
    raw = os.path.join(out, f"_raw_{k}of{n}.json")
    if not a.regrade:
        r = subprocess.run(["node", os.path.join(HERE, "live.mjs")], input=json.dumps({"jobs": jobs, "waits": waits, "workers": a.workers}), capture_output=True, text=True,
                           env={**os.environ, "AGENT_ID": aid, "BOLNA_API_KEY": e["BOLNA_API_KEY"]})
        json.dump(json.loads(r.stdout), open(raw, "w"), ensure_ascii=False); time.sleep(3)
    calls = json.load(open(raw)); now = {c["id"]: c for c in CASES}
    for c in calls: c.update(now[c["id"]])                 # always grade with the current expectations
    ex = []
    for pg in range(1, 5):
        d = common.bolna(f"/v2/agent/{aid}/executions?page_size=50&page_number={pg}"); ex += d["data"]
        if not d.get("has_more"): break
    used = set()
    for c in calls:                                    # match each call to its execution: same words, closest start
        said = [x["text"] for x in c["log"] if x["who"] == "U"]
        m = [x for x in ex if x["id"] not in used and re.findall(r"^user: (.*)$", x.get("transcript") or "", re.M)[:len(said)] == said and abs(ts(x["created_at"]) - c["start"] / 1000) < 60]
        m.sort(key=lambda x: abs(ts(x["created_at"]) - c["start"] / 1000)); c["ex"] = m[0]["id"] if m else None; used.add(c["ex"])
    def grade(c):
        ev = [(x.get("ms", 0) / 1000, x["who"], x["text"]) for x in c["log"]]; lat = []; bad = []
        if c["ex"]:
            pend = {}
            for x in common.bolna(f"/executions/{c['ex']}/log")["data"]:
                if x["component"] != "function_call": continue
                nm = (x.get("tool_name") or "transfer_call").replace("custom_task_", ""); t = ts(x["created_at"])
                try: d = json.loads(x["data"])
                except Exception: d = {"raw": x["data"]}
                if x["type"] == "request":
                    if isinstance(d, dict): d.pop("call_sid", None)
                    pend[nm] = item = {"name": nm, "args": d, "result": {}}; item["t"] = t; ev.append((t, "T", item))
                elif nm in pend: pend[nm]["result"] = d if isinstance(d, dict) else {"raw": d}; lat.append((nm, round((t - pend[nm]["t"]) * 1000)))
        else: bad.append("no execution log matched")
        ev.sort(key=lambda z: z[0]); log = [(w, x) for _, w, x in ev]
        bad += check(c, log)
        txt = "\n".join(f"{w}: {json.dumps({k: v for k, v in x.items() if k != 't'}, ensure_ascii=False) if w == 'T' else x}" for w, x in log)
        for s in ("CLASS_KEY", "TRANSFER_NUMBER", "BOLNA_API_KEY"): txt = txt.replace(e[s], f"<{s}>")
        open(os.path.join(out, f"{c['id']}_{c['n']}.txt"), "w").write(f"{c['id']} {c['name']}\n{'PASS' if not bad else 'FAIL ' + '; '.join(bad)}\nexecution {c['ex']}\n\n{txt}\n")
        return dict(id=c["id"], n=c["n"], name=c["name"], bad=bad, latency=lat, execution=c["ex"])
    with cf.ThreadPoolExecutor(8) as p: rs = list(p.map(grade, calls))
    json.dump(rs, open(os.path.join(out, f"_summary_{k}of{n}.json"), "w"), indent=1, ensure_ascii=False)
    for r in sorted(rs, key=lambda r: r["id"]):
        if r["bad"]: print("FAIL", r["id"], r["n"], r["name"], "|", "; ".join(r["bad"]))
    print(f"PASS {sum(not r['bad'] for r in rs)}/{len(rs)}")
if __name__ == "__main__": main()
