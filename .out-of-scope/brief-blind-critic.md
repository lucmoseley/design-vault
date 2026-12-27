# A critic that reads a first screen without the brief

A design round has no separate critic that is given only a first screen, says what the page is, who it is for and why they should care, and has its answer compared with the brief. A fresh critic that holds the brief asks this, as design-critique §2's 5-second test (#807). <!-- ruling:R807-1 -->

## Why this is out of scope

Holding the brief does not hide the fault. Measured with `claude-opus-5-6` on 27 Dec 2026, on the recall kit's six landing pages, each as a clear first screen and a vague one that never names the kind of product, three runs each:

| Critic | Vague screens it says do not tell what the page is | Clear ones it passes on that | Tokens a screen |
| --- | --- | --- | --- |
| Given the brief, asked the 5-second test | 18 of 18 | 18 of 18 | 14k |
| Given no brief, its answer then matched to the brief | 18 of 18 | 18 of 18 | 20k |

The same holds when the test is one lens among many. On the kit's `p01`, whose own hero never says it sells a phone, all 18 critic replies stored from #829 (4 plain, 14 whole-page and its variants) name that fault, each at P0 or P1.

No published study found compares the two on a page's first screen.

## What would reopen it

A page whose first screen people misread, and which the round's critics passed. A model with no brief still knows more than a visitor, so test it on that page before adding it. Brand art and social images were not measured.
