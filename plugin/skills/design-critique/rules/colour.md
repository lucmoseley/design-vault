# Rule records: colour

The palette and how colour is used: its roles and distances, logo anchors, tints, contrast minimums, colour as a signal and the theme. The form is [rules.md](../rules.md)'s.

### vault.contrast
- applies-when: web-surface; every line of text, at desktop and phone width
- question: Does all text, generated `::before` and `::after` text included, reach 4.5:1 contrast against what is drawn behind it, or 3:1 where it is large (24 px, or 18.66 px bold), save text in a disabled control, pure decoration, or a logotype the project's rules file names by its CSS selector in §4, which the script exempts and reports?
- answered-by: script
- writes: text contrast
- yields-to: none
- source: WCAG 2.2 success criterion 1.4.3 Contrast (Minimum); strength: WCAG 2.2 AA
- era: timeless
- owner: vault
- stage: value
- script: check-access.py <page> --out <dir>
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: BTN-8, BTN-95, COL-1, COL-2, COL-11, COL-14, COL-21, COL-53, COL-65, COL-66, COL-71, FRM-71, SUR-104, TXL-4, TYS-9, TYS-47
- status: live

### vault.colour-look
- applies-when: web-surface; every state, error, required field, selected option, chart series or other meaning shown in colour, links inside a line of text, a hover tint and a press's darker fill aside
- question: Is every meaning colour carries also carried by text, an icon, a shape or a position, so a visitor who cannot tell the colours apart still gets it?
- answered-by: builder
- writes: colour signal
- yields-to: vault.colour-script
- source: WCAG 2.2 success criterion 1.4.1 Use of Color, and its Understanding page (source changed 16 Nov 2026); strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: treatment
- target: Carry every meaning shown in colour by text, an icon, a shape or a position as well.
- reasons: design-critique/references/brand-palette.md#colour-never-carries-meaning-alone
- ledger: BTN-74, COL-4, COL-36, COL-60, COL-62, COL-106, FFB-1, FFB-7, IMG-31, IMG-32, IMG-59, NAV-114, NAV-262, OTH-21, OTH-24
- status: live

### vault.marks-stand-out
- applies-when: web-surface; every view a reader acts from or finds their place in, and in it each mark they must pick out at a glance: where they are, what is selected, what is due now against later, a changed or unavailable item, a warning, the figure they act on; never continuous prose with no state or rank to show
- question: With the marks this view needs listed first, from what its reader comes to do, does each one at a squint, its words unread, differ visibly by weight, size, space, shape or colour from its neighbours and from any mark that asks something else of the reader, and does what colour the page uses go to a mark that needs it before decoration, marks that stand out in greys passing as they are and a state left plain so that the open ones stand out being no fault?
- answered-by: whole-page
- writes: visibility of states and ranks
- yields-to: vault.colour-look, vault.calm-colour-share, level 2
- source: GOV.UK Design System, Complete multiple tasks (as read Dec 2026): a finished task is "black text with no background colour. This will draw more attention to tasks that require action"; NN/g, Gordon, "Visual Hierarchy in UX: Definition" (2021): hierarchy comes from "the contrast in value and saturation between the element and the context in which it appears", from scale and from grouping; impeccable 4.5.0 `colorize.md`: on Operate and Read, colour "primarily encodes action, selection, status, wayfinding, and reading hierarchy"; no source says how much a mark must differ, so the question is the house's; strength: design-system guidance
- era: timeless
- owner: vault
- stage: role
- target: Write down the marks the reader's task needs before styling any; blur the page, strengthen each mark that sinks into its neighbours or passes for one with another meaning, and give a mark the colour before any decoration has it; where a page looks dull, strengthen a mark rather than add colour.
- reasons: design-critique/references/brand-palette.md#the-readers-marks-stand-out
- ledger: TXL-90
- status: live

### vault.palette-roles
- applies-when: any; every colour in the palette
- question: Does every palette colour hold a job (the main action, text, ground, surface, border, a status), each job one hue family laid out as a ramp of lightness steps, the body of the palette in near hues with one contrasting hue given a single job as the figure, every colour picked in OKLCH or measured in CIELAB rather than HSL, and is a colour with no job dropped?
- answered-by: builder
- writes: palette
- yields-to: vault.logo-anchors, vault.contrast, level 2
- source: Schloss and Palmer 2011 (docs/research/brand-palette.md); Material 3, Radix Colors, Carbon, Apple HIG; W3C CSS Color 4; strength: published research and design-system guidance
- era: dated 2027-10-14
- owner: vault
- stage: role
- target: Name each colour by its job, give each job one hue family as a lightness ramp, keep most hues near each other with one contrasting figure hue for one job, work in OKLCH, and drop any colour with no job.
- reasons: design-critique/references/brand-palette.md#a-palette-is-roles
- ledger: BTN-13, COL-22, COL-23, COL-25, COL-32, COL-33, COL-34, COL-42, COL-43, COL-78, SUR-62
- status: live

### vault.render-palette-look
- applies-when: brand-art; every render whose brief rules a palette
- question: Leaving aside its shadows, its glints and the soft blends between two ruled colours, does the bulk of the render read as the colours the brief rules, and does every ruled colour appear in it?
- answered-by: builder
- writes: palette
- yields-to: vault.palette-roles, level 2
- source: #338's research (docs/research/render-palette-plain-area.md §1): each pixel's distance to its nearest palette colour is the published measure (Lin & Hanrahan 2013), read in both directions, every image colour near a palette colour and every palette colour present (Aharoni et al. 2025); no study, standard or brand tool sets how much of a render may stray, and a render that kept its palette failed every strict line on its shading, so where the bulk ends is the critic's judgement, no number having been found (#339 closed not planned; #350 ruled no look test); strength: published research for what to look at, the critic's judgement for the line
- era: timeless
- owner: vault
- stage: treatment
- target: Prompt and pick renders whose broad areas sit in the brief's ruled colours, each of them used somewhere, with only shading, highlights and blends between them falling outside.
- reasons: design-round/references/prompts.md#art-direction--the-model-agnostic-template
- ledger: none
- status: live

### vault.colour-distance
- applies-when: any; every pair of colours that can share a view, a ramp's own steps aside
- question: Measured in ΔE00 (never ΔEOK scaled), is every pair of colours that can share a view either one token or as far apart as the lookup below asks, with two meanings in one view also carried by a label or an icon?
- answered-by: builder
- writes: colour difference
- yields-to: vault.logo-anchors, vault.contrast, level 2
- source: W3C CSS Color 4 §14.2.1 for under 2; Brychtová and Çöltekin 2016 for 10 between meanings; the founder's ruling on #178 for 20 on small marks; four proxies for the near-miss line at 10 (docs/research/de00-thresholds.md); design systems' surface layering for 3 on surfaces (docs/research/de00-greys.md); Williams, The Non-Designer's Design Book, and Apple HIG Color for the rule; strength: founder ruling for 20, practitioner research for 10 and 3, standard and peer-reviewed research for the rest
- era: timeless
- owner: vault
- stage: value
- inputs: ΔE00 between the pair; whether they are two large greys near the page ground sharing an edge (a grey tinted up to OKLCH chroma 0.05 counts as grey); whether they carry two meanings in one view; whether either is a small mark (a dot, a thin line, small text)
- output: under 2, one token; two large greys near the ground sharing an edge, 3 or more; two meanings, 10 or more on large areas and 20 or more on small marks; any other pair, 10 or more; a pair between 2 and its line is a near-miss to snap together or move apart
- target: Run design-project's palette.py over the palette and the logo colours, and snap together or move apart every pair it flags.
- reasons: design-critique/references/brand-palette.md#the-same-colour-or-clearly-different
- ledger: COL-4, COL-6, COL-34, COL-36, COL-62, COL-78, COL-106, SUR-62
- status: live

### vault.logo-anchors
- applies-when: any; a project with a client logo or a brand colour the client chose, against every palette colour
- question: Is each logo colour held fixed unless the client opens it, either joining the palette as a token with a job or declared logo-only, with neutrals and dark grounds taking an anchor's hue at low chroma, every other hue a figure with one job, the palette moved to the anchor and never the anchor to the palette, any hue shift toward the main hue (at most 15°) made to interface colours only, an anchor that fails 4.5:1 as text given a text-safe partner, and every ground drawn from an anchor's hue clearing 3:1 against every logo colour?
- answered-by: builder
- writes: palette anchors
- yields-to: vault.contrast, level 2
- source: W3C Understanding SC 1.4.3 and 1.4.11, on logo colours fixed by brand guidelines; GOV.UK's palette drawn from its wordmark, Material 3's fidelity scheme and harmonize, Spotify's logo kept apart from its interface colours; impeccable `colorize` (weak); the house, from Manta's and mmm-infra's measured cases, for measuring against anchors and who moves; strength: design-system guidance
- era: dated 2027-10-14
- owner: vault
- stage: role
- target: Ask whether the logo's colours are fixed; build the palette around them in OKLCH, tinting neutrals and dark grounds toward an anchor's hue, and snap any near-miss palette colour to the anchor, never the logo file to the palette.
- reasons: design-critique/references/brand-palette.md#fixed-logo-colours-are-anchors
- ledger: COL-14, COL-21, COL-28, COL-32, COL-35, COL-78
- status: live

### vault.text-tint
- applies-when: web-surface; every text colour and neutral grey
- question: Is any tint on text and neutral greys toward the brand's main hue alone, never toward a spot accent, at about OKLCH chroma 0.01–0.03 (up to 0.05 for a deliberate blue-grey) falling toward white, made in OKLCH or HCT rather than HSL or Sass `darken()` and `lighten()`; on a page of several strong hues or many photographs, the dominant hue or pure grey as the project's rules file picks; and secondary text on a coloured ground in that ground's own hue at another lightness?
- answered-by: builder
- writes: text tint
- yields-to: vault.contrast, level 2
- source: Material 3 `material-color-utilities`, Radix Colors, Tailwind v4 neutrals; Evil Martians on OKLCH, Sitnik and Turner 2025; impeccable `colorize` (weak); strength: design-system guidance
- era: dated 2027-10-14
- owner: vault
- stage: treatment
- target: Tint text and greys toward the main hue at low chroma in OKLCH, or keep them pure grey; on a coloured ground, take that ground's hue for secondary text; measure contrast after tinting on every ground.
- reasons: design-critique/references/text-presentation.md#the-tint-rule
- ledger: COL-15, COL-40, COL-41, COL-42, COL-43, COL-53
- status: live

### vault.dna-near-black
- applies-when: web-surface; every near-black ground and text colour, on a project that takes the House DNA
- question: Is each near-black either tinted toward the brand's main hue as `vault.text-tint` sets, or a pure grey that the rules file or the brief picks?
- answered-by: whole-page
- writes: near-black
- yields-to: vault.text-tint, vault.logo-anchors, level 2
- source: House DNA `never` line 5, from Anthropic `frontend-design` SKILL.md (anthropics/skills 41bbe19, 3 Sep 2026), trait 5, template chrome; strength: model maker's AI-look calibration
- era: dated 2027-04-14
- owner: vault
- stage: treatment
- target: Take every near-black from the palette, tinted toward the main hue at low chroma, or pure grey only where the brief or the rules file picks it.
- reasons: design-critique/references/text-presentation.md#near-black-and-the-house-dna
- ledger: none
- status: live

