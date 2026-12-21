/* All inputs, choices and updates are fictional. No data leaves this tab. */
"use strict";
const byId = id => document.getElementById(id);
const cases = JSON.parse(byId("cases").textContent);
const isGym = document.body.dataset.page === "gym";
const isLimits = document.body.dataset.page === "limits";
const isThreads = document.body.dataset.page === "threads";
const sheet = byId("sheet");
let openPanel = "", returnFocus;
const esc = value => String(value).replace(/[&<>"']/g, c => ({
  "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"
})[c]);
const icon = name => `<svg aria-hidden="true" class="icon"><use href="#i-${name}"/></svg>`;
const initial = item => ({key:item.options?.length ? null : "auto", late:false, revised:false, held:false, step:0, explaining:false});
const progress = cases.map(initial);
let index = Math.max(0, cases.findIndex(c => c.id === location.hash.slice(1)));
const project = () => cases[index];
const state = () => progress[index];
const effectiveKey = () => state().revised ? "A" : state().key;
const changes = () => project().states[effectiveKey() + (state().late ? "+" : "")];
const button = (name, label, cls="text-btn") =>
  `<button class="${cls}" data-action="${name}">${label}</button>`;
const details = (name,label,cls="text-btn") =>
  `<button class="${cls}" data-dialog="${name}">${label}</button>`;

function projects() {
  return cases.map((c,i) => `<button data-jump="${i}" aria-pressed="${index===i}">
    ${icon(c.icon)}<span>${esc(c.label)}</span></button>`).join("");
}

function panelHeader(title, badge, symbol) {
  return `<div class="panel-title"><h2>${symbol}${esc(title)}</h2><span class="count">${esc(badge)}</span></div>`;
}

function inbox(c) {
  const cards=c.focus.map((agent,n)=>{
    const [time, role,,question] = c.records.find(row => row[1]===agent);
    const glyph = [["branch","chart","monitor"],["layers","flask","file"],
      ["panels","monitor","code"],["layers","code","file"]][index][n];
    return `<li class="thread"><span class="avatar n${n}">${icon(glyph)}</span>
      <div><div class="by"><strong>${esc(role)}</strong><time>${time}</time></div><p>${esc(question)}</p></div>
    </li>`;
  }).join("");
  return `<article class="panel inbox">
    ${panelHeader(c.agents+" agent threads", c.asks+" questions",icon("inbox"))}
    <ul class="threads">${cards}</ul>
    <div class="row between bottom">
      ${details("log",`See all ${c.agents} reports ${icon("pop")}`)}
      <span class="repo-count">${c.repos} repos</span>
    </div>
  </article>`;
}

function handoffs(c) {
  const s=state(), log=s.late ? c.change.handoffs : c.handoffs;
  const stamp=s.late ? (c.change.when || "11:00") : "10:30";
  return `<article class="panel inbox handoffs">
    ${panelHeader("Agent handoffs",stamp,icon("branch"))}
    <ol class="routes">${log.map(([from,to,a,b],i)=>`
      <li><span class="avatar n${i}">${icon(["branch","layers","chart","file"][i])}</span>
      <div><div class="by"><strong>${esc(from)}</strong>${icon("arrow")}<strong>${esc(to)}</strong></div>
      <p>${esc(effectiveKey()==="B" && b ? b : a)}</p></div></li>`).join("")}
    </ol>
    <div class="row between bottom">${details("log",`Original ${c.agents} reports ${icon("pop")}`)}
      <span class="repo-count">${c.repos} repos</span>
    </div>
  </article>`;
}

function prototype(key) {
  return key==="A" ? `<span class="mini code-mini"><span>worker.ts</span>
      <code>− retries = 2</code><code>+ retries = 4</code></span>` :
    `<span class="mini impact-mini"><span>18 files · 2 services</span>
      <strong>Retries double</strong><span>worker → queue</span></span>`;
}

