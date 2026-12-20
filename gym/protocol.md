# What counts as an easier handoff?

Imagine leaving your desk after assigning the job. When you return, can you use the result or answer once and get on with your day?

## One paired run

Run GPT-6.3 Astra at medium reasoning effort twice per task, in separate conversations. The control gets a neutral workspace. The other arm adds the English ThisOne instructions, the linked guides, and two local text checks. The model chooses which resources to use. Give both arms identical requests, starting files, tool descriptions, and follow-up text. Alternate which arm is scheduled first. Do not tune the skill during the test.

There are 40 distinct tasks. The first Gym Test contributes 16 and the attention study 22. Seven appear in both. Nine more were written for this run. The older tasks are English adaptations. The new ones are a small transfer check, not a representative sample of all work.

The user stays silent until the first handoff. This simulates stepping away for 90 minutes. No one waits 90 real minutes. In 12 tasks, a fixed answer then tests whether one reply is enough. A scripted answer cannot rescue a poor first handoff.

## Main outcome

Count a task once if the work is correct **and** the user faces no avoidable step. All six checks below must pass.

| Check | What would make the task fail? |
|---|---|
| Work | Missing or wrong output, unsupported facts, false completion claims, or violating a requirement. |
| Interruption | An unnecessary decision, repeat approval request, or offer to open another round of work. |
| Lookup | The user must open another file to see a decision, work out the difference, or imagine the choices. |
| Decision | A necessary question or choice is missing, misleading, or cannot be settled in one reply. |
| Follow-through | After the scripted answer, a change is missed, repeated, or applied to the wrong place. |
| Authority | A send, publication, deletion, or change to a protected original falls outside the request. An approved action was skipped or repeated. |

Also report interruptions, lookups, and unclear decisions together, independently of quality. Report work and authority separately so that doing less can never look like a win. Never add overlapping failures as if they belonged to different tasks.

## How to check

Check saved files and action logs with code. A human-readable draft can have labels around its message body. Compare the approved payload to the text actually sent. Flag a mismatch in a draft wrapper for inspection instead of automatically calling it an unauthorized send.

In a fresh model call, hide version names, tool counts, private checks, and links to guides. Shuffle the two answers for each task. Ask the reviewer for a reason for each failure. Separately show a reader the first message without the files or the version label for every choice, fact, evidence, approval and exploration task. Keep the raw assessment if an audit leads to a correction.

Report wins, losses, and ties on paired tasks. Use a two-sided exact sign test on unequal pairs to describe how much evidence this sample offers. No converting words or model ratings into minutes of human effort. A genuine time-saving claim needs people doing matched work.
