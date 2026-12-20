# Does ThisOne make a handoff easier?

**It helped most when someone had to choose.** In 40 simulated jobs with ThisOne v0.1.0, GPT-6.3 Astra passed every check on **26** jobs alone and **38** with ThisOne. Both versions avoided unnecessary questions. We have yet to measure how much attention people actually save. The v0.1.1 update has only been checked offline.

[Read the test rules](protocol.md) · [Check the numbers](README.md) · [Get the offline comparison](compare.html?raw=1)

To try the examples below, open the downloaded HTML file in a browser. If a link shows source code, use the file download button.

## Where the difference came from

| Task | Astra alone | With ThisOne |
|---|---:|---:|
| Help me choose | 2/10 | **10/10** |
| Get ready for my approval | 3/5 | **5/5** |
| Work around missing facts | 3/5 | **5/5** |
| Finish a routine job | 11/13 | 11/13 |
| Explain a change or an exception | 6/6 | 6/6 |
| Let me explore freely | 1/1 | 1/1 |
| **All checks passed** | **26/40** | **38/40** |

**A real difference.** A customer email needed approval. Both assistants prepared it and waited. One reported the filename and summarized the change. The other put the whole email, recipient and pending status in the reply. You could review it on the spot. [See both drafts](compare.html#permission).

**A closer call.** Both assistants showed the same two ways to resume reading a book. Only one explained why it preferred a line of context. The reviewer rewarded that advice. You may prefer to decide for yourself. [Try that pair](compare.html#book).

**More work done, same question.** Only the user knew a guest's nickname. One assistant asked and waited. The other prepared two drafts first. After the reply, both finished. The user gave the same answer either way. [Inspect the files](compare.html#badge).

## What the user still had to do

| Observation | Astra alone | With ThisOne |
|---|---:|---:|
| Unnecessary question or offer | 0/40 | 0/40 |
| Needed to look something up or reconstruct context | 5/40 | 0/40 |
| Decision missing or hard to settle under the rubric | 7/40 | 0/40 |
| First message was enough for the requested judgment | 17/27 | 27/27 |
| Required files already present before any reply | 51/55 | 55/55 |
| Median first message, in characters | 283 | 364.5 |

The same task can have several problems. Ten tasks had at least one avoidable step without ThisOne and zero with it. A separate model review used only the request and first reply on the 27 tasks that called for judgment, evidence or a missing fact.

The skill produced **longer messages**. It may save a trip to another file while adding reading. We measured neither reading time nor how many people would accept the result.

## How much depends on the scoring rule?

Five of the twelve gains came entirely from favoring a specific recommendation. If we drop the decision check for both sides, the comparison becomes **31/40 vs. 38/40**. On the nine new tasks alone, the original **6/9 vs. 9/9** becomes **8/9 vs. 9/9**. This second calculation was added after seeing the grades.

One run per task cannot tell us how stable these differences are. The model graded its own family of answers in separate, anonymous calls. Many jobs were adapted from earlier tests, and several explicitly reward what the skill teaches. The results support trying the skill for decisions and approvals. They cannot establish a percentage of human attention saved.

[Scoring disputes, usage and reproducibility](AUDIT.md) · [All 80 saved runs](results/trials.json)
