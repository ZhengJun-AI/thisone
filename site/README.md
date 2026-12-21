# The ThisOne project demo

Open four hand-written simulations. Pick a plan, inspect the drafts and advance the project clock. Each project keeps its own selection until you reload. The short question below each recommendation shows an explanation in place. The two options remain available. Evidence opens the full comparison. Use A or B for a choice and the left and right arrows to switch projects.

## Build and check

Run these commands in the repository folder with Python 3.10 or newer.

```sh
python3 -B gym/projects/verify.py
python3 -B gym/verify.py
python3 -B site/build.py
```

Open `dist/index.html`. Keep the contents of `dist` together for the complete offline version. The site needs no server, network, model calls or account. You can also serve that directory as a static website.

With Node.js 18 or newer, run `node --test site/thread-check.test.cjs` to check every combination of rule, request count, refund count and exception in the exercise. No dependencies are needed.

## What to edit

- [cases.json](../gym/projects/cases.json) contains the four fictional projects. The records include a time, role, report type, message and explanation. Each draft has a path, label, initial value and one value for each plan.
- [replay.py](../gym/projects/replay.py) builds the possible draft changes and an exercise ZIP. The facilitator notes stay separate from the files for the agent.
- [template.html](template.html), [style.css](style.css) and [app.js](app.js) control the shared layout and interactions. [limits.py](../gym/projects/limits.py) supplies the prompts, examples and explanations for `limits.html`. [limits.css](limits.css) styles that page. The [landscape](assets/valley.svg) is a local SVG.
- [threads.py](../gym/projects/threads.py) holds the two-chat exercise and its answer key. [threads.js](threads.js) shows the prompts. [thread-check.js](thread-check.js) compares five one-line text files in the browser and returns fixed labels. No file contents go into the page or the feedback text.
- [build.py](build.py) bundles only named public files. Add new public source files to the list when the layout changes.
- [copilot.json](copilot.json) and [copilot.md](copilot.md) become the manifest and README in `dist/thisone-copilot.zip`. The build puts the same skill files under `skills/thisone/`. To check a published plugin, compare that folder with the release's `thisone/` directory. The `copilot-v0.4.0` tag contains only the unpacked plugin.
- [The project marketplace](../.github/plugin/marketplace.json) pins the plugin to a release tag and a full commit ID. Check that the tag resolves to that commit and that its tree matches the extracted plugin before publishing.

The homepage illustrates intended behavior. The [project exercises](../gym/projects/README.md) let someone try it. The [earlier model results](../gym/RESULTS.md) cover different tasks.

The original code and illustrations use the [MIT License](../LICENSE). The fonts use the SIL Open Font License. See the [DM Sans notice](assets/dm-sans-LICENSE.txt) and [Instrument Serif notice](assets/instrument-serif-LICENSE.txt).
