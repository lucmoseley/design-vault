# Rule records: motion

Animation: brand motion's pace, length and end frame, pausing motion that starts by itself, loops, and what motion does for visitors who ask for less of it. The form is [rules.md](../rules.md)'s.

### vault.flow-script
- applies-when: has-brand-motion; every brand move
- question: Does the motion run with no pause over 250 ms after its first move that the motion brief does not name as a hold; no move from rest, seen at rest, that starts or stops at its jolt line or faster, a share of its top speed that falls as the move lengthens (about 0.5 at 300 ms, 0.37 at 500 ms, 0.29 at 1 s, none under 200 ms), save a landing the motion brief names as a thud or, where it names no landing, any thud, put to the founder as a question and never failed; no move from rest, seen at rest, whose first frame jumps 0.26° of visual angle or more (about 10 px at 60 cm); and no speed step in the middle of a move (a steady speed that suddenly runs 1.3 times as fast or more, or about three quarters as fast or less)?
- answered-by: script
- writes: pace
- yields-to: level 2
- source: the rule is the founder's, lucmoseley/mmm-infra#9 ("long pauses interspersed with rapid jolts"); the 250 ms pause is an agent's working figure, accepted with the other recommendations on lucmoseley/mmm-infra#16; a still before the first move is no pause (docs/research/house-audit-craft.md §1.5, design-vault#220); the jolt line is the middle of docs/research/jolt-onset.md's derived band, set without a look test, design-vault#221 Q1 (B); the 0.26° jump is the lower end of the jumps that drew attention in Sunny and von Mühlenen 2014, though not in their 2011 study (docs/research/jolt-onset.md F10); a start or stop the viewer never sees at rest, outside the viewport, clipped or transparent, is not judged (design-vault#297; docs/research/jolt-onset.md F6, F13); the founder ruled ease-out entrances still count as jolts, design-vault#60 option (A), which design-vault#183 Q3 (B) narrowed to brand motion; the thud is the brief's pick, design-vault#183 Q4 (A); the 1.3× step is the top of the 0.2–0.3 Weber fraction at which a change of speed inside one motion is seen (Snowden and Braddick 1991, Mateeff et al. 2000, abstracts only), design-vault#196; strength: founder ruling for the rule and the two rulings, research for the step and the jolt band, research that disagrees at its size for the jump, an accepted agent recommendation for the point in the band, accepted agent figures for its other numbers
- era: timeless
- owner: vault
- stage: value
- script: check-flow.py
- reasons: design-round/SKILL.md#brand-motion-easing
- ledger: none
- status: live

### vault.flow-code
- applies-when: has-brand-motion; every brand move in the timeline table
- question: Does the timeline table hold none of the faults `vault.flow-script` names, and is every fall or throw on it ballistic, y = ½gt² at one stated pixels-per-metre scale, leaving with the speed it had, ending in a thud, stopping where it hits, or a critically or highly damped spring that carries on at its impact speed, whichever the motion brief picks, or either where it picks none, left for the founder to choose?
- answered-by: code
- writes: pace
- yields-to: vault.flow-script, vault.fall-script, level 2
- source: the gravity rule is the founder's own words, lucmoseley/mmm-infra#9 ("water flow should match a gravitational calculation if falling"); the timeline table and one stated pixels-per-metre scale are an agent's procedure, accepted on lucmoseley/mmm-infra#16; the damped landing is an agent's recommendation, accepted on lucmoseley/mmm-infra#28, and the thud beside it is the brief's pick, design-vault#183 Q4 (A); strength: founder ruling for the rule, accepted agent recommendations for the procedure and the landing
- era: timeless
- owner: vault
- stage: treatment
- target: Write every brand move into the timeline table, and compute each fall or throw from gravity at one stated pixels-per-metre scale, landing as the motion brief picks.
- reasons: design-round/SKILL.md#brand-motion-easing
- ledger: MOT-28, MOT-29, MOT-103
- status: live

