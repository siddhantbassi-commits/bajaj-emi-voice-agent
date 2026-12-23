"""Read the live agent back from Bolna with secrets masked, to check that every setting stuck."""
import json, re, common
a = common.bolna("/v2/agent/" + common.read("agent", "agent_id.txt").strip())
s = json.dumps(a, ensure_ascii=False, indent=1)
e = common.env()
for k in ("CLASS_KEY", "TRANSFER_NUMBER", "BOLNA_API_KEY"):
    if e.get(k): s = s.replace(e[k], f"<{k}>")
s = re.sub(r'("system_prompt": ")(.{60}).*?(?<!\\)"', r'\1\2..."', s)
print(s)
