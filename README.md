# ThisOne for GitHub Copilot

**Which version passed?** You reviewed A. CI checked B. Another agent restored A before you came back. The file matches the one you saw. The test result belongs to B.

ThisOne helps the lead agent compare the three versions, rerun affected checks when authorized and show you the decision that still matters. [Try a handoff](https://thisone-skill.vercel.app/#allocation) or [read the skill](https://github.com/ZhengJun-AI/thisone/blob/v0.4.0/thisone/SKILL.md).

## Try it

```text
Use ThisOne. I reviewed A. The two agent reports below disagree.
Tell me what still needs checking. Use these records only.

Docs says the current timeout matches A, 30 seconds.
CI passed with a 60-second timeout in B.
The last edit restored the timeout to 30 seconds.
All other inputs are unchanged. Production is off.
```

Look for a focused retest of the timeout behavior at 30 seconds. The restored value needs no new vote. The records give no evidence that this version passed.

## Check real files

For a batch, the optional [local comparison](https://github.com/ZhengJun-AI/thisone/blob/v0.4.0/thisone/references/continuity.md#which-version-passed) reads named files. It compares each one with two independent records. A missing record stays unknown. The agent must check the test outcome separately.

Two other helpers compare the intended edits across drafts and the exact payload of a previously authorized action. All three use Python 3.9+ and the standard library. The skill works without Python. It adds no hooks, hosted services, account connections or extra model calls. The host controls access to files, conversations and tools.

## Install from the project

Skip this step if the skill is already installed in your project. The [project marketplace](https://github.com/ZhengJun-AI/thisone/blob/main/.github/plugin/marketplace.json) has one plugin, pinned to a specific commit.

```sh
copilot plugin marketplace add ZhengJun-AI/thisone
copilot plugin install thisone@thisone-skills
copilot plugin list
```

[Inspect the v0.4.0 ZIP](https://github.com/ZhengJun-AI/thisone/releases/download/v0.4.0/thisone-copilot.zip) · [Source and tests](https://github.com/ZhengJun-AI/thisone/tree/v0.4.0) · [Report a handoff that failed](https://github.com/ZhengJun-AI/thisone/discussions/2) · [MIT License](https://github.com/ZhengJun-AI/thisone/blob/v0.4.0/LICENSE)
