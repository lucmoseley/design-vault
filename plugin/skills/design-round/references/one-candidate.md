# A round of one

**Everything a round does still runs, the [precedent step](../SKILL.md#1b-precedent-before-round-one) and every critic included. Only the choosing drops out**: the other candidates, the blind view, the leader and confidence questions, and the reveal.

Read design-round and [gate-check](gate-check.md) with two swaps:

- **"The reveal" is [the look request](#the-look-request).** Whatever either file sends to the reveal, or leaves for the founder, goes in one of its lists.
- **"The leader" is this candidate**, or in a later pass the last pass's.

## Before rendering

1. **There is no later round to fix a wrong guess**, so [R1 and R4](../SKILL.md#ask-or-infer) fire on their stricter triggers. On a web surface, write [the content list](../SKILL.md#the-content-list) first: its order is what R1 asks about.
2. **One direction card**, its Tone the brief's own position on each scale.
3. **On a web surface, impeccable's Final rows run before the critics**, and `optimize`, which waits on their `audit` score, among their fixes. None runs again at the stop step, so that the page he says yes to is the page that lands. <!-- ruling:R777-1 -->
4. **The first [by-eye edit](../SKILL.md#1c-the-building-session) (§1c step 5) comes after those rows**, the last change before the critics. A later one follows `optimize` with the other fixes.
5. **A motion asset goes on past its strip.** Once the strip meets the brief, the same session makes [the playable build](../SKILL.md#6-per-asset-class). The critics and his look judge that build.

## The look request

Once re-checks stop, he gives one yes or no. A change he asks for that names a fault is checked by [gate-check §5a](gate-check.md#5a-a-fault-he-named) before the next request, and a fault it cannot confirm gone goes in list 3. **Nothing lands on `main` or goes live before the yes.**

Post the round record on the ticket: its round-record line and [its three parts](../SKILL.md#the-round-record), the commit the look shows, the five lists below, an empty Look line, `**Look**` alone on it, in place of the Pick line, then the brief delta. Then publish [the review page](../../../review-page/README.md) with one card: `image` the whole page at the width of his window on [the Devices line](../SKILL.md#the-devices-line) (or the art itself), `link` the live preview or the motion, `line` the five lists, `marks` a yes and a no, a page note asking what to change, and no `pick`. After the second link check, ask him in this session, giving the page's link and the same five lists in the message.

Every request carries all five headings, in plain English, each with "none" where it is empty:

1. **Rules that clash** — every clash a critic or `gate/list.txt` named: both rules quoted, the evidence `gate/list.txt` prints for it, and what the page does now.
2. **What we guessed** — every brief line marked inferred.
3. **Found and not fixed** — every critic finding, gate fault and minor case left, written as the `**Declined:**` block: that line naming the artefact's paths, then one `- D<ticket>-<n> <finding>: <reason>` line each, the id being its register row's ([design-round §4](../SKILL.md#4-judging)). Each line carries its severity in words, why it was left, and the research its rule record's `source:` cites, or "the critic's own judgement". Never say what a professional would think (R907-4).
4. **Questions for you** — every gate question left for the founder, with each critic's answer, the settle critic's included.
5. **Steps skipped** — every vault step skipped, stopped or not able to run, a script included, each with why. The steps the choosing drops are not skips.

Close with the question, saying what a yes accepts: each fault in list 3 stays, naming any gate it fails, each clash stays as the page has it now, and each open question passes. While he has not answered, the message says the look waits on him, never that nothing does. <!-- ruling:R777-1 -->

## Stages

His answer is his mark and note on the review page, his words in a session, or his first comment after the record. Read the page before calling it unanswered.

- **Look line empty, no answer** → waiting for his look. Make the look request again in this session, after a fresh link check, and never on the ticket, where the next session would read it as his answer. Render and land nothing.
- **Look line empty, an answer** → [record it](#record-the-answer), then act on it as below. A `no` or a change that names no part runs the parts list first ([§3 step 3](../SKILL.md#3-review-choose-and-render-the-next-round)) on the one card, or, where the record says that list went out, reads his card notes. The Look line stays empty until he has pointed.
- **Look line `yes`** → the stop step: land the candidate and write the design record (§5), unless the ticket already carries it. The yes covers the commit he saw: a later change to the page takes [the commit a yes covers](../SKILL.md#the-commit-a-yes-covers) first. The tweak step runs only where he asks for it.
- **Look line `no`, or `yes, with changes`** → another pass. Nothing lands. His words are the brief delta: render one candidate from it, never three variants, in a fresh session (§1c), as the next round of one. A `repair:` delta takes its repair prompt, as rule 6 says.

## Record the answer

1. Edit the round record in place: the Look line takes `yes` and the commit it covers, `no`, or `yes, with changes`, then his words and where he gave them. Write the delta below it, and add the weakest parts. Record what he said, or a yes accepted, on each clash the request gave evidence for, as [gate-check §6](gate-check.md) says.
2. Append the pass's row to [the round log](../SKILL.md#the-round-log), check it and commit it as §3 step 5 says:

   ```json
   {"date":"2026-12-27","project":"health-and-fitness","ticket":"lucmoseley/health-and-fitness#952","round":1,"first_pick":null,"reason":"one-candidate pass; his answer: no, \"the warm-up is too far down\"","confidence":null,"critic_pick":null,"agree":null,"splits":3,"settled":2,"first_settle":{"no":{"yes":1,"no":1},"unsure":{"unsure":1}}}
   ```

3. Log his notes as corrections, as §3 step 7 says.
