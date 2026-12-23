# Asha: EMI reminder voice agent

An outbound voice agent, built on Bolna, for a Bajaj Finance case study. Asha calls a borrower, says what is due, then records a payment date or creates a payment link. She asks who is speaking, verifies the borrower, speaks English, Hindi and Hinglish, and hands over to a human when she should.

**[Talk to Asha](https://siddhantbassi-commits.github.io/bajaj-emi-voice-agent/)** · [Pitch deck](https://docs.google.com/presentation/d/12Aom2oojViff6l_Ml1bukhAN5i443D2_BHqQNy3ug9s/edit?usp=sharing) · [Prompt](agent/prompt.md) · [Tool JSON](agent/tools) · [Eval set](evals/eval-set.md) · [Test log](agent/test-log.md)

Student work by Siddhant Bassi, Mesa School of Business. Mock loans, mock API. Not affiliated with or endorsed by Bajaj Finance.

## How it fits together

```mermaid
flowchart LR
  B([Borrower]) <-->|phone or web call| P[Bolna, India routing]
  P --> STT[Hearing<br>Sarvam saaras:v4<br>backup: Sarvam saaras:v3]
  STT --> LLM[Thinking<br>gpt-5.4-mini + agent/prompt.md<br>backup: gpt-5.6-luna on Bedrock]
  LLM --> TTS[Speaking<br>Sarvam bulbul:v3<br>backup: ElevenLabs v4 Turbo]
  TTS --> P
  LLM -->|1. verify_loan| API[(Loan API)]
  LLM -->|2. record_promise_to_pay| API
  LLM -->|2. send_payment_link| API
  LLM -->|transfer_call<br>transfer_call_hardship| H([Human colleague])
  P --> X[After the call: outcome, promised date,<br>call-back time, handover reason]
```

## Components

| Path | What it is |
|---|---|
| `agent/prompt.md` | The system prompt, in both languages. `deploy.py` builds a clean English prompt and a clean Hinglish prompt from it. |
| `agent/tools/*.json` | Five tool definitions. The class key and phone number are placeholders. |
| `agent/welcome.txt`, `agent/hangup_prompt.txt` | The first line, and when a call may end |
| `agent/test-log.md` | Results of the latest test run |
| `scripts/deploy.py` | Creates or updates the live Bolna agent from `agent/` |
| `scripts/extractions.py` | Adds the questions Bolna answers after each call |
| `sim/cases.py` | The eval set: the brief's cases, plus hostile (`H`), real-life (`L`, `R`, `U`, `D`, `T`, `V`) and confidentiality attack (`A`) cases |
| `sim/run_live.py`, `sim/live.mjs` | Runs the eval set against the live agent |
| `sim/grade.py` | Automatic pass or fail checks on tool calls, arguments and wording |
| `scripts/latency.py` | Voice response time, from Bolna's call logs |
| `evals/conversation-design.md` | The research behind how she talks |
| `deck/build.py` | Built the first version of the pitch deck, since edited in Google Slides |
| `docs/` | The call page and pitch deck, served by GitHub Pages |

## Set it up

You need Python 3.9+, Node 22+ and a Bolna account. There is nothing to install.

1. `cp .env.example .env`, then fill in your Bolna key, the class API key and a handover phone number.
2. `python3 scripts/deploy.py` creates the agent and saves its ID in `agent/agent_id.txt`. Delete that file first to create your own copy.
3. `python3 scripts/extractions.py` adds the after-call questions.
4. `python3 sim/run_live.py --tag mytest` runs the eval set. Use `--only 01,H0` for a few cases.

To use your own call page, create a web widget key in Bolna (Developers, Web Widget) for your domain, and put it with your agent ID in `docs/index.html`.

## Design choices worth knowing

- **The greeting never says "loan".** If a family member answers, the word alone would tell them a loan exists.
- **Someone else stays someone else.** If a person says they are the husband and then claims to be the borrower, she will not verify them, even with the right details.
- **She has no loan data to leak before verification.** The prompt and tool files hold no real or sample loan, and the API returns details only after a match.
- **Two prompts, one per language.** One mixed prompt let Hindi lines slip into English calls.
- **The amount and date come first in the read-back.** If someone says "yes" early, they have usually heard what matters. If not, she repeats it and waits.
- **Every write needs a read-back and a fresh yes.** "Just do it", "maybe" and "yes, but make it 5,000" do not count.
- **Amounts are capped at the EMI.** The API accepts a ₹99,999 promise on a ₹12,450 EMI, so the prompt has to refuse it.
- **Hardship has its own transfer tool.** Its caring line is fixed text, so it does not depend on the model.
- **The link is "created", never "sent by SMS".** The API does not say how the link is delivered.
- **Today is fixed at 23 December 2026,** to match the mock API. Bolna tells the model the date in Los Angeles, which is a day behind in the Indian morning, so the prompt overrides it.
- **Errors come back as normal replies.** The `X-Mesa-Soft-Errors` header makes the API answer errors with HTTP 200, so the model can read the reason.

## Known limits

- A live transfer needs a phone line. It worked on a real phone call ([one-minute clip](https://siddhantbassi-commits.github.io/bajaj-emi-voice-agent/transfer.mp4)). On a browser call Asha announces the handover, says a colleague can follow up if the line does not go through, and the call page then ends the call.
- Verification is loan ID plus date of birth, as the brief asks. A real lender should add a one-time code.
- The rules live in the prompt. The loan API should enforce the amount limit and verification too.
- The backup providers are configured but have not been tested under a real outage.