### vault.chroma-ends
- applies-when: any; every colour near white or near black
- question: Does each colour's chroma fall as its lightness nears white or black, staying inside the gamut there?
- answered-by: whole-page
- writes: chroma at the ends
- yields-to: vault.text-tint, level 2
- source: W3C CSS Color 4 gamut mapping; strength: standard
- era: timeless
- owner: vault
- stage: treatment
- target: Lower chroma on the lightest and darkest steps of every ramp.
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: COL-40
- status: live

### vault.theme
- applies-when: web-surface; every page, in each theme it ships
- question: Does a project with both themes follow the visitor's system setting, one with a single theme ship light unless its rules file rules dark, and is any dark theme designed for its own grounds rather than the light one inverted?
- answered-by: whole-page
- writes: theme
- yields-to: vault.dark-palette, level 2
- source: Apple HIG Dark Mode (6 Aug 2024, as read Dec 2026): people "generally expect all apps and games to respect their preference", a dark-only interface "in rare cases" such as "immersive media viewing", dark colours that "aren't necessarily inversions of their light counterparts"; NN/g, Budiu, "Dark Mode vs. Light Mode" (2 Feb 2020): "in users with normal vision, light mode leads to better performance most of the time", so no dark default for "the general population"; strength: domain evidence
- era: dated 2027-12-27
- owner: vault
- stage: function
- target: Follow `prefers-color-scheme` where both themes exist; ship light for reading where one does, unless the rules file rules dark; design a dark theme's grounds, text and elevation for dark.
- reasons: design-critique/references/colour-schemes.md#which-themes-the-site-ships
- ledger: COL-46, COL-47, COL-49, COL-78, OTH-47, SUR-65
- status: live

### vault.body-ink
- applies-when: web-surface; body text on a light ground
- inputs: the ground's lightness, the text's role
- output: text declared `secondary-text` is left to `vault.text-steps`. The script does not judge the 12:1
- question: Is body text on a light ground a near-black or dark grey at 7:1 or more against its ground, about 12:1 where the brand allows, rather than a mid grey?
- answered-by: script
- writes: body text colour
- yields-to: level 2
- source: Apple HIG Dark Mode, "no lower than 4.5:1 … strive for a contrast ratio of 7:1, especially in small text" (6 Aug 2024); USWDS Color, "Avoiding pure black text on a white background helps dyslexia, Irlen Syndrome, light sensitivity, and autism" (as read Oct 2026); Butterick, Practical Typography, "Color", "on screen, dark-gray text can be more comfortable to read than black text"; Typography Handbook (2026), "#161616 or #333 is easier to read at length with no accessibility cost"; the 12:1 aim is #333 on white (12.6:1), the house's reading of that example and of Legge (1987) read second-hand in research B1.2; strength: design-system guidance
- era: timeless
- owner: vault
- stage: value
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/text-presentation.md#near-black-body-text
- ledger: COL-17, TYS-47
- status: live

### vault.text-steps
- applies-when: web-surface; every ground that holds text
- question: Does each ground hold at most two readable text colours, primary about 12:1 and secondary 4.5:1 or more, a status or link hue aside, each a solid colour measured on that ground, plus a defined placeholder colour at 4.5:1 and a defined disabled colour, with further rank carried by weight, size and space rather than a third grey?
- answered-by: script
- writes: text colour steps
- yields-to: level 2
- source: Radix Colors, "Understanding the scale", steps 11 and 12 "designed for text", low- and high-contrast (as read Oct 2026); Apple HIG Color, label and secondary label (16 Dec 2025); W3C Understanding SC 1.4.3, which "applies to … placeholder text" and exempts disabled controls; NN/g, Gordon, "Visual Hierarchy in UX" (2021); the primary's 12:1 is the house's figure, as in `vault.body-ink`; strength: design-system guidance
- era: timeless
- owner: vault
- stage: value
- inputs: the grounds that hold text, the text's role (primary, secondary, placeholder, disabled)
- output: per ground, primary about 12:1 and secondary 4.5:1 or more, both solid; placeholder 4.5:1 or more; disabled defined, free of the contrast floor and may be an opacity; a third readable grey is refused, and its rank goes to weight, size or space. The script counts greys (OKLCH chroma under 0.05), a disabled control and its label left out; it judges neither the 12:1 nor the placeholder and disabled colours
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/text-presentation.md#two-text-colours-per-ground
- ledger: COL-18, TYS-27
- status: live