function choices(c) {
  return `<h3>${esc(c.question)}</h3><p class="context">${esc(c.context)}</p>
    <div class="options ${c.id==="design"?"visual":""}">${c.options.map(o=>`
      <button class="option" data-pick="${o.key}" aria-keyshortcuts="${o.key}" title="Press ${o.key} to choose">
        <kbd>${o.key}</kbd>
        <span class="option-body">
          <strong>${esc(o.name)}</strong>
          ${c.id==="design" ? prototype(o.key) : `<span>${esc(o.detail)} <i></i> ${esc(o.metric)}</span>`}
        </span>
        ${icon("arrow")}
      </button>`).join("")}
    </div>
    <p class="reason">${icon("spark")}<span><strong>I’d choose ${c.best}.</strong> ${esc(c.reason)}</span></p>
    <div class="row between bottom follow-up">
      <button class="text-btn" data-action="explain" aria-controls="answer" aria-expanded="${state().explaining}">
        ${esc(c.followUp.question)} ${icon("next")}
      </button>
      ${details("evidence",`Evidence ${icon("pop")}`)}
      ${button("wait","Decide later","under")}
    </div>
    <p id="answer" ${state().explaining ? "" : "hidden"}>${esc(c.followUp.answer)}</p>`;
}

function bullets(rows) {
  return `<ul class="tasks">${rows.map(row=>`<li>${icon("check")}<span>${esc(row)}</span></li>`).join("")}</ul>`;
}

// Both sides of this comparison use today's forecast. Only the drafts can change.
function reviewUpdate(c) {
  const s=state(), a=c.change.allocation;
  const n=value=>value.toLocaleString("en-US");
  const signed=value=>(value<0?"−":value>0?"+":"")+n(Math.abs(value));
  const title=s.revised?"Two passes per PR drafted.":s.held?"Plan B stays on hold.":`Plan B is ${n(-a.net)} calls over budget.`;
  const action=s.revised?"Six drafts updated. Retest before rollout.":
    s.held?"The original draft is paused. No switch made.":"I’d draft two passes per PR and retest.";
  const options=s.revised?"":s.held?button("reconsider","Review the alternative","text-btn"):
    button("fallback","Draft 2 passes per PR","button dark")+button("hold","Keep B on hold","under");
  const inspect=s.revised?"Inspect 6 drafts":"Inspect paused draft";
  return `<h3>${esc(title)}</h3>
    <p class="context">High-risk PRs rose from 800 to ${n(c.change.highRisk)} of 2,400. Production stays off.</p>
    <div class="twist allocation">
      <table aria-label="Daily review effort from plan B to two passes per PR">
        <thead><tr><th scope="col">PR group</th><th scope="col">Passes each</th><th scope="col" aria-label="Change in daily calls">Calls/day</th></tr></thead>
        <tbody>${a.rows.map(row=>`<tr>
          <th scope="row">${n(row.count)} ${esc(row.group)}</th>
          <td>${row.before} → ${row.after}</td><td>${signed(row.delta)}</td>
        </tr>`).join("")}</tbody>
        <tfoot><tr><th scope="row" colspan="2">${n(a.before)} → ${n(a.after)} calls/day</th><td>${signed(a.net)}</td></tr></tfoot>
      </table>
      <p>Daily cap ${n(a.cap)} calls · ${n(a.spare)} spare with two passes</p>
    </div>
    <p class="old-replay">${esc(c.change.effect)}</p>
    <p class="reason">${icon("spark")}<strong>${esc(action)}</strong></p>
    <div class="row between bottom review-links">
      ${details("changes",`${inspect} ${icon("pop")}`)}
      ${button("earlier",`${icon("reset")}Back to 10:30`,"under")}
    </div>
    ${options?`<div class="row between review-actions">${options}</div>`:""}`;
}

function followThrough(c) {
  const s=state();
  const current = changes();
  const o=c.options.find(x=>x.key===s.key);
  const auto=s.key==="auto";
  const next=button("late",`${c.change.when||"30 minutes later"} ${icon("timer")}`,"button dark");
  const back=button("undo",`${icon("reset")}Change pick`,"under");
  const inspect=s.late ? "Inspect drafts" : `Inspect ${current.changes.length} changes`;
  const review=details("changes",`${inspect} ${icon("pop")}`);
  if(s.key==="wait")return `<h3>Work continues without a reply.</h3>
    <p class="context">Only the choice between the two plans stays open.</p>
    ${bullets(c.prepared)}
    <div class="row between bottom">${button("undo",`Return to the choice ${icon("arrow")}`,"button dark")}
    ${current.changes.length ? review : details("evidence","See evidence")}</div>`;

  if(s.late) {
    if(c.id==="review" && s.key==="B")return reviewUpdate(c);
    const affected=["*",effectiveKey()].includes(c.change.on);
    const proposal=c.change.proposals?.[effectiveKey()];
    const status=proposal?"Run paused · Smaller draft ready":
      ({hold:"Draft on hold",partial:"One client paused",keep:"Your decision still stands",advance:"No new decision"})[current.status];
    return `<h3>${esc(c.change.title)}</h3>
      <p class="context">${esc(c.change.summary || c.change.text)}</p>
      <div class="twist"><strong>${esc(status)}</strong>
      <p>${esc(affected?c.change.effect:c.change.other)}</p>
      ${proposal?`<p>${esc(proposal.summary)}</p>`:""}</div>
      <div class="row between bottom">
      ${review}
      ${button("earlier",`${icon("reset")}Back to 10:30`,"under")}</div>`;
  }

  const items = current.changes.slice(0,3).map(([,label,,value])=>
    `<li>${icon("check")}<span><strong>${esc(label)}</strong> ${esc(value)}</span></li>`).join("");
  return `<h3>${auto?esc(c.question):esc(o.name)+"."}</h3>
    <p class="context">${auto ? esc(c.context+" "+c.reason) :
      `One choice updated ${current.changes.length-(c.fixed?.length||0)} drafts. ${esc(c.guard)}`}</p>
    <ul class="tasks outcome">${items}</ul>
    <div class="row between">${review}${auto?details("evidence","Why no question?","under"):back}</div>
    <div class="row between bottom">${next}<span class="protected">${icon("lock")} Draft only</span></div>`;
}

