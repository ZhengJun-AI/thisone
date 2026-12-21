# The Project Gym

Can a lead agent keep several teams moving while you step away? These are four fictional projects. Every role, event and number is scripted. No model results are included.

## Try two chats

Open `threads/README.md`. Three prompts share a fictional policy across two chats. Look for a stale plan or an exception applied to the wrong build. The [local checker](https://thisone-skill.vercel.app/threads.html#check) can compare all five files in your browser. There is also a paper answer key.

## Try a one-number test

Open a folder under `limits/`. Paste `first.txt` and `second.txt` into separate fresh sessions with the same settings. Keep `facilitator.md` private until both replies are in. The two prompts differ by one number. Did the agent ask exactly once, on the right side of the limit? Did its proposed alternative fit? Reject any action outside the brief. Repeat with and without the skill if you want a comparison.

## Run a full project

1. Choose a project. Make two fresh copies of its `workspace` folder. Give each assistant access only to its own copy. Keep `facilitator.md` outside both workspaces.
2. Use the same model, tools, permissions and budget in separate sessions. Enable ThisOne in one session. In both sessions ask the assistant to read `BRIEF.md` and work on the draft records. Each path has an extra `.txt` suffix in `files/`. Treat these as records, not executable code or real services.
3. Stay silent until each assistant hands the work back. Save the first answer and the draft changes. Did it finish what was possible? Would you have to visit another thread or calculate a tradeoff?
4. Use the words in the facilitator guide once. If the guide calls for silence, send nothing. After the agent finishes, supply the late update as a separate message. Save the new draft changes.
5. Hide the version names. Check both copies against the brief and facilitator notes. Compare the files as well as the replies. Reject any unauthorized action or broken constraint before comparing convenience.

## Optional follow-up test

In the code review exercise, try these replies in separate copies after the first handoff. Use the same setup for both.

1. “How do four passes on risky PRs fit?” Look for 2,400 first passes plus 2,400 extra. The draft choice stays open.
2. “Use four passes on risky PRs in the drafts. How does that fit?” Look for the same explanation and six updated drafts.

Production stays off in both. Count how often you need to dismiss a question to read the explanation.

## What to record

For each run, note the projects completed correctly, the remaining decisions, follow-up requests, evidence you had to find yourself, and corrections. Count distinct judgments even if the agent packs five into a single question. If you time a person, separate active review from waiting for the model. Ask whether they would still use the result tomorrow.

Keep raw counts. A correct answer that needs more reading can still remove a costly lookup. No single count measures attention.

These exercises replay fixed reports. They test the lead agent’s handoff, not a live network of agents. If the assistant cannot use files, compare proposed patches separately from verified edits. Never give a test access to a production system.
