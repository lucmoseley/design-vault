# Links

The source checks behind the records are on design-vault#792: https://github.com/lucmoseley/design-vault-tracker/issues/792#issuecomment-8131976800.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. Which cue marks a link belongs to [text-presentation.md](text-presentation.md#the-link-rule), visited links to [the same file](text-presentation.md#visited-links), and leaving the site without a warning box to [interaction-and-forms.md](interaction-and-forms.md#leaving-the-site-is-not-interrupted).

## Principles

### What a link says

Records: `vault.link-text`, `vault.link-text-unique`.

- **Why.** People scan a page by its links and read their first words. A screen reader can list the links alone, where five entries saying "Read more" tell its user nothing.
- **Trade-off.** WCAG accepts a vague link whose sentence explains it. The record asks for more, because the list of links and the scanning eye both lose the sentence.
- **Clash.** `vault.label-in-name` needs a link's hidden name to contain its visible words, so add to them and do not replace them.

### The hue of a link

Records: `vault.link-hue`, `vault.link-red-green`.

- **Why.** Blue is the colour people most expect of a link, and any other works nearly as well once it stands clear of the text and means only one thing.
- **Trade-off.** An editorial page may leave links in the text colour and rely on the underline.
- **Clash.** `vault.status-hue` gives blue to information and red to errors. A brand whose action colour is red keeps it for links, underlined. `vault.link-style` lets a colour at 3:1 replace the underline, save a red or a green, which `vault.link-red-green` keeps underlined.

### The underline

Records: `vault.link-underline-weight`, `vault.link-underline-offset`, `vault.link-underline-colour`.

- **Why.** The browser's own line sits tight under the letters. Solid is the form a reader knows: browsers draw dots under an abbreviation and waves under a misspelling.
- **Trade-off.** A thick, coloured line half behind the words is a known way to give a link character (Refactoring UI). The rules file or direction card can choose it.
- **Descenders.** A "g" hangs about 0.21 em, so near the top of the range the line clears it, and below that the gap `vault.skip-ink` leaves does the work.

### A pressed link

Record: `vault.link-press`.

- **Why.** On a slow page a changed colour is the only sign that the press was taken.
- **Trade-off.** One more colour to choose and check for contrast.
- **Clash.** `vault.press-state` shows a press by a fill, a shadow or a scale. A link in a sentence has no fill or shadow, and scaling it would shift the line, so its colour does the work.

### Which words and where

Records: `vault.link-span`, `vault.link-place`.

- **Why.** A link over a whole sentence hides the word that matters. A link at the end lets the reader finish the thought, and know what the link is for, before choosing.
- **Trade-off.** A very short link is hard to tap. Take in the next telling word before linking the whole sentence.
- **Clash.** `vault.target-size` exempts links in running text from its floor.

### How many links

Records: `vault.link-count`, `vault.page-links`.

- **Why.** Each link is a small decision that breaks the reading.
- **Trade-off.** No source gives a number, for a passage or a page. Two a sentence leaves room for a pair ("terms and privacy policy").
- **Clash.** `vault.related-links` gathers optional reading at the end, which `vault.page-links` leaves alone.

### New tabs

Records: `vault.new-tab`, `vault.new-tab-mark`, `vault.new-tab-visible`.

- **Why.** A new tab breaks the Back button and can go unnoticed by someone who cannot see it open. Anyone who wants one can open it themselves.
- **Trade-off.** Losing a part-filled form is worse than an extra tab.
- **Clash.** Atlassian opens external sites in a new tab. The record follows GOV.UK and NN/g, for whom leaving the site is not a reason.

### Links to other sites

Record: `vault.external-mark`.

- **Why.** An icon on some links tells the reader that the bare ones stay on the site.
- **Trade-off.** GOV.UK uses no icon at all and relies on the words.
- **Clash.** `vault.exit-warning-look` puts the destination in the link's words, which an indicator never replaces. A site may still carry one; this record keeps it the same on every outbound link.

### Links to files

Record: `vault.file-link`.

- **Why.** A file may download, open another app or use up a phone's data.
- **Trade-off.** The size has to be kept right when the file changes, so let the build write it.
- **Clash.** None known.

### Links behind a sign-in

Record: `vault.login-link`.

- **Why.** Meeting a sign-in page after a promising link wastes the visit.
- **Trade-off.** None known.
- **Clash.** `vault.icon-use` wants icons labelled; a lock with a text name passes here, and words satisfy both.

### Further reading

Record: `vault.related-links`.

- **Why.** Links in the middle of an argument pull people away from it, and readers in USWDS's test looked for references at the bottom.
- **Trade-off.** GOV.UK bans the block at the end, because a reader who needs a link should not have to hunt for it and loose lists of "more information" help nobody. Needed links therefore stay in the text, and the block holds only what is optional, named entry by entry.
- **Clash.** None known.

### Phone numbers

Record: `vault.phone-link`.

- **Why.** On a phone one tap places the call, and the country code makes it work from abroad. The number stays readable for anyone dialling by hand.
- **Trade-off.** GOV.UK would hide the link on devices that cannot call, where it opens a setup screen. No page can tell which devices those are, and many computers now place calls.
- **Clash.** None known.

### What a task costs

Record: `vault.task-cost`.

- **Why.** A fee found after the click feels hidden, and it may decide which task the visitor picks.
- **Trade-off.** A fee that varies needs a "from", or the page that explains it.
- **Clash.** None known.