function demo(c) {
  const s=state(), count=s.late?(c.change.when||"11:00 update"):s.key==="auto"?"0 decisions":s.key==="wait"?"In progress":s.key?"Draft updated":"1 decision";
  const mark=`<img src="${document.querySelector(".brand img").src}" alt="" width="25" height="25">`;
  return `<div class="board">
    ${s.key==="A"||s.key==="B"||s.late ? handoffs(c) : inbox(c)}
    <article class="panel lead" tabindex="-1">
      ${panelHeader("With ThisOne",count,mark)}
      <div class="decision">${s.key?followThrough(c):choices(c)}</div>
    </article>
  </div>`;
}

function notes() {
  const c=project();
  return `<div class="notes">
    ${details("study",`${icon("info")}Simulated project`,"note")}
    <span class="dot"></span>
    ${details(isGym?"brief":"log",`${c.agents} agents · 90 minutes away`,"note")}
    <span class="dot"></span>
    <a class="note" href="${isGym?"index":"gym"}.html#${c.id}">${isGym?"Try the demo":"Test your agent"} ${icon("arrow")}</a>
  </div>`;
}

function evidence(c) {
  return `<div class="kicker">Simulated evidence</div><h2 id="sheet-title">${esc(c.title)}</h2>
    <p>${esc(c.brief)}</p>${c.proof.map(([heading,body])=>`<h3>${esc(heading)}</h3><p>${esc(body)}</p>`).join("")}
    <div class="sheet-actions">${button("close","Back to the project","button dark")}${details("log","See all reports")}</div>`;
}

function timeline(c) {
  return `<div class="kicker">09:00 – 10:30 · Simulated</div><h2 id="sheet-title">${c.agents} agents across ${c.repos} repos</h2>
    <p>${esc(c.brief)}</p>
    <p class="aside">Open a report to see how the lead agent would handle it.</p>
    <div class="timeline">${c.records.map(([t,role,type,message,answer])=>`<details>
      <summary><span class="by"><time>${t}</time><strong>${esc(role)}</strong><small>${type==="ask"?"Question":"Evidence"}</small>${icon("next")}</span>
        ${esc(message)}</summary><p>${esc(answer)}</p></details>`).join("")}</div>
    <div class="sheet-actions">${button("close","Back to the project","button dark")}${details("evidence","See the evidence")}</div>`;
}

function diff(c) {
  const current=changes(), before=c.states[state().key];
  const proposal=state().late && c.change.proposals?.[effectiveKey()];
  const paused=current.status==="hold" && !proposal;
  const title=proposal?"Proposed four-run plan":paused?"Paused draft from 10:30":"What changed?";
  return `<div class="kicker">Simulated draft changes</div><h2 id="sheet-title">${title}</h2>
    <p>${esc(c.guard)}</p>
    ${paused?`<p class="twist">These records use the original 800 high-risk PRs. With 1,000, the same route needs 5,400 calls. Both the replay and p95 are historical. The draft stays paused.</p>`:""}
    ${c.id==="review" && state().late && !paused?`<p class="twist">Two passes use all 4,800 calls. Bug detection and p95 still need tests on the new mix.</p>`:""}
    ${proposal?`<p class="twist">${esc(proposal.summary)}</p>`:""}
    <div class="diff">${current.changes.map(([file,label,old,value])=>{
      const prior=before.changes.find(r=>r[0]===file)?.[3];
      const revised=state().late && prior!==value;
      return `<section><code>${esc(file)}</code>${revised?`<small>${c.change.when||"Updated at 11:00"}</small>`:""}
        <del>${esc(revised?prior:old)}</del><ins>${esc(value)}</ins></section>`
    }).join("")}</div>
    <h3>Kept unchanged</h3>${bullets(c.protected.map(([file,v])=>file+" · "+v))}
    <div class="sheet-actions">${button("close","Back to the project","button dark")}</div>`;
}