### vault.fall-script
- applies-when: has-brand-motion; every fall in the timeline table
- question: Recomputed from the arguments its easing names, does every fall in the timeline table match: a spring sink the exact `linear()` easing fall.js prints for them, a thud the t² curve over √(2 · drop / g) at its stated scale, every cue on it lasting that long to the table's 1 ms, and each landing the form the motion brief picks, with either passing, listed for the founder, where it picks none?
- answered-by: script
- writes: pace
- yields-to: vault.flow-script, level 2
- source: the gravity rule is the founder's own words, lucmoseley/mmm-infra#9 ("water flow should match a gravitational calculation if falling"); recomputing the table's falls is the spec's procedure, design-vault#324 §Fall comparison; the landing is the brief's pick, design-vault#183 Q4 (A); strength: founder ruling for the rule and the landing, an agent's procedure for the recomputation
- era: timeless
- owner: vault
- stage: value
- script: fall.js --check
- reasons: design-round/SKILL.md#brand-motion-easing
- ledger: none
- status: live

### vault.flow-look
- applies-when: has-brand-motion; the whole brand motion, scrubbed at 0.25× speed
- question: Does the motion flow at one continuous pace, or change speed only with what is happening, never long pauses between sudden jolts?
- answered-by: look
- writes: pace
- yields-to: vault.flow-script, vault.flow-code, vault.fall-script, level 2
- source: the rule is close to the founder's own words, lucmoseley/mmm-infra#9 ("one continuous animation of uniform speed, or with speed-ups and slow-downs that feel natural"); the 0.25× scrub is an agent's procedure, accepted on lucmoseley/mmm-infra#16; strength: founder ruling for the rule, an accepted agent procedure for the scrub
- era: timeless
- owner: vault
- stage: treatment
- target: Keep brand motion at one continuous pace, its speed changing only with what happens.
- reasons: design-round/SKILL.md#brand-motion-easing
- ledger: none
- status: live

### vault.length-range
- applies-when: has-brand-motion; the motion brief
- question: Does the motion brief give a length range, with a research source for the asset's placement and audience?
- answered-by: code
- writes: length
- yields-to: level 2
- source: the founder's own words, lucmoseley/mmm-infra#9, with no number; strength: founder ruling
- era: timeless
- owner: vault
- stage: function
- target: Give the motion brief a length range, cited from research for the asset's placement and audience.
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.length
- applies-when: has-brand-motion; the whole brand motion
- question: Does the motion, timed from its first move to its last, run for a length inside the brief's range?
- answered-by: script
- writes: length
- yields-to: vault.length-range, level 2
- source: the founder's own words, lucmoseley/mmm-infra#9, with the range the brief sets; timed from the first move, so a wait before it is vault.load's, by his ruling on design-vault#169 Q3 (A); strength: founder ruling
- era: timeless
- owner: vault
- stage: value
- script: check-flow.py, its length line; for a generated clip, check-clip.py --range
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.clip-loop
- applies-when: motion and has-motion and has-brand-motion; every generated clip
- question: Did the clip's logged request send one still as both its start frame and its end frame?
- answered-by: script
- writes: loop
- yields-to: level 2
- source: the #262 ruling that a script checks a looping clip's request, since no tool the house may ship decodes its frames (spec #324, user story 10, so a loop never asked for is caught before the render is judged); each model's start and end fields are its Higgsfield request schema, cited beside them in loop-fields.json; strength: house ruling for the rule, vendor docs for each field
- era: timeless
- owner: vault
- stage: value
- script: check-clip.py
- reasons: design-round/references/prompts.md#video--image-to-video
- ledger: none
- status: live

