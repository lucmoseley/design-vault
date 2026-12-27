# A round of one

For when the founder wants one finished version (design-round §0). **Everything a round does still runs; only the choosing drops out**: the other candidates, the blind view, the leader and confidence questions, and the reveal. So the whole brief, the precedent step ([§1b](../SKILL.md#1b-precedent-before-round-one)) wherever either of its conditions holds, the staged build in a fresh session (§1c), the finish scripts, the gate check, every critic, the two re-checks, the weakest parts, the round folder and its tag all stand.

Read design-round and [gate-check](gate-check.md) with two swaps:

- **"The reveal" is [the look request](#the-look-request).** Whatever either file sends to the reveal, or leaves for the founder, goes in one of its lists.
- **"The leader" is this candidate**, or in a later pass the last pass's. No critic names one.

## Before rendering

1. **There is no later round to fix a wrong guess**, so [R1 and R4](../SKILL.md#ask-or-infer) fire on their stricter triggers.
2. **The reader's screens.** Where no file, no ruling and no library `projects.<key>.desktop` settles them, ask with R1 and R4: "Which screens will <the reader> open <page> on?", defaulting to a 1920x1080 desktop and a 390 px phone. Write the answer in Intent, and render and judge at those sizes.
3. **One direction card**, its Tone the brief's own position on each scale. The whole-page critic reads that Tone.
4. **On a web surface, impeccable's Final rows run before the critics**, so that the page he says yes to is the page that lands. <!-- ruling:R777-1 -->

## The look request

Once re-checks stop, he gives one yes or no. **Nothing lands on `main` or goes live before the yes.**

Post the round record on the ticket: [its three parts](../SKILL.md#the-round-record), the five lists below, an empty **Look** line in place of the Pick line, then the brief delta. Then publish [the review page](../../../review-page/README.md) with one card: `image` the whole page at his screen's width (or the art itself), `link` the live preview or motion, `line` the five lists, `marks` a yes and a no, a page note asking what to change, and no `pick`. After the second link check, ask him in this session, giving the page's link and the same five lists in the message.

Every request carries all five headings, in plain English, each with "none" where it is empty:

1. **Rules that clash** — every clash a critic or `gate/list.txt` named: both rules quoted, and what the page does now.
2. **What we guessed** — every brief line marked inferred.
3. **Found and not fixed** — every critic finding, gate fault and minor case left, with its severity in words, why it was left, and the research its rule record's `source:` cites, or "the critic's own judgement". Never say what a professional would think (R907-4).
4. **Questions for you** — every gate question left for the founder, with the critics' answers and the settle critic's.
5. **Steps skipped** — every vault step skipped, stopped or not able to run, a script included, each with why. The steps the choosing drops are not skips.

Close with the question, saying what a yes accepts: each clash stays as the page has it now, and each open question passes. While he has not answered, the message says the look waits on him, never that nothing does. <!-- ruling:R777-1 -->

## Stages

These replace design-round §0's rules 2 to 7 for a record with a Look line. His answer is his mark and note on the review page, his words in a session, or his first comment after the record. Read the page before calling it unanswered.

- **Look line empty, no answer** → waiting for his look. Make the look request again in this session, after a fresh link check. Render and land nothing.
- **Look line empty, an answer** → [record the answer](#record-the-answer), then act on it as below.
- **Look line `yes`** → the stop step: land the candidate and write the design record (§5), unless the ticket already carries it. The tweak step runs only where he asks for it.
- **Look line `no`, or `yes, with changes`** → another pass. Nothing lands. His words are the brief delta: render one candidate from it, never three variants, in a fresh session (§1c), as the next round of one. Where they name no part, run the parts list first ([§3 step 3](../SKILL.md#3-review-choose-and-render-the-next-round)) on the one card.

## Record the answer

1. Edit the round record in place: the Look line takes `yes`, `no` or `yes, with changes`, then his words and where he gave them. Write the delta below it, and add the weakest parts.
2. Append the pass's row to [the round log](../SKILL.md#the-round-log), check it and commit it as §3 step 5 says. Every pass gets one, a `no` included:

   ```json
   {"date":"2026-12-27","project":"health-and-fitness","ticket":"lucmoseley/health-and-fitness#952","round":1,"first_pick":null,"reason":"one-candidate pass; his answer: no, \"the warm-up is too far down\"","confidence":null,"critic_pick":null,"agree":null,"splits":3,"settled":2}
   ```

3. Log his notes as corrections, as §3 step 7 says.
