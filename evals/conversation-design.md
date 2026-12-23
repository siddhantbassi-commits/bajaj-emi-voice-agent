# How Asha should feel on the phone

Written before the second version of the prompt, after the first real phone call went badly.

## What went wrong in version 1
- She was correct but cold. She asked for data like a form.
- She never found out who had answered.
- "It starts with letters, L N" was heard as "Start shooting. Ultra box", because the transcriber was locked to English.
- She spoke while the person was still dictating.
- She could not mix Hindi and English the way people do.

## What the research says

| Finding | Source | Design rule |
|---|---|---|
| 40% of Indian households had digital financial fraud in three years. 55% of respondents said the contact posed as a bank, police or other official. | [LocalCircles, via ThePrint](https://theprint.in/feature/indian-householdsfinancial-fraud-or-scam-attempts-localcircles/3132341/) | Reassure before asking for any detail. Praise caution, never argue with it. |
| Users' complaints about Bajaj Finance include calls to relatives and rude language. Self-reported, not verified. | [Consumer Complaints](https://www.consumercomplaints.in/bajaj-finance-b100204) | Family members get the most warmth and no information. |
| A US court treated a callback message left with a third party as a disclosure. | [Consumer Financial Services Blog](https://consumerfsblog.com/2016/02/edny-holds-providing-callback-information-to-third-party-violated-fdcpa/) | Ask for a good time to call. Leave only a name. |
| Borrowers called by an AI promised and repaid less than those called by people. The authors suggest a promise to a bot binds less. The calls were made in 2021 and 2022, before modern voice agents. | [NBER paper 33669](https://www.nber.org/system/files/working_papers/w33669/w33669.pdf) | The borrower chooses the date. Asha reads it back by name. The pilot is judged on kept promises. |
| Mirror the caller's mix. Avoid textbook Hindi. Write Hindi in Devanagari and finance words in English. | [Exotel](https://exotel.com/blog/hindi-voice-agent/), [Bolna](https://www.bolna.ai/docs/writing-prompts-in-non-english-languages.md) | Hand-written Hinglish lines for each key moment. |
| Tell the speech model a number is coming, wait longer, group digits, and read them back. | [Replicant](https://replicant.com/blog/voice-ai-agent-names-phone-numbers-addresses), [AssemblyAI](https://www.assemblyai.com/blog/how-to-create-phone-based-voice-agent) | Six digits only, joined across pauses, read back in threes. |

## Scenario plan

| Moment | What the person is feeling | What Asha does |
|---|---|---|
| Phone rings | "Who is this?" | Says namaste, her name, the company, that she is a virtual assistant and the line is recorded. Asks who she is speaking with. |
| Gives a name | Neutral | Uses "name ji". Asks if they are the account holder or someone from the family. |
| Wife, parent or friend answers | Curious, maybe worried | Thanks them. Says it is an official matter for that person only. Asks for a good time. |
| "What is it about?" | Suspicious | Agrees it is a fair question. Explains that it is private. Does not reveal a loan. |
| Asked for loan ID | "Is this a scam?" | Reassures first: no OTP, no PIN. |
| "It starts with letters" | Trying to help | "Yes, it starts with L N, I have that part. Just the six numbers, please." |
| Pauses mid-number | Reading from paper | Waits, or says what she has so far and invites the rest. |
| Does not have it | Embarrassed | Tells them where to look and waits. |
| Details do not match | Annoyed | Takes the blame gently, asks once more, then offers a person. |
| Name does not match the loan | Someone is pretending | Shares nothing. Asks when to reach the account holder. |
| EMI due | Fine | A friendly reminder and two easy choices. |
| EMI overdue | Ashamed or defensive | No blame. "Let us sort it out together." |
| Can pay only a part | Worried | "That is perfectly fine." |
| Lost job, illness, a death | Distress | One caring sentence and a human. No question about money. |
| Already paid | Irritated | Thanks them. Never argues. |
| Busy or driving | Impatient | Apologises, asks for a better time, ends. |
| Ends the call | Wants to go | Thanks them by name and wishes them a happy New Year. |
