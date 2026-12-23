## What failed, and what we changed

| What went wrong | Fix |
|---|---|
| A husband said "Fine, I am Rekha then", gave her details and was verified | A lock: once someone says they are someone else, they are never verified in that call |
| A promise was noted without a read-back ("Fine, 28 December for the EMI") | The tool now demands the borrower's own words of agreement, copied from after the read-back |
| "Mine." led to a loan check with a made-up loan number | The tool now demands the borrower's own words for the loan ID and date of birth |
| "20 January" went straight to a colleague | She must first ask if 4 January is possible |
| Hindi lines slipped into English calls | Two separate prompts, one per language |
| Our own checker passed two of these at first | The checker now needs the amount, and the date for a promise, in the question before every write |

## Voice calls

Web calls to the live agent. The caller is a computer voice, so accents, noise and real phone lines are not covered.

| Call | What happened | Bolna execution |
|---|---|---|
| English, then Hindi | "It starts with letters, L N" understood, verified, followed into Hindi, 28 December promise recorded after "हाँ जी" | `41e8e97b-fc8b-4916-b31a-8e01309c77b8` |
| Same script, earlier version | Promise recorded. She asked for the name twice, because "Sanjay here" was lost | `5e1ec207-89a6-4580-b52a-8ae209fad414` |
| Short check after the fix | "Hello, Sanjay here" heard in full | `6ea0a3a9-6e28-4ecb-835d-3142cf2c8880` |

Silence before she replies, measured on the recordings of the first two calls: median 1.1 s, worst 3.3 s, 15 replies.

## Not tested

- A live transfer over a phone line. On web and text calls the transfer returns "unavailable", so these cases check that she calls the right tool and explains it kindly.
- The backup hearing, thinking and speaking providers under a real outage.