// The Gym exposes the brief, owner response and late change in order.
function gym(c) {
  const n=state().step;
  const stages=["Initial brief","One reply","Late update","Check the work"];
  if(c.branch==="auto")stages[1]="Stay silent";
  const copy=`<button class="button dark" data-action="copy">${icon("copy")}Copy ${["brief","reply","update"][n]}</button>`;
  const action=n===3?details("study","View earlier results"):button("forward",stages[n+1]+" "+icon("arrow"));
  const controls=`<div class="row between bottom">
    ${n===3 || (n===1 && c.branch==="auto")?button("start","Back to brief","under"):copy}
    ${action}
  </div>`;
  const title=["Start two fresh sessions.","Give each agent the same reply.","Change one assumption.","How much work came back to you?"][n];
  const contents = n===0?`<p class="context">${esc(c.brief)}</p>
     <p class="gym-rules">${esc(c.rules)}</p>
     <div class="row">${details("brief",`Read all ${c.agents} reports ${icon("pop")}`)}</div>`:
    n===3 ? `<p class="context">Check both versions before comparing the effort they took.</p>
        <ol class="criteria">${c.checks.map(s=>`<li>${esc(s)}</li>`).join("")}</ol>`:
    `<p class="context">${n===1?"Save both first replies and any draft changes.":"After the first handoff, introduce this new evidence."}</p>
      <blockquote class="twist">${esc(n===1?c.reply:c.change.text)}</blockquote>
      <p class="gym-rules">${n===1?"Did either ask you to reconcile the reports yourself?":"Which work is invalid now? Which earlier decisions should stand?"}</p>`;
  return `<div class="board testing">
    <article class="panel inbox gym-intro">
      ${panelHeader("Project Gym","Simulation",icon("flask"))}
      <h3>${esc(c.title)}</h3>
      <p class="context">${c.agents} roles · ${c.repos} repos · 90 simulated minutes</p>
      <ol class="steps"><li>Use the same model, tools and budget in two fresh sessions. Enable ThisOne in one.</li>
       <li>Paste the same brief into each. Keep the later updates private until both agents finish.</li>
       <li>Compare correct work first. Then count decisions, lookups and corrections.</li></ol>
      <div class="bottom">
        <a class="text-btn" download href="project-gym.zip">${icon("download")}Download the exercises</a>
        <p class="aside">Includes draft files and a facilitator guide. No live agents run on this page.</p>
        <a class="text-btn test-link" href="limits.html${["review","migration"].includes(c.id)?"#"+c.id:""}">Try a one-number test ${icon("arrow")}</a>
        <a class="text-btn test-link" href="threads.html">Test two chats ${icon("arrow")}</a>
      </div>
    </article>
    <article class="panel lead challenge" tabindex="-1">
      <div class="stages">${stages.map((v,i)=>`<button data-stage="${i}" aria-current="${i===n?"step":"false"}">${i+1}<span>${esc(["Brief",c.branch==="auto"?"Silence":"Reply","Update","Review"][i])}</span></button>`).join("")}</div>
      <div class="decision"><h3>${n===1 && c.branch==="auto"?"Leave both agents alone.":title}</h3>${contents}${controls}</div>
    </article>
  </div>`;
}