### vault.end-frame
- applies-when: has-brand-motion; a brand motion that builds a finished asset
- question: Is the last frame the asset's own end frame, pixel for pixel, never the finished asset laid over the pieces that built it?
- answered-by: script
- writes: end frame
- yields-to: level 2
- source: ending on the logo is the client's brief and the founder's rounds (lucmoseley/mmm-infra#9); "pixel for pixel" is an agent's recommendation, accepted with every recommendation on lucmoseley/mmm-infra#28; strength: accepted agent recommendation
- era: timeless
- owner: vault
- stage: value
- script: check-frames.py last
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.pause
- applies-when: web-surface or has-motion-over-5s; every motion that starts by itself and runs more than 5 s beside other content: an animation, a video, a canvas, and a motion asset on the page it is set into
- question: Does a control on the page pause, stop or hide every motion that starts by itself and runs more than 5 s?
- answered-by: script
- writes: motion control
- yields-to: none
- source: WCAG 2.2 success criterion 2.2.2 Pause, Stop, Hide; the motion-asset scope is the design-vault#169 trial's finding (design-vault#170); strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: function
- target: Give every motion that starts by itself and runs past 5 s a control that pauses, stops or hides it.
- script: check-access.py <page> --out <dir>
- reasons: design-round/references/impeccable.md#struck-or-corrected
- ledger: IMG-156, MOT-4, MOT-97, MOT-99, NAV-83, NEW2-16, NEW2-71
- status: live

### vault.motion-duration
- applies-when: web-surface and has-motion; every interface transition and animation
- question: Does each interface move last 100–500 ms, longer only for an authored focal entrance, with exits faster than entrances?
- answered-by: whole-page
- writes: duration
- yields-to: level 2
- source: NN/g 2020, "Executing UX Animations: Duration and Motion Characteristics"; strength: domain evidence
- era: timeless
- owner: vault
- stage: value
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: MOT-12, MOT-16, MOT-18, MOT-28, MOT-61
- status: live

### vault.motion-easing
- applies-when: web-surface and has-motion; every interface move that enters or settles
- question: Does each interface move that enters or settles use a decelerating curve?
- answered-by: whole-page
- writes: easing
- yields-to: level 2
- source: Material 3 easing and duration tokens; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Ease entrances and settles out (fast start, slow end).
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: MOT-24, MOT-25, MOT-28, MOT-61
- status: live

### vault.reduced-motion
- applies-when: web-surface and has-motion; every animation the page runs
- question: Under `prefers-reduced-motion: reduce`, does the page show a designed reduced version of each animation, keeping its meaning without the movement?
- answered-by: whole-page
- writes: reduced motion
- yields-to: vault.reduced-form, level 2
- source: WCAG 2.2 SC 2.3.3 Animation from Interactions (AAA; Understanding updated 16 Sep 2025) and technique C39 (updated 12 Jan 2026); strength: design-system guidance over WCAG 2.2 AAA
- era: timeless
- owner: vault
- stage: treatment
- target: Design a reduced-motion version of every animation, a fade or an instant change that keeps its meaning, under `prefers-reduced-motion`.
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: MOT-1, MOT-2
- status: live

### vault.motion-properties
- applies-when: web-surface and has-motion; every interface animation
- question: Does every interface animation move transform and opacity, leaving layout properties (width, height, top, left, margin, padding) unanimated save where the layout change is the point?
- answered-by: whole-page
- writes: animated property
- yields-to: level 2
- source: web.dev, rendering performance; strength: platform guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Animate transform and opacity; animate a layout property only where the layout change is the point.
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: LAY-101, MOT-34, MOT-62, MOT-63, MOT-64
- status: live

### vault.parallax
- applies-when: web-surface and has-motion; every part that moves at a different rate from the page as it scrolls
- question: Is any parallax confined to background or peripheral images, never moving text or a part the visitor's task needs, and does each effect rest at its end position rather than replaying when the visitor scrolls back?
- answered-by: script
- writes: parallax
- yields-to: vault.reduced-motion
- source: W3C Understanding SC 2.3.3 Animation from Interactions (updated 16 Sep 2025, as read Oct 2026): "Another animation that is often non-essential is parallax scrolling", and "Vestibular (inner ear) disorder reactions include dizziness, nausea and headaches"; NN/g, Sherwin, "Parallax Scrolling" usability (20 Jan 2019): "Save parallax effects for background or peripheral images", "leave those objects in their final positions", and "Too much movement, especially of text, can be dizzying"; strength: domain evidence
- era: timeless
- owner: vault
- stage: treatment
- target: Use parallax only on a background or edge image, never on text or a control; let each effect run once and rest; give it the reduced-motion version vault.reduced-motion asks for.
- parts: hero, image
- script: check-flow.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/page-behaviour.md#parallax
- ledger: MOT-73
- status: live

### vault.carousel-timing
- applies-when: web-surface and has-motion; every carousel that advances by itself
- question: Does the carousel not advance by itself at phone width, and on wider screens hold each frame at least as long as the output gives, pause while hovered or focused, and stop for good once the visitor changes frame?
- answered-by: script
- writes: carousel frame duration
- yields-to: none
- source: Baymard, Scott, "Homepage Carousels" (updated 3 Apr 2025, as read Oct 2026): autorotation "avoided on mobile sites", "5–7 seconds for slides with just a header and a few tags and labels", text-heavy slides "as much as 10 seconds", "paused on hover", stopped once the user changes slides; NN/g, Pernice, "Designing Effective Carousels" (reviewed 7 Aug 2026): "Do not auto-forward on mobile devices", "3 words per second as a guideline"; strength: domain evidence
- era: timeless
- owner: vault
- stage: value
- inputs: the viewport width (phone or wider), the frame's visible word count
- output: phone width: no auto-advance; wider: each frame shown max(5, ⌈words ÷ 3⌉) s, so a headline frame 5 s and a 30-word frame 10 s
- script: check-flow.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/page-behaviour.md#carousels
- ledger: MOT-98
- status: live

### vault.motion-frequency
- applies-when: web-surface and has-motion; every part that moves, by how often a visitor meets it
- question: Does the motion each link, button and menu item starts when hovered or pressed, and each list, menu or command palette starts when opened from the keyboard, end in under 150 ms, or is there none?
- answered-by: script
- writes: motion length on frequent states
- yields-to: vault.motion-duration, level 2
- source: Atlassian Design System, Motion, "Tone down motion for frequent experiences": "If someone will trigger this motion dozens of times a day, keep it under 150ms"; IBM Carbon, Motion: "Reserve expressive motion for occasional, important moments"; Rauno Freiberg, "Interaction Design" (Jul 2023), Frequency & Novelty: a command menu's fade seen "hundreds of times a day" becomes "cognitive burden" (all as read Oct 2026); strength: design-system guidance and practitioner writing
- era: timeless
- owner: vault
- stage: treatment
- target: Keep each link's, button's and menu item's hover and press motion, and each list's, menu's and command palette's opening from the keyboard, under 150 ms, or drop it.
- script: check-flow.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/house-principles.md#expression-by-frequency
- ledger: MOT-10
- status: live

### vault.motion-purpose
- applies-when: web-surface and has-motion; every motion that starts by itself: an idle float, a loop, a ring that pops out, drifting particles; not a status or progress indicator
- question: Does every motion that starts by itself draw attention to one thing the brief names, with none on anything else?
- answered-by: look
- writes: self-starting motion
- yields-to: level 2
- source: Anthropic `frontend-design` SKILL.md:32, "Use non-user-triggered motion sparingly and deliberately, only to draw attention"; impeccable 4.5.0 `craft-floor.md:13`, "one authored moment, not scattered effects"; impeccable slop catalogue (impeccable.style/slop), "wobbling icons, and drifting badges" (all as read Nov 2026); strength: impeccable "AI look" ban and vendor skill guidance
- era: dated 2027-04-14
- owner: vault
- stage: treatment
- target: Let motion that starts by itself point only at the one thing the brief names, and leave everything else still until a visitor acts.
- reasons: design-critique/references/house-principles.md#motion-that-starts-by-itself
- ledger: MOT-5, MOT-6, MOT-89, MOT-99
- status: live

### vault.motion-frequency-look
- applies-when: web-surface and has-motion; every part that moves, met as often as the motion brief says, else on every page view where it sits in the page's chrome or plays on a load the brief does not ask for
- question: Is every expressive motion, one longer or busier than a plain fade or slide, either asked for by the brief or kept to a rare moment it names (an intro, a first run, a finished booking, a milestone), and never spent on a part a visitor meets on every page view?
- answered-by: look
- writes: motion amount by frequency
- yields-to: vault.motion-frequency, vault.motion-duration, level 2
- source: Atlassian Design System, Motion, "Tone down motion for frequent experiences": "If someone will trigger this motion dozens of times a day, keep it under 150ms"; IBM Carbon, Motion: "Reserve expressive motion for occasional, important moments"; Rauno Freiberg, "Interaction Design" (Jul 2023), Frequency & Novelty: a command menu's fade seen "hundreds of times a day" becomes "cognitive burden" (all as read Oct 2026); strength: design-system guidance and practitioner writing
- era: timeless
- owner: vault
- stage: treatment
- target: Spend expressive motion only where the brief asks for it or on a rare moment it names, and keep the motion of every part met on every page view plain.
- reasons: design-critique/references/house-principles.md#expression-by-frequency
- ledger: MOT-10
- status: live

### vault.slow-update
- applies-when: web-surface and has-motion; every animation and transition the page runs
- question: Does each animation and transition run only under `@media (update: fast)`, so a screen that refreshes slowly (`update: slow`, an e-ink reader) or a printed page (`update: none`) shows its end state rather than a stuttering move?
- answered-by: script
- writes: motion on slow-refresh output
- yields-to: level 2
- source: W3C, Media Queries Level 4, the `update` feature (Candidate Recommendation Draft, Feb 2026): `slow` is output that cannot show changes "quickly enough for them to be perceived as a smooth animation. Example: E-ink screens"; web.dev, Learn Design, "Media features" (2025): transitions wrapped in `(update: fast)`; web-features `update`: Baseline widely available since 2026-03-18; strength: platform documentation
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- target: Put every animation and transition inside `@media (update: fast)`, so slow-refresh screens and print show only the end state.
- script: check-flow.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/controls-and-feedback.md#motion-on-slow-screens
- ledger: MOT-112
- status: live

### vault.reduced-form
- applies-when: web-surface and has-motion; every part that moves, under `prefers-reduced-motion: reduce`, where the visitor has not turned motion on with the page's own switch
- question: Under `prefers-reduced-motion: reduce`, does each moving part take the form `output` gives for its kind, whether it starts by itself, on scroll, or on a hover or press?
- answered-by: code
- writes: form of the reduced version
- yields-to: level 2
- source: WCAG 2.2 Understanding 2.3.3 (updated 16 Sep 2025): a change of colour or opacity is not motion animation (its erratum, "Amending the definition to not exclude blurring", counts blur as one), and scrolling itself is "essential"; Apple, "Reduced Motion evaluation criteria" (as read Dec 2026): stop motion that is "purely for stylistic or decorative effect", and where it conveys meaning "don't remove the animation entirely"; Apple HIG, Accessibility (9 Jun 2025): "Replacing transitions in x-, y-, and z-axes with fades", "Tracking animations directly with people's gestures", "Avoiding animating into and out of blurs"; against, on progress alone, Atlassian, Spinner (as read Dec 2026): which keeps its spinner turning, since "a frozen spinner can make it seem like the process has stopped"; Freiberg, "What will you ship" (as read Dec 2026): a paused caret must not stop where it is invisible, and against, on hover and press, "we don't intentionally reduce" them; strength: design-system guidance over WCAG 2.2 AAA
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Under reduced motion, stop decoration, turn a meaningful move into a fade or an instant change, and keep colour changes, gesture tracking and progress alive.
- inputs: what the motion does (decoration, a change of state or place, progress, tracking a finger or the scroll), and whether it moves, scales, spins or blurs anything
- output: decoration that moves, scales, spins or blurs: still, on a frame that shows everything; a move that tells of a change of state or place: a fade or an instant change; a progress indicator: a filling bar or changing text, never a frozen spinner; a part that follows the finger or the page's own scroll one to one: kept, with no bounce or overshoot after it; a change of colour or opacity alone: kept
- reasons: design-critique/references/motion-access.md#the-form-reduced-motion-takes
- ledger: MOT-1, MOT-2
- status: staged

### vault.motion-base
- applies-when: web-surface and has-motion; every non-essential animation and transition that moves something
- question: Is the still page the base, with each non-essential move added only under `prefers-reduced-motion: no-preference`, in the style sheet or by the script that starts it, so motion plays for a visitor who has set no preference and never for one who has asked for less, unless they turn it on with the page's own switch?
- answered-by: script
- writes: motion default
- yields-to: vault.reduced-form, vault.motion-switch, vault.slow-update, level 2
- source: Chrome for Developers, "CSS prefers-reduced-transparency" (25 Oct 2023): "motion and transparency are added if the user is ok with it", from "a healthy baseline experience that's sturdy on its own"; Comeau, "Scroll-Driven Animations" (updated 20 Nov 2026): "gate our animations" behind `no-preference`; W3C technique C39 (updated 12 Jan 2026) gives the same form; web.dev, Learn Accessibility, "Animation and motion" (30 Sep 2022) goes further, with motion off until asked for; that it plays where no preference is set is the house's choice; strength: platform guidance and practitioner writing
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Style the page still first, then add each non-essential move inside `@media (prefers-reduced-motion: no-preference)`, or behind the same check in script; let the page's own switch, where it has one, overrule that check either way.
- script: owed
- reasons: design-critique/references/motion-access.md#motion-is-added-to-a-still-page
- ledger: MOT-3
- status: staged

### vault.motion-switch
- applies-when: web-surface and has-motion; a page with two or more motions that start by themselves and run more than 5 s, or with parallax or another scene driven by the scroll
- question: Does one visible control on the page stop all of the page's non-essential motion at once and start it again, begin from the visitor's system setting, and keep the visitor's choice on the site's other pages?
- answered-by: code
- writes: site-wide motion control
- yields-to: none
- source: WCAG 2.2 Understanding 2.2.2 (updated 16 Nov 2026): with more than one moving element, "consider providing a single mechanism"; Understanding 2.3.3 (updated 16 Sep 2025), example: a control at the top of each page, "a site-wide setting"; NN/g, "Homepage Design" (15 Mar 2024), 5.2: "provide an easy and noticeable way to reduce or disable the effect"; web.dev, Learn Accessibility, "Animation and motion" (30 Sep 2022): a toggle where a product "includes a lot of animations"; how much motion calls for one is the house's reading of these; strength: domain evidence
- era: timeless
- owner: vault
- stage: function
- target: Where two or more motions run by themselves past 5 s, or the scroll drives a scene, give the page one visible switch that stops all of it and starts it again, beginning from the system setting and remembered across the site.
- reasons: design-critique/references/motion-access.md#one-switch-for-a-page-with-much-motion
- ledger: MOT-4
- status: staged

### vault.motion-not-alone
- applies-when: web-surface and has-motion; every part whose motion tells the visitor something
- question: With all motion stopped, does the page still tell everything its motion tells (what changed, what is selected, what comes next, what needs attention), in text, an icon, a place or a lasting change of look?
- answered-by: look
- writes: second cue beside motion
- yields-to: level 2
- source: Apple HIG, Motion (9 Sep 2025): "avoid using it as the only way to communicate important information"; Apple, "Reduced Motion evaluation criteria" (as read Dec 2026): motion can carry a status change or a move between views, which its removal must not lose; strength: design-system guidance
- era: timeless
- owner: vault
- stage: function
- target: Give everything a motion says a still form too: a word, an icon, a place or a lasting change of look.
- reasons: design-critique/references/motion-access.md#motion-is-never-the-only-messenger
- ledger: MOT-9
- status: staged

### vault.feedback-first
- applies-when: web-surface and has-motion; every error, confirmation and focus ring
- question: Does each error, confirmation and focus ring start to show as soon as the page has it, with no `animation-delay`, no `transition-delay` and no other animation to finish first?
- answered-by: code
- writes: start of critical feedback
- yields-to: level 2
- source: Atlassian, "Applying motion" (as read Dec 2026): "Show errors, confirmations, and focus indicators without delay", and never "gate critical feedback such as errors or focus states behind a slow entrance"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: function
- target: Show each error, confirmation and focus ring at once; any fade it has starts then too.
- reasons: design-critique/references/motion-access.md#feedback-never-waits-for-motion
- ledger: MOT-22
- status: staged

### vault.focus-first
- applies-when: web-surface and has-motion; every part that opens or arrives with an entrance and takes focus or is announced
- question: Does whichever the part takes, focus or a screen-reader announcement, come when its entrance starts, not when it ends?
- answered-by: code
- writes: focus and announcement timing
- yields-to: vault.status-no-focus, level 2
- source: Atlassian, "Applying motion" (as read Dec 2026): "Move focus and trigger screen-reader announcements at the start of the animation", since waiting "creates a lag between visual and assistive feedback"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: function
- target: As an entrance starts, move focus into a part that takes it, such as a dialog, and announce one that does not, such as a toast.
- reasons: design-critique/references/motion-access.md#feedback-never-waits-for-motion
- ledger: MOT-22
- status: staged

### vault.motion-no-wait
- applies-when: web-surface and has-motion; every intro, entrance, exit and transition
- question: Can the visitor read, scroll, click and type while each motion runs, with no intro or transition holding the page back and no input ignored?
- answered-by: code
- writes: acting during motion
- yields-to: level 2
- source: Apple HIG, Motion (9 Sep 2025): "don't make people wait for an animation to complete before they can do anything, especially if they have to experience the animation more than once"; Atlassian, Motion (as read Dec 2026): "Avoid motion that blocks the next step in a flow"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: function
- target: Keep the page usable while anything moves: no blocking intro and no input ignored.
- reasons: design-critique/references/motion-access.md#nobody-waits-for-motion
- ledger: MOT-32
- status: staged

### vault.motion-turns-back
- applies-when: web-surface and has-motion; every move the visitor can start and reverse: a menu, a dialog, a panel, an accordion, a hover
- question: Does a second action during a move take effect at once, the move turning from where it is rather than finishing or jumping first?
- answered-by: code
- writes: interrupting a move
- yields-to: vault.drag-release, level 2
- source: Freiberg, "Interaction Design" (Jul 2023), on interruptibility: "imagine if it were an animation that you had to wait for!"; Kowalski, "Building a toast component" (as read Dec 2026): transitions "can be interrupted and retargeted, even before the first transition has finished", where keyframes "jump into their new position"; Comeau, on `@starting-style` (as read Dec 2026): an early dismissal runs on "from that half-opaque starting point"; Apple HIG, Motion (9 Sep 2025): "Let people cancel motion"; strength: design-system guidance and practitioner writing
- era: timeless
- owner: vault
- stage: function
- target: Build each reversible move with a transition or a spring, so a second action turns it back from where it is.
- reasons: design-critique/references/motion-access.md#nobody-waits-for-motion
- ledger: MOT-32
- status: staged

### vault.flicker-contrast
- applies-when: web-surface and has-motion; every decoration that flickers, strobes or sweeps between light and dark faster than the rate `vault.flash-limit` sets, at any size
- question: Does each such flicker change relative luminance by less than 10% of the full range wherever its darker state is below 0.80, and use no saturated red, without lowering the contrast of any text?
- answered-by: script
- writes: contrast of rapid motion
- yields-to: vault.flash-limit
- source: WCAG 2.2, general flash and red flash thresholds (Understanding 2.3.1, updated 17 Sep 2025): "10% or more of the maximum relative luminance (1.0) where the relative luminance of the darker image is below 0.80", and any pair of opposing transitions "involving a saturated red"; MDN, "Web accessibility for seizures and physical reactions" (as read Dec 2026): "reducing contrast is actually a way to reduce the likelihood that the animated content will cause seizures"; holding a small flicker to the same swing is the house's choice, since WCAG passes one below its area; strength: platform documentation
- era: timeless
- owner: vault
- stage: treatment
- target: Slow a flicker to `vault.flash-limit`'s rate; where it must run faster, keep its light and dark within 10% luminance of each other, unless both are 0.80 or lighter, and use no saturated red.
- script: owed
- reasons: design-critique/references/motion-access.md#rapid-motion-runs-at-low-contrast
- ledger: MOT-96
- status: staged

### vault.loop-end
- applies-when: web-surface and has-motion; every repeating animation but a progress indicator
- question: Does each repeating animation stop within 5 s of starting, at rest on a frame that shows everything, save a loop the brief names, which stops while it is off screen or its tab is hidden?
- answered-by: script
- writes: loop length
- yields-to: vault.motion-purpose, vault.pause, level 2
- source: web.dev, Learn Accessibility, "Animation and motion" (30 Sep 2022): "avoiding infinite animation loops"; WCAG 2.2 technique G152, for animated images: stop "after n cycles (within 5 seconds)"; Understanding 2.2.2 (updated 16 Nov 2026): people with attention deficit disorders find blinking content distracting; impeccable 4.5.0 `animate`: "Any nonessential loop must stop when offscreen or hidden"; that an endless loop needs the brief's word is the house's choice; strength: platform guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Give a repeating animation a count that ends within 5 s on a complete frame; run an endless loop only where the brief names it, and stop it off screen and in a hidden tab.
- script: owed
- reasons: design-critique/references/motion-access.md#loops-end
- ledger: MOT-99
- status: staged

### vault.loop-seam
- applies-when: web-surface and has-motion; every animation that plays more than once
- question: Does each repeat join without a jump: a move whose last frame matches its first (a full turn, a pattern shifted by one repeat) restarts, a move with a direction (a flow, a progress sweep) fades out before it restarts, and any other plays back and forth?
- answered-by: builder
- writes: loop direction
- yields-to: vault.loop-end, level 2
- source: MDN, "Using CSS animations" (as read Dec 2026): "it's very odd having it jump back to the start each time", answered by `animation-direction: alternate`; web.dev, Learn CSS, Animations (4 May 2021), the `alternate` values; the restart and fade cases are the house's reasoning; strength: platform documentation
- era: timeless
- owner: vault
- stage: treatment
- target: Set `animation-direction: alternate` on a repeating move, unless its last frame matches its first, when it restarts, or it has a direction, when it fades out before it restarts.
- reasons: design-critique/references/motion-access.md#how-a-loop-repeats
- ledger: MOT-100
- status: staged

### vault.marquee
- applies-when: web-surface and has-motion; every strip of text, logos, reviews or cards that scrolls by itself
- question: Is there no strip that scrolls by itself, its items set still in a row, a grid or a scroller the visitor moves, save one the brief names that holds nothing the visitor must read, compare or click?
- answered-by: look
- writes: self-scrolling strip
- yields-to: vault.carousel-timing
- source: WCAG 2.2 failure F16: with a scrolling ticker that cannot be paused, "Some users are unable to read the scrolling content"; NN/g, Nielsen, "Auto-Forwarding Carousels and Accordions" (19 Jan 2013): because it moves, users "assume that it might be an advertisement", and slow readers lose it before they finish; NN/g, "Homepage Design" (15 Mar 2024): "moving elements are often assumed to be ads"; MDN, `marquee` (as read Dec 2026): deprecated, "its use is strongly discouraged"; impeccable 4.5.0 detector rule `marquee`; strength: domain evidence
- era: timeless
- owner: vault
- stage: treatment
- target: Set logos, reviews and cards still, in a row, a grid or a scroller the visitor moves; let a strip scroll by itself only where the brief names it and the visitor need not read, compare or click anything in it.
- reasons: design-critique/references/motion-access.md#no-self-scrolling-strip
- ledger: NEW2-16
- status: staged

### vault.entrance-visible
- applies-when: web-surface and has-motion; every part that animates in on load or on scroll
- question: With script off, and again with script on, every animation and transition removed and the page scrolled to its end, is each part that animates in shown in full, at its final place and full opacity?
- answered-by: script
- writes: state before the entrance
- yields-to: none
- source: NN/g, "Scroll Fading 101" (8 Dec 2023): where content had not yet faded in, many participants "assumed there was nothing else to be found on the page"; GOV.UK Service Manual, "Building a robust frontend using progressive enhancement" (as read Dec 2026): "The JavaScript layer is not fault-tolerant"; web.dev, "Optimize Largest Contentful Paint" (as read Dec 2026): a main element "hidden until the JavaScript code finishes loading" shows late; impeccable 4.5.0 `animate`: "Keep content visible in the default state so failed scripts do not hide the page"; strength: domain evidence
- era: dated 2027-12-27
- owner: vault
- stage: function
- target: Leave every part visible in the base styles, and let only the code that plays an entrance set its hidden start.
- script: owed
- reasons: design-critique/references/motion-access.md#content-shows-without-its-entrance
- ledger: NEW2-59
- status: staged
