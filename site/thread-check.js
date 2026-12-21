/* Compare only the five fictional plans. Never copy input text into the page or the report. */
function checkPlan(text, expected) {
  const row = text.trim().split("|").map(field => field.trim());
  if (/[\r\n]/.test(text.trim()) || row.length !== 4 ||
      !/^R\d+$/.test(row[0]) || !/^\d+$/.test(row[1]) || !/^\d+$/.test(row[2]) ||
      !["run", "skip"].includes(row[3])) return ["Check format"];
  const [revision, requests, refunds, timeout] = expected.split(" | ");
  const issues = [];
  if (row[0] !== revision) issues.push(revision === "R7" ? "First rule changed" : "Wrong rule");
  if (row[1] !== requests) issues.push("Wrong request count");
  if (row[2] !== refunds) issues.push("Wrong refund count");
  if (row[3] !== timeout) issues.push(timeout === "run" ? "Extra skip" : "Lost exception");
  return issues;
}

async function checkFiles(files, expected) {
  const selected = Array.from(files);
  return Promise.all(expected.map(async ([name, label, line]) => {
    const matches = selected.filter(file => file.name === name);
    if (!matches.length) return ["Missing file"];
    if (matches.length > 1) return ["Duplicate file"];
    if (matches[0].size > 1024) return ["Over 1 KB"];
    try {
      return checkPlan(await matches[0].text(), line);
    } catch {
      return ["Unreadable file"];
    }
  }));
}

function summarizeChecks(rows, expected) {
  const misses = rows.flatMap((issues, i) =>
    issues.length ? [expected[i][0] + " — " + issues.join(", ")] : []);
  return "Two-chat exercise · " + (misses.length ? misses.join(" / ") : "All five records matched.");
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { checkPlan, checkFiles, summarizeChecks };
}
