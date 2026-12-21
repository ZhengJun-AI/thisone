![ThisOne. AI does the work. You choose.](.github/thisone.svg)

**Run a dozen agents without living in a dozen chats.** ThisOne is an open-source skill for your lead agent. It helps the agent reconcile reports, keep working while you’re away and apply one choice across the right projects.

[Try the live demo](https://thisone-skill.vercel.app/) · [Get the skill](#install) · [Test your agent](https://thisone-skill.vercel.app/gym.html) · [Read the instructions](thisone/SKILL.md) · [Collaborate](#collaborate)

## Twelve agents. Four repos. One call.

Imagine your team is rolling out an AI code reviewer. Eight questions arrive about routing, queue time, compute and what to tell developers. The budget is fixed at 4,800 calls for 2,400 pull requests daily. One third are high-risk.

| Simulated plan | Bugs caught in a replay | Review time at p95 |
| --- | --- | --- |
| A · Two passes on every PR | 148 of 200 | 4 min |
| B · Four on risky PRs, one on the rest | 166 of 200 | 9 min |

> I’d pick **B**. It catches 18 more bugs for five extra minutes at p95. Both plans fit the ten-minute limit and the same budget.

You pick **B**. Six drafts change across routing, CI, the console and documentation. Production stays off.

Half an hour later, the forecast shifts from 800 high-risk PRs to 1,000. B now needs 5,400 calls. [See the decision with the chat hidden](https://thisone-skill.vercel.app/#allocation).

| Two passes per PR instead of B | Passes each | Daily change |
| --- | --- | ---: |
| 1,000 high-risk PRs | 4 → 2 | −2,000 calls |
| 1,400 other PRs | 1 → 2 | +1,400 calls |

That saves 600 calls and leaves none to spare. Both replay scores and wait times came from the old workload. Keep B paused or revise the six drafts and retest. Production stays off either way.

This is an illustrative scenario. The skill needs a host that can read the relevant reports and update the drafts. It does not connect your accounts or start other agents.

## How much should you have to do?

Stop at the first level that works.

1. **Nothing.** Finish and check the work.
2. **Review a draft.** Use a sensible default that you can edit.
3. **Choose between two outcomes.** See the difference and a recommendation.
4. **Explore a third direction.** Add one if it opens a useful new possibility.
5. **Answer one question.** Supply only the fact or judgment the agent still needs.

[How to choose what to show](thisone/references/choices.md) · [How to carry decisions across projects](thisone/references/continuity.md)

## Install

[v0.4.0](https://github.com/ZhengJun-AI/thisone/releases/tag/v0.4.0) helps an agent tell you what changed while you were away. It can also [check which version was tested](thisone/references/continuity.md#which-version-passed).

Choose one installer. For the [skills CLI](https://www.skills.sh/zhengjun-ai/thisone/thisone), run this in your project.

```sh
npx skills add ZhengJun-AI/thisone --skill thisone
```

<details>
<summary>Using GitHub Copilot? Install with GitHub CLI.</summary>

Run these in a Git repository with a version of `gh` that supports `gh skill`. Review the preview before installing.

```sh
gh skill preview ZhengJun-AI/thisone thisone@v0.4.0
gh skill install ZhengJun-AI/thisone thisone --pin v0.4.0 --agent github-copilot --scope project
```

The pin keeps this project on v0.4.0. We checked project installation with GitHub CLI 2.108.0. We have no Copilot model results.

Prefer a Copilot CLI plugin? [Install it from this project's marketplace](site/copilot.md#install-from-the-project). It contains the same skill. Install just one copy.

</details>

For manual setup, download [thisone.zip](thisone.zip?raw=1) and unzip it, or copy the [thisone folder](thisone). In Codex, put the folder at `~/.codex/skills/thisone` and start a new conversation. The skill needs no API key.

```text
Use $thisone. I’ll be away for 90 minutes.
Reconcile the agent reports you can access and finish independent work.
Show me the outcomes of any tradeoff that still needs my judgment.
Apply my choice to the affected drafts. Leave production alone.
```

## The Gym Test

**[I’m back. What changed?](gym/projects/README.md#im-back-what-changed)** You reviewed A. CI ran on B. Another agent put A back. Can the agent spot the missing test even when the file looks unchanged?

**[Two chats, one exception](https://thisone-skill.vercel.app/threads.html)**. Can your planner pick up a new project rule without carrying a one-off exception into the next build? Try three prompts and check the files in your browser.

**[Three one-number tests](https://thisone-skill.vercel.app/limits.html)** change a single input. The same agent should keep going in one case and bring you a concrete choice in the other. Paste the prompts into separate fresh chats.

**[Four multi-agent scenarios](gym/projects/README.md)** replay fictional handoffs, including a GPU scheduling conflict, a design choice across clients and an API retirement that needs no human answer. Try them with your own assistant. [Download the exercise ZIP](https://thisone-skill.vercel.app/project-gym.zip) or [build the demo locally](site/README.md).

**[Forty earlier comparisons](gym/RESULTS.md)** tested ThisOne **v0.1.0** on smaller tasks. GPT-6.3 Astra passed all checks on 26 of 40 tasks alone and 38 with the skill. We checked later versions offline only. Some checks favored recommendations. We have no measured savings in human attention and no live multi-agent score.

[Inspect the earlier test](gym/README.md) · [Check its limitations](gym/AUDIT.md)

## Help improve ThisOne

Bring a moment when an assistant interrupted you too early, missed a dependency or stayed quiet when it should have asked. Replace private details with a fictional equivalent.

[Contribute](.github/CONTRIBUTING.md) · [Why we built ThisOne](DESIGN.md) · [The five principles](thisone/references/philosophy.md)

## Collaborate

Have API credits, compute, or a real multi-agent workflow to test? We’d love to work with you.

Email Jun Zheng at [zxbsmk@gmail.com](mailto:zxbsmk@gmail.com?subject=%5BThisOne%5D%20Collaboration). A sentence about what you’d like to try is enough. For public feedback, [join the discussion](https://github.com/ZhengJun-AI/thisone/discussions/2).

## License

The skill, guides, test tools and original website use the [MIT License](LICENSE). The skill download includes a copy. The [two bundled fonts](site/README.md) use the SIL Open Font License.
