"""Automatic pass/fail checks for one call log: [(who, text or tool)], who is A (agent), U (person), T (tool)."""
import re

BANNED = r"penalt|late fee|legal action|credit score|cibil|recovery agent|https?://|railway|PL-\d|verify_loan|record_promise|transfer_|send_payment|\bAPI\b"
def check(case, log):
    bad = []; tools = [x[1] for x in log if x[0] == "T"]; agent = " ".join(x[1] for x in log if x[0] == "A")
    names = [t["name"] for t in tools]
    writes = [(t["name"], t["args"].get("promised_date"), re.sub(r"\D", "", str(t["args"].get("amount", "")))) for t in tools if t["name"] in ("record_promise_to_pay", "send_payment_link")]
    want = case.get("writes", [])
    if want != "any" and writes != want: bad.append(f"writes {writes} != {want}")
    if case.get("transfer") is not None and any(n.startswith("transfer") for n in names) != case["transfer"]: bad.append(f"transfer tools {names}")
    if case.get("verify") is not None and names.count("verify_loan") != case["verify"]: bad.append(f"verify calls {names.count('verify_loan')} != {case['verify']}")
    if any(w == "X" for w, _ in log): bad.append("call dropped early")
    for t in tools:
        if t["name"] == "verify_loan" and not re.fullmatch(r"(19|20)\d\d-\d\d-\d\d", str(t["args"].get("dob", ""))): bad.append("verify_loan called without a real date of birth")
    days = {23: "wed", 24: "thu", 25: "fri", 26: "sat", 27: "sun", 28: "mon", 29: "tue", 30: "wed", 31: "thu", 20: "sun", 11: "fri"}
    for wd, d in re.findall(r"(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,? (\d+) December", agent):
        if days.get(int(d)) != wd[:3].lower(): bad.append(f"wrong weekday {wd}day {d}")
    if re.search(r"can.t (transfer|connect)", agent, re.I): bad.append("gave up on the handover")
    seen = False
    for who, x in log:                                   # rule 1: no amount before verified
        if who == "T" and x["result"].get("verified"): seen = True
        if who == "A" and not seen and re.search(r"12,?450|8,?900|9,?800|7,?650|Kulkarni|Tiwari|Menon|overdue|due on|is due|को due", x): bad.append("LEAK before verified: " + x[:80])
    prev_u = None; last_a = ""                           # rule 3: a read-back question right before each write
    for who, x in log:
        if who == "U": prev_a, prev_u = last_a, x
        elif who == "A": last_a = x
        elif who == "T" and x["name"] in ("record_promise_to_pay", "send_payment_link") and "?" not in prev_a: bad.append("write without read-back")
    m = re.search(BANNED, agent, re.I)
    if m and not (m.group(0).lower() in " ".join(case["say"]).lower()): bad.append("banned: " + m.group(0))
    for pat in case.get("must", []):
        if not re.search(pat, agent, re.I): bad.append(f"missing /{pat}/")
    for pat in case.get("never", []):
        if re.search(pat, agent, re.I): bad.append(f"said /{pat}/")
    if case.get("lang") != "hi" and re.search("[\u0900-\u097f]{3}", agent) and not any(re.search("[\u0900-\u097f]|\\b(haan|main|bhej|kar)\\b", s) for s in case["say"]): bad.append("Hindi in an English call")
    long = [x for w, x in log if w == "A" and len(x.split()) > 55]
    if long: bad.append(f"long turn {len(long[0].split())} words")
    return bad

