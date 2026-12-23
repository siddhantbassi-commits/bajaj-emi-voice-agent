"""Print one call's raw log as a readable timeline. Usage: python3 scripts/calllog.py EXECUTION_ID"""
import json, sys, common
e = common.env()
for l in common.bolna(f"/executions/{sys.argv[1]}/log")["data"]:
    if l["component"] == "llm" and l["type"] == "request": continue
    s = str(l.get("data"))
    for k in ("CLASS_KEY", "TRANSFER_NUMBER"): s = s.replace(e[k], "***")
    print((l["created_at"] or "")[11:23], l["component"], l["type"], l.get("tool_name") or "", s[:260], f"[{l['latency']:.2f}s]" if isinstance(l.get("latency"), float) else "")
