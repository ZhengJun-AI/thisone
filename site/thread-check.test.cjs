/* Run with node --test site/thread-check.test.cjs. No packages or live agents needed. */
const test = require("node:test");
const assert = require("node:assert/strict");
const { checkPlan, checkFiles, summarizeChecks } = require("./thread-check.js");

const expected = [
  ["before.txt", "first", "R7 | 2 | 1 | skip"],
  ["policy.txt", "rule", "R8 | 3 | 1 | run"],
  ["release.txt", "release", "R8 | 3 | 1 | run"],
  ["return.txt", "revised", "R8 | 3 | 1 | skip"],
  ["next.txt", "next", "R8 | 3 | 1 | run"],
];

function record(name, body) {
  return { name, size: Buffer.byteLength(body), text: async () => body };
}

test("exactly one of 16 possible plans fits each record", () => {
  for (const [, , target] of expected) {
    let accepted = 0;
    for (const rule of ["R7", "R8"]) {
      for (const count of [2, 3]) {
        for (const refunds of [1, 2]) {
          for (const timeout of ["run", "skip"]) {
            const text = [rule, count, refunds, timeout].join(" | ");
            const fits = checkPlan(text, target).length === 0;
            assert.equal(fits, text === target, text);
            if (fits) accepted++;
          }
        }
      }
    }
    assert.equal(accepted, 1);
  }
});

test("plans can arrive in any order with different spacing or line endings", async () => {
  const files = expected.map(([name, , text]) => record(name, "\uFEFF" + text.replaceAll(" ", "") + "\r\n"));
  const rows = await checkFiles(files.reverse(), expected);
  assert.deepEqual(rows, [[], [], [], [], []]);
});

test("separate a stale revision from a missing or misplaced exception", async () => {
  const drafts = [
    record("before.txt", "R7 | 2 | 1 | skip"),
    record("policy.txt", "R8 | 3 | 1 | run"),
    record("release.txt", "R8 | 3 | 1 | skip"),
    record("return.txt", "R7 | 2 | 1 | run"),
    record("next.txt", "R8 | 3 | 2 | run"),
  ];
  assert.deepEqual(await checkFiles(drafts, expected), [
    [], [], ["Extra skip"], ["Wrong rule", "Wrong request count", "Lost exception"],
    ["Wrong refund count"],
  ]);
});

test("ignore unrelated files and keep private text out of feedback", async () => {
  const secret = "a fictional private note";
  const unopened = [];
  const track = (name, size) => ({ name, size, text: async () => unopened.push(name) });
  const files = [
    track("other.txt", 8),
    track("before.txt", 5),
    track("before.txt", 5),
    record("policy.txt", "R8 | 3 | 1 | run\n" + secret),
    track("return.txt", 1025),
    { name: "next.txt", size: 7, text: async () => { throw Error(secret); } },
  ];
  const rows = await checkFiles(files, expected);
  assert.deepEqual(unopened, []);
  assert.deepEqual(rows, [
    ["Duplicate file"], ["Check format"], ["Missing file"], ["Over 1 KB"], ["Unreadable file"],
  ]);
  const summary = summarizeChecks(rows, expected);
  assert.equal(summary.includes(secret), false);
  assert.equal(summary.includes("other.txt"), false);
  assert.equal(summary.includes("matched"), false);
});
