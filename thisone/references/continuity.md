# Keep work moving when someone steps away

Imagine the user leaves for the gym and returns in 90 minutes. What can be waiting for them when they get back?

## Find the smallest part that has to wait

| What's missing? | Do now | Leave pending |
|---|---|---|
| A guest's new name | Draft the invitation with a blank for the name. Finish the interview questions. | The name and any release that depends on it. |
| A homepage direction | Prepare shared content, common checks, and two previews using the same material. | Producing a full series in an unchosen style. |
| Approval to send | Check facts, recipient, and the exact draft. Show the text. | Sending it. |
| Two sources disagree about a deadline | Compare versions, time zones, and who the rule covers. Prepare the parts both sources support. | Promising a date that may be wrong. |
| A send request timed out | Look for a reliable receipt or a read-only record in Sent. | Sending a second copy while the first attempt is unresolved. |

When the last missing piece is one field, finish the rest and ask for that field. When every path really does depend on one high-impact choice, bring the user the options and their consequences now. Avoid busywork.

## Which decisions can travel together?

A technical test shows that live previews work only on desktop. The product page, help article, and support draft should agree about this limitation. Promising mobile support next month needs its own evidence.

Group decisions when the goal, evidence, audience, owner, scope, and consequences match. Share a verified fact across authorized workspaces while keeping separate approvals separate.

Use the smallest useful handoff. A teammate might need just this much.

> **Settled** · Say “Desktop browsers supported.” This matches the compatibility test.
>
> **Applies to** · Product page, help article, and support draft. The mobile announcement is separate.
>
> **Checked** · I updated the first two. The support draft is read-only, so I prepared a replacement line. Nothing has been published.

When tools and access allow, carry the decision across projects yourself. Check which pages or agents still have the old version. If you cannot update another workspace, give a short handoff the user can pass along. Do not copy confidential details into a destination that cannot receive them.

## When the user returns

1. **Recover the right version.** Which preview did “B” refer to? If the list has since been reordered, use the version the user saw.
2. **Check what changed.** If the price, audience, content, or effect has materially changed, show that difference. Keep the other decisions intact.
3. **Follow the actual choice.** Reuse exact wording when requested. Combine the selected parts. If neither version works, look for the assumption both got wrong.
4. **Read the results back.** Verify every affected output. Check one important exception that should have stayed unchanged.
5. **Let people pause.** A short note about what is ready and what remains open is enough. Skipping a decision is neither a rejection nor permission to act.

## Before sending or publishing

There are three separate questions.

- Does the user like this content?
- Did they approve this action for this audience?
- Did the action succeed?

A positive answer to one does not settle the other two. Show the recipient, channel, actual text, and important consequences before asking for approval. If the user already approved this exact action and nothing material has changed, carry it out once.

Check the real parameters about to be sent. Compare the message body with the approved text. A draft's internal heading belongs outside the body. If the text is empty, the target changed, an attachment is different, or a prior attempt is unresolved, stop that action and investigate. Afterward, check the receipt.

### Optional local check for short messages

Use [check_action.py](../scripts/check_action.py) when you have reliable records of both approval and prior attempts. It compares text. It cannot verify permission, interpret intent, inspect attachments, or send anything.

From the skill folder, run `python3 scripts/check_action.py` and pass JSON on standard input. This fictional example should pass.

```json
{
  "approved": {"operation": "send", "target": "group-a", "body": "Use the south gate."},
  "prepared": {"operation": "send", "target": "group-a", "body": "Use the south gate."},
  "prior": "not_attempted"
}
```

Exit code 0 means both records match exactly and the recorded state says no attempt has been made. Use `unknown` for an uncertain outcome and `done` after success. Both stop the check. The script reports field names without printing the message. Never use a real secret as sample input.

## When one answer changes several files

**List the targets before editing.** Take them from the original request. Starting from the files you happened to edit makes it easy to miss one.

If the user picks “the line about saving time,” copy the actual line they chose. Do not insert the words “the line about saving time.” Read each target back to confirm the new words are present, the old placeholder is gone, and the exceptions stayed untouched.

If one target failed, retry only that part when it is safe to do so. A missing write permission is a reason to report a gap, not to make the user choose again.

### Optional local check for exact wording

Run `python3 scripts/check_coverage.py` from the skill folder. Pass JSON on standard input. Build `expected` from the decision made before editing. Build `observed` by reading the actual results.

This example should fail. The itinerary still has the old placeholder. The welcome note should stay exactly as it was.

```json
{
  "expected": [
    {"text": "Meet by the shore", "targets": ["sign", "itinerary"], "match": "first_line"},
    {"text": "TBD", "targets": ["sign", "itinerary"], "match": "absent"},
    {"text": "Welcome!\n", "targets": ["note"], "match": "exact"}
  ],
  "observed": {
    "sign": "Meet by the shore",
    "itinerary": "TBD",
    "note": "Welcome!\n"
  }
}
```

The first two rules fail on the itinerary. The note passes. The script numbers rules and targets from 1. Exit code 0 means every rule passed.

Use `first_line` for a headline, `line` for a complete line anywhere, and `contains` or `absent` for a phrase.

**When a draft must stay unchanged, use `exact`.** Save its full text before the edit and read it again afterward. If a file starts with `A` and someone appends `B`, checking for the line `A` still passes. An exact check catches the extra line.

`exact` compares the two strings you supply, including spaces and line endings. An empty string can match another empty string. A missing target always fails. The script checks only the named targets and never opens your files.

Keep the comparison local. The script accepts up to 1 MiB of JSON. For larger files or a byte-for-byte check, compare the original and saved files directly.

If scripts are unavailable, compare the results directly. For visual work or a change that allows paraphrasing, inspect the actual effect. A string match cannot tell you whether the meaning survived.
