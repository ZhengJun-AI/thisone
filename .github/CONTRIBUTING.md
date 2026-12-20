# Help improve ThisOne

Think of a time you gave an assistant a job and ended up doing its work for it. What did you have to look up, explain, compare or repeat?

A few lines are enough. Replace real names, private messages and customer details with fictional ones.

> **My request** · Prepare the new review screen across the web app, desktop and editor. Keep the terminal unchanged.
>
> **Where I got stuck** · I answered the same question in three threads. The editor then turned out to require an older version.
>
> **What would help** · Show me the two review screens on the same patch. Apply my choice everywhere it works and flag the editor exception.
>
> **When that rule could go wrong** · A graphical preference should never change the patch format used by terminal scripts.

## If you want to change the skill

| What went wrong? | Where to start |
| --- | --- |
| An unnecessary question stopped the work | [Main instructions](../thisone/SKILL.md) |
| The options were hard to tell apart | [Choosing what to show](../thisone/references/choices.md) |
| My answer didn't reach every file | [Continuity and boundaries](../thisone/references/continuity.md) |
| I had to dig through attachments | [Reviewing the handoff](../thisone/references/review.md) |
| A simple example would explain the rule | [Worked examples](../thisone/references/cookbook.md) |

Change one thing. Try a request where it helps and another where it might get in the way. Show both outcomes, including any tradeoff.

## Check the example run

From a clean copy, run `python3 -B gym/verify.py`. This checks the archived comparison without a key. It will flag changes to the tested files. Keep the original task records intact when trying a different skill. A new experiment belongs in its own directory.

You can contribute an example without running a paid test. If you choose to run one, [read the Gym guide](../gym/README.md) first.
