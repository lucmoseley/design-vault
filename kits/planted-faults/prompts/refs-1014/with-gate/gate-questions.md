# The gate's look questions

- vault.table-markup-look: Is content set in rows and columns built as a `table` of `tr`, `th` and `td`, or with the ARIA table roles, never as a grid of plain `div`s?
   Applies to: content set in rows and columns a visitor reads across and down
- vault.auth-paste-look: Does no step ask for chosen characters of a password, and where a step blocks paste or a password manager, does it offer another way to sign in that needs no remembering or transcription?
   Applies to: every sign-in, sign-up or verification step
- vault.redundant-entry: Within one process, is every answer the visitor already gave that is not filled in for them offered to pick (a "same as" checkbox, a carried-forward answer, an earlier upload to reuse), save where re-entry is essential, needed for security, or the earlier answer no longer valid?
   Applies to: every process that asks a visitor for the same information twice: a second address, a repeated upload, a later step needing an earlier answer
- vault.keep-answers: Where a form is long, can the visitor save and resume it, and does a problem page say what happened to their answers?
   Applies to: every form, above all a long or multi-step one
- vault.form-help: Does a long or complex form offer a way to get help that keeps the visitor on the form, with more help offered where they hit the same error again?
   Applies to: every long or complex form
- vault.sign-in: Can every sign-in step be passed without remembering, transcribing or solving anything, save recognising objects or the visitor's own pictures: paste and password-manager autofill allowed (`autocomplete="username"`, `current-password`, `one-time-code`), the password showable, and a passkey, an email link or a third-party sign-in offered beside any puzzle or code to retype?
   Applies to: every sign-in, sign-up and verification step
- vault.time-limit-look: Where a time limit gives no warning with one action to extend it, can the visitor turn it off or set it to at least ten times its length, or is it a real-time event, an essential limit or one over 20 hours, and does an automatic redirect give "Go now" and "Stay" controls?
   Applies to: every time limit the page sets: a session timeout, an automatic redirect, a timed step
- vault.one-thing-per-page: Is a long form split across pages that each hold one thing (one piece of information, one decision or one question), with pages merged only where user research shows the visitors answer them together, and is no page cut down by spreading the same fields over more steps rather than dropping the fields the task does not need?
   Applies to: every form longer than one screen of questions, checkout included
- vault.icon-use: Does each icon mark an action or a piece of information a visitor looks for (a phone number, a download, a share) rather than decorate, take the conventional symbol for that one meaning and no other, and carry a visible text label, save the few icons nearly everyone knows (home, print, the magnifier for search) and the icon-only controls `vault.carry-act` allows, each with an accessible name?
   Applies to: every icon on the page other than a logo
- vault.icon-market: Does each icon avoid hand gestures, body parts, flags, religious symbols and objects found in only one country (a US roadside mailbox rather than a letter), and where a mark reads otherwise in a target market (a check mark, which can mean incorrect in Japan), take that market's form or a text label?
   Applies to: every icon on a page served in more than one language or market
- vault.rating-star: Is each rating drawn as stars, with the star standing for no other meaning on the page, such as a favourite or a save?
   Applies to: every rating shown as a row of symbols
- vault.image-earns: Does each image carry information the visitor uses (the product, the place, the real person, the evidence) or a feeling the brief names, none being generic stock or AI filler set to fill space?
   Applies to: every photo and illustration on the page that is not an icon or the logo
- vault.affordance: Does every part a visitor can act on look as if they can, and every part they cannot look as if they cannot, save a hidden link that goes where a part that does look actable also goes, which is reported and does not fail?
   Applies to: each part on the parts map's key, at desktop and phone width, answered part by part
- vault.whole-target-look: Does each accordion heading and chip that does one thing take a press anywhere it is drawn, its words, icon and count included, and not only where its words sit?
   Applies to: every composite part that does one thing and is no row, list item or article: an accordion heading, a chip