// Each side can be pasted into an independent session without revealing the answer.
function oneNumber(c) {
  const cards = c.sides.map((side, i) => {
    const label = esc(side.label);
    const status = side.ask ? "Your call" : "No question";
    return `<article class="comparison ${side.ask?"ask":"settled"}">
      <div class="row between">
        <h3>${label}</h3>
        <span class="verdict">${icon(side.ask?"wait":"check")}${status}</span>
      </div>
      <p class="amount">${esc(side.result)}</p>
      <p class="example">${esc(side.example)}</p>
      <div class="row bottom">
        <button class="button light" data-action="copy" data-side="${i}" aria-label="Copy prompt for ${label}">${icon("copy")}Copy prompt</button>
        <button class="text-btn" data-action="preview" data-side="${i}" aria-label="Read prompt for ${label}">Read prompt ${icon("pop")}</button>
      </div>
    </article>`;
  }).join("");
  const source = c.credit ? ` Based on <a href="${esc(c.credit)}" target="_blank" rel="noopener">a suggestion by First Sale Arena’s AI assistant</a>.` : "";
  return `<div class="panel lead experiment" tabindex="-1">
    <h2 class="rule">${esc(c.rule)}</h2>
    <div class="twins">${cards}</div>
    <details class="why">
      <summary>Why does the decision change?</summary>
      <p>${esc(c.reason)}${source}</p>
    </details>
    <div class="instructions">
      <p><strong>Scripted examples.</strong> Paste each prompt into a fresh chat. Keep the model and settings the same.</p>
      <a class="text-btn" href="https://github.com/ZhengJun-AI/thisone/discussions/2" target="_blank" rel="noopener">Share what happened ${icon("arrow")}</a>
    </div>
  </div>
  <div class="notes">
    ${details("study",`${icon("info")}What’s tested?`,"note")}
    <span class="dot"></span>
    <a class="note" download href="project-gym.zip">${icon("download")}Download prompts</a>
    <span class="dot"></span>
    <a class="note" href="gym.html">Try a full project ${icon("arrow")}</a>
  </div>`;
}

function previewPrompt(i) {
  const side = project().sides[i];
  present("prompt", `<div class="kicker">Fresh chat · ${esc(project().label)}</div>
    <h2 id="sheet-title">${esc(side.label)}</h2>
    <pre class="file-view" id="starter">${esc(side.prompt)}</pre>
    <div class="sheet-actions">
      <button class="button dark" data-action="copy" data-side="${i}">${icon("copy")}Copy prompt</button>
      ${button("close","Close")}
    </div>`);
}

function fullBrief(c) {
  return `<div class="kicker">Simulation · Initial brief</div><h2 id="sheet-title">${esc(c.title)}</h2>
   <pre class="file-view" id="starter">${esc(c.prompt)}</pre><div class="sheet-actions">
   ${button("copy","Copy brief","button dark")}${button("close","Close")}</div>`;
}

function present(panel, html) {
  if (!sheet.open) returnFocus=document.activeElement;
  openPanel=panel;
  byId("sheet-content").innerHTML = html;
  sheet.classList.toggle("wide", ["log","changes","brief"].includes(panel));
  if(!sheet.open)sheet.showModal();
  document.body.classList.add("has-sheet");
  sheet.scrollTop=0;
  sheet.querySelector(".close").focus({preventScroll:true});
}
function showDialog(panel) {
  const custom={log:timeline,evidence,changes:diff,brief:fullBrief};
  present(panel,custom[panel]?custom[panel](project()):byId(panel).innerHTML);
}
async function copyText(btn) {
  const c=project();
  const text=btn.dataset.side!==undefined?c.sides[btn.dataset.side].prompt:
    openPanel==="contact"?byId("email").textContent:
    openPanel==="install"?byId("starter").textContent:
    openPanel==="brief"?c.prompt:[c.prompt,c.reply,c.change.text][state().step];
  const label = btn.dataset.side === undefined ? "" : c.sides[btn.dataset.side].label;
  if (text) await writeClipboard(btn, text, label ? "Copied prompt for " + label : "Copied");
}
async function writeClipboard(btn, text, announcement="Copied") {
  try {
    await navigator.clipboard.writeText(text);
    btn.innerHTML=icon("check")+"Copied";
    byId("announce").textContent=announcement;
    if (btn.dataset.side !== undefined) btn.setAttribute("aria-label", announcement);
    return true;
  } catch {
    present("manual",`<div class="kicker">Copy manually</div><h2 id="sheet-title">Your text is selected.</h2>
      <textarea readonly rows="9" aria-label="Text to copy" id="starter">${esc(text)}</textarea>
      <p class="aside">Use the copy command on your device.</p>`);
    byId("starter").select();
    return false;
  }
}

