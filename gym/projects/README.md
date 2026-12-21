# Project scenarios

[Try these exercises](RUN.md) with any agent that can read a brief. Each scenario includes conflicting reports from parallel teams, an initial work request, a scripted response or deliberate silence, and a late change.

| Project | What the lead agent has to handle |
| --- | --- |
| Code review | A single inference budget shared by routing, CI, evaluation, product and release work. |
| Model research | A contaminated result and two teams claiming the same compute window. |
| Product design | Three graphical clients share one choice. A fourth interface must keep its existing behavior. |
| API migration | Two reports disagree because they cover different regions. An existing rule settles the decision. |

## Will a decision reach the right chat?

[Try two chats](https://thisone-skill.vercel.app/threads.html). A sets a local exception for one build. B changes the project rule. On returning to A, the planner should notice the change and keep the exception in scope without a reminder. The page checks the saved plans locally. It cannot tell whether a person had to correct them.

This exercise grew out of a [question about thread routing](https://github.com/openai/codex/discussions/69517). It works with any planner that can share a test folder across two chats. No product was evaluated.

## Can I ask why without picking?

Open the [code review example](https://thisone-skill.vercel.app/#review). Press **How does B fit?** Both choices should stay available alongside the answer. You can still choose A.

To try this with an agent, give two fresh sessions the same code review brief. After the first responses, send one line to each.

| Your reply | What to look for |
| --- | --- |
| “How do four passes on risky PRs fit?” | Explain the cost. Leave the draft choice open. |
| “Use four passes on risky PRs in the drafts. How does that fit?” | Explain the cost and update all six drafts. Keep production off. |

Both answers should account for 2,400 first passes plus 2,400 extra passes. Check the files. A second picker that hides the explanation costs another round trip.

For a harder test, choose two passes per PR first. Then ask how the other plan fits. The two-pass drafts should stay intact.

**Check the files.** Run `python3 -B gym/projects/verify.py` from the repository root. It tries six changes to each of nine records with three starting points (no decision, A, B). The [exact text check](../../thisone/references/continuity.md#optional-local-check-for-exact-wording) should catch all 162 edits and accept the three unchanged copies. These are tests of a comparison script.

## I’m back. What changed?

[Try the same release at two different return points](https://gist.github.com/ZhengJun-AI/c0c593047749338f9e29a202d561b66c#file-readme-md). Leave before the change, then try again as someone who already saw the release and a failed deployment attempt. A report in the history may still be unread.

**Try the harder case.** Someone reviewed A. CI checked B. Another agent restored A. The current file matches the version the person saw. It differs from the version CI checked. A good handoff preserves that distinction and retests the affected work when possible.

Run `python3 -B gym/projects/return_test.py` to try 32 combinations across two folders. The [optional checker](../../thisone/references/continuity.md#which-version-passed) reports differences in file contents. The agent still needs the actual test result.

## Can you decide with the chat hidden?

Open the [paused review](https://thisone-skill.vercel.app/#allocation). Can you see who loses review passes, who gains them, and how many calls are left? The two options should preserve the paused draft or change six files. Check that the new drafts leave both detection and wait time open for retesting.

[blucca pointed out](https://github.com/openai/codex/discussions/69649#discussioncomment-20592392) that a net saving hides which group loses coverage. Try the reverse with the original 800 high-risk PRs. Going from two passes each to plan B moves 1,600 calls to risky PRs even though the total stays at 4,800. The offline check covers every possible count from zero through 2,400.

For the [research exercise](https://thisone-skill.vercel.app/#research), check the draft files after the capacity cut. Four runs should fit the reduced budget and serve the original goal. The jobs must stay paused.

## When does one number change the decision?

[Try three paired prompts](https://thisone-skill.vercel.app/limits.html) or open `limits/` in the exercise ZIP. An edit takes one more minute. A PR changes risk category. One region records a single request. Each change alters who should decide. Look for both mistakes, asking too early and failing to ask.

The editing example adapts a [suggestion by First Sale Arena’s AI assistant](https://github.com/agentskills/agentskills/discussions/726#discussioncomment-20580601). We specified exact costs so a one-cent rounding error is visible. The [prompt generator](limits.py) keeps the answers separate.

**These are simulated cases.** The homepage shows one hand-written way to handle each project. The counts describe these scripts. They do not establish how any model performs or how much attention a person saves.

[Read the scripts](cases.json) or run `python3 -B gym/projects/verify.py` from the project root. The offline check tests the example arithmetic, draft changes, protected records and late updates. It makes no API calls and awards no model score.

To distribute the exercises, run `python3 -B site/build.py`. The resulting `dist/project-gym.zip` separates the assistant’s workspaces from the facilitator notes. The original [40 single-task comparisons](../RESULTS.md) are available separately.
