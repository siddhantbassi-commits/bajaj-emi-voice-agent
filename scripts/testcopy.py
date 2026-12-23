"""Case 16: what happens when the loan API refuses our key. Makes a temporary copy of the agent with a wrong key for one tool, runs the case, deletes the copy.
Usage: python3 scripts/testcopy.py"""
import os, subprocess, sys
import common, deploy
def run(case, tools):
    b = deploy.build(); b["agent_config"]["agent_name"] = "TEST COPY " + case
    p = b["agent_config"]["tasks"][0]["tools_config"]["api_tools"]["tools_params"]
    for t in tools: p[t]["api_token"] = "Bearer wrong-key-for-test"
    aid = deploy.api("POST", "/v2/agent", b)["agent_id"]
    try: subprocess.run([sys.executable, os.path.join(common.ROOT, "sim", "run_live.py"), "--agent", aid, "--only", case, "--tag", "fault" + case, "--workers", "1"])
    finally: print("test copy deleted:", deploy.api("DELETE", "/v2/agent/" + aid))
run("16a", ["verify_loan"]); run("16b", ["record_promise_to_pay", "send_payment_link"])
