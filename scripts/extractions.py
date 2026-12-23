"""Create the post-call questions once. Bolna answers them from every transcript, so a handover or call-back leaves a record staff can act on."""
import common
aid = common.read("agent", "agent_id.txt").strip()
opt = lambda **k: [{"value": v, "condition": c} for v, c in k.items()]
Q = [
 ("Call outcome", "What was the final outcome of this EMI reminder call?", opt(promise_recorded="A payment date was recorded and confirmed", link_created="A payment link was created", nothing_due="The EMI was already paid", handed_to_human="A human handover was started or the call was marked for follow up", callback_requested="Someone other than the borrower answered", not_verified="Loan ID or date of birth could not be verified", incomplete="None of the above")),
 ("Follow up needed", "Does a human colleague need to follow up with this person?", opt(yes="A handover was requested or needed: dispute, hardship, complaint, asked for a person, cannot pay by 4 January, or a system error", no="No follow up is needed")),
 ("Handover reason", "If a human is needed, what is the reason, in one short sentence? Otherwise answer none.", None),
 ("Call back time", "If the borrower was not available, when did the person say to call back? Otherwise answer none.", None),
 ("Promised date and amount", "If a payment date was recorded, give the date and the amount in rupees. Otherwise answer none.", None)]
have = str(common.bolna("/dispositions/?agent_id=" + aid))
for name, q, o in Q:
    if f"'{name}'" in have: continue
    r = common.bolna("/dispositions/", "POST", {"agent_id": aid, "name": name, "question": q, "category": "EMI call result", "model": "gpt-5.4-mini", "is_subjective": o is None, "is_objective": o is not None, **({"objective_options": o} if o else {})})
    print("created", name)