- vault.drag-alternative: Can everything a drag or a multipoint gesture such as a pinch does also be done by single taps or clicks with no drag or multipoint gesture (a tap on the slider track, move-up and move-down buttons, a "Choose file" button beside the drop zone, previous and next buttons, map pan and zoom buttons, a refresh button, a tap on the sheet's grabber), keyboard support alone not counting?
   Applies to: every part the page lets a visitor drag: a slider, a reorderable list, a drop zone, a swipe carousel or row, a map, a resizable sheet, a custom pull-to-refresh; and every multipoint gesture the page reads, such as a pinch zoom
- vault.motion-input: Can each thing device or body motion does also be done with an on-screen control, and can the visitor turn the response to motion off?
   Applies to: every feature worked by shaking, tilting or moving the device or the body
- vault.stack-order: When the page falls to one column, do its parts come in the page's priority order (the brief's ranking of the visitor's tasks, the main content before its supporting pane), with no group's members pushed apart by the stacking?
   Applies to: the page at each width where it falls to one column, at phone width and at 200% text
- vault.motion-not-alone: With all motion stopped, does the page still tell everything its motion tells (what changed, what is selected, what comes next, what needs attention), in text, an icon, a place or a lasting change of look?
   Applies to: every part whose motion tells the visitor something
- vault.exit-warning-look: Does each link that leaves the site name its destination in its own words?
   Applies to: every link or button that takes the visitor to another site
- vault.carousel-use: Is a hero one static image or message and a set of items a grid or list, a carousel used only for a set the visitor browses one at a time that the page cannot lay out (a listing's photos)?
   Applies to: every hero, and every set of like items shown on the page
- vault.once-only-back: After an action in a flow that must happen once, does the browser's Back button still work and show a sensible message, rather than repeat the action?
   Applies to: every flow step that follows an action that must happen once: a payment taken, a booking or form sent
- vault.borrowing: Does each part show its function only by that function's own look, never one another kind of part keeps for itself (a static label shaped and filled like the button, a heading in the link colour, a fact in the filter chip's shape), with each distinct look meaning one function across the page?
   Applies to: every part, against every other part on the page
- vault.primary-action: Does each view hold at most one part that looks like its main action, with no other part matching or outweighing it?
   Applies to: each view: the first screen and every screen below it, at desktop and phone width
- vault.destructive-action: Does each destructive button take a secondary or text rung wherever it sits beside other actions, never the primary style even where it is the likeliest choice, with the danger hue on a filled button kept for the final confirmation of the loss, and a label naming that loss so the red is never its only cue?
   Applies to: every button that deletes data or does what a visitor cannot easily undo
- vault.action-rung: Does each such button sit below the filled rung — an alternative on the tonal or outlined rung, a Cancel or Back beside a main action on the outlined rung (Cancel on the text rung where Back already holds it), a same-page sub-task on the outlined or text rung, and an action inside a card, row or toolbar on the text rung — with a filled button inside a dialog or side panel only for that surface's one main action?
   Applies to: every button that is not the view's main action: an alternative, a Cancel or Back, a same-page sub-task, an action inside a card, row, toolbar, dialog or side panel
- vault.imagery-colour: Do the colours of parts near a photograph or artwork sit with it, accents drawn from the image or checked beside it, while controls over a colourful image stay neutral or clearly apart from its colours?
   Applies to: every part on or beside a photograph or artwork: a hero's text and buttons, a card over its image, a section beside its illustration
- vault.gradient-function: Does every gradient, glow or pattern behind content, and every blurred or glowing orb drawn as an object, do one job (a scrim under text on an image, a light or depth cue on a raised surface, a brand ground where vault.tone-colour-share lets the surface go committed, an ambient pattern on a message or promotional area, a chart or progress ring), with none behind a region visitors work in, per vault.decoration-place?
   Applies to: every gradient, glow or pattern drawn behind content, and every blurred or glowing orb wherever it sits
- vault.table-narrow-form: At phone width, does each wide table take the form its use needs, with its headers kept and never shrunk to fit: scrolling for a table read across rows or columns, label-value blocks for a list of records, two items or one tab each for a comparison, collapsible single-column sections for a spec sheet?
   Applies to: each data table wider than the screen at phone width
- vault.badge-kind: Does each small label take the part its content asks for: a count or metric in a badge, a status or other attribute that changes what a visitor does in a status label, descriptive metadata that only classifies or filters in a tag, with none of them made a link or a button and each status label an adjective, not a verb?
   Applies to: every small label beside or on an item: a count, a status, a category or other metadata
- vault.choice-control: Where a visitor may pick only one option, is the set a radio group (or a select box), and where they may pick several, a set of checkboxes, with a single checkbox only for one option toggled on or off?
   Applies to: every set of options a visitor chooses from
- vault.map-list: Does the results page show the list beside an interactive map in one view on the page itself, not the map in a separate tab or an overlay?
   Applies to: a results page for things a visitor compares by place (stays, venues, shops), at widths with room for two columns
- vault.header-footer-place: At every width, does the site header span the window across the top of the page and the site footer close its bottom, with the main content and any panes between them, neither moved to a side or into the middle, save that where this candidate is drawn, by its card or its own part of the brief, as one sheet, pad or panel, the header may sit inside its top edge, and a style tile with no footer among the parts it is to build needs none?
   Applies to: the site header and site footer at each width the round renders
- vault.pane-split: Where two panes sit side by side, does the main pane take about 70% and the supporting pane about 30%, and does each keep its minimum content width, the page showing one pane wherever both cannot?
   Applies to: a page whose main and supporting panes sit side by side, at each width from 840 px the round renders
- vault.component-swap: Where a part changes component with width, is it swapped only for one doing the same job with the same items in the same order: a bottom navigation bar for a rail, tabs for stacked sections, a wide table for stacked rows, a side pane for a sheet?
   Applies to: each part that changes component as the window narrows or widens
- vault.filter-bar: Where a map sits beside the results list, do the filters and sort sit in one horizontal bar above both, never in a vertical sidebar?
   Applies to: a results page with filters or sort and a map beside its list, at desktop width
- vault.filter-panel: On a desktop results or listing page with no map, do the filters stay visible in a persistent panel?
   Applies to: a results or listing page with filters and no map, at desktop width
- vault.filter-drawer: On a phone, do the filters open from one fixed button into a drawer, with the applied filters shown above the results?
   Applies to: a results or listing page with filters or sort, at phone width
- vault.local-nav-place: At 1024 px and over, does a section's secondary navigation sit below the main navigation, either as one horizontal row right under it where it has two or three tiers at most, or as a vertical column on the left beside the content where it has more than five links or deeper tiers; and under 1024 px, does it drop under the main content or behind a labelled menu button rather than stay squeezed beside the content?
   Applies to: the secondary (local) navigation among one section's pages, on a site or product with five pages or more, at desktop width (1024 px and over) and below it
- vault.bar-overflow: As the window narrows, does each bar keep its most-used actions in view and move the rest, least used first, into one "More" menu at its trailing end, so that on a phone a wide toolbar never runs off the screen?
   Applies to: each bar of actions or tools (the header's end items, a toolbar, a drawing or editing bar) as the window narrows
- vault.sheet-grabber: Does each resizable sheet show a grabber at its top edge that a tap or click on cycles through its resting heights, a named button to screen readers, drawn at 3:1 against the sheet where it is the only sign the sheet resizes?
   Applies to: every bottom sheet or panel a visitor can resize by dragging
- vault.dialog-default-look: Is an action that destroys something the visitor did not deliberately choose to destroy neither the dialog's default button nor in the primary style, and is the default otherwise the action the visitor most likely came to take?
   Applies to: every dialog, alert or confirmation whose action destroys something
- vault.region-ground: Does the content sit on the default surface, each persistent sidebar, rail, toolbar or panel either sharing it behind a divider or one neutral level apart, and does a region change its ground across screen widths only where it becomes another component, such as a rail turning into a bottom bar or a docked panel into a drawer?
   Applies to: every persistent region of an app or signed-in tool: sidebar, rail, toolbar, panel, and the frame around the content
- vault.heading-length: Does each heading run to about 65 characters or fewer, spaces included, longer only where a shorter wording would be unclear?
   Applies to: every heading but a question (a form's, an FAQ's), a quotation, or a published work's own title
- vault.related-links: Does optional further reading sit in one block at the end of the article, never in boxes or asides between its paragraphs?
   Applies to: every long article, guide or reference page with links to further or related reading
- vault.sibling-emphasis: Does an item set apart from its equal siblings differ by the step named for it by its direction card, by what the brief asks of this candidate or by the project's rules file or, where none names one, by a step a glance catches (bold or heavier against regular, never semibold against regular; a fill on the item itself; its size or its position), and in either case not by a hue that marks links or actions, nor by a tag where buttons sit?
   Applies to: one item set apart from equal siblings: new, recommended, current or selected in a list, row or set of cards
- vault.list-type: Is a list numbered only where its order or count matters or its items are cited by number, and bulleted everywhere else?
   Applies to: every list with bullets or numbers
- vault.wordmark-legible: Can someone who has never met the name read every letter of the wordmark at the smallest size it is shown, whatever its style?
   Applies to: every wordmark drawn, chosen or resized in the round
- vault.disabled-look: Does each control that can be unavailable have its own disabled look, plainly unlike its default, hover and every rung of the emphasis ladder and with no hover or press change, and does the page say why it is unavailable and how to make it available?
   Applies to: every control that can be unavailable
- vault.button-icon: Does each button carry an icon only where the icon's meaning is well established, always beside a visible label?
   Applies to: every button that carries an icon and a label
- vault.help-button-target: Does each view's help button open the help for that view rather than a general help page, where such help exists?
   Applies to: every view with a help button
- vault.button-place: Does each button take the size its place gives it: a larger size only for a standalone key action (a start or hero call to action, a floating action), and a compact size only in dense rows and tight spaces?
   Applies to: every button, and every link styled as one
- vault.colour-look: Is every meaning colour carries also carried by text, an icon, a shape or a position, so a visitor who cannot tell the colours apart still gets it?
   Applies to: every state, error, required field, selected option, chart series or other meaning shown in colour, links inside a line of text, a hover tint and a press's darker fill aside
- vault.vibrating-edge: Where two saturated colours of strongly different hue touch below a contrast ratio of 3:1, with no white or black between them, does their edge, seen rendered, hold still rather than shimmer or seem to float?
   Applies to: every edge where two saturated colours of strongly different hue touch: a coloured button on a coloured ground, coloured text on a coloured field, a logo colour on a brand field
- vault.yellow-accent: Does each yellow or amber accent still read as yellow, with none darkened to a brown or olive so it can serve as text, an icon or a thin line on a light ground?
   Applies to: every yellow or amber used as an accent
- vault.text-accent: Is such coloured text kept to one hue across the page, on a whole heading, eyebrow or short line of its own, never on part of a line, and never in the colour the page gives its links or text buttons?
   Applies to: every piece of coloured text that carries no meaning by its colour, so not a link, a control, a status, a category or a chart label
- vault.category-colour: Does the colour help a visitor find or group items across the view, with each category in one colour everywhere, its name written on or beside it, and no category in a colour the page gives a status or its main action?
   Applies to: every view whose items (tags, cards, events, content types) are coloured by category
- vault.badge-colour: Does each badge or label take its colour from what it says: a status its status colour, a count that needs the visitor now the one bold fill, a "new" or offer label one accent kept for that, and any other label neutral grey?
   Applies to: every badge, status label and tag that is not a control
- vault.icon-hue: Does each icon beside a label take the label's colour or a lighter step of it, and each icon alone a text colour, any other colour marking its status, its selected state, its category or the page's main action?
   Applies to: every interface icon, save a logo, a flag, a rating star and a file-type icon with colours of its own
- vault.meter-colour: Does each meter's fill suit the value it shows, in one steady colour at an ordinary level and in a warning or error colour only at one that needs the visitor (nearly full, too low), with the value also shown by the fill's length and a figure or word, and a spectrum only on a scale whose hues mean something, such as temperature?
   Applies to: every meter, gauge and capacity bar, a bar that shows a task's progress aside
- vault.nav-colours: Do the navigation's labels and icons use two colours at most, one at rest and one for the current item, any further colour kept to a badge or to a single icon it sets apart for a reason?
   Applies to: every navigation bar, rail and sidebar, a call-to-action button in it aside
- vault.offer-deadline: Is each deadline real, and shown as a plain end date and time with its time zone, with no ticking countdown, no timer that resets or reappears, and no urgency styling (flashing, red, scarcity badges) on it?
   Applies to: every offer, price or availability shown as ending at a time
- vault.chart-carried: Is each chart mark `vault.chart-contrast` or `vault.theme-contrast` lists as exempt one a visitor does not need to read the chart: a gridline no value is read against, a mark whose data a label or value on the chart carries, or a decorative mark that carries no data and that nothing is read from?
   Applies to: every chart mark `vault.chart-contrast` or `vault.theme-contrast` lists as exempt
- vault.zebra-rows: Are alternating row fills used only on a wide table of many columns, or a label-and-value spec table, where the eye must track along a row, each stripe a subtle tint in the direction of reading, and every other table read by alignment, space and rules alone?
   Applies to: every data table
- vault.axis-range: Does each chart's value axis fit its data, so that its main marks (points, averages, central intervals) use the plot's width? A bar on a linear axis starts at 0; points, lines and intervals need not, and a shortened axis shows its range. One long interval or outlier does not justify a wide axis: it may run past the end, marked and explained in the key. A full scale passes where the brief or the page gives the reason, such as showing a part of a whole or that every value is small, never that the chart was drawn so before. Charts read against each other share one range.
   Applies to: every chart with a value axis
- vault.column-format: Do all cells of each column use one unit, one notation and one symbol treatment? An icon beside one count and a bare number for another fails. A plain 0, a floor such as "<1%", an empty cell for what does not apply, and words naming the kind of count beside a 0 pass; how many decimal places is not asked here.
   Applies to: every data table
- vault.grouped-rows: Is each set of rows that belongs together shown as a group: a short group heading, its members under it, and more space around the group than inside it, with no blank spacer row? A sentence or a run of links listing the members, set as one row among the data rows, fails. Where the group has a value of its own and the column draws its values as marks, the group's value is drawn too.
   Applies to: rows of a data table that belong together
- vault.count-badge: Does each mark of new or waiting items show a number where the visitor needs the count, and a plain dot only where the count does not matter and the control's label already says what the dot marks, and does a count that describes its item sit as a plain number beside an icon naming what it counts?
   Applies to: every mark of new or waiting items (unread, new, pending), and every count shown beside an item it describes (comments, replies, items)
- vault.disabled-legibility: Does a disabled control look muted, a grey or desaturated fill and label at lower contrast than its live state, yet stay legible, and does one a visitor must learn the reason for stay focusable with `aria-disabled`?
   Applies to: every control a visitor cannot use right now, not content shown as unavailable, such as a full hostel's row, which keeps `vault.contrast`
- vault.curves-look: Viewed at 8× zoom, is the tightest bend of every curve free of corners?
   Applies to: the tightest bend of every curve
- vault.contacts-look: Rendered at device pixel ratios 1, 2 and 3, and each render magnified 4× without being drawn again, does every contact close with no gap, no overlap and no seam of the ground along an edge both sides share (the conflation seam, which a shared edge does not cure)?
   Applies to: every place two elements touch, on the first frame, every key frame and the last
- vault.icon-fill: Does each icon take its outline form by default, beside text, in toolbars and lists, and its filled form only for a selected or current item (the current tab or nav item) or the few statuses that must draw the eye, never filled throughout?
   Applies to: every interface icon with an outline and a filled form
- vault.icon-fill-dark: On the dark appearance, does each icon keep the outline or filled form its role gives it on the light one, with any change for the dark ground made by colour or a lighter stroke rather than by switching outline icons to filled?
   Applies to: every interface icon with an outline and a filled form on a page with a dark appearance or dark ground
- vault.pixel-image-kind: Is each such image declared as the round's `pixel-image` part, and is no photograph declared as one?
   Applies to: every raster image shown larger than its natural size whose content is pixels or hard edges: pixel art, a QR or bar code, a screenshot of interface or a line diagram
- vault.rtl-icons: In the right-to-left render, are icons showing reading direction or forward and back movement mirrored (back, next, previous, a text-lines icon, a volume slider), while logos, check marks, slashes, clocks and clockwise arrows, right-handed objects such as a search glass, and media playback buttons and their progress bar keep their left-to-right form?
   Applies to: every icon on a page in a right-to-left language, rendered with `dir="rtl"`
- vault.illustration-detail: Does each illustration use as few elements as carry its message, in flat fills from the palette or its tints, with no shadow or gradient save to show depth or a telling feature, and the same line widths, radii and colours across a set?
   Applies to: every illustration the asset draws or commissions
- vault.card-over-image: Does each card over an image take an opaque fill, rather than separating from the image by a hairline, a shadow, a blur or a translucent tint?
   Applies to: every card set over a photograph, video or busy ground
- vault.icon-detail: At the size it is shown, does each icon read at a glance from a few simple shapes, with no inner gap closing up and no fine part blurring into a dark patch?
   Applies to: every interface icon, at the size it is shown
- vault.icon-view: Is each interface icon drawn flat, its object seen straight on or in full profile, with no 3D perspective or depth?
   Applies to: every interface icon
- vault.icon-set: Do all the page's interface icons match in stroke, corners, detail, viewpoint and visual size, none borrowed from a second set that shows?
   Applies to: a page with two or more interface icons
- vault.icon-style: Does the icon set's style fit the page's type and corners, rounded icons with round corners or curved letterforms, sharp-cornered ones with square corners?
   Applies to: the icon set as a whole, beside the page's type and corners
- vault.icon-source: Is each icon a drawing, with no emoji, arrow character or other text symbol standing in for one?
   Applies to: every mark that does an icon's job
- vault.icon-gradient: Is each interface icon free of gradients, save one shown large as a picture in its own right?
   Applies to: every interface icon, save a logo, a flag and a file-type icon with colours of its own
- vault.icon-level: Does each level icon show its value by how many of its steps are filled, lowest first, with the unfilled steps still visible, the parts that do not change left alone, and filled told from unfilled by more than hue?
   Applies to: an icon that shows a level, such as signal, battery or volume
- vault.icon-tile: Is each enclosed icon enclosed for a reason (a small icon filling a large space, legibility at a tiny size or over a picture, or a control's own shape), rather than a tile repeated above every heading?
   Applies to: every icon set in a circle, square or tile
- vault.icon-badge-align: In a column of icons, do the icons themselves line up, with each badge hanging outside that line?
   Applies to: a column of icons where some carry a badge
- vault.icon-prominence: Do each icon and its label look equally strong, neither drawing the eye first by size, weight or contrast, save where one is meant to lead?
   Applies to: an icon beside a text label
- vault.editable-shown: Does each editable value in a read view carry an edit cue that shows without hover — a pencil icon or an "Edit" link beside the value, its label or its column header, or one "Edit" link for a section whose values are all editable — and does no value the visitor cannot edit carry one?
   Applies to: every value the visitor edits in place, declared as the editable-value part
- vault.focus-colour: Is the site's focus colour kept off hover and brand accents, either the browser's own two-colour ring or a project colour paired with a second colour so the ring clears 3:1 on every ground it meets?
   Applies to: every focus indicator, and every other use of the focus colour
- vault.alignment-lines-look: Where the main content is laid on columns with no CSS grid, does each top-level content container start and end on a shared column line, never in a gutter or margin?
   Applies to: every top-level content container (text block, card, image, table, form) in the main content area that no CSS grid places
- vault.alignment-break: Does each part or section that leaves the page's shared alignment lines show why it does: it leads the page, sets one block apart, or is an image band?
   Applies to: a full-bleed part or centred section among sections that share the page's alignment lines
- vault.optical-icon: Does each icon beside text look aligned with it, its drawn shape centred on the text's line and balanced in its box, the padding on a button's icon side trimmed, rather than aligned by its box alone?
   Applies to: an icon beside text: in a button, a link, a list item or a label
- vault.grid-ornament: Is each visible page frame, grid line or crosshair mark either one called for by this candidate's direction card, the brief's request for this candidate or the project's rules file, or else the site's own signature, drawn in vault.border-roles' decorative edge and held at one position on every page rather than a default ornament or the broadsheet-hairline look; and is it kept off working areas, save a ground so asked for that lies beneath them?
   Applies to: every visible page frame, column rule, grid line or crosshair mark
- vault.grid-across-pages: At one width, do the header, the side margins and the content's left edge sit in the same place on every page, save where a page's role gives it another container width?
   Applies to: a candidate of two or more pages of one site, seen at the same width
- vault.grid-coarseness: Do the page's side-by-side blocks use at most three different splits of the width, such as halves, thirds, and two thirds with one third, a split and its mirror counting once?
   Applies to: the main content of a page at desktop width, laid in columns
- vault.motion-purpose: Does every motion that starts by itself draw attention to one thing the brief names, with none on anything else?
   Applies to: every motion that starts by itself: an idle float, a loop, a ring that pops out, drifting particles; not a status or progress indicator
- vault.motion-frequency-look: Is every expressive motion, one longer or busier than a plain fade or slide, either asked for by the brief or kept to a rare moment it names (an intro, a first run, a finished booking, a milestone), and never spent on a part a visitor meets on every page view?
   Applies to: every part that moves, met as often as the motion brief says, else on every page view where it sits in the page's chrome or plays on a load the brief does not ask for
- vault.marquee: Is there no strip that scrolls by itself, its items set still in a row, a grid or a scroller the visitor moves, save one the brief names that holds nothing the visitor must read, compare or click?
   Applies to: every strip of text, logos, reviews or cards that scrolls by itself
- vault.inverse-surface-look: Is the action in each snackbar or toast set in the inverse primary, the theme's primary as it reads on the inverse surface?
   Applies to: every snackbar and toast that holds an action
- vault.shadow-meaning: Is each edge outside the controls that carries meaning drawn as a `border` or `outline`, or as a `box-shadow` over a transparent `border` or `outline` of equal width, so no meaning rests on a shadow that forced-colours mode drops?
   Applies to: every edge or level outside the controls that carries meaning: a selected or current state, the edge of a menu, dialog, popover or card that must stand apart from what lies under it
- vault.tooltip-radius: Does a plain text tooltip, like a text badge or status label, take the radius scale's low step with tags, below the controls, and a tooltip with a title, an image or actions the card step?
   Applies to: every tooltip, and every text badge or status label
- vault.surface-layers: Does every container fill come from a small set of named surface levels (page ground, container, nested container, and a sunken well where one is used), a container nested in another taking the next level rather than its parent's tone, a sunken well used only on the default level as a backdrop that groups content such as a board's columns and never inside a raised or overlay surface, and any border on a level taking the border paired with that level?
   Applies to: every container fill: page ground, card, panel, well
- vault.card-type: Does a card take a treatment unlike the rest of its set only where it is a different kind of thing?
   Applies to: every set of like cards: one list, grid or carousel
- vault.glass-dimming: Where a clear glass layer floats over bright media, does a dark dimming layer of about 35% opacity sit behind it, and is none added over media already dark or with its own dimming?
   Applies to: every clear, highly translucent glass layer over photos, video or other bright media
- vault.card-image-tint: Where repeated cards each take a tint from their own image, is the tint a low-chroma container tone drawn from the image's source colour with the card's text measured on it, used only where the image is the item's identity (an album, a place, a video), and never where a tint could read as a status or a category?
   Applies to: every set of repeated cards that each carry an image
- vault.generated-content-look: Is every `::before` and `::after` symbol a screen reader announces one that carries meaning, a decorative one kept out by an empty alternative (`content: "→" / ""`) or `aria-hidden` on its element?
   Applies to: every `::before` and `::after` whose `content` holds text or a symbol
- vault.heading-numbering: Are nested headings numbered in tiers of plain numerals (1, 1.1, 1.1.1), never in roman numerals or letters, save an appendix lettered to stand apart (A, A.1)?
   Applies to: a page whose headings are numbered because readers cite its sections by number (terms, a policy, a standard, a manual)
- vault.lang-parts-look: Does each passage or phrase in a language other than the page's carry its own `lang`?
   Applies to: every passage or phrase in a language other than the page's, save proper names, technical terms and words the surrounding language has taken in
- vault.kept-breaks: Does text whose line breaks carry meaning, and only that text, keep its typed breaks and repeated spaces, by `pre`, `white-space-collapse: preserve` or `preserve-breaks`?
   Applies to: code, poetry, addresses and other text whose line breaks carry meaning
- vault.link-hue: Do the page's unvisited text links share one hue, the project's action colour or else blue, in a lighter step or white on a dark ground?
   Applies to: every text link that takes a colour of its own, but not a visited link or a link inside an error or status message
- vault.link-span: Does each link inside a sentence cover only the words that name where it goes, never the whole of a longer sentence and never the full stop or comma after it?
   Applies to: every link inside a sentence
- vault.list-style-kept: Does every list inside running text keep its bullets or numbers, indented or hung in the margin, with plain lists kept for items the layout already sets apart (navigation, cards, rows with rules or clear gaps, tags)?
   Applies to: every list of text items
- vault.child-indent: Is each subordinate item indented one step under its parent, every step the same and siblings sharing one edge, the step reaching the parent's label where the parent is a checkbox or a setting with its control in front?
   Applies to: every item that belongs to the one above it (a nested checkbox, a setting another setting governs, a sub-item in a tree)
- vault.text-case: Is each of these in sentence case, capitals kept for the first word, proper nouns, acronyms and a label of the page that running text names, one case for each kind of element across the site, with no title case and no capitals beyond the short labels `vault.caps-extent` allows, save a case that the rules file, this candidate's own card or the brief's ask of it sets, and the title of the client's own published article or work, quoted as published?
   Applies to: every heading, page title, button label, link, tag or status label, list item, menu item and tooltip
- vault.type-width: Is a narrow width kept to labels and dense cells, no condensed width in text read at a glance, and a wide width only in short headings and pull quotes with room for it?
   Applies to: every face with a width axis or width cuts
- vault.display-step: Is text larger than a page title's size kept to one text in a hero, page header or full-width banner, never inside a card or other container, nor on a page whose job is a form, a list or a tool, leaving aside big type that its direction card, or the brief for this one design, sets it to show, as in a style tile's type specimen?
   Applies to: all text larger than the page title's heading size
- vault.text-spacing-reveal: Once WCAG 1.4.12's four spacing values are set, can the visitor show the whole of each such text, by the control beside it or on the page its link opens?
   Applies to: each text `check-layout.py --text spacing` lists as hidden in a link or beside a control
- vault.text-style-count: Is every text style on the page (its face, size, weight and colour together) one of the site's named type-scale styles, with no one-off combination outside the scale and the lead or display sizes held to at most two elements a view?
   Applies to: all visible text on the page
