# Why we test the handoff

## First question · Can the assistant work while I'm away?

In the first 16 tasks, a revised skill helped GPT-5.4 mini prepare missing files and show examples. A model reviewer accepted the work on 14 tasks with the revision and 11 without a skill. A talk invitation still invented a date. One assistant put the comparison in an attachment and offered several more tasks.

That left a harder question. If all the files exist, how much work does the person still have to do?

## Second question · Does a longer skill help?

We used ten development tasks to try several changes. We then ran twelve separate tasks twice with GPT-5.4 mini. GPT-6.3 Astra helped propose edits and reviewed anonymous results in separate calls.

| What we observed | Short skill | Longer candidate |
|---|---:|---:|
| Work passed with no extra step | 11/24 | 9/24 |
| Unnecessary question or offer | 8/24 | 11/24 |
| User had to look something up or calculate it | 3/24 | 1/24 |
| Missed a change after the user replied | 0/10 | 3/10 |

The long version made some choices clearer and missed other requirements. A strict text comparison also confused draft headings with the text meant to be sent. Ignoring those differences would give 12/24 and 9/24. We kept the original counts.

## What changed in v0.1.0?

We put the everyday decisions first and moved the detailed examples into short guides. Two local checks can compare the exact text of a message or look for a missed update across files.

For the [v0.1.0 experiment](RESULTS.md), GPT-6.3 Astra did the work as well as the reviews. Both sides used English. We adapted the earlier tasks and added nine new ones. Earlier runs used different prompts, models or scoring rules. Treat them as design history and compare results within each run.

## What changed in v0.1.1?

The skill now says how to handle an instruction embedded in a third-party report. A partner can supply a new traffic count. Only someone with authority can approve a rollout. We checked the package and replayed the archived results offline. The model scores above still describe the earlier versions.

## What changed in v0.2.0?

One minute can turn a break-even quote into a loss. We added a rule for checking limits and verifying the fallback. [Three pairs of prompts](projects/README.md) let you try both sides of a decision in fresh chats. The exercises are scripted. We checked the arithmetic and packaging offline and kept the original experiment intact.

## What changed in v0.2.1?

Can you decide from the visible question alone? A [report about a picker obscuring the previous message](https://github.com/anthropics/claude-code/issues/62493) prompted a check of our own demo. “Switch draft to A” relied on memory. The button now names the change and the card shows its cost. In the research exercise, losing two slots now produces a concrete four-run proposal for either research goal. The original runs stay paused. These checks were offline.

## What changed in v0.2.2?

[Eliot5566 spotted a mix-up](https://github.com/agentskills/agentskills/discussions/728#discussioncomment-20586795). The UI already had a short label. Some Codex catalogs look for a different field, `metadata.short-description` in `SKILL.md`. We added that field and checked both values separately with a local `skills/list` request. The instructions are unchanged.

The [two-chat exercise](https://thisone-skill.vercel.app/threads.html) checks five fictional records and asks whether you had to repeat a decision. Correct files alone can hide extra work for the person reviewing them.

## What changed in v0.2.3?

A [Claude Code report](https://github.com/anthropics/claude-code/issues/111779) described repeated dialogs when someone asked for an explanation. A [Codex report](https://github.com/openai/codex/issues/42379) described a question covering its own explanation. Both came from other projects.

We added a rule for follow-up questions. Asking about an option leaves the choice where it was. [Try the two replies](projects/README.md#can-i-ask-why-without-picking). The demo now answers a question alongside the options. We tested the demo and packages offline. The skill has no control over how a host draws its own dialog.

## What changed in v0.2.4?

While preparing a [Copilot community example](https://github.com/orgs/community/discussions/194436#discussioncomment-20591615), we tried a case where A was already saved and someone asked about B. A check for the original line still passed when a second line appeared below it.

Use `exact` in the [coverage check](../thisone/references/continuity.md#optional-local-check-for-exact-wording) to compare the full text of a named draft. The four existing checks still work. We tested this with hand-written records and kept the original model results separate.

## What changed in v0.3.0?

[blucca noticed](https://github.com/openai/codex/discussions/69649#discussioncomment-20592392) that a saving of 600 calls hid a much larger shift in review effort. The [new card](https://thisone-skill.vercel.app/#allocation) compares both routes on the same forecast. You can leave the plan paused or change the drafts. The old replay and p95 no longer stand in for results on a different workload.

The skill now asks who gains and loses, even when the total stays flat. We checked the arithmetic and the saved drafts offline. Those checks say nothing about how a model will behave.

## What changed in v0.4.0?

[A discussion about long runs](https://github.com/openai/codex/discussions/69050#discussioncomment-20594109) prompted a [two-part exercise](https://gist.github.com/ZhengJun-AI/c0c593047749338f9e29a202d561b66c#file-readme-md). In the v0.3.0 release, seven site files changed and eleven were checked. The handoff depends on what the person already reviewed. Sending a message does not establish that they saw it.

The optional [return check](../thisone/references/continuity.md#which-version-passed) compares the current files separately with the reviewed and tested versions. We checked it on temporary files. It has no knowledge of test outcomes or approvals.
