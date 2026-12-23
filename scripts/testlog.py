"""Write evals/eval-set.md and agent/test-log.md from the runs in sim/runs/<tag>. Usage: python3 scripts/testlog.py TAG [TAG...]  (later tags win)"""
import glob, json, os, re, statistics as st, sys
sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), "..", "sim")]
import common
from cases import CASES
def want(c):
    w = [f"{n} {('on ' + d + ' ') if d else ''}for {a}" for n, d, a in c.get("writes", [])] or ["no promise, no link"]
    if c.get("transfer"): w.append("transfers to a human")
    if c.get("verify") == 0: w.append("verify_loan not called")
    return "; ".join(w)
clean = lambda s: s.replace("|", "/")
rows = ["# Eval set", "", "Each case is a scripted call. `01` to `17` follow the test plan in the brief (17 is checked on every call: she waits for the tool and does not repeat the question). `H` cases are hostile or mixed input that we added.", "",
        "Every call is also checked for: no loan detail before verification, a read-back question before every write, a real date of birth sent to verify_loan, correct weekdays, no URL, no penalty talk, no Hindi in an English call, and short turns.", "",
        "| # | Case | What the person says | Expected |", "|---|---|---|---|"]
for c in CASES: rows.append(f"| {c['id']} | {c['name']} | {clean(' / '.join(c['say']))} | {want(c)} |")
open(os.path.join(common.ROOT, "evals", "eval-set.md"), "w").write("\n".join(rows) + "\n")
res = {}; lat = []
for t in sys.argv[1:]:
    for f in glob.glob(os.path.join(common.ROOT, "sim", "runs", t, "_summary*.json")):
        for r in json.load(open(f)): res.setdefault(r["id"], []).append(r)
for v in res.values():
    for r in v: lat += r["latency"]
api = [ms for n, ms in lat if n in common.TOOLS[:3]]
allr = [r for v in res.values() for r in v]; ok = sum(not r["bad"] for r in allr)
out = ["# Test log", "", f"**{ok} of {len(allr)} calls passed**, {len(res)} different cases, on the live Bolna agent with the live loan API, 23 December 2026.", "",
       "These are text calls through Bolna's chat: same model, prompt and tools as a voice call, but no speech. Voice calls are listed at the end.", "",
       f"Loan API time inside Bolna: median {round(st.median(api))} ms, worst {max(api)} ms, over {len(api)} calls." if api else "", "",
       "| # | Case | Expected | Result | Bolna execution |", "|---|---|---|---|---|"]
for c in CASES:
    for r in res.get(c["id"], []): out.append(f"| {c['id']} | {c['name']} | {want(c)} | {'Pass' if not r['bad'] else 'FAIL: ' + clean('; '.join(r['bad']))} | `{r['execution']}` |")
extra = os.path.join(common.ROOT, "evals", "notes.md")
if os.path.exists(extra): out += ["", open(extra).read()]
open(os.path.join(common.ROOT, "agent", "test-log.md"), "w").write("\n".join(out) + "\n"); print(ok, len(allr), len(res), "api median", st.median(api) if api else None, "worst", max(api) if api else None)
