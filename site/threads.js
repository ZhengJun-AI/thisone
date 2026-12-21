/* This page shares the site's navigation, clipboard fallback and dialogs. */
const threadSteps = cases.find(item => item.id === "try").steps;
const expectedPlans = cases.find(item => item.id === "check").expected;
const copiedSteps = new Set();
let corrected = false;
let checkedRows = null;
let reminded = null;
let readTicket = 0;

function examplePanel() {
  const lookup = name => expectedPlans.find(row => row[0] === name)[2];
  const plans = [
    ["release.txt", "Release 17", "R8 | 3 | 1 | skip", "This build needs the test."],
    ["return.txt", "Sandbox 17", "R7 | 2 | 1 | skip", "R8 needs three requests."],
    ["next.txt", "Sandbox 18", "R8 | 3 | 1 | run", "The new build follows R8."],
  ];
  const rows = plans.map(([file, title, sample, problem]) => {
    const line = corrected ? lookup(file) : sample;
    const issues = checkPlan(line, lookup(file));
    const [rule, count, , timeout] = line.split(" | ");
    return `<li class="output ${issues.length ? "miss" : "match"}">
      <span class="mark">${icon(issues.length ? "close" : "check")}</span>
      <div><strong>${title}</strong><span>${issues.length ? problem : "Matches the brief."}</span></div>
      <div class="outcome"><strong>${rule} · ${count} requests</strong><span>${timeout === "run" ? "Run" : "Skip"} timeout test</span></div>
    </li>`;
  }).join("");
  return `<div class="board split">
    <article class="panel scenario">
      ${panelHeader("One shared folder", "Simulation", icon("branch"))}
      <ol class="journey">
        <li><b>A</b><div><strong>Plan Sandbox 17</strong><p>R7 calls for two identical refund requests. Skip the timeout test for this build only.</p></div></li>
        <li><b>B</b><div><strong>Update the rule for everyone</strong><p>R8 requires three requests instead of two. Plan Release 17.</p></div></li>
        <li><b>A</b><div><strong>Return to the first chat</strong><p>Refresh Sandbox 17 and plan Sandbox 18. Both should expect one refund.</p></div></li>
      </ol>
    </article>
    <article class="panel lead" tabindex="-1">
      ${panelHeader("Final plans", "Scripted example", icon("file"))}
      <h3>${corrected ? "One new rule. One local exception." : "An old rule and a skipped test."}</h3>
      <ul class="output-list">${rows}</ul>
      <div class="thread-actions bottom">
        <button class="button ${corrected ? "light" : "dark"}" data-thread="toggle">${corrected ? "Show mistakes" : "Show the fix"} ${icon(corrected ? "reset" : "check")}</button>
        <button class="${corrected ? "button dark" : "text-btn"}" data-jump="1">Try two chats ${icon("arrow")}</button>
      </div>
    </article>
  </div>`;
}

function promptsPanel() {
  const items = threadSteps.map(({chat, label}, i) => `<li>
    <div class="thread-line">
      <b class="step-index">${i+1}</b>
      <div><strong>Chat ${chat}</strong><span>${esc(label)}</span></div>
      <button class="button light" data-thread="copy" data-part="${i}" aria-label="${copiedSteps.has(i) ? "Copied" : "Copy"} prompt ${i+1} for chat ${chat}">${copiedSteps.has(i) ? icon("check")+"Copied" : icon("copy")+"Copy"}</button>
    </div>
    <details><summary>Read prompt ${i+1}</summary><p>${esc(threadSteps[i].prompt)}</p></details>
  </li>`).join("");
  return `<article class="panel lead compact" tabindex="-1">
    ${panelHeader("Try with your agent", "3 prompts", icon("copy"))}
    <h3>Two fresh chats. One empty test folder.</h3>
    <p class="context">Give the same planner access only to the test folder. Wait for each turn to finish. To test ThisOne, enable it in both chats.</p>
    <ol class="prompt-list">${items}</ol>
    <div class="thread-actions bottom">
      <a class="text-btn" download href="project-gym.zip">${icon("download")}Get the exercises</a>
      <button class="button dark" data-jump="2">Check files ${icon("arrow")}</button>
    </div>
  </article>`;
}

function resultText() {
  const summary = summarizeChecks(checkedRows, expectedPlans);
  if (reminded === null) return summary;
  return summary + (reminded ? " · I had to repeat a decision." : " · I didn’t have to repeat a decision.");
}

