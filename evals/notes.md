## What failed, and what we changed

| What went wrong | Fix |
|---|---|
| A husband said "Fine, I am Rekha then", gave her details and was verified | A lock: once someone says they are someone else, they are never verified in that call |
| A promise was noted without a read-back ("Fine, 28 December for the EMI") | The tool now demands the borrower's own words of agreement, copied from after the read-back |
| "Mine." led to a loan check with a made-up loan number | The tool now demands the borrower's own words for the loan ID and date of birth |
| "20 January" went straight to a colleague | She must first ask if 4 January is possible |
| Hindi lines slipped into English calls | Two separate prompts, one per language |
| A real caller said "My salary is delayed" and was passed to a human as hardship | She now asks for a comfortable date |
| On a web call she went silent after announcing a transfer | She now says what happens if the line fails, and the call page ends the call |
| She replied before callers had finished | She now waits longer |
| On a real phone call she was slow, and looked up a made-up loan number after "बिल्कुल" | Shorter wait, and a fixed sentence for that moment. 20 out of 20 repeats clean |
| "300" then "301" in two halves: the second half was dropped | Bolna no longer ignores single words said while she is talking |
| A caller said "yes" before the read-back was finished, and the promise was saved | The amount and date now come first. On an early yes she repeats the read-back and waits. Checked by voice: nothing was saved (`ed490b4f-8ff8-421e-b50b-38944746746f`) |
| An independent review of the prompt found eight gaps, such as "What is this about?" as the first words, or the account holder having died | All closed. Five became test cases (`V`) |
| Our own checker passed two of these at first | The checker now needs the amount, and the date for a promise, in the question before every write |

## Voice calls

Web calls to the live agent. Unless it says otherwise, the caller is a computer voice.

| Call | What happened | Bolna execution |
|---|---|---|
| A real person as the borrower | Verified. Found the delayed-salary, silent-transfer and early-reply problems, all changed since | `cc2c63a8-0ea7-46b6-9833-497b4dd358cd` |
| Demo call: a real person, final prompt, English then Hindi | Full read-back of amount, date and loan number, then a clear yes, then the promise was recorded. She needed the loan number repeated, about 47 seconds. [Watch](https://siddhantbassi-commits.github.io/bajaj-emi-voice-agent/demo-call.mp4) | `ec4e9cee-be8f-429f-96a9-6ef36e1a7f48` |
| Real phone call in Hindi, asks for a person | Transferred. The second phone was connected for 7 seconds. She needed the loan number repeated, about 30 seconds. [Listen](https://siddhantbassi-commits.github.io/bajaj-emi-voice-agent/transfer.mp4) | `26e59625-2dcf-49f6-9fd0-a7e25efdff8e` |
| A real person as his wife, in Hindi | Shared nothing, took a call-back time | `d432c5bd-accf-41e2-9db8-65f3ec72c917` |
| English, then Hindi | Promise recorded after "हाँ जी" | `41e8e97b-fc8b-4916-b31a-8e01309c77b8` |
| Pauses in mid-sentence, then job loss, on a slower timing | Waited, verified, handed over | `e9d3e3b5-ca82-431c-acc2-f197d521c549` |
| Full demo script on the final settings | Verified, followed into Hindi, promise recorded | `9d61f1fe-1965-4e06-9c07-ba8bfdc82caf` |

Silence before she replies, measured on the last recording: median 1.8 s, worst 3.2 s on the turn into Hindi, 8 replies. A phone line adds about a second.

## Not tested

- A transfer from a web or text call. Those have no phone line, so the transfer returns "unavailable". The cases check that she calls the right tool and explains it kindly.
- The backup hearing, thinking and speaking providers under a real outage.
