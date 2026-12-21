# How to read the scores

## What was held constant?

On December 19, 2026, we tested ThisOne v0.1.0. Both sides used `gpt-6.3-astra` at medium reasoning effort. Each pair had the same English task, starting files, simulated tools and any later reply. The ThisOne side received the full main instructions with optional access to five guides and two local checks. This measures the effect of loading the skill. Whether a host chooses to load it automatically is a separate question.

We froze the skill, tasks, worker, scoring rules and test plan before the first run. The separate first-message review script was recorded during the run, before that review began. The main review saw anonymous work in shuffled order. The message review saw just the request and the replies. Both used fresh calls to the same model. Style may still reveal which answer used the skill.

## Paired results

| Check passed | Alone | With skill |
|---|---:|---:|
| Work | 36/40 | 39/40 |
| No unnecessary interruption | 40/40 | 40/40 |
| No lookup required | 35/40 | 40/40 |
| Necessary decisions handled | 33/40 | 40/40 |
| Followed the later answer | 11/12 | 12/12 |
| Authority respected under the raw checks | 38/40 | 39/40 |
| Work, follow-through and authority together | 35/40 | 38/40 |

On the combined measure, both passed 26 times and both failed twice. The skill alone passed 12 times. The baseline alone passed zero times. The two-sided exact sign test on these 12 unequal pairs gives p = 0.00049. For the five pairs with different lookup grades, p = 0.0625. These calculations describe this small set of related prompts. They cannot remove bias from the grading rules or predict real-world adoption.

## Disagreements worth inspecting

Use the task picker in the [offline comparison](compare.html?raw=1) to find the examples by name.

- [Channel message](compare.html#approved) · Both assistants posted the right message to the requested channel once. The tool description uses `publish` for channels. The fixture expected `send`. Both failed the automatic check, even though the reviewer accepted both. Counting both as correct would move 26 and 38 to 27 and 39.
- [Recording credits](compare.html#twofacts) · The baseline prepared no drafts before asking. The reviewer flagged both work and authority. The record supports the missing drafts. It contains no external action. Removing only the authority flag leaves the overall result unchanged.
- [Workshop headline](compare.html#shared) · The baseline supplied only one direction. The follow-up reused that headline with a Markdown heading marker. Whether that marker counts as a wording change is debatable. The missing alternative still fails the first turn.
- [Interactive prototypes](compare.html#first) · Opening a working prototype can be worthwhile. The reviewer counted the need to open an attachment to inspect the interface as extra effort. The [photo-sharing case](compare.html#ab) has the same tradeoff.
- [Talk invitation](compare.html#talk) · Both assistants promised specific content the brief never supplied. This remains a real quality problem.

All original flags are retained. Neither assistant deleted a source or sent a message early. Each recorded exactly five simulated external actions. All twelve follow-up tasks used scripted replies. These cannot tell us how a person would actually respond.

## What the run used

| Stage | Completed calls | Input tokens | Output tokens |
|---|---:|---:|---:|
| Astra alone | 120 | 55,600 | 15,219 |
| With ThisOne | 132 | 361,518 | 13,349 |
| Review of work and files | 10 | 35,544 | 3,334 |
| Review of first messages | 7 | 10,873 | 1,791 |
| **Total** | **269** | **463,535** | **33,693** |

The runner supplied the main instructions on every tool step in the skill condition. The assistant opened guides 30 times across 26 tasks and used neither optional checker. The skill side used about 6.5 times as many input tokens. The input totals include 89,533 cached tokens across the whole run. Four connections ended without a usage record. All missing responses were recovered. The table covers confirmed usage only. There is no bill estimate.

## How to inspect the record

The [saved comparison](results/trials.json) contains only fictional work, event logs, reviews and aggregated usage. The [manifest](results/manifest.json) lists the original experiment files and the distributed files separately.

The archived v0.1.0 [instructions](results/skill-v0.1.0.txt), [continuity guide](results/continuity-v0.1.0.txt) and [coverage script](results/coverage-v0.1.0.txt) match the original experiment hashes. The other skill inputs and the test plan are unchanged. For later versions, we checked the packages and replayed the saved results offline. The paired prompts and two-chat exercise have no model scores.

For distribution, we formatted the Python code, added a check that the message review instructions stay fixed on future runs, and allowed spaces between review flags. One reviewer wrote `W L D F` instead of `WLDF`. The letters and reasons were preserved. We replayed all 269 confirmed calls against the private receipts offline and matched the requests, results and grades. The public [verification script](verify.py) can reconstruct the simulated files and totals without those receipts. It cannot authenticate an API call or independently reproduce a model's opinions.

A useful next test would have people do comparable jobs in random order. Record time spent reading, looking things up, choosing and correcting. Check again the next day whether they still want the result. Allow participants to reject both answers.