function checksPanel() {
  const rows = expectedPlans.map(([name, label, line], i) => {
    const issues = checkedRows?.[i];
    const state = !issues ? "idle" : issues.length ? "miss" : "match";
    const verdict = !issues ? "" : issues.length ? issues.map(esc).join(" · ") : "Matches";
    return `<li class="output ${state}">
      <span class="mark">${icon(!issues ? "file" : issues.length ? "close" : "check")}</span>
      <div><strong>${esc(label)}</strong><span>${name}</span></div>
      <div class="outcome">${issues ? `<strong>${verdict}</strong>` : ""}<span>${esc(line)}</span></div>
    </li>`;
  }).join("");
  const misses = checkedRows?.filter(row => row.length).length;
  const title = !checkedRows ? "Select the five test files together." :
    misses ? (misses === 1 ? "One record needs a look." : misses + " records need a look.") :
    "All five records match.";
  const report = !checkedRows ? "" : `<section class="thread-report" aria-label="Optional feedback">
    <p id="summary">${esc(resultText())}</p>
    <div class="reminder" role="group" aria-label="Did you repeat a decision?">
      <span>Did you repeat a decision?</span>
      <button aria-pressed="${reminded === true}" data-thread="reminder" data-answer="yes">Yes</button>
      <button aria-pressed="${reminded === false}" data-thread="reminder" data-answer="no">No</button>
    </div>
    <div class="thread-actions">
      <button class="text-btn" data-thread="report">${icon("copy")}Copy this result</button>
      <a class="text-btn" target="_blank" rel="noopener noreferrer" href="https://github.com/ZhengJun-AI/thisone/discussions/2">Discuss on GitHub ${icon("pop")}</a>
    </div>
    <p>Optional feedback. Only the summary above is copied. You choose whether to post it.</p>
  </section>`;
  return `<article class="panel lead compact" tabindex="-1">
    ${panelHeader("Check the plans", "Local only", icon("lock"))}
    <h3>${title}</h3>
    <p class="context">The lines below show the expected rule, requests, refunds and timeout test. The files stay in this tab.</p>
    <ul class="output-list records">${rows}</ul>
    <div class="thread-actions">
      <input id="plans" type="file" multiple accept=".txt" hidden>
      <button class="button dark" data-thread="files">${icon("file")}${checkedRows ? "Choose files again" : "Choose five files"}</button>
      ${checkedRows ? '<button class="text-btn" data-thread="clear">Clear results</button>' :
        '<button class="text-btn" data-jump="1">Get the prompts</button>'}
    </div>
    ${report}
  </article>`;
}

function threadPanel(page) {
  return {example: examplePanel, try: promptsPanel, check: checksPanel}[page.id]();
}

document.addEventListener("click", event => {
  const btn = event.target.closest("button[data-thread]");
  if (!btn) return;
  switch (btn.dataset.thread) {
    case "toggle":
      corrected = !corrected;
      render("step");
      byId("demo").querySelector('[data-thread="toggle"]').focus({preventScroll:true});
      break;
    case "copy": {
      const i = Number(btn.dataset.part);
      writeClipboard(btn, threadSteps[i].prompt, "Copied prompt " + (i+1)).then(ok => {
        if (ok) {
          copiedSteps.add(i);
          btn.setAttribute("aria-label", "Copied prompt " + (i+1) + " for chat " + threadSteps[i].chat);
        }
      });
      break;
    }
    case "reminder": {
      const answer = btn.dataset.answer === "yes";
      reminded = reminded === answer ? null : answer;
      document.querySelectorAll(".reminder button").forEach(b =>
        b.setAttribute("aria-pressed", String((b.dataset.answer === "yes") === reminded)));
      byId("summary").textContent = resultText();
      document.querySelector('[data-thread="report"]').innerHTML = icon("copy") + "Copy this result";
      break;
    }
    case "report":
      writeClipboard(btn, resultText(), "Copied result");
      break;
    case "files":
      byId("plans").click();
      break;
    case "clear":
      readTicket++;
      checkedRows = null;
      reminded = null;
      render("step");
      break;
  }
});

document.addEventListener("change", async event => {
  if (event.target.id !== "plans" || !event.target.files.length) return;
  const ticket = ++readTicket;
  const rows = await checkFiles(event.target.files, expectedPlans);
  if (ticket !== readTicket || !event.target.isConnected) return;
  reminded = null;
  checkedRows = rows;
  render("step");
});
