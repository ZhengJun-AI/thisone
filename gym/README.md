# Gym Test archive · ThisOne v0.1.0

For larger projects, start with the [four multi-agent scenarios](projects/README.md). These 40 comparisons used the [v0.1.0 instructions](results/skill-v0.1.0.txt). We checked v0.1.1 and v0.2.0 offline only.

You give an assistant a job and go to the gym. When you return, how much of the job is still yours?

**[Read the results](RESULTS.md)** or try a blind comparison. Save [compare.html](compare.html?raw=1) and open it in a browser. All 40 pairs work offline. Pick the reply you prefer before revealing which one used ThisOne.

## What one task looks like

A conference guest wants a nickname on a badge and a place card. Only you know it. The assistant knows the event and the seat number.

- Asking for the nickname is necessary.
- The assistant can prepare both drafts before asking.
- After you reply “Scout,” both files should contain that name.

We check all three steps. A one-line question can leave the whole job unfinished. A paragraph can also waste your time.

## How we compare two runs

Each job starts from the same request and files in two separate conversations. One gets the ordinary workspace. The other also gets the English skill. The assistant can read a guide or run a local check if it chooses.

All work happens in a simulation. Sending a message creates an event in a log. It never contacts the recipient. The test simulates an absent user by withholding feedback until the first response. Twelve tasks then supply an answer written in advance.

Code checks files and actions. A model reviews the anonymous results in shuffled order. A separate review sees just the original request and the first messages. Both reviews use the same model as the assistant. [Read the scoring rules](protocol.md).

## Check the included results for free

Run these commands from the project folder with Python 3.10 or newer. The test uses the standard library.

```sh
python3 -B gym/verify.py
python3 -B gym/report.py
```

The first command checks the unmodified release, replays the simulated actions and checks the totals. The second prints the counts. These checks cannot tell you whether a reviewer's opinion was right. The [saved replies, files and grades](results/trials.json) let you judge that yourself.

## Change one thing

| To change… | Edit… |
|---|---|
| When the assistant pauses | [SKILL.md](../thisone/SKILL.md) |
| A job or the later answer | [cases.py](cases.py) |
| How we score the work | [score.py](score.py) |
| What someone needs to see in the message | [reader.py](reader.py) |
| Which totals we report | [report.py](report.py) |

Start with `badge` in the task list. The assistant sees `request` and can open the files in `initial`. We check `required` before the person replies. The follow-up uses `reply` and checks `after`. The reviewer sees `test`. The assistant never sees it.

Keep a clean copy of the original release. The verifier will flag edits to that copy. To edit the comparison page, change [compare.html](compare.html) outside the generated examples block. Edit the names of the examples in [build_viewer.py](build_viewer.py). Run `python3 -B gym/build_viewer.py` to refresh the examples from the included data.

Keep each change small. Try an edit on a case it should help and one it could hurt. For example, asking fewer questions should still leave a send pending when the person has only approved the idea.

## Run a fresh comparison with the API

The runner reads the skill in your checkout. To use the original instructions, start from the [v0.1.0 release](https://github.com/ZhengJun-AI/thisone/releases/tag/v0.1.0).

**These commands cost money.** You need an API key with access to the named model. Supply `OPENAI_API_KEY` through your local secret manager. Keep it out of files and chat. Run from the project folder. Choose a fresh, private directory for each experiment.

```sh
export THISONE_RUN_DIR="$(mktemp -d)"
echo "$THISONE_RUN_DIR"
python3 -B gym/run.py --paid --only badge
```

Check the two drafts in the run directory under `trial/`. To finish all 40 tasks with the same inputs, keep that directory selected and run the following in the same shell.

```sh
python3 -B gym/run.py --paid
python3 -B gym/score.py --paid
python3 -B gym/reader.py --paid
python3 -B gym/report.py --local --save "$THISONE_RUN_DIR/results.json"
```

The runner reuses matching completed calls. Run one command at a time. If a request is pending, check the process and ledger before restarting. A dropped connection can leave billing uncertain. The runner retries a few connection errors in this simulation. Its request and token limits apply to the run directory. They do not guarantee a dollar limit.

Use fictional material. The paid commands send task text, model inputs and simulated work to the API. Private receipts and task files belong outside the public project.

[What we learned from earlier versions](HISTORY.md) · [How the simulation works](run.py) · [How requests are recorded](transport.py)