### vault.text-on-dark
- applies-when: web-surface; text on a dark ground: a dark theme, a night section, a dark nav or footer
- question: On a dark ground, is primary text an off-white at about 10:1 rather than pure white on near-black, secondary text 7:1 or more where it is small, and is a status shown by a coloured border, icon or chip beside off-white text rather than by small coloured text?
- answered-by: script
- writes: text colour on dark
- yields-to: level 2
- source: Typography Handbook, "Dark mode typography" (2026), text #e0e0e0–#f0f0f0 on #121212–#1a1a1a, "around 10:1 rather than the maximum possible"; Apple HIG Dark Mode, 4.5:1 floor and "strive for … 7:1, especially in small text" (6 Aug 2024); Apple HIG Color, "Color in lightweight text or small areas can make them harder to see" (16 Dec 2025); strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: value
- inputs: the ground's colour, the text's role and size
- output: primary off-white at about 10:1 (never pure #FFF on #000); secondary 7:1 or more under 24 px (18.66 px bold), 4.5:1 at or above; status carried by a border, icon or chip with off-white text. The script judges neither the 10:1 nor that the border, icon or chip is there
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/text-presentation.md#text-on-a-dark-ground
- ledger: COL-52
- status: live

### vault.controls-on-photo
- applies-when: web-surface; every control set over a photograph or video: carousel arrows and page dots, save and share buttons
- question: Does each control over a photo or video carry its own backdrop, halo or shadow so its glyph or edge holds 3:1 against the lightest and darkest image under it, and does the current page dot differ from the rest by fill, size or shape rather than a slight opacity change?
- answered-by: script
- writes: control contrast on images
- yields-to: level 2
- source: Baymard, "Page Control UI" (15 May 2026), "a light dot on a light sky or a dark dot on a dark product image can disappear entirely. A semi-transparent backdrop or subtle drop shadow behind the indicator group is an effective solution", and a faint opacity difference "can render the active state invisible"; NN/g, Pernice, "Carousel Usability" (2013, reviewed Aug 2026), buttons "on top of a busy background are not easy to notice or click"; Apple HIG Page controls, "A solid dot denotes the current page" (2023); W3C Understanding SC 1.4.11 and technique G18; strength: WCAG 2.2 AA for the 3:1, expert guidance for the rest
- era: timeless
- owner: vault
- stage: treatment
- target: Give every control on a photo or video its own backdrop or shadow, clearing 3:1 over the worst image under it, and mark the current dot by fill or size.
- script: check-access.py <page> --out <dir> [--parts <declaration>]
- parts: image, video
- reasons: design-critique/references/text-presentation.md#controls-on-photos
- ledger: COL-77, BTN-10
- status: live

### vault.dark-ground
- applies-when: web-surface; the base ground of a dark theme or a dark section
- inputs: the ground's lightness, whether the page holds a video
- output: the script takes pure black on a page with a video as a media view; it does not tell a slide view
- question: Is each dark base ground a near-black, OKLCH lightness about 0.18–0.22 (#121212 to #1a1a1a as a pure grey), rather than pure black, save a slide or media view watched in a dim room, which may take black?
- answered-by: script
- writes: dark ground lightness
- yields-to: level 2
- source: material-components-android `docs/theming/Dark.md` (16 May 2024, as read Oct 2026): background and surface "dark grey instead of black, which increases visibility for shadows and also reduces eye strain for light text"; Typography Handbook, "Dark mode typography" (updated for 2026): pure black under white text "causes halation", and "A background of #121212 – #1a1a1a"; Butterick, "Presentations": a slide in a dimmed room starts "with a black background. Not dark gray"; strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- target: Set a dark base ground near black, OKLCH L about 0.18–0.22 and tinted as `vault.dna-near-black` allows, never #000, unless it is a slide or media view meant for a dim room; raise surfaces above it per `vault.dark-elevation`.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/text-presentation.md#a-dark-ground-is-near-black
- ledger: COL-51
- status: live

### vault.colour-pair
- applies-when: web-surface; every element whose text colour or background colour the page sets
- question: Wherever the page sets a text colour, does it or an ancestor also set a background colour, and wherever it sets a background colour, a text colour, so a visitor's own default colours never meet the page's half of the pair?
- answered-by: script
- writes: text and background colour pairing
- yields-to: none
- source: WCAG 2.2 failure F24, "Failure of Success Criterion 1.4.3, 1.4.6 and 1.4.8 due to specifying foreground colors without specifying background colors or vice versa" (as read Oct 2026); strength: WCAG 2.2 failure technique
- era: timeless
- owner: vault
- stage: value
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/surface-styling.md#colour-pairs
- ledger: COL-105
- status: live

### vault.image-fallback-colour
- applies-when: web-surface; every element that sets text over a background image
- inputs: the fallback colour, the text's colour, size and weight
- output: the text floor of `vault.contrast` on the fallback, the image blocked; the script does not judge an image drawn by a pseudo-element or an `img` behind the text
- question: Does every element that sets text over a background image also set a background-color beneath the image that holds the text's contrast if the image does not load?
- answered-by: script
- writes: fallback colour under a background image
- yields-to: none
- source: MDN, "Backgrounds and borders", Accessibility considerations: "you should also specify a `background-color` that will allow the text to be legible if the image does not load"; WCAG 2.2 failure F24: background colour may be set by a background image, whose contrast is checked in case images are not displayed (both as read Oct 2026); strength: platform documentation and WCAG failure technique
- era: timeless
- owner: vault
- stage: value
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/surface-styling.md#colour-pairs
- ledger: COL-12
- status: live

### vault.color-scheme
- applies-when: web-surface; the page's root and head
- inputs: the root's color-scheme, the meta tag, the ground under each scheme
- output: the script takes the schemes a page styles from the ground it draws under each, and reads "before any CSS" as no filled `style` or stylesheet link ahead of the meta
- question: Does the page declare `color-scheme` on `:root`, naming each scheme it styles (`light`, `dark` or both), with a matching color-scheme meta tag in the head before any CSS?
- answered-by: script
- writes: color-scheme
- yields-to: vault.theme
- source: MDN, `color-scheme` (last modified 21 Jul 2026, as read Oct 2026): the browser matches "The color of the canvas surface", scrollbars, form controls and "other browser-provided UI"; declare it on `:root` and in a `<meta name="color-scheme">` before the CSS to avoid "unwanted screen flashes"; strength: platform documentation
- era: dated 2027-10-19
- owner: vault
- stage: value
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/surface-styling.md#browser-drawn-parts-follow-the-scheme
- ledger: COL-99
- status: live

### vault.caption-colours
- applies-when: web-surface and has-motion; every video with captions
- question: Does every author `::cue` rule that sets a caption colour or background set both, and does its text hold 4.5:1 against that background, drawn over black and over white where it is translucent, as the WebVTT default of white on black at 80% opacity does?
- answered-by: script
- writes: caption colours
- yields-to: none
- source: W3C WebVTT §7, CSS rendering: cue `color` "rgba(255,255,255,1)" and cue background "rgba(0,0,0,0.8)"; WCAG 2.2 SC 1.4.3, 4.5:1 for text (all as read Oct 2026); strength: web standard
- era: timeless
- owner: vault
- stage: treatment
- target: Leave captions white on 80% black, or style `::cue` with its own background, and hold its text to 4.5:1 on that background over any frame.
- parts: video
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/surface-styling.md#caption-colours
- ledger: COL-104
- status: live

### vault.caption-settings
- applies-when: web-surface and has-motion; every video with captions in a custom player
- question: Does a custom player leave the viewer able to change caption colour, opacity, size and background, as the browser's own caption settings do?
- answered-by: builder
- writes: caption settings
- yields-to: vault.caption-colours
- source: 47 CFR 79.103(c): US video apparatus lets the viewer set caption character colour, opacity, size, background colour and opacity, and edges (as read Oct 2026); strength: US regulation
- era: timeless
- owner: vault
- stage: treatment
- target: In a custom player, keep the viewer's caption colour, size and background settings.
- parts: video
- reasons: design-critique/references/surface-styling.md#caption-colours
- ledger: COL-104
- status: live

### vault.colour-in-place
- applies-when: any; every palette colour, while it is chosen
- question: Was each palette colour judged rendered on every ground it will sit on and beside the neighbours it will touch, rather than as a swatch on white?
- answered-by: builder
- writes: where a colour is judged
- yields-to: level 2
- source: Chevreul, The Principles of Harmony and Contrast of Colours, tr. Martel, §16: two contiguous colours "will appear as dissimilar as possible, both in their optical composition and in the height of their tone"; Butterick, Practical Typography, "Presentations": a pale grey reads as grey beside white and as white on its own, "an optical phenomenon known as simultaneous contrast"; strength: published research
- era: timeless
- owner: vault
- stage: role
- target: Judge and adjust each palette colour rendered on every ground it will sit on and beside each neighbour it will touch, never as a swatch on white.
- reasons: design-critique/references/colour-interaction.md#a-colour-is-judged-in-place
- ledger: COL-108
- status: live

### vault.vibrating-edge
- applies-when: any; every edge where two saturated colours of strongly different hue touch: a coloured button on a coloured ground, coloured text on a coloured field, a logo colour on a brand field
- question: Where two saturated colours of strongly different hue touch below a contrast ratio of 3:1, with no white or black between them, does their edge, seen rendered, hold still rather than shimmer or seem to float?
- answered-by: builder
- writes: adjacent saturated pair
- yields-to: level 2
- source: MDN, "Colors and luminance", working with blue (as read Oct 2026): "a pure red and a pure blue color that are immediately adjacent and touching may 'shimmer'"; Adobe Spectrum, "Using color": colours with "a high degree of hue contrast with near-equal saturation or lightness" create "a visual illusion of depth or vibration (chromostereopsis)", and "Use static white or static black components instead of colored components on top of color or image backgrounds"; a pair at 3:1 or more has a clear lightness edge and is not judged, and below it the pair is looked at rendered, as docs/research/brand-palette.md §1.2 says, since no source gives the gap where vibration stops (its Gaps 2); strength: platform documentation and design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Where two saturated colours of strongly different hue must touch, separate them in lightness to a contrast ratio of 3:1 or more, or set white or black between them.
- reasons: design-critique/references/colour-interaction.md#vibrating-edges
- ledger: COL-107
- status: live

### vault.imagery-colour
- applies-when: web-surface; every part on or beside a photograph or artwork: a hero's text and buttons, a card over its image, a section beside its illustration
- question: Do the colours of parts near a photograph or artwork sit with it, accents drawn from the image or checked beside it, while controls over a colourful image stay neutral or clearly apart from its colours?
- answered-by: builder
- writes: colour near imagery
- yields-to: vault.logo-anchors, vault.palette-roles, level 2
- source: Apple Human Interface Guidelines, Color, best practices (changed Dec 2025): "Consider how artwork and translucency affect nearby colors", and "Avoid using similar colors in control labels if your app has a colorful background"; material-components-android, Color, content-based dynamic colour (as read Oct 2026): a scheme derived from in-app content "such as album artwork, a brand logo, or a video tile"; the founder on lucmoseley/mmm-infra#8, "it's hard to choose the right colors before having the right photograph ... it's also hard to choose the right photo before having the right colour palette" (docs/research/past-design-rejections.md B11); strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: role
- target: Choose the palette with the key photograph or artwork in view, drawing accents from it or checking them beside it, and keep controls over a colourful image neutral or clearly apart from its colours.
- reasons: design-critique/references/colour-interaction.md#colour-from-imagery
- ledger: COL-55
- status: live

### vault.contrast-ladder
- applies-when: web-surface; every line of text, every icon and every edge, at desktop and phone width
- question: Does each part keep the contrast its role takes in the lookup below, against what is drawn next to it?
- answered-by: script
- writes: contrast by role
- yields-to: vault.contrast, vault.control-edges, vault.focus
- source: W3C Understanding SC 1.4.3, 1.4.6 and 1.4.11 (WCAG 2.2, 2023; pages updated 6 Sep 2026), thin strokes harder to read at low contrast, an icon that identifies a control at 3:1, a boundary needed only where nothing else shows the control, and thin lines rendered fainter than their colour; Apple HIG Dark Mode, "strive for a contrast ratio of 7:1, especially in small text" (6 Aug 2024); decorative edges in @atlaskit/tokens 20.6.1 `color.border` (1.35:1 light, 1.39:1 dark), Material 3 `outlineVariant` (1.6:1 light, 2.0:1 dark, Compose tokens v0_210) and GOV.UK `border` (1.6:1), all as read Oct 2026; Material 3 contrast curves, `outline` 3 → 4.5 and `on_surface_variant` 4.5 → 7 from standard to medium contrast, alike in light and dark (material-color-utilities `color_spec_2021.ts`, changed 20 Jan 2026, read 19 Oct 2026); strength: design-system guidance over WCAG 2.2 AA, the 7:1 aim for thin faces, the 4.5:1 aim for 1 px lines and `prefers-contrast: more` read as Material's medium contrast level the house's mapping
- era: timeless
- owner: vault
- stage: value
- inputs: the part's role; for text, its size and weight and the face's stem (face-profile.py `stem`)
- output: body and secondary text 4.5:1, aiming at 7:1 (SC 1.4.6) where the face's stem is under 0.06 em or the weight is under 400; large text (24 px, or 18.66 px at 700) 3:1, aiming at 4.5:1 on the same thin-face terms; an icon or edge that is a control's only identifier, a state mark and a chart mark 3:1, a 1 px line aiming at 4.5:1 because anti-aliasing fades it; an icon beside its own text label, no floor; a decorative edge or divider about 1.3–2:1 and no floor; focus, as `vault.focus` measures it; disabled, as `vault.disabled-legibility` sets it. Rungs, floor first, the last also the rung under `prefers-contrast: more`: body and secondary text 4.5:1 then 7:1; large text 3:1 then 4.5:1; an icon or edge that alone identifies a control, a control on a photo, a state mark and a chart mark 3:1 then 4.5:1. A part's rung is the highest of its role's it clears
- script: check-access.py <page> --out <dir>
- reasons: design-critique/references/edges-and-contrast.md#contrast-by-role
- ledger: COL-1, COL-2, COL-71
- status: live

### vault.theme-contrast
- applies-when: web-surface; every colour scheme the page ships: light, dark, and `prefers-contrast: more` where the page styles it
- question: Measured in each colour scheme the page ships, separately, does every part reach the contrast `vault.contrast-ladder` gives its role, on the same rung in light and dark and a higher rung under more contrast?
- answered-by: script
- writes: contrast per colour scheme
- yields-to: vault.contrast-ladder
- source: Atlassian Elevation, "Don't assume that because UI is accessible in light mode, it will be in dark mode", and its increased-contrast themes (@atlaskit/tokens 20.6.1, as read Oct 2026); Apple HIG Accessibility, "check the minimum contrast in both light and dark appearances" (9 Jun 2025), and Color, an increased-contrast variant of each custom colour (16 Dec 2025); Material 3 contrast curves, one minimum per role in light and dark, rising with the contrast level, `outline` 3 → 4.5 and `on_surface_variant` 4.5 → 7 from standard to medium contrast (material-color-utilities `color_spec_2021.ts`, changed 20 Jan 2026, read 19 Oct 2026); strength: design-system guidance over WCAG 2.2 AA
- era: timeless
- owner: vault
- stage: value
- script: check-access.py <page> --out <dir>
- reasons: design-critique/references/edges-and-contrast.md#contrast-by-role
- ledger: COL-53, COL-57
- status: live

### vault.fill-text
- applies-when: web-surface; every piece of text and every icon on a coloured or dark fill: a button, badge, banner, band or section ground
- question: Does text on a fill take the polarity the lookup below gives, a mid-tone fill that fails 4.5:1 both ways moved lighter or darker rather than given a size workaround, and a same-hue text partner at least 50 USWDS grades from its fill?
- answered-by: script
- writes: text polarity on a fill
- yields-to: vault.contrast, vault.logo-anchors
- source: MDN `contrast-color()`, white or black by the greater contrast, mid-tones failing both (22 Apr 2026), Baseline 2026-04-10; USWDS magic number, a grade gap of 40 for AA large text, 50 for AA, 70 for AAA (as read Oct 2026); Atlassian inverse tokens on bold fills, with yellow's own warning.inverse; Radix Colors step 9, white text but for Sky, Mint, Lime, Yellow and Amber; Chrome, "CSS relative color syntax" (2023), an L* gap of about 50 for medium contrast; strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- inputs: the fill's relative luminance Y; for a same-hue partner, the two colours' USWDS grades or their OKLCH lightness
- output: white text where Y is under 0.179, where white and black tie at 4.58:1, black or the near-black text colour above it; a fill that leaves the chosen polarity under 4.5:1 moves away from Y 0.179; a same-hue partner 50 grades or more away (40 for large text and icons), about 0.5 OKLCH lightness (0.4 for large text and icons)
- target: Set white text on a fill whose luminance is under 0.179 and near-black text above it, and move a mid-tone fill until one of them clears 4.5:1.
- script: check-access.py <page> --out <dir>
- reasons: design-critique/references/edges-and-contrast.md#text-on-a-fill
- ledger: COL-14
- status: live

### vault.tone-colour-share
- applies-when: any; the whole asset, every view, against the tone the brief or direction card states in its tone line
- question: Does the share of the surface in colour fit the stated energy and the visitor mode by the lookup in `output`, with neutrals carrying the rest and one hue leading rather than several at equal weight?
- answered-by: whole-page
- writes: share of surface in colour
- yields-to: vault.calm-colour-share, vault.brand-layer, level 2
- source: Atlassian Design, Color, neutrals on "most backgrounds, text, and shapes"; USWDS theme tokens, 60/30/10 across the non-neutral families with the neutral base predominant; Reinecke and Gajos, CHI 2014, colourfulness appeal peaking moderate-to-high and varying by audience; Rauno, "Novelty" (Feb 2026), the small accent share; impeccable 4.5.0 `new-work.md` §4 colour strategies (as read Oct 2026); the bands are the house's lookup; strength: published research and design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: role
- inputs: the stated energy (calm, middle, loud); the visitor mode of the view or zone (operate or read, persuade or experience), a hero or marketing zone of a working product counting as persuade
- output: calm, any mode: restrained, neutrals carry the surface and colour sits on actions, status and one accent, about a tenth at most, never a target; operate or read, middle or loud: restrained too, going past the tenth only where the added colour marks state, category, selection or data, and never past full palette; persuade or experience, middle: full palette, the neutral base predominant and the colour split about 60/30/10 across its families; persuade or experience, loud: committed, one hue carrying 30–60% of the surface, or drenched, the surface in that hue; a tint under OKLCH chroma 0.05 counts as neutral
- target: Set how much of the surface is in colour from the tone's energy and the visitor mode by the lookup in `output`, let one hue lead, and keep neutrals on the rest.
- reasons: design-critique/references/tone.md#colour-share
- ledger: COL-24
- status: live

### vault.calm-colour-share
- applies-when: any; the whole asset, every view, against the tone the brief or direction card states in its tone line
- question: Where the brief's energy is calm, is a tenth of the page or less in colour (OKLCH chroma 0.05 or more), a page framed in it counted in the total area and never as colour?
- answered-by: script
- writes: share of surface in colour
- yields-to: none
- source: Atlassian Design, Color, neutrals on "most backgrounds, text, and shapes"; USWDS theme tokens, 60/30/10 across the non-neutral families with the neutral base predominant; Reinecke and Gajos, CHI 2014, colourfulness appeal peaking moderate-to-high and varying by audience; Rauno, "Novelty" (Feb 2026), the small accent share; impeccable 4.5.0 `new-work.md` §4 colour strategies (as read Oct 2026); the bands are the house's lookup; strength: published research and design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: role
- target: Keep colour on a calm page to a tenth of its surface or less; less is no fault.
- script: check-style.py <page> --out <dir> --brief energy=<calm, middle or loud> [--parts <declaration>]
- reasons: design-critique/references/tone.md#colour-share
- ledger: COL-24
- status: live

### vault.tone-saturation
- applies-when: any; every palette colour, against the tone the brief or direction card states in its tone line
- question: Does the palette's chroma sit at the stated energy, higher for a louder tone and lower for a calmer one, with the highest chroma spent where attention should go, no neon outside it, and every colour inside the display's gamut?
- answered-by: whole-page
- writes: saturation
- yields-to: vault.contrast, vault.logo-anchors, vault.brand-layer, level 2
- source: Valdez and Mehrabian 1994, J Exp Psych: General 123(4), "Arousal = -.31B + .60S"; Wilms and Oberfeld 2018, Psychological Research 82(5), saturated and bright colours with higher arousal; NN/g, Gordon, "Good Visual Design" (14 Nov 2025), one site's greens "neither too bright nor overly saturated" and caution with neon; jakub.kr, "OKLCH colors" (2025), maximum chroma by gamut; strength: published research and expert guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Raise chroma for a louder tone and lower it for a calmer one, keep the most saturated colour for what should draw the eye, and keep every colour inside the gamut.
- reasons: design-critique/references/tone.md#saturation
- ledger: COL-27
- status: live

### vault.image-wash
- applies-when: web-surface; every wash, tint or gradient laid over a background image
- question: Is a wash over a background image the lightest that lets the worst image the slot can hold clear the text floor where text sits on it, and under 0.9 alpha so the image still shows, with the text moved off the image or onto a panel wherever only 0.9 or more would clear it?
- answered-by: script
- writes: wash opacity
- yields-to: vault.photo-text-fix, vault.contrast
- source: impeccable engine 0.1.11 rule `buried-raster`, "Let the material show (a tint under 0.9 alpha, a blend mode, an opacity you can see) or remove the file" (as read Nov 2026); NN/g, "Text Over Images" (updated 13 Jan 2026), a box raised from 30% to 50% to pass; W3C failure F83, measured at the lightest or darkest part of the image under the text (WCAG 2.2, 2023); strength: WCAG 2.2 AA and domain evidence for the floor; impeccable alone for the 0.9 ceiling
- era: timeless
- owner: vault
- stage: value
- inputs: whether text sits on the image; the wash alpha at which the worst image the slot can hold clears the text floor under the text
- output: no text: any alpha under 0.9; text: that clearing alpha where it is under 0.9; 0.9 or more needed: move the text off the image or set it on a panel per vault.photo-text-fix. The script judges neither the clearing alpha, a pseudo-element's wash, nor where the text sits
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/grounds-and-gradients.md#washes-over-a-background-image
- ledger: COL-13
- status: live

### vault.gradient-function
- applies-when: web-surface; every gradient, glow or pattern drawn behind content, and every blurred or glowing orb wherever it sits
- question: Does every gradient, glow or pattern behind content, and every blurred or glowing orb drawn as an object, do one job (a scrim under text on an image, a light or depth cue on a raised surface, a brand ground where vault.tone-colour-share lets the surface go committed, an ambient pattern on a message or promotional area, a chart or progress ring), with none behind a region visitors work in, per vault.decoration-place?
- answered-by: builder
- writes: gradient use
- yields-to: vault.gradient-place, vault.decoration-place, vault.brand-layer, vault.ai-look
- source: Atlassian Design, Illustrations, Ambient pattern, "Use patterns for messages or promotional areas that need visual interest but don't require a specific conceptual image" (as read Nov 2026); Krehel, "Understanding gradients" (as read Nov 2026), radial "for glows, backgrounds or depth lighting", conic "for charts, rings"; NN/g, "Text Over Images" (updated 13 Jan 2026), a fade under text; impeccable 4.5.0 `quieter.md`, "Remove decorative elements: Gradients, shadows, patterns, textures that don't serve purpose", and engine 0.1.11 rules radial-halo and radial-spotlight-glow; Hallmark `sloplint.mjs` gate 29 (`check29Glow`), a blurred orb over 40 px; strength: design-system guidance, and a lint gate for the orb
- era: dated 2027-11-13
- owner: vault
- stage: role
- target: Give every gradient, glow, orb or pattern one job (a text scrim, a light cue, a brand ground where colour may lead, an ambient pattern on a promotion, a chart), and keep all of them out of working regions.
- reasons: design-critique/references/grounds-and-gradients.md#when-a-gradient-has-a-function
- ledger: COL-80
- status: live

### vault.gradient-place
- applies-when: web-surface; every gradient, glow or pattern drawn behind content
- inputs: what each gradient sits behind, the declared hero, each text shadow
- output: the script reads a part visitors work in by its tag or role and a glow as a blurred shadow with no offset; it does not judge a gradient on a pseudo-element or a sibling laid behind
- question: Is no gradient drawn behind a form, table, grid, list box or field, no radial gradient behind the hero, and no text given a glow?
- answered-by: script
- writes: gradient use
- yields-to: none
- source: Atlassian Design, Illustrations, Ambient pattern, "Use patterns for messages or promotional areas that need visual interest but don't require a specific conceptual image" (as read Nov 2026); Krehel, "Understanding gradients" (as read Nov 2026), radial "for glows, backgrounds or depth lighting", conic "for charts, rings"; NN/g, "Text Over Images" (updated 13 Jan 2026), a fade under text; impeccable 4.5.0 `quieter.md`, "Remove decorative elements: Gradients, shadows, patterns, textures that don't serve purpose", and engine 0.1.11 rules radial-halo and radial-spotlight-glow; strength: design-system guidance
- era: dated 2027-11-13
- owner: vault
- stage: role
- target: Keep gradients out of the parts visitors work in, radial halos off the hero, and glows off text.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/grounds-and-gradients.md#when-a-gradient-has-a-function
- ledger: COL-80
- status: live

### vault.gradient-text
- applies-when: web-surface; every heading or run of text filled with a gradient through `background-clip: text`
- inputs: whether the gradient clips to text; whether the word is declared `brand-fill`
- output: the script takes a word declared `brand-fill` as the one earned back, and judges neither its weakest stop nor its forced-colours `color`
- question: Is text given emphasis by weight, size or one solid colour rather than a gradient fill, save a display word in the brand layer that the brief or a direction card earns back, which then clears the text floor at its weakest stop against the ground and keeps a solid `color` under forced colours?
- answered-by: script
- writes: gradient text fill
- yields-to: vault.ai-look, vault.contrast
- source: impeccable 4.5.0 `craft-floor.md`, "Gradient text. Emphasis comes from weight or size."; MDN `forced-colors` (source changed 20 Apr 2026), "background-image is forced to 'none' for values that are not url-based"; W3C technique G18, each letter meeting the ratio against the background immediately behind it (WCAG 2.2, 2023); strength: impeccable "AI look" ban checked against WCAG 2.2 AA and platform documentation
- era: dated 2027-11-13
- owner: vault
- stage: treatment
- target: Emphasise text by weight, size or one solid colour; where the brief earns a gradient word, check its weakest stop against the ground and give it a solid colour under forced colours.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/grounds-and-gradients.md#gradient-text
- ledger: COL-84
- status: live

### vault.gradient-space
- applies-when: web-surface; every CSS gradient between two or more colours
- question: Does every gradient whose stops differ enough to show a muddy middle, and whose stops are written in hex, rgb() or hsl(), name its interpolation space (oklab() and oklch() stops already blend in Oklab), `in oklab` for stops in one hue family or toward white or black and `in oklch` (shorter hue) where the hues sit far apart and the middle must keep its chroma, never the gamma-sRGB or HSL blend, with `longer hue` kept for a spectrum on purpose and a plain declaration before it for browsers without the `in` syntax?
- answered-by: script
- writes: gradient interpolation space
- yields-to: level 2
- source: W3C CSS Color 4 §13, hex, rgb() and hsl() stops interpolating "in gamma-encoded sRGB space" unless a space is named, and Oklab the default otherwise; CSS Images 4 §3.1.1, sRGB "too dark at the midpoint", Oklab "with no purple cast at all", polar spaces "chroma-preserving" (Editor's Drafts, as read Nov 2026); web-features gradient-interpolation, Baseline 2024-06-11; Comeau, "Make Beautiful Gradients" (updated 28 Oct 2025), the "gray dead zone" and HSL "overly bright and vivid"; Krehel, "Understanding gradients", oklch showing "colors that you've never defined"; strength: standard and platform documentation
- era: dated 2027-11-13
- owner: vault
- stage: treatment
- inputs: the difference between the gamma-sRGB and Oklab midpoints of neighbouring stops; the hue difference between the stops; whether the middle must keep its chroma; whether a browser older than Baseline 2024 must see the same blend
- output: one hue family, or toward white or black: `in oklab`; hues far apart with a vivid middle: `in oklch`, checked for colours no stop names; a spectrum on purpose: `in oklch longer hue`; any `in` gradient: the same gradient declared first without `in`, or with in-between stops computed in Oklab where an older browser must match. The script leaves out a gradient in which every pair of neighbouring stops has its two midpoints under ΔE00 2 apart, one token by `vault.colour-distance` (ruling:R1059-2), has a fully transparent stop, or meets at one position, and judges neither the plain declaration, a spectrum on purpose, or a gradient on a pseudo-element, border or mask
- target: Write each gradient `in oklab`, or `in oklch` where its hues sit far apart, after a plain fallback declaration.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/grounds-and-gradients.md#how-a-gradient-blends
- ledger: COL-82
- status: live

### vault.gradient-stops
- applies-when: web-surface; every gradient with a visible transition
- question: Is a blend's midpoint moved with a colour hint, or its stops eased along the gradient, wherever the even blend shows a band or a muddy middle, with two stops at one position used only for a hard edge on purpose, such as a stripe?
- answered-by: builder
- writes: gradient colour distribution
- yields-to: vault.gradient-space
- source: MDN, "Using CSS gradients" (as read Nov 2026), a color hint location to "control the interpolation, or progression, between two color stops"; Krehel, "Understanding gradients", hints "change the rate of interpolation, not the endpoints", and two stops at one position "create a sharp edge"; Comeau, "Make Beautiful Gradients" (updated 28 Oct 2025), an easing curve over the stops; strength: platform documentation and expert writing
- era: timeless
- owner: vault
- stage: treatment
- target: Move a gradient's midpoint with a colour hint or ease its stops until the blend reads smooth; put two stops at one position only for a hard edge you want.
- reasons: design-critique/references/grounds-and-gradients.md#how-a-gradient-blends
- ledger: COL-83
- status: live

### vault.gradient-kind
- applies-when: web-surface; every gradient background
- inputs: each gradient's kind and what it sits on; the declared `brand-fill` and `chart`; a `progress`, `meter` or `img` role; a round box
- output: the script takes a repeating gradient on a `brand-fill` part as the brand's own; it judges neither a scrim's direction nor whether a radial gradient reads as one light source
- question: Does each gradient's kind follow its job, linear for a scrim (running toward where the text sits), radial for one light source or depth on a surface, conic for a chart, ring or progress mark, and repeating only for a stripe or pattern the brand owns?
- answered-by: script
- writes: gradient kind
- yields-to: vault.gradient-function
- source: Krehel, "Understanding gradients" (as read Nov 2026), linear "the most common type", radial "for glows, backgrounds or depth lighting", conic "for charts, rings, animated borders", repeating for "a pattern or a texture"; web.dev Learn CSS, Gradients (as read Nov 2026), conic for "pie charts", repeating-linear for stripes; impeccable engine 0.1.11 rules radial-halo and repeating-stripes-gradient; strength: platform documentation and expert writing
- era: timeless
- owner: vault
- stage: treatment
- target: Pick the gradient kind by its job: linear for a scrim, radial for one light source, conic for a chart or ring, repeating only for a brand pattern.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/grounds-and-gradients.md#when-a-gradient-has-a-function
- ledger: SUR-98
- status: live

### vault.box-fills
- applies-when: web-surface; every filled or bordered container, card, section heading and coloured box; the large-container clause binds working (operate) views, and a persuade or experience hero or band may take a coloured ground on purpose
- question: Is bright or contrasting colour kept to small elements that must draw the eye (a button, a badge), with large containers in a working view neutral or a muted grey that recedes, no label given a filled box that makes it look like a button, and no page holding many coloured boxes of different sizes that compete with its controls?
- answered-by: whole-page
- writes: container fill colour and count
- yields-to: vault.heading-fill, vault.palette-roles, vault.tone-colour-share, level 2
- source: NN/g, Loranger, "Beyond Blue Links" (2015), "Avoid having many colorful boxes of different sizes on a page" and "giving headings a background color will make them resemble buttons"; Polaris, Creating depth (2024), bright or contrasting container colours "creates a cluttered UI", a grey background "visually recedes"; Polaris, Using color (2024), fills "on smaller surface areas", never "on large components"; strength: expert usability guidance and design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Keep bright fills for buttons and badges, give a working view's large containers a neutral or muted ground, and never fill a heading or label so it looks pressable.
- reasons: design-critique/references/busyness.md#coloured-boxes
- ledger: COL-26
- status: live

### vault.heading-fill
- applies-when: web-surface; every heading
- inputs: each heading's background colour, image, size and clip
- output: the script takes a sized background as a drawn rule and one clipped to text as the text's fill; it does not judge a pseudo-element's fill
- question: Is every heading drawn with no background fill?
- answered-by: script
- writes: heading fill
- yields-to: none
- source: NN/g, Loranger, "Beyond Blue Links" (2015), "Avoid having many colorful boxes of different sizes on a page" and "giving headings a background color will make them resemble buttons"; Polaris, Creating depth (2024), bright or contrasting container colours "creates a cluttered UI", a grey background "visually recedes"; Polaris, Using color (2024), fills "on smaller surface areas", never "on large components"; strength: expert usability guidance and design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Never fill a heading's box.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/busyness.md#coloured-boxes
- ledger: COL-26
- status: live

### vault.dark-palette
- applies-when: web-surface; every accent, link, status colour and filled container on a page that ships a light and a dark theme
- question: In the dark theme, does each accent, link and status colour hold the contrast rung it has in light, keeping its light value only where that does, and each filled container but a brand fill take its role's dark tone, every changed colour in the same hue, with no page-wide `filter: invert()`?
- answered-by: script
- writes: dark palette values
- yields-to: vault.dark-ground, vault.text-on-dark, vault.fill-text, vault.dark-elevation, vault.theme-contrast, vault.logo-anchors, level 2
- source: Material 3 tone by role, light → dark (material-color-utilities `color_spec_2021.ts`, changed 24 Nov 2026): primary, secondary and error 40 → 80, container 90 → 30; Apple HIG Dark Mode (6 Aug 2024): "brighter foreground colors"; Atlassian, Color (as read Dec 2026): "Each color design token maps to a different value for each theme"; Strom-Awn, "How to generate color palettes for design systems" (20 Apr 2024), the scale's direction reversed on a dark ground and each step solved for its contrast; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- inputs: the colour's role, its light value's hue, the dark ground
- output: CIE L* in the same hue, light → dark: an accent, link or status colour about 40 → 80, then moved until it holds its rung of `vault.contrast-ladder` on the dark ground; a filled container about 90 → 30, then moved until its text passes `vault.fill-text`
- target: Give each filled container but a brand fill its dark tone from the lookup, and each accent, link or status colour that loses its contrast rung on the dark ground a dark value from it, in the same hue; never invert the page.
- script: check-access.py <page> --out <dir> --schemes --parts <declaration>
- reasons: design-critique/references/colour-schemes.md#deriving-the-dark-palette
- ledger: COL-49
- status: live

### vault.theme-switch
- applies-when: web-surface; every control that changes the site's theme, colours or contrast
- question: Does each such control keep the visitor's choice across pages and visits and apply it before the page first paints, and does one that picks light or dark start from the system setting, offer that setting as a choice, and set `color-scheme` along with the colours?
- answered-by: code
- writes: theme control behaviour
- yields-to: level 2
- source: web.dev, "Building a theme switch component" (Argyle, 19 Jan 2022): "the control needs to first sync with the system then allow client-side stored exceptions", the preference known "as soon as possible to prevent page color flashes"; web.dev, "Color themes with Baseline CSS features" (11 Dec 2025), the choice set through `color-scheme`; Chrome for Developers, `color-mix()` (30 Jan 2023), a theme control with an `auto` choice; Apple HIG Dark Mode (6 Aug 2024): "Avoid offering an app-specific appearance setting", since people "have to adjust more than one setting"; NN/g, Budiu (2 Feb 2020), a switch where a site "sees frequent use"; strength: expert guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Follow the system setting without a control; add one only to a site people use often or read at length, with System, Light and Dark, System first, the choice stored and set in the head before the CSS.
- reasons: design-critique/references/colour-schemes.md#a-theme-switch
- ledger: COL-48
- status: live

### vault.section-scheme
- applies-when: web-surface; every part of a page drawn dark on a light page, or light on a dark one, a toast or plain tooltip aside
- question: Does each such part keep its own scheme only where its content needs it (a photo or video viewer, satellite imagery, a sample of a theme), or the rules file, the brief, `vault.section-ground`, `vault.footer-ground` or `vault.bar-ground` sets it, and is `color-scheme` set on it to match?
- answered-by: builder
- writes: colour scheme of a part
- yields-to: vault.theme, vault.section-ground, vault.footer-ground, vault.bar-ground, vault.inverse-surface, level 2
- source: CSS Color Adjustment 1, editor's draft (22 Dec 2026): a page can have "a sub-section that needs to be rendered in a particular color scheme", its samples of a theme, while "the rest of the page will respect the user's preference"; MDN `light-dark()` (10 Nov 2026): forcing a section's scheme "should not be done" as a rule, since "you generally should not override their preferences"; Apple HIG Color (16 Dec 2025), Maps dark "when in satellite mode"; web-features: `light-dark()` Baseline widely available since 2026-11-13; strength: platform documentation
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Let every part follow the page's scheme; where one must stay light or dark, set `color-scheme` on it and write its colours with `light-dark()` or tokens redefined on it, so text, controls and scrollbars change together.
- reasons: design-critique/references/colour-schemes.md#a-part-with-its-own-scheme
- ledger: COL-54
- status: live

### vault.placed-colours
- applies-when: web-surface; every component placed on more than one ground: the page, a tinted aside, a coloured or dark part
- question: Where the records this one yields to change a component's colours with its ground, does the component read those colours from custom properties the ground redefines, rather than from an override written for each placement?
- answered-by: builder
- writes: where a placed component's colours are set
- yields-to: vault.token-roles, vault.text-tint, vault.edge-alpha, vault.fill-text, vault.action-on-dark, vault.dark-elevation, level 2
- source: Comeau, "How I Built My Blog" (updated 20 Oct 2026), "contextual styles", a code snippet taking the colours of the aside around it; strength: expert guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Set the colours that change with the ground as custom properties on each ground, and let every component placed there read them.
- reasons: design-critique/references/colour-schemes.md#a-part-with-its-own-scheme
- ledger: COL-54
- status: live

### vault.more-contrast
- applies-when: web-surface; a page where any text, or any icon, edge or mark a visitor needs, sits on the lower rung `vault.contrast-ladder` gives its role
- question: Does the page answer `prefers-contrast: more` by giving each such part more contrast, in every theme it ships?
- answered-by: script
- writes: response to a request for more contrast
- yields-to: vault.theme-contrast, vault.glass, level 2
- source: Apple HIG Color (16 Dec 2025): colours that "work well in light, dark, and increased contrast contexts"; Apple HIG Accessibility (9 Jun 2025): below the minimum by default, "a higher contrast color scheme when the system setting Increase Contrast is turned on"; Material 3 (`color_spec_2021.ts`, changed 24 Nov 2026), each role's contrast rising with the contrast level; web.dev Learn Design, "Media features" (23 Aug 2025): `prefers-contrast: more` for "users who request high contrast"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Redefine the colour tokens under `prefers-contrast: more` so secondary text, thin edges and faint marks all gain contrast, in light and in dark, as far as `vault.theme-contrast` asks.
- script: check-access.py <page> --out <dir> --schemes
- reasons: design-critique/references/colour-schemes.md#more-contrast-on-request
- ledger: COL-57
- status: live

### vault.forced-marks
- applies-when: web-surface; every text, icon, state and chart mark, under `forced-colors: active` with a light and with a dark contrast theme
- question: Under forced colours, does every text, icon, state and chart mark that shows normally still show against its ground, with `forced-color-adjust: none` only on a part whose colours are its content, such as a swatch, a colour picker or a chart and its key?
- answered-by: script
- writes: visibility under forced colours
- yields-to: vault.forced-colours-edge, vault.forced-colour-edges, vault.ring-outline, vault.border-image, vault.gradient-text, level 2
- source: MDN `forced-colors` (20 Apr 2026): `background-color` takes a system colour, a non-url `background-image` is "forced to 'none'", and the media query is for "small tweaks", not "a separate design"; MDN `forced-color-adjust` (12 Nov 2026): never "to prevent user choices being respected"; web.dev Learn Design, "Media features" (23 Aug 2025): opt out "on specific elements" such as "a color picker or a graph with a color key"; measured on design-vault#783 in Chromium 149; strength: platform documentation and a measurement
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Draw icons as inline SVG in an inherited `currentColor`; give any mark or state drawn by a background a system colour under `forced-colors: active`; keep `forced-color-adjust: none` to swatches, colour pickers and charts.
- script: check-access.py <page> --out <dir> --schemes --parts <declaration>
- reasons: design-critique/references/colour-schemes.md#forced-colours
- ledger: COL-58
- status: live

### vault.toolbar-colour
- applies-when: web-surface; the browser's toolbar and status bar around the page, in each colour scheme the page ships
- question: Does the head give one `theme-color` per colour scheme the page ships, each the solid colour at the top of the page in that scheme, and does the page's root, with any bar fixed to its top or bottom that is not glass, carry the solid `background-color` it is meant to lend the browser?
- answered-by: builder
- writes: browser toolbar colour
- yields-to: vault.glass, level 2
- source: MDN `theme-color` (22 Apr 2026): "a suggested color", one per scheme through `media`; MDN browser-compat-data (11 Nov 2026): Chrome for Android since 92, desktop Chrome installed apps alone, Firefox none, and "From Safari 26, the theme color is only used for installed web apps"; WebKit bug 301756 (Hsieh, 7 Nov 2025), Safari drawing "a solid background color extension" from "a viewport-constrained (fixed or sticky) element near one of the edges of the viewport", so that a glass bar lends it none is the house's inference; web.dev Learn Design, "Theming" (2021), the meta element read before the CSS; strength: platform documentation
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Put a `theme-color` meta element for each scheme in the head, matching the header or page ground at the top, repeat it in any web app manifest, and give the root and each fixed bar that is not glass the same solid `background-color`, which Safari 26 reads instead.
- reasons: design-critique/references/colour-schemes.md#the-browser-toolbar
- ledger: COL-97
- status: live

### vault.toolbar-change
- applies-when: web-surface; the browser's toolbar colour while the page is in use
- question: Does the toolbar colour stay the same while the page is in use, changing only with the colour scheme or when a layer covers the whole page, in one step to the solid colour then at the top, and never section by section as the visitor scrolls?
- answered-by: builder
- writes: browser toolbar colour change
- yields-to: vault.toolbar-colour, level 2
- source: web.dev Learn Design, "Theming" (2021, as read Dec 2026): "It can be overwhelming for users if their browser's color scheme changes too often", and where changes "are too jarring, users will leave in annoyance"; Kowalski, "Building a drawer component" (as read Dec 2026): "you can't use CSS transitions and semi-transparent colors in the theme bar", so an overlay's tint is worked out as a solid; he fades it by script through 50 solids, which "doesn't match the overlay transition when some frames are dropped", so one step, and no change on scroll, are the house's choice; WebKit bug 302272 (Nov 2025): in iOS 26.1 a shown dialog's own background took over the toolbar's tint, since fixed; strength: expert guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Leave the toolbar colour alone in use; behind a full-page overlay, set `theme-color` once to the overlay mixed over the ground as a solid, and set it back on close; Safari 26 takes no such change outside an installed app.
- reasons: design-critique/references/colour-schemes.md#the-browser-toolbar
- ledger: COL-98
- status: live

### vault.brand-hue
- applies-when: any; a project whose client fixes no brand colour
- question: Does the brand hue have a reason in the subject itself (a colour of its product, place or material, or the feeling the brief states), rather than coming from a palette generator or from trade habit alone?
- answered-by: builder
- writes: brand hue
- yields-to: vault.logo-anchors, vault.brand-distinct, vault.contrast, level 2
- source: MDN, Using color wisely (27 Aug 2026): a colour "naturally associated with the topic of your content" or "physically present on that item"; NN/g, "Trustworthy Design" (updated 31 Oct 2020): colours "should match the type of service"; Refactoring UI, "Building Your Color Palette" (as read Dec 2026), on generators: "not very useful"; impeccable 4.5.0 `colorize`: "never from a default category association"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: role
- target: Take the brand hue from the subject or the feeling the brief states, and note the reason in one line; a trade's usual colour needs a reason of its own.
- reasons: design-critique/references/palette-building.md#the-brand-hue
- ledger: COL-28
- status: live

### vault.reflex-palette
- applies-when: web-surface; the page's ground and accents together
- question: Does the palette avoid the two pairings that now read as machine-made, a near-black ground with one neon accent or coloured glows, and a cream ground with a terracotta accent, save where the brief, a direction card, the rules file or a fixed logo colour asks for one?
- answered-by: whole-page
- writes: reflex palette
- yields-to: level 5
- source: Anthropic, `frontend-design` skill (as read Dec 2026): "a warm cream background" with "a terracotta or warm-clay accent", and "a near-black background with a single bright acid-green or vermilion accent"; impeccable.style/slop (as read Dec 2026): "Neon on dark", "Cream / beige palette"; Krebs, "Scoring Show HN submissions for AI design patterns" (20 Apr 2026): "Large colored glows"; strength: named practitioners' lists
- era: dated 2027-04-14
- owner: vault
- stage: treatment
- target: Leave out neon or glows on near-black, and terracotta on cream, unless the brief, a direction card, the rules file or the logo asks for one.
- reasons: design-critique/references/palette-building.md#palettes-that-read-as-machine-made
- ledger: COL-29
- status: live

### vault.yellow-accent
- applies-when: any; every yellow or amber used as an accent
- question: Does each yellow or amber accent still read as yellow, with none darkened to a brown or olive so it can serve as text, an icon or a thin line on a light ground?
- answered-by: builder
- writes: yellow accent
- yields-to: vault.contrast, vault.logo-anchors, level 2
- source: Atlassian, Accents (as read Dec 2026): yellow "can appear more like brown", its tokens "become brown to meet contrast requirements"; Radix Colors, Understanding the scale (as read Dec 2026): yellow and amber solid steps "are designed for dark foreground text"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Use yellow or amber for fills and shapes, with dark text on them, or on a dark ground; on a light ground give text, icons and thin lines another accent, such as orange, or the text colour.
- reasons: design-critique/references/palette-building.md#yellow-as-an-accent
- ledger: COL-30
- status: live

### vault.colour-culture
- applies-when: any; an asset for visitors from more than one country, or from a country other than the designer's
- question: Is each colour that carries a meaning or a mood (the lead hue, a status, a rise or fall in price) checked against what it means in the countries the brief names, with a different value for a market where it says the opposite?
- answered-by: builder
- writes: colour meaning by culture
- yields-to: vault.logo-anchors, level 2
- source: Apple HIG, Color (as read Dec 2026): "red communicates danger in some cultures, but has positive connotations in other cultures"; Jonauskaite et al. 2020, 30 nations: colour-emotion links largely shared (r = .88), with nation adding its own pattern; NN/g (updated 2 Feb 2024): "color interpretation will vary from culture to culture"; strength: published research
- era: timeless
- owner: vault
- stage: function
- target: Look up what the lead hue and each status colour mean in each country the brief names, and change the value for a market where it says the opposite.
- reasons: design-critique/references/palette-building.md#colour-across-cultures
- ledger: COL-31
- status: live

### vault.random-colours
- applies-when: any; decorative colours a script picks: confetti, particles, avatars, generated covers
- question: Do randomly picked decorative colours come from a fixed list of palette colours, or vary in hue alone at one OKLCH lightness and chroma, spaced evenly round the wheel wherever a few sit side by side?
- answered-by: builder
- writes: generated colour set
- yields-to: vault.contrast, level 2
- source: Comeau, "Color Shifting in CSS" (updated 5 May 2026): random RGB replaced by a random hue with saturation and lightness locked, and "randomness can be clumpy"; the house for OKLCH, as `vault.palette-roles` sets, and for even spacing; strength: named practitioner
- era: timeless
- owner: vault
- stage: treatment
- target: Pick from palette colours, or vary hue alone at one OKLCH lightness and chroma, stepping the hue evenly where only a few colours show.
- reasons: design-critique/references/palette-building.md#colours-a-script-picks
- ledger: COL-37
- status: live

### vault.ramp-steps
- applies-when: any; every ramp in the palette
- question: Is each ramp a fixed set of named steps, one for each job it fills and no step without a job, inside the count, OKLCH lightness range and step size the lookup below gives?
- answered-by: builder
- writes: ramp steps
- yields-to: vault.palette-roles, vault.contrast-ladder, vault.dark-ground, level 2
- source: Refactoring UI, "Building Your Color Palette" (as read Dec 2026): "at least 5 shades per color, and probably closer to 10", greys "8-10"; Radix Colors, 12 steps, each for a use; Radix and Tailwind v4, lightness range, and Tailwind's step sizes, measured Dec 2026; Butterick, "Color": "light colors, make gentle adjustments; dark colors need bigger adjustments"; the house for counting by job; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- inputs: the jobs the ramp fills: page ground, tint, hover and selected tints, border, fill, its hover, text; whether it is a hue or a grey
- output: count: one step a job, usually 5 to 10 for a hue and 8 to 12 for a grey, never over 12; lightest step OKLCH lightness 0.96 to 0.99; darkest step 0.26 to 0.36 for a hue, down to about 0.13 for a grey; step size: narrower on average above lightness 0.88 than below it, a full 11-step scale running about 0.02 to 0.06 above and 0.05 to 0.12 below, and a shorter ramp leaving out steps of such a scale
- target: List the jobs each ramp fills, give each one fixed step, and set the steps by the lookup, closer together at the light end.
- reasons: design-critique/references/palette-building.md#steps-in-a-ramp
- ledger: COL-38
- status: live

### vault.ramp-hue
- applies-when: any; every coloured ramp
- question: Seen as a strip, does each ramp read as one colour from its palest step to its darkest, its hue moved along the ramp by what the lookup below gives, so that no dark yellow turns olive?
- answered-by: builder
- writes: ramp hue shift
- yields-to: vault.logo-anchors, level 2
- source: Strom-Awn, "How to generate color palettes for design systems" (20 Apr 2024): a shift of 5° end to end, "tweak the numbers to your liking"; Radix Colors and Tailwind v4, hue from pale to dark step measured Dec 2026; against Material 3's tonal palettes, which hold one hue; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- inputs: the ramp's base hue
- output: OKLCH hue, pale step to dark: orange, amber or yellow, 15° to 50° toward red; cyan, sky or blue, 5° to 30° toward purple; any other hue, 0° to 20° in whichever direction keeps the strip one colour by eye, trying 5° first; a grey, none needed
- target: Start each ramp from one hue, move it by the lookup as it darkens, then judge the strip by eye.
- reasons: design-critique/references/palette-building.md#hue-along-a-ramp
- ledger: COL-39
- status: live

### vault.ramp-chroma
- applies-when: any; every coloured ramp
- question: Does each ramp's chroma peak at or near its base step and taper toward both ends, rather than stay level or peak at a pale or near-black step?
- answered-by: builder
- writes: ramp chroma curve
- yields-to: vault.chroma-ends, vault.text-tint, vault.tone-saturation, level 2
- source: Strom-Awn, "How to generate color palettes for design systems" (20 Apr 2024): peak chroma "around the middle", values that "taper off" at the extremes; Radix Colors (as read Dec 2026): step 9 "has the highest chroma of all steps"; Tailwind v4, peak at steps 400 to 600, measured Dec 2026; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Give the base step, or the step beside it, the ramp's highest chroma, and lower it step by step toward both ends.
- reasons: design-critique/references/palette-building.md#chroma-along-a-ramp
- ledger: COL-40
- status: live

### vault.ramp-base
- applies-when: any; every ramp of a main-action, brand or accent hue
- question: Is the base step of each accent ramp, the one its lighter and darker steps are built from, the shade that works as a filled button with its label on it, chosen by eye and contrast rather than set at a fixed lightness?
- answered-by: builder
- writes: ramp base step
- yields-to: vault.logo-anchors, vault.fill-text, vault.contrast, level 2
- source: Refactoring UI, "Building Your Color Palette" (as read Dec 2026): "pick a shade that would work well as a button background", with no rule "like 'start at 50% lightness'"; Radix Colors, step 9 for solid fills; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Choose the base step first, as a button fill that passes with its label (dark text on yellow, amber, lime, mint or sky), then build the lighter and darker steps from it.
- reasons: design-critique/references/palette-building.md#the-base-step
- ledger: NEW1-1
- status: live

### vault.derived-variants
- applies-when: web-surface; every tint, shade, hover or pressed version of a palette colour used for a fill, text or a border, scrims, image washes, shadows and glass aside
- question: Is every variant of a colour a solid step fixed in its ramp, with one worked out in the browser (`color-mix()` or relative colour, in OKLab or OKLCH) kept for a base colour not known until the page runs or for one state layer laid over many grounds, and its contrast measured on each ground it meets?
- answered-by: builder
- writes: colour variant source
- yields-to: vault.edge-alpha, vault.text-steps, vault.hover-signal, vault.press-state, level 2
- source: Refactoring UI, "Building Your Color Palette" (as read Dec 2026): "define a fixed set of shades up front"; impeccable 4.5.0 `colorize`: "explicit colors over chains of translucent overlays when alpha would make contrast context-dependent"; Dannaway, UI design system (23 May 2025), for one see-through state layer on every part; web-features: `color-mix()` Baseline high 2025-11-09, relative colour low 2024-09-16; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Use a fixed ramp step for every variant; derive one in the browser only from a colour set at run time or for a state layer over many grounds, with a plain fallback declared before relative colour.
- reasons: design-critique/references/palette-building.md#fixed-steps-or-derived-ones
- ledger: COL-43
- status: live

### vault.wide-gamut
- applies-when: web-surface; a palette with a vivid accent, brand colour or artwork
- question: Is every colour complete in sRGB, with any Display P3 version a more vivid twin of a vivid accent or brand colour, at the same hue and lightness, set inside `@media (color-gamut: p3)` after its sRGB value, and text contrast measured on both?
- answered-by: builder
- writes: wide-gamut colour
- yields-to: vault.logo-anchors, vault.contrast, vault.tone-saturation, level 2
- source: Krehel, "OKLCH colors" (as read Dec 2026): an sRGB screen "maps the out-of-gamut color back inside the sRGB gamut", and "grays are identical in sRGB and Display-P3"; web.dev, Learn CSS, Color: P3 holds "50% more colors than sRGB"; Apple HIG, Color, wide colour for photos, video and status; web-features: `color-gamut` Baseline high 2025-08-14, `color()` 2025-11-09; the house for the same hue and lightness; strength: platform documentation
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Finish the palette in sRGB; add a P3 twin only where more vividness serves the accent or brand, in a `color-gamut: p3` query, and leave text and greys alone.
- reasons: design-critique/references/palette-building.md#colour-beyond-srgb
- ledger: COL-44
- status: live

### vault.generated-scheme
- applies-when: web-surface; the page's colour scheme
- question: Is the colour scheme fixed by the project, with one generated only from a single piece of content the page is about (an album, a book) or from a visitor's choice for their own space, over a fixed scheme to fall back on, and limited to grounds and decoration so the main action, links and statuses keep their own colours?
- answered-by: builder
- writes: scheme source
- yields-to: vault.logo-anchors, vault.contrast, vault.theme, level 2
- source: Android Developers, Color (12 Dec 2024): "we strongly recommend creating a static scheme" even beside dynamic colour, "try to avoid pulling colors from multiple content pieces", and one meaning per colour "throughout the app"; Spotify, Design & Branding Guidelines (as read Dec 2026): behind an album, "Extract artwork color for background", with a set colour where that fails; the house for a fixed scheme as the default and for limiting a generated one to grounds and decoration; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: role
- target: Fix the scheme; generate one only for a page about a single work or a visitor's own space, for its grounds and decoration alone, with the fixed scheme as fallback, and measure text contrast on the palest and darkest result.
- reasons: design-critique/references/palette-building.md#a-fixed-scheme-or-a-generated-one
- ledger: COL-56
- status: live

### vault.font-palette
- applies-when: web-surface; all text set in a colour font
- question: Does text in a colour font use a `font-palette` whose colours are the project's, set by `@font-palette-values` or a palette the font ships that matches, with each colour the letter needs clearing the text floor on its ground in every scheme the page ships?
- answered-by: builder
- writes: colour font palette
- yields-to: vault.contrast, level 2
- source: MDN, `font-palette` and `@font-palette-values` (as read Dec 2026): "The color property will not override a font palette", `override-colors` replaces a palette's colours, and `light` and `dark` act as `normal` in a font without that metadata; web-features: Baseline since November 2022; strength: platform documentation
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Set a colour font's palette with `@font-palette-values` in project colours, one per scheme, since `color` does not reach it.
- reasons: design-critique/references/palette-building.md#colour-fonts
- ledger: COL-103
- status: live

### vault.palette-cvd
- applies-when: any; a page or image where two colours carry two meanings: two statuses, a danger colour beside an accent, two chart series
- question: Was the asset rendered as a viewer with protanopia, deuteranopia and tritanopia sees it, and is each pair of meanings still apart in lightness there, or told apart by its label, icon or shape alone?
- answered-by: builder
- writes: colour-blind check
- yields-to: vault.logo-anchors, level 2
- source: MDN, Using color wisely (27 Aug 2026): filter the palette "so you can see what they look like to people with various forms of color blindness"; National Eye Institute, Color Blindness (as read Dec 2026): "About 1 in 12 men"; Chrome DevTools, Rendering (12 Mar 2024), which emulates each; strength: standards-body and platform guidance
- era: timeless
- owner: vault
- stage: value
- target: Render the asset under Chrome's protanopia, deuteranopia and tritanopia emulation, and where a pair merges, part the two by lightness first, then check the label or icon carries it.
- reasons: design-critique/references/palette-building.md#the-palette-through-colour-blind-eyes
- ledger: COL-106
- status: live

### vault.ambient-light
- applies-when: web-surface; a page visitors use outdoors or on the move
- question: Rendered under Chrome's reduced-contrast emulation, does the page keep every text, control and state a visitor needs, with none resting on a faint tint or hairline alone?
- answered-by: builder
- writes: colours in ambient light
- yields-to: vault.logo-anchors, vault.body-ink, level 2
- source: Apple HIG, Color (as read Dec 2026): "Test your app's color scheme under a variety of lighting conditions", as "in bright surroundings, colors look darker and more muted"; PMC3903962: on handhelds "performance deteriorates" as ambient light rises; the house for the emulation; strength: design-system guidance
- era: timeless
- owner: vault
- stage: value
- target: Check the page under Chrome's reduced-contrast emulation, and give anything lost a stronger tint, a visible edge or darker text.
- reasons: design-critique/references/palette-building.md#bright-sun
- ledger: COL-109
- status: live

### vault.dark-room
- applies-when: web-surface; a page visitors mostly use in a dark room: a film or slide view, a night guide, a bedside page
- question: Does the page offer a dark theme, or, where it ships light alone, keep its largest areas off pure white and off full-chroma colour?
- answered-by: whole-page
- writes: page brightness in the dark
- yields-to: vault.theme, vault.logo-anchors, vault.body-ink, level 2
- source: Apple HIG, Color (as read Dec 2026): "In dark environments, colors appear bright and saturated", so test "under a variety of lighting conditions"; Apple HIG, Dark Mode (6 Aug 2024), a dark appearance for immersive viewing; the house for what a light-only page does; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Give a page used in the dark a dark theme; where it ships light alone, take its largest areas off pure white and off full-chroma colour.
- reasons: design-critique/references/palette-building.md#dark-rooms
- ledger: COL-109
- status: live

### vault.text-accent
- applies-when: web-surface; every piece of coloured text that carries no meaning by its colour, so not a link, a control, a status, a category or a chart label
- question: Is such coloured text kept to one hue across the page, on a whole heading, eyebrow or short line of its own, never on part of a line, and never in the colour the page gives its links or text buttons?
- answered-by: builder
- writes: accent colour in text
- yields-to: vault.emphasis-cue, vault.gradient-text, vault.logo-anchors, level 2
- source: Butterick, Practical Typography, "Color" (as read Dec 2026): "less color is more effective. When everything is emphasized, nothing is emphasized", and colour on "non-clickable text" "may confuse readers"; Typography Handbook (2026): "One strong accent, used sparingly, works harder than five"; Apple HIG Color (16 Dec 2025): a brand colour that marks a button is "confusing" on "noninteractive text"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Emphasise words and figures by weight or slant; keep an accent hue for a whole heading, eyebrow or short line, one hue a page, and leave it out where that hue already marks links.
- reasons: design-critique/references/role-colours.md#colour-as-emphasis-in-text
- ledger: COL-20
- status: live

### vault.text-colour-strength
- applies-when: web-surface; every line of text in a hue (OKLCH chroma 0.05 or more) on a light ground, at less than 7:1 against it, links inside running text aside
- question: Does each coloured line take the colour strength the lookup below gives for its size?
- answered-by: script
- writes: coloured text strength
- yields-to: vault.contrast, vault.text-tint, vault.logo-anchors, level 2
- source: Butterick, Practical Typography, "Color" (as read Dec 2026): "a thin or small font can carry a more intense color than a heavy or large font"; Apple HIG Color, visionOS (16 Dec 2025): "Prefer using color in bold text and large areas"; Atlassian text tokens for its five statuses, measured Dec 2026: OKLCH lightness 0.48 to 0.51, chroma 0.11 to 0.17, 6:1 or more on white; the 0.08 floor and the 7:1 cut-off are the house's; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: the text's size and weight
- output: under 24 px (18.66 px bold), OKLCH chroma 0.08 or more, from a dark step of the hue, lightness about 0.5; at or above it, a lighter or softer step is free down to the 3:1 floor
- target: Give small coloured text a dark, saturated step of its hue; keep lighter and softer steps for large text.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/role-colours.md#strength-of-coloured-text
- ledger: COL-21
- status: live

### vault.category-colour
- applies-when: web-surface; every view whose items (tags, cards, events, content types) are coloured by category
- question: Does the colour help a visitor find or group items across the view, with each category in one colour everywhere, its name written on or beside it, and no category in a colour the page gives a status or its main action?
- answered-by: builder
- writes: category colour
- yields-to: vault.colour-distance, vault.carry-status, vault.badge-kind, level 2
- source: Atlassian, Accents (as read Dec 2026): accents "don't communicate any specific meaning", serve "experiences where color helps categorize content", and never stand for "information, warning, or success"; Atlassian, Object (as read Dec 2026): each content type "has an assigned color to help people identify the content type faster"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Leave categories neutral unless visitors scan for them; then give each one fixed accent from a set apart from the status and action colours, no larger than `vault.colour-distance` can hold apart, with the name always written.
- reasons: design-critique/references/role-colours.md#colour-for-categories
- ledger: COL-36
- status: live

### vault.status-hue
- applies-when: web-surface; the main fill, icon or edge colour of each status (error, warning, success, information, emergency), its pale tints and its text step aside
- question: Is each status in the hue the lookup below gives it, the same family in every colour scheme the page ships?
- answered-by: script
- writes: status hue
- yields-to: vault.colour-culture, vault.carry-status, vault.contrast-ladder, vault.dark-palette, vault.ramp-hue, level 2
- source: Carbon, Status indicators (as read Dec 2026): "red represents danger or error, orange represents a serious warning, yellow represents a regular warning, green represents normal or success, and blue represents passive notifications"; Baymard, "Banner UI" (18 Jun 2026), the same, information "Blue or neutral"; USWDS, State color tokens (as read Dec 2026), emergency a darker error red; Material 3, Color roles (as read Dec 2026): error is static "even in dynamic color schemes" and still adapts "to light and dark theme"; hue bands measured Dec 2026 on the tokens of Atlassian, Carbon, USWDS and GOV.UK; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- inputs: the status; the ground's lightness
- output: OKLCH hue: error 20 to 40; warning 50 to 95, and for an icon or edge on a light ground its orange end, about 50; success 125 to 165; information 215 to 265, or a neutral grey; emergency 20 to 45, as a solid fill darker than the error colour, with white text
- target: Give each status its hue from the lookup, a lightness for each scheme, and where the brand hue falls in a status's band, shift the status within its band until `vault.colour-distance` passes.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/role-colours.md#a-hue-for-each-status
- ledger: COL-62
- status: live

### vault.badge-colour
- applies-when: web-surface; every badge, status label and tag that is not a control
- question: Does each badge or label take its colour from what it says: a status its status colour, a count that needs the visitor now the one bold fill, a "new" or offer label one accent kept for that, and any other label neutral grey?
- answered-by: builder
- writes: badge colour
- yields-to: vault.carry-status, vault.category-colour, vault.tag-fill, level 2
- source: Atlassian, Badge and Lozenge (as read Dec 2026): "Use the correct semantic color for your use case", and "Don't use accents when the label has semantic meaning"; its bold danger badge is for "unread notification counts"; Atlassian, Color: discovery for "something new", neutral for secondary elements; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Start every label neutral grey; colour it only for a status, a count that needs action, or the one accent for new and offers, and never put an offer in the error red on a page that shows errors.
- parts: badge, tag
- reasons: design-critique/references/role-colours.md#the-colour-of-a-badge
- ledger: COL-63
- status: live

### vault.switch-on
- applies-when: web-surface; every switch a visitor can use, a disabled one aside
- question: Is every switch's on track filled in one colour across the site, its action colour or its success green, at 3:1 or more against the ground, with the off track a neutral?
- answered-by: script
- writes: switch on colour
- yields-to: vault.carry-select, vault.control-edges, vault.logo-anchors, level 2
- source: Apple HIG Toggles (29 Mar 2024): "The default green color tends to work well in most cases, but you might want to use your app's accent color instead"; Carbon, Toggle style (as read Dec 2026), on in its success colour, off in a grey; Material 3, Switch specs (as read Dec 2026), on in primary; WCAG 2.2 Understanding 1.4.11 (updated 16 Nov 2026), 3:1 for what identifies a control and its state; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Fill the on track with the action colour, or green where the action colour is red or orange or fails 3:1 on the ground; keep the off track grey, and let the handle's place show the state too.
- parts: switch
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/role-colours.md#a-switch-that-is-on
- ledger: COL-68
- status: live

### vault.native-accent
- applies-when: web-surface; every checkbox, radio button, range slider and progress bar the browser draws
- question: Does each take the site's action colour through `accent-color`, at a value that holds 3:1 or more against the ground in every colour scheme the page ships?
- answered-by: script
- writes: native control accent
- yields-to: vault.color-scheme, vault.logo-anchors, level 2
- source: web.dev, "CSS accent-color" (11 Aug 2021): it tints checkbox, radio, range and progress, and "The browser will not change your color in a dark theme"; Refactoring UI, "Supercharge the defaults" (as read Dec 2026): a brand colour for selected states "instead of the browser defaults"; WCAG 2.2 Understanding 1.4.11 (updated 16 Nov 2026), 3:1, the browser's own unmodified look exempt; strength: platform documentation
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Set `accent-color` on the root from the action colour token, with a lighter value in the dark scheme where the light one falls under 3:1 there.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/role-colours.md#browser-drawn-controls
- ledger: COL-69
- status: live

### vault.icon-hue
- applies-when: web-surface; every interface icon, save a logo, a flag, a rating star and a file-type icon with colours of its own
- question: Does each icon beside a label take the label's colour or a lighter step of it, and each icon alone a text colour, any other colour marking its status, its selected state, its category or the page's main action?
- answered-by: builder
- writes: icon colour
- yields-to: vault.icon-prominence, vault.status-hue, vault.category-colour, vault.nav-colours, vault.contrast-ladder, level 2
- source: Carbon, Icons usage (as read Dec 2026): "Do match your icon color with your text color when pairing them"; USWDS, Icon (as read Dec 2026): "the color of the icon will be the text color of its parent element"; Apple HIG Sidebars (8 Jun 2026): icon colours "serve a clear purpose"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Let every icon inherit its label's colour, and give one a colour of its own only to say something: a status, a selection, a category or the main action.
- parts: icon
- reasons: design-critique/references/role-colours.md#the-colour-of-an-icon
- ledger: COL-71
- status: live

### vault.meter-colour
- applies-when: web-surface; every meter, gauge and capacity bar, a bar that shows a task's progress aside
- question: Does each meter's fill suit the value it shows, in one steady colour at an ordinary level and in a warning or error colour only at one that needs the visitor (nearly full, too low), with the value also shown by the fill's length and a figure or word, and a spectrum only on a scale whose hues mean something, such as temperature?
- answered-by: builder
- writes: meter fill colour
- yields-to: vault.colour-look, vault.icon-level, vault.rating-star, level 2
- source: Apple HIG Gauges (23 Sep 2022): "you can change the fill color when the current value reaches certain levels, such as very low, very high", and a red-to-blue gradient for "temperatures that range from hot to cold"; MDN `meter` (as read Dec 2026), whose `low`, `high` and `optimum` let the browser "color the meter's bar differently"; WCAG 2.2 success criterion 1.4.1 Use of Color; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Fill a meter in one neutral, green or action colour, switch it to the warning or error colour at a level that asks for action, and write the value beside it; keep a spectrum for a scale whose hues mean something, such as temperature.
- reasons: design-critique/references/role-colours.md#meters-and-gauges
- ledger: COL-74
- status: live

### vault.nav-colours
- applies-when: web-surface; every navigation bar, rail and sidebar, a call-to-action button in it aside
- question: Do the navigation's labels and icons use two colours at most, one at rest and one for the current item, any further colour kept to a badge or to a single icon it sets apart for a reason?
- answered-by: builder
- writes: navigation colour count
- yields-to: vault.carry-navigate, vault.badge-colour, vault.logo-anchors, level 2
- source: Material 3, Navigation rail, Accessibility (as read Dec 2026): "Don't use more than two colors for destinations or low-contrast colors"; Apple HIG Color (16 Dec 2025): over "colorful backgrounds or visually rich content, prefer a monochromatic appearance for toolbars and tab bars"; Apple HIG Sidebars (8 Jun 2026): fixed icon colours only "sparingly", to "clarify the meaning of an icon or draw attention to it"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Set labels and icons at rest in one neutral and the current item in the primary text colour or the accent, with its other cue; over colourful content keep the bar in one colour.
- parts: nav
- reasons: design-critique/references/role-colours.md#colours-in-navigation
- ledger: COL-76
- status: live

### vault.skeleton-colour
- applies-when: web-surface; every loading skeleton
- question: Is each skeleton block a neutral, never a status, action or category colour, at the contrast against its ground the lookup below gives?
- answered-by: script
- writes: skeleton colour
- yields-to: vault.text-tint, level 2
- source: Atlassian, Skeleton (as read Dec 2026): "Keep custom colors subtle so the placeholder reads as loading content instead of a status, chart, or interactive element"; the default skeleton colours of Atlassian, Carbon and MUI, measured Dec 2026: 1.13 to 1.71:1 on light, 1.17 to 1.57:1 on dark; the range's low end is the house's; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: the ground under the skeleton
- output: contrast with the ground 1.05 to 1.75:1, about 1.2:1 by default; a shimmer moves between two values inside that range
- target: Fill skeleton blocks with the neutral one or two steps from the ground, tinted as the page's greys are, with a value for each colour scheme.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/role-colours.md#loading-skeletons
- ledger: COL-93
- status: live

### vault.scrollbar-colour
- applies-when: web-surface; the page's scrollbar and that of every part that scrolls on its own
- question: Is each scrollbar left to the browser under the right `color-scheme`, or, on a part whose ground differs from the page's, coloured by `scrollbar-color` with a neutral thumb at 3:1 or more against a track that matches the part's ground?
- answered-by: builder
- writes: scrollbar colour
- yields-to: vault.color-scheme, vault.section-scheme, level 2
- source: MDN `scrollbar-color` (12 Nov 2026): "ensure the specified colors have enough contrast between them", by the 3:1 technique; impeccable 4.5.0 `craft-floor`, "custom scrollbars" themed "from the palette", taken here only where the ground differs; strength: platform documentation
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Leave the page's scrollbar alone and set `color-scheme`; on a tinted or dark panel that scrolls, set `scrollbar-color` to a neutral thumb and the panel's own ground.
- reasons: design-critique/references/role-colours.md#scrollbars
- ledger: COL-100
- status: live

### vault.selection-colour
- applies-when: web-surface; every `::selection` rule the page sets
- question: Does each `::selection` rule set both a background and a text colour, the text at 4.5:1 or more on that background, and the background clearly different from every ground it appears on?
- answered-by: script
- writes: selected text colours
- yields-to: vault.contrast, vault.forced-marks, level 2
- source: MDN `::selection` (17 Apr 2026): "the contrast ratio between the text and background colors of the selection" at 4.5:1, or 3:1 for large text; impeccable 4.5.0 `craft-floor`, selection themed "from the palette"; "clearly different" as `vault.colour-distance` measures it, ΔE00 10 or more, is the house's; strength: platform documentation
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Set selected text to a pale tint of the main hue with the page's text colour on it, and to a dark tint with light text on dark grounds.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/role-colours.md#selected-text
- ledger: COL-102
- status: live
