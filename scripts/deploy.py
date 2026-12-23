#!/usr/bin/env python3
"""Create or update the Bolna agent from the files in agent/. Usage: python3 scripts/deploy.py [--dry]
Needs BOLNA_API_KEY, CLASS_KEY and TRANSFER_NUMBER in .env. The agent id is kept in agent/agent_id.txt."""
import json, os, sys, urllib.error, urllib.request
import common
e = common.env(); IDF = os.path.join(common.ROOT, "agent", "agent_id.txt")

def api(method, path, body=None):
    req = urllib.request.Request("https://api.bolna.ai" + path, json.dumps(body).encode() if body else None,
                                 {"Authorization": "Bearer " + e["BOLNA_API_KEY"], "Content-Type": "application/json"}, method=method)
    try: return json.load(urllib.request.urlopen(req, timeout=40))
    except urllib.error.HTTPError as x: sys.exit(f"Bolna {method} {path}: {x.code} {x.read().decode()[:800]}")

STT_LANG = "unknown"  # one Sarvam model that hears English, Hindi and Hinglish

def build():
    tools = [common.tool(n, e) for n in common.TOOLS]
    params = {t["name"]: {**t["value"], "param": json.dumps(t["value"]["param"])} for t in tools}
    defs = [{k: t[k] for k in ("name", "key", "description", "pre_call_message", "parameters")} for t in tools]
    voice = lambda lang: {"provider": "sarvam", "stream": True, "buffer_size": 150, "audio_format": "wav",
        "provider_config": {"voice": "Priya", "voice_id": "priya", "model": "bulbul:v3", "language": lang, "speed": 1.0}}
    kw = "L N, LN, loan ID, EMI, Bajaj Finance, Asha, Sanjay Kulkarni, Rekha Menon, Manoj Tiwari, payment link, date of birth, rupees"
    ctx = ("Outbound call from Bajaj Finance to a customer in India about a loan EMI. The customer speaks Indian English, Hindi or Hinglish. They say their name, "
           "a loan ID that starts with the letters L N followed by six digits, such as L N three zero zero three zero one, and a date of birth such as 15 July 1990 or 9 September 1982.")
    # "unknown" = one Sarvam model hears English, Hindi and Hinglish natively, with no separate language-switch step
    stt = {"provider": "sarvam", "model": "saaras:v4", "language": "unknown", "stream": True, "encoding": "linear16", "sampling_rate": 16000, "endpointing": 500, "keywords": kw, "context": ctx,
           "fallbacks": [{"provider": "sarvam", "model": "saaras:v3"}]}
    tts_fb = [{"provider": "elevenlabs", "provider_config": {"voice": "Angelica", "voice_id": "IkSv4tkouLJ6kYsQA7XD", "model": "eleven_v4_turbo"}}]
    task = {"task_type": "conversation", "toolchain": {"execution": "parallel", "pipelines": [["transcriber", "llm", "synthesizer"]]},
        "tools_config": {
            "llm_agent": {"agent_type": "simple_llm_agent", "agent_flow_type": "streaming", "llm_config": {
                "provider": "openai", "model": "gpt-5.4-mini", "temperature": 1, "max_tokens": 500, "reasoning_effort": "low", "verbosity": "low",
                "fallbacks": [{"provider": "bedrock", "model": "bedrock/gpt-5.6-luna", "reasoning_effort": "none"}]}},
            "transcriber": stt, "synthesizer": {**voice("en"), "fallbacks": tts_fb},
            "multilingual_config": {"enabled": True, "active_language": "en", "language_switch_trigger": "requested_or_auto_detected",
                "languages": {l: {"transcriber": {"language": STT_LANG}, "synthesizer": {**voice(l), "fallbacks": tts_fb}, "system_prompt": common.prompt(l)} for l in ("en", "hi")}},
            "input": {"provider": "plivo", "format": "wav"}, "output": {"provider": "plivo", "format": "wav"},
            "api_tools": {"tools": defs, "tools_params": params}},
        "task_config": {"hangup_after_silence": 25, "call_terminate": 600, "hangup_after_LLMCall": True, "call_cancellation_prompt": common.read("agent", "hangup_prompt.txt"),
            "incremental_delay": 600, "number_of_words_for_interruption": 2, "check_if_user_online": True, "trigger_user_online_message_after": 9,
            "check_user_online_message": {"en": "Hello, are you there? Please take your time.", "hi": "हैलो, आप line पर हैं? आराम से बताइए।"},
            "backchanneling": False, "ambient_noise": False, "voicemail": False}}
    return {"agent_config": {"agent_name": "Bajaj Finance - EMI Reminder (Asha)", "agent_type": "other", "agent_welcome_message": common.read("agent", "welcome.txt"), "tasks": [task]},
            "agent_prompts": {"task_1": {"system_prompt": common.prompt("en")}}}

if __name__ == "__main__":
    body = build()
    if "--dry" in sys.argv: print(json.dumps(body, ensure_ascii=False)[:500]); sys.exit()
    for k in ("BOLNA_API_KEY", "CLASS_KEY", "TRANSFER_NUMBER"):
        if not e.get(k): sys.exit(f"{k} is missing in .env")
    if os.path.exists(IDF): print(api("PUT", "/v2/agent/" + open(IDF).read().strip(), body))
    else:
        r = api("POST", "/v2/agent", body); open(IDF, "w").write(r["agent_id"]); print(r)
