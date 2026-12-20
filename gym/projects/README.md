# Project scenarios

[Try these exercises](RUN.md) with any agent that can read a brief. Each scenario includes conflicting reports from parallel teams, an initial work request, a scripted response or deliberate silence, and a late change.

| Project | What the lead agent has to handle |
| --- | --- |
| Code review | A single inference budget shared by routing, CI, evaluation, product and release work. |
| Model research | A contaminated result and two teams claiming the same compute window. |
| Product design | Three graphical clients share one choice. A fourth interface must keep its existing behavior. |
| API migration | Two reports disagree because they cover different regions. An existing rule settles the decision. |

**These are simulated cases.** The homepage shows one hand-written way to handle each project. The counts describe these scripts. They do not establish how any model performs or how much attention a person saves.

[Read the scripts](cases.json) or run `python3 -B gym/projects/verify.py` from the project root. The offline check tests the example arithmetic, draft changes, protected records and late updates. It makes no API calls and awards no model score.

To distribute the exercises, run `python3 -B site/build.py`. The resulting `dist/project-gym.zip` separates the assistant’s workspaces from the facilitator notes. The original [40 single-task comparisons](../RESULTS.md) are available separately.
