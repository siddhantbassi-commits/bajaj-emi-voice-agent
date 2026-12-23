"""List recent voice calls with latency, tools and transcript. Usage: python3 scripts/calls.py [--full N]"""
import json, sys, common
aid = common.read("agent", "agent_id.txt").strip()
v = [x for x in common.bolna(f"/v2/agent/{aid}/executions?page_size=50")["data"] if x["provider"] != "websocket"]
n = int(sys.argv[2]) if "--full" in sys.argv else 0
for i, x in enumerate(v):
    print(i, x["id"], x["created_at"][11:19], x["provider"], x["status"], x["conversation_duration"], "s  cost(c)", x["total_cost"], x["termination_reason"])
if v:
    x = common.bolna("/executions/" + v[n]["id"]); print(x["transcript"]); print(json.dumps(x["latency_data"])[:3500]); print("extracted", json.dumps(x["extracted_data"], ensure_ascii=False)[:1500]); print("rec", bool((x.get("telephony_data") or {}).get("recording_url")), x.get("transfer_call_data"), x.get("error_message"))