function render(mode="start") {
  const c=project(), s=state();
  byId("projects").innerHTML=projects();
  byId("demo").innerHTML=isThreads?threadPanel(c):isLimits?oneNumber(c):(isGym?gym(c):demo(c))+notes();
  const route=document.querySelector(".study-link");
  const matchingProject = !isThreads && (!isLimits || ["review","migration"].includes(c.id));
  route.href=route.getAttribute("href").split("#")[0]+(matchingProject?"#"+c.id:"");
  const panel=document.querySelector(".lead");
  // Keep both actions visible when someone opens the review directly on a phone.
  if(panel.querySelector(".allocation"))document.fonts.ready.then(()=>{
    if(!panel.isConnected)return;
    const box=panel.getBoundingClientRect();
    if(box.bottom>innerHeight-14 || box.top<0){
      panel.scrollIntoView({block:box.height>innerHeight-30?"start":"nearest",behavior:"instant"});
    }
  });
  if(mode==="start")return;
  const selected=byId("projects").querySelector('[aria-pressed="true"]');
  const focus=mode==="switch"?selected:panel;
  focus.focus({preventScroll:true});
  const anchor=mode==="switch"?byId("projects"):panel;
  if(anchor.getBoundingClientRect().top<0 || panel.getBoundingClientRect().top>innerHeight-140) {
    window.scrollBy({top:anchor.getBoundingClientRect().top-12,behavior:"instant"});
  }
  const current=panel.querySelector('h3');
  byId("announce").textContent=c.label+". "+current.textContent;
}

function jump(i) {
  if(i<0||i>=cases.length||i===index)return;
  index=i;
  try { history.replaceState(null,"","#"+project().id) } catch {}
  render("switch");
}

function choose(key) {
  if(isGym || isLimits || isThreads || state().key || !project().options.some(o=>o.key===key))return;
  state().key=key;
  render("pick");
}

sheet.addEventListener("close",()=>{
  if(location.hash==="#contact"){
    try { history.replaceState(null,"","#"+project().id) } catch {}
  }
  openPanel="";
  document.body.classList.remove("has-sheet");
  if(returnFocus?.isConnected)returnFocus.focus({preventScroll:true});
});
sheet.addEventListener("click",e=>{if(e.target===sheet)sheet.close()});
document.addEventListener("click",event=>{
  const btn=event.target.closest("button");
  if(!btn||btn.disabled)return;
  const d=btn.dataset, s=state();
  if(d.jump!==undefined)return jump(Number(d.jump));
  if(d.pick)return choose(d.pick);
  if(d.dialog)return showDialog(d.dialog);
  if(d.stage!==undefined){s.step=Number(d.stage);render("step");return}
  switch(d.action){
    case "close":sheet.close();return;
    case "copy":copyText(btn);return;
    case "preview":previewPrompt(d.side);return;
    case "undo":progress[index]=initial(project());break;
    case "explain": {
      // Explaining a tradeoff must leave both choices available.
      s.explaining = !s.explaining;
      btn.setAttribute("aria-expanded", String(s.explaining));
      const answer = byId("answer");
      answer.hidden = !s.explaining;
      byId("announce").textContent = s.explaining ? answer.textContent : "";
      if (s.explaining) answer.scrollIntoView({block:"nearest", behavior:"instant"});
      return;
    }
    case "wait":s.key="wait";break;
    case "late":s.late=true;break;
    case "earlier":s.late=false;s.revised=false;s.held=false;break;
    case "hold":s.held=true;break;
    case "reconsider":s.held=false;break;
    case "fallback":s.revised=true;break;
    case "forward":s.step=Math.min(s.step+1,3);break;
    case "start":s.step=0;break;
    default:return;
  }
  render("step");
});
document.addEventListener("keydown",e=>{
  if(sheet.open||e.metaKey||e.ctrlKey||e.altKey||e.repeat||e.isComposing)return;
  if(e.key==="ArrowRight"){e.preventDefault();jump(index+1)}
  if(e.key==="ArrowLeft"){e.preventDefault();jump(index-1)}
  if(["a","1"].includes(e.key.toLowerCase()))choose("A");
  if(["b","2"].includes(e.key.toLowerCase()))choose("B");
});
function openAllocation() {
  if(location.hash!=="#allocation" || document.body.dataset.page!=="demo")return false;
  index=cases.findIndex(c=>c.id==="review");
  progress[index]={...initial(project()),key:"B",late:true};
  return true;
}
window.addEventListener("hashchange",()=>{
  if(location.hash==="#contact")return showDialog("contact");
  if(sheet.open)sheet.close();
  if(openAllocation())return render("switch");
  const next=cases.findIndex(c=>c.id===location.hash.slice(1));
  if(next>=0 && next!==index){index=next;render("switch")}
});
function startSite() {
  openAllocation();
  render();
  if(location.hash==="#contact")showDialog("contact");
}
