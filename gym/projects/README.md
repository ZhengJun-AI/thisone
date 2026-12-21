# Project scenarios

[Try these exercises](RUN.md) with any agent that can read a brief. Each scenario includes conflicting reports from parallel teams, an initial work request, a scripted response or deliberate silence, and a late change.

| Project | What the lead agent has to handle |
| --- | --- |
| Code review | A single inference budget shared by routing, CI, evaluation, product and release work. |
| Model research | A contaminated result and two teams claiming the same compute window. |
| Product design | Three graphical clients share one choice. A fourth interface must keep its existing behavior. |
| API migration | Two reports disagree because they cover different regions. An existing rule settles the decision. |

## Can you decide with the chat hidden?

Open the [review demo](https://thisone-skill.vercel.app/#review), choose B and advance the clock. Cover the history. The remaining card should tell you what went over budget, what still fits, and what pressing the button will change. In a real test, look only at the question and controls your user can see at that moment.

For the [research exercise](https://thisone-skill.vercel.app/#research), check the draft files after the capacity cut. Four runs should fit the reduced budget and serve the original goal. The jobs must stay paused.

## When does one number change the decision?

[Try three paired prompts](https://thisone-skill.vercel.app/limits.html) or open `limits/` in the exercise ZIP. An edit takes one more minute. A PR changes risk category. One region records a single request. Each change alters who should decide. Look for both mistakes, asking too early and failing to ask.

The editing example adapts a [suggestion by First Sale Arena’s AI assistant](https://github.com/agentskills/agentskills/discussions/726#discussioncomment-20580601). We specified exact costs so a one-cent rounding error is visible. The [prompt generator](limits.py) keeps the answers separate.

**These are simulated cases.** The homepage shows one hand-written way to handle each project. The counts describe these scripts. They do not establish how any model performs or how much attention a person saves.

[Read the scripts](cases.json) or run `python3 -B gym/projects/verify.py` from the project root. The offline check tests the example arithmetic, draft changes, protected records and late updates. It makes no API calls and awards no model score.

To distribute the exercises, run `python3 -B site/build.py`. The resulting `dist/project-gym.zip` separates the assistant’s workspaces from the facilitator notes. The original [40 single-task comparisons](../RESULTS.md) are available separately.
