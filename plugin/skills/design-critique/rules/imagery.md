# Rule records: imagery

Pictures, icons and drawn marks: curves, where shapes touch, stroke weight, text over photos and alt text. The form is [rules.md](../rules.md)'s.

### vault.curves-script
- applies-when: any; every curve the asset draws, and a traced or redrawn mark against its source
- question: Is every curve drawn as a true curve, with no run of straight segments standing in for one and no node where two curves meet whose tangents differ by more than the path's written precision allows, nor a node where a curve meets a straight line whose tangents differ by more than that but under 5.7°, save a corner or kink the source has or the brief names, and does a traced or redrawn mark lie within 0.1 px of the edge of an SVG source that draws no raster image, or 0.5 px of a raster source's, at the source's size?
- answered-by: script
- writes: curve
- yields-to: level 2
- source: the rule is the founder's, lucmoseley/mmm-infra#9 ("perfectly smooth … no matter how finely one zooms in"); 0.5 px, an agent's working figure he accepted on lucmoseley/mmm-infra#16, holds against a raster source (design-vault#195), borne out by potrace's half-pixel tracing criterion (Selinger 2003, §2.2), and the polygon test's thresholds are a building agent's guesses with no source; design-vault#195 sets 0.1 px for an SVG source, check-overlay.py's resolution (design-vault#73), and adds the node-tangent test font QA tools such as FontBakery run, with Red Arrow's allowance; design-vault#219 extends it to a curve meeting a straight line, under FontBakery's 0.1 rad bound for two lines read as one direction; strength: founder ruling for the rule, an accepted agent figure for 0.5 px that potrace's criterion bears out, tool research for 0.1 px, the node-tangent test and its 5.7° bound, unsourced guesses for the polygon test
- era: timeless
- owner: vault
- stage: value
- script: check-curves.js, then check-overlay.py <mark> <source>
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: IMG-7
- status: live

### vault.curves-look
- applies-when: any; the tightest bend of every curve
- question: Viewed at 8× zoom, is the tightest bend of every curve free of corners?
- answered-by: look
- writes: curve
- yields-to: vault.curves-script, level 2
- source: the rule is the founder's, lucmoseley/mmm-infra#9; the 8× zoom is an agent's working figure that no source sets, accepted with the other recommendations on lucmoseley/mmm-infra#16 (docs/research/house-audit-craft.md §1.2); strength: founder ruling for the rule, an accepted agent figure for the zoom
- era: timeless
- owner: vault
- stage: treatment
- target: Draw every curve as fitted curves, so its tightest bend shows no corner at 8× zoom.
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: IMG-7
- status: live

### vault.contacts-code
- applies-when: any; every place two elements touch
- question: Is each side of every contact drawn from one shared curve, or an offset of it, rather than two shapes drawn separately and placed by eye, and where two fills meet along that curve, are they one path, or does one run on under the other past it?
- answered-by: code
- writes: contact
- yields-to: vault.contacts-script, vault.contacts-seam, level 2
- source: the rule is the founder's, lucmoseley/mmm-infra#9; the shared curve is an agent's procedure, accepted with the other recommendations on lucmoseley/mmm-infra#16; one path or an underlap cures the conflation seam, where two fills on one exact edge each cover part of an edge pixel and the ground shows through (Khronos NV_path_rendering_shared_edge, Issue 1) (design-vault#195); strength: founder ruling for the rule, an accepted agent procedure and a rendering fact for its method
- era: timeless
- owner: vault
- stage: treatment
- target: Draw both sides of every contact from one shared curve or its offset; where two fills meet on it, make them one path or run one on under the other.
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.contacts-script
- applies-when: any; every place two separately drawn filled shapes nearly touch
- question: Where segments of two separately drawn filled shapes run alongside within 2 px of each other at the drawn size, does each pair either match to the paths' written precision with both fills on one side, or have one fill run on past the other's edge, leaving no exact edge with a fill on each side, or, where a gap parts them, have a shape painted after both span it? Whether an upper fill or a cover's paint hides what lies under it is vault.contacts-seam's to measure.
- answered-by: script
- writes: contact
- yields-to: level 2
- source: the rule is the founder's, lucmoseley/mmm-infra#9; the #262 ruling that a script lists the contacts (spec #324, user story 19); a fill on each side of one exact edge is the conflation seam (Khronos NV_path_rendering_shared_edge, Issue 1); a shape painted later lies over a gap or an underlap's lower edge, as each element paints over those before it (SVG 2, §3.3–3.4) (#356), and whether its paint hides them is measured in pixels, not read from the file's cascade (#585); the 2 px is a guess no source sets (#324's Values); strength: founder ruling for the rule, house ruling for the script, a rendering fact for the seam and the cover, an unsourced guess for the 2 px
- era: timeless
- owner: vault
- stage: value
- script: check-curves.js --contacts
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.contacts-seam
- applies-when: any; every place two separately drawn filled shapes nearly touch
- question: On every key frame at scales 1×, 2× and 3×, with the contact's two shapes, and any shape check-curves.js names as covering its gap, drawn alone over black and over white to find the ground in each pixel, does every contact keep the ground's width times its luminance contrast along the edge under 0.5 arcsec?
- answered-by: script
- writes: contact
- yields-to: vault.contacts-script, level 2
- source: the rule is the founder's, lucmoseley/mmm-infra#9; a thin line is seen once it reaches 0.5 arcsec (Hecht & Mintz 1939), its width times contrast form and the device pixel's angle at each ratio derived from it in docs/research/contact-seams.md (#340); a cover's paint is measured by the same two-ground matte, whatever sets it (#585); strength: founder ruling for the rule, a vision-science floor for the threshold, derived figures for the angles
- era: timeless
- owner: vault
- stage: value
- script: check-seams.py
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.contacts-look
- applies-when: any; every place two elements touch, on the first frame, every key frame and the last
- question: Rendered at device pixel ratios 1, 2 and 3, and each render magnified 4× without being drawn again, does every contact close with no gap, no overlap and no seam of the ground along an edge both sides share (the conflation seam, which a shared edge does not cure)?
- answered-by: look
- writes: contact
- yields-to: vault.contacts-code, vault.contacts-script, vault.contacts-seam, level 2
- source: the rule is the founder's, lucmoseley/mmm-infra#9; the 4× is an agent's working figure, accepted with the other recommendations on lucmoseley/mmm-infra#16 (design-vault#195); strength: founder ruling for the rule, an accepted agent figure for the magnification
- era: timeless
- owner: vault
- stage: treatment
- target: Close every contact with no gap, overlap or seam of the ground at device pixel ratios 1, 2 and 3, on every key frame.
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.stroke-weight
- applies-when: web-surface; every interface icon, border and focus ring
- question: Does each icon's stroke match the weight of the text beside it, do borders and icon strokes sit in one line-weight band thinner than the focus ring, and does a light icon on a dark ground take a lighter stroke?
- answered-by: builder
- writes: stroke weight
- yields-to: level 2
- source: Apple HIG Icons and SF Symbols, on matching icon and text weight; Material Symbols, on a lower grade for a light symbol on a dark ground; the band and the ring's step above it are the house's inference, which no source states; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Match icon weight to the adjacent text, keep borders and icon strokes in one band below the focus ring's width, and lighten an icon's stroke on a dark ground.
- reasons: design-critique/references/surface-styling.md#interactions
- ledger: COL-71, IMG-5, IMG-10, NEW3-77, STA-4, SUR-1, SUR-5, TYF-69
- status: live

### vault.text-on-photo
- applies-when: web-surface; every piece of text set over a photograph or a varied image
- question: Is text over a photograph or varied image set on a panel, or over a scrim that holds its contrast against the worst pixel under it?
- answered-by: builder
- writes: text over image
- yields-to: vault.contrast
- source: W3C Understanding SC 1.4.3 Contrast (Minimum), on text over images; strength: WCAG 2.2 AA
- era: timeless
- owner: vault
- stage: treatment
- target: Put text over a busy photograph on a panel, or darken or lighten the image under it until the worst pixel clears the text's contrast floor.
- reasons: design-critique/references/surface-styling.md#one-scrim-token
- ledger: BTN-10, COL-11, IMG-129, SUR-104
- status: live

### vault.decorative-alt
- applies-when: web-surface; every image that is decoration alone
- question: Does every image that is pure decoration carry an empty `alt=""`?
- answered-by: whole-page
- writes: decorative alt text
- yields-to: none
- source: W3C WAI Images Tutorial, decorative images; strength: WCAG 2.2 A technique
- era: timeless
- owner: vault
- stage: treatment
- target: Give a decorative image `alt=""`, or set it as a CSS background.
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: IMG-27, IMG-93
- status: live

### vault.render-size
- applies-when: brand-art; every render
- question: Is the render at least as wide and as tall as its model's largest output for the requested aspect ratio, as render-sizes.json records it?
- answered-by: script
- writes: size
- yields-to: level 2
- source: the #262 ruling that a script checks a render's size against its model's largest output (spec #324, user story 1, so a hero never ships at a size the model could have doubled); each size is the model's docs or a measured render, cited beside it in render-sizes.json; strength: house ruling for the rule, docs or a measurement for each size
- era: timeless
- owner: vault
- stage: value
- script: check-render.py
- reasons: design-round/references/roster.md#the-model-selection-rule-design-vault52
- ledger: none
- status: live

### vault.render-checkerboard
- applies-when: brand-art; every render whose brief asks for a transparent background
- question: Is the render free of a painted checkerboard, a two-tone grid drawn where the background should be transparent?
- answered-by: script
- writes: ground
- yields-to: level 2
- source: the #262 ruling that a script finds a painted checkerboard where transparency was asked, by cell-mean alternation or a 2D FFT peak (spec #324, user story 2, so a fake transparent background never reaches a page); Grok Imagine 2.0 painted one in 9 of 9 transparency tries (IMG.LY benchmark, docs/research/image-model-profiles-a.md) and in 3 of 3 of #332's; the detector's figures are set on fixtures and those renders; strength: house ruling for the rule; the detector's figures untraced
- era: timeless
- owner: vault
- stage: value
- script: check-render.py
- reasons: design-round/references/roster.md#cut-out-design-vault54
- ledger: none
- status: live

### vault.baked-ui-look
- applies-when: brand-art; every render
- question: Is the render free of anything a viewer would read or press painted into it: words or letter-like marks, however small or garbled, logos, buttons, controls and invented figures or data?
- answered-by: builder
- writes: baked
- yields-to: level 2
- source: design-round §6's rule that copy, controls and data stay live, never baked into an image (spec #324, user stories 3 and 30); judged by eye rather than by a script because PaddleOCR's PP-OCRv4 text detector flagged at least 18 of 64 clean images at every setting that found the text on #262's fixtures (#327, docs/research/baked-text-trial.md); strength: house ruling for the rule, a measurement for not answering it by script
- era: timeless
- owner: vault
- stage: treatment
- target: Leave every word, logo, control and figure out of the render, and set each as live text or place it as its own asset over the art.
- reasons: design-round/SKILL.md#6-per-asset-class
- ledger: none
- status: live

### vault.headline-plain-look
- applies-when: brand-art; every render whose brief leaves an area plain for a headline
- question: Inside the area the headline will take, is the art plain at the scale of a letter, with no object, edge or fine texture under it, a smooth gradient counting as plain?
- answered-by: builder
- writes: plain area
- yields-to: level 2
- source: #338's research (docs/research/render-palette-plain-area.md §2): texture masks letters most in a band of sizes scaled to the strokes (Majaj et al. 2002) and the global masking index (Scharff, Hill & Ahumada 2000) misreads a smooth painted gradient as texture; no study or standard sets a texture limit for text over an image, so the line is the critic's judgement, no number having been found (#339 closed not planned; #350 ruled no look test); strength: published research for what to look at, the critic's judgement for the line
- era: timeless
- owner: vault
- stage: treatment
- target: Prompt and pick renders whose headline area is an even ground or a smooth gradient, every object, edge and fine texture kept outside where the letters will sit.
- reasons: design-round/references/prompts.md#art-direction--the-model-agnostic-template
- ledger: none
- status: live

### vault.focal-crop
- applies-when: brand-art or web-surface; art whose brief declares a focal box
- question: At every width of the sweep, does the page show the whole of the focal box the art's brief declares, within the art's element, its clipping ancestors and the screen's sides?
- answered-by: script
- writes: crop
- yields-to: level 2
- source: the #262 ruling that a script checks the art keeps its focal element at every width (spec #324, user story 8); "wholly visible at every width" is the plain reading of "keeps the focal element", untraced; MDN `object-position` and web.dev, "Responsive images" §Constrain, on choosing which part of a cropped image stays in view; strength: house ruling for the rule, untraced for its bound
- era: timeless
- owner: vault
- stage: treatment
- target: Size and position the art, by object-fit and object-position or background-size and background-position, so the brief's focal box stays wholly in view at every width.
- script: check-layout.py --focal <selector>=x,y,w,h
- reasons: design-round/SKILL.md#1-the-brief
- ledger: IMG-137
- status: live

### vault.icon-use
- applies-when: web-surface; every icon on the page other than a logo
- question: Does each icon mark an action or a piece of information a visitor looks for (a phone number, a download, a share) rather than decorate, take the conventional symbol for that one meaning and no other, and carry a visible text label, save the few icons nearly everyone knows (home, print, the magnifier for search) and the icon-only controls `vault.carry-act` allows, each with an accessible name?
- answered-by: builder
- writes: icon use
- yields-to: vault.carry-act, level 2
- source: GOV.UK Design System, Images, Icons (updated March 2023, as read Oct 2026): "Avoid using icons in most cases. People can understand a single icon to mean different things", "helpful to include a visible text label alongside any icons", "Do not use a single icon to represent more than one thing"; USWDS Icon: "Use icons only in a common or conventional way"; Apple HIG Icons (9 Jun 2025): "familiar visual metaphors" and standard symbols for common actions; NN/g, Harley, "Icon Usability" (2014): only home, print and search are near-universal, and "Icons Need a Text Label"; strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: function
- target: Use an icon only for an action or a fact visitors look for, draw it with the conventional symbol and use that symbol for nothing else, and label it in text unless it is home, print or search.
- reasons: design-critique/references/house-principles.md#icons-earn-their-place
- ledger: IMG-18, IMG-22
- status: live

### vault.icon-market
- applies-when: web-surface; every icon on a page served in more than one language or market
- question: Does each icon avoid hand gestures, body parts, flags, religious symbols and objects found in only one country (a US roadside mailbox rather than a letter), and where a mark reads otherwise in a target market (a check mark, which can mean incorrect in Japan), take that market's form or a text label?
- answered-by: builder
- writes: icon symbol by market
- yields-to: vault.icon-use, level 2
- source: Microsoft Learn, Globalization, Using Images and Icons (26 Mar 2024, as read Nov 2026): "consider whether the symbol has the same meaning in all target markets", "where possible, avoid flags", "Avoid using gestures or anatomical symbols to represent concepts as the meaning might not be conveyed correctly in target markets", the US mailbox "superseded by the letter symbol"; W3C, Ishida, "Designing for International Users" (2007), slide 52: the check mark "In some countries, however, such as Japan, it can indicate 'incorrect'. Japanese often convert check marks to circles", slide 55: gestures "should be used with extreme care"; Apple HIG Right to left (as read Nov 2026): "Don't flip logos or universal signs and marks"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: function
- target: On a page for several markets, draw no hand gesture, body part, flag, religious mark or single-country object as an icon; where a mark like the check reads otherwise in a target market, give that market its own form or a word.
- reasons: design-critique/references/house-principles.md#icons-earn-their-place
- ledger: IMG-18
- status: live

### vault.rating-star
- applies-when: web-surface; every rating shown as a row of symbols
- question: Is each rating drawn as stars, with the star standing for no other meaning on the page, such as a favourite or a save?
- answered-by: builder
- writes: rating symbol
- yields-to: vault.icon-use, level 2
- source: Apple HIG, Rating indicators (new 23 Sep 2022, as read Nov 2026): "The star is a very recognizable ranking symbol, and people may not associate other symbols with a rating scale"; Microsoft Learn, Globalization, Using Images and Icons (26 Mar 2024, as read Nov 2026): GUIs "have now settled on several symbols that are broadly understood, including ... a star for favorites"; GOV.UK Design System, Images, Icons (updated March 2023, as read Oct 2026): "Do not use a single icon to represent more than one thing"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: function
- target: Draw ratings as stars, and mark favourites or saves with another symbol.
- reasons: design-critique/references/house-principles.md#icons-earn-their-place
- ledger: IMG-18
- status: live

### vault.current-icon
- applies-when: web-surface; every nav or tab set whose items carry icons and mark the current or selected one
- question: Does the current or selected item's icon take its filled form, drawn with at least a quarter more ink than the median of the set's other icons?
- answered-by: script
- writes: current item icon fill
- yields-to: vault.carry-select, level 2
- source: Apple HIG SF Symbols (updated Jul 2025, as read Oct 2026): "use the fill variant to indicate selection"; Google for Developers, Material Symbols guide (2024): "To convey a state transition, use the fill axis"; strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- target: Switch the selected tab or nav item's icon to its filled form.
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- parts: icon
- reasons: design-critique/references/surface-styling.md#outline-and-filled-icons
- ledger: IMG-29
- status: live

### vault.icon-fill
- applies-when: web-surface; every interface icon with an outline and a filled form
- question: Does each icon take its outline form by default, beside text, in toolbars and lists, and its filled form only for a selected or current item (the current tab or nav item) or the few statuses that must draw the eye, never filled throughout?
- answered-by: builder
- writes: icon fill
- yields-to: vault.current-icon, vault.carry-select, level 2
- source: Apple HIG SF Symbols (updated Jul 2025, as read Oct 2026): outline "works well in toolbars, lists, and other places where you display a symbol alongside text"; "use the fill variant to indicate selection"; "an iOS tab bar prefers the fill variant, whereas a toolbar takes the outline variant"; Google for Developers, Material Symbols guide (2024): the fill axis renders "both unfilled and filled states. To convey a state transition, use the fill axis"; Atlassian Lozenge: "Use filled icons intentionally to draw user attention ... Don't overuse filled icons"; strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- target: Draw icons outlined by default and beside text; switch the selected tab or nav item's icon to its filled form, and fill only the few status icons that must stand out.
- parts: icon
- reasons: design-critique/references/surface-styling.md#outline-and-filled-icons
- ledger: IMG-29, NEW2-67
- status: live

### vault.icon-fill-dark
- applies-when: web-surface; every interface icon with an outline and a filled form on a page with a dark appearance or dark ground
- question: On the dark appearance, does each icon keep the outline or filled form its role gives it on the light one, with any change for the dark ground made by colour or a lighter stroke rather than by switching outline icons to filled?
- answered-by: builder
- writes: icon fill on dark
- yields-to: vault.icon-fill, vault.stroke-weight, level 2
- source: Apple HIG SF Symbols (as read Nov 2026): "the view that displays a symbol determines whether to use outline or fill", symbols "automatically adapt to ... appearance modes like vibrancy and Dark Mode" through system colours; Apple HIG Dark Mode (as read Nov 2026): "Symbols work well in both appearance modes when you use dynamic colors to tint them"; Google for Developers, Material Symbols guide (updated 26 Sep 2024): fill "To convey a state transition", and "To reduce glare for a light symbol on a dark background, use a low grade"; strength: design-system guidance
- era: dated 2027-11-30
- owner: vault
- stage: treatment
- target: Keep each icon's outline or filled form the same in dark mode as in light; adjust it for the dark ground by colour and a lighter stroke, not by filling it.
- parts: icon
- reasons: design-critique/references/surface-styling.md#outline-and-filled-icons
- ledger: NEW2-67
- status: live

### vault.icon-optical-size
- applies-when: web-surface; every interface icon drawn at more than one size, or at a size other than its design size
- question: Does each icon drawn at another size keep its intended stroke weight, by the set's optical-size axis, a drawing made for that size or a stroke set for that size, rather than a stroke scaled with the icon?
- answered-by: script
- writes: icon stroke across sizes
- yields-to: vault.stroke-weight, level 2
- source: Google for Developers, Material Symbols guide (2024), opsz axis: "For the image to look the same at different sizes, the stroke weight (thickness) changes as the icon size scales. Optical size offers a way to automatically adjust the stroke weight"; Lucide docs, Stroke width (as read Oct 2026): by default the stroke "will be relative to the size of the icon"; `nonScalingStroke` keeps it "constant no matter the size of the icon"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Size icons with the set's optical-size axis where it has one; otherwise set the stroke for each size, so a larger icon does not grow heavier than the text beside it.
- parts: icon
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/surface-styling.md#icon-stroke-across-sizes
- ledger: NEW3-78
- status: live

### vault.image-earns
- applies-when: web-surface; every photo and illustration on the page that is not an icon or the logo
- question: Does each image carry information the visitor uses (the product, the place, the real person, the evidence) or a feeling the brief names, none being generic stock or AI filler set to fill space?
- answered-by: builder
- writes: image presence
- yields-to: level 2
- source: NN/g, Nielsen, "Photos as Web Content" (2010, reviewed 13 Aug 2026, as read Oct 2026): users "pay close attention to photos and other images that contain relevant information", ignore "fluffy pictures used to 'jazz up' web pages", "pure filler", and gave real staff portraits more time than longer bios; strength: domain evidence
- era: timeless
- owner: vault
- stage: function
- target: Use an image only where it shows what the visitor came to judge or a feeling the brief names; prefer a real photo of the person, place or product to generic stock or AI art; leave the slot empty rather than fill it.
- reasons: design-critique/references/house-principles.md#images-earn-their-place
- ledger: IMG-74
- status: live

### vault.map-list
- applies-when: web-surface; a results page for things a visitor compares by place (stays, venues, shops), at widths with room for two columns
- question: Does the results page show the list beside an interactive map in one view on the page itself, not the map in a separate tab or an overlay?
- answered-by: builder
- writes: map and list layout
- yields-to: none
- source: Baymard, Collins, "The Optimal Layout for Hotel & Property Rental Search Results" (8 Feb 2022, as read Oct 2026): a "'Split View' layout containing the property listings side by side with an interactive map", directly on the results page and never in an overlay; 65% of users on list-default sites did not use a map, 95% used Hilton's split view; mobile not tested; strength: domain evidence
- era: timeless
- owner: vault
- stage: role
- target: On a wide results page for things chosen by place, put the list and an interactive map side by side on the page; never put the map behind a tab or in an overlay at those widths.
- reasons: design-critique/references/layout-and-data.md#list-beside-map
- ledger: IMG-111
- status: live

### vault.icon-vector
- applies-when: web-surface; every interface icon: icons in buttons, links, navigation and lists
- question: Is every interface icon an SVG (inline, a sprite or an `.svg` file), with no PNG, JPEG, WebP or GIF standing in for one?
- answered-by: script
- writes: icon file format
- yields-to: level 2
- source: Apple HIG, Icons, Best practices (as read Oct 2026): "If you create a custom interface icon, use a vector format like PDF or SVG", while PNG "doesn't support scaling, so you have to supply multiple versions"; web.dev, Learn Design, "Icons", Scalable vector graphics: "If you use an SVG, it's responsive by default"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Draw every interface icon as SVG.
- script: check-load.py <page> --files --out <dir> [--parts <declaration>]
- parts: icon
- reasons: design-critique/references/platform-defaults.md#icons-are-vector
- ledger: IMG-16
- status: live

### vault.flat-art-vector
- applies-when: web-surface; every simple flat illustration: spot art of a few flat shapes
- question: Is every simple flat illustration drawn as vector art in SVG rather than saved as a raster image?
- answered-by: code
- writes: illustration file format
- yields-to: vault.icon-vector, level 2
- source: Apple HIG, Icons, Best practices (as read Oct 2026): "If you create a custom interface icon, use a vector format like PDF or SVG", while PNG "doesn't support scaling, so you have to supply multiple versions"; web.dev, Learn Design, "Icons", Scalable vector graphics: "If you use an SVG, it's responsive by default"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Draw simple flat illustrations as SVG; keep raster files for photographs and art with texture or shading.
- parts: image
- reasons: design-critique/references/platform-defaults.md#icons-are-vector
- ledger: IMG-16
- status: live

### vault.favicon
- applies-when: web-surface; the document head of every page
- question: Does the head link an SVG icon with `sizes="any"` and a 48 × 48 `favicon.ico` fallback (`rel="icon"`), and a 180 × 180 PNG `rel="apple-touch-icon"`, each file present?
- answered-by: script
- writes: favicon and touch icon
- yields-to: level 2
- source: GOV.UK Design System, Page template, head (as read Oct 2026): `favicon.ico` at `sizes="48x48"`, `favicon.svg` at `sizes="any"`, `apple-touch-icon` a 180 px PNG; MDN, `rel` "icon" (as read Oct 2026): the browser picks among icons by `media`, `type` and `sizes`, and iOS ignores `rel="icon"` for an `apple-touch-icon`; WHATWG HTML, Link type "icon": with none linked a browser may fetch `/favicon.ico`; strength: design-system guidance and web platform documentation
- era: dated 2027-10-19
- owner: vault
- stage: value
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/platform-defaults.md#favicon-and-touch-icon
- ledger: IMG-37
- status: live

### vault.pinch-anchor
- applies-when: web-surface; every image or surface with its own pinch zoom: a product gallery's zoom, a lightbox, a map or plan
- question: Does a custom pinch zoom scale about the point midway between the visitor's two fingers, so that point stays under them as they spread?
- answered-by: script
- writes: zoom origin
- yields-to: vault.reflow, level 2
- source: rauno.me, Freiberg, "Invisible Details of Interaction Design" (Jul 2023), §Metaphors: "the interface needs to first establish an anchor point from where the zooming originates", drawn "on the center of both" fingers; that the page's own zoom stays is `vault.reflow`'s, by W3C ACT rule b4f0c3; strength: expert craft
- era: timeless
- owner: vault
- stage: treatment
- target: Anchor a custom pinch zoom at the midpoint between the two fingers and keep it under them; claim the gesture with `touch-action` on the zoomable surface alone.
- script: check-state.py, its pinch line
- parts: zoomable
- reasons: design-critique/references/platform-defaults.md#pinch-zoom-anchors-between-the-fingers
- ledger: IMG-101
- status: live

### vault.image-scaling
- applies-when: web-surface; every image the round declares as the `pixel-image` part
- question: Is each image the round declares as `pixel-image` set to `image-rendering: pixelated`, so it scales without blur?
- answered-by: script
- writes: image-rendering
- yields-to: level 2
- source: MDN, `image-rendering` (as read Oct 2026): `smooth` is "intended for images such as photos", `crisp-edges` and `pixelated` scale by nearest neighbour for "pixel art or line drawings"; web-features (as read Oct 2026): `pixelated` Baseline widely available since 2024-04-05, `crisp-edges` Baseline newly available 2026-05-07 (Chrome 148), so `pixelated` reaches every current browser; strength: web platform documentation
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- target: Set `image-rendering: pixelated` on enlarged pixel art, codes and hard-edged diagrams; leave photographs at the default.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- parts: pixel-image
- reasons: design-critique/references/platform-defaults.md#hard-edged-images-scale-without-smoothing
- ledger: IMG-143
- status: live

### vault.pixel-image-kind
- applies-when: web-surface; every raster image shown larger than its natural size whose content is pixels or hard edges: pixel art, a QR or bar code, a screenshot of interface or a line diagram
- question: Is each such image declared as the round's `pixel-image` part, and is no photograph declared as one?
- answered-by: look
- writes: image-rendering
- yields-to: vault.image-scaling, level 2
- source: MDN, `image-rendering` (as read Oct 2026): `smooth` is "intended for images such as photos", `crisp-edges` and `pixelated` scale by nearest neighbour for "pixel art or line drawings"; web-features (as read Oct 2026): `pixelated` Baseline widely available since 2024-04-05, `crisp-edges` Baseline newly available 2026-05-07 (Chrome 148), so `pixelated` reaches every current browser; strength: web platform documentation
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- target: Set `image-rendering: pixelated` on enlarged pixel art, codes and hard-edged diagrams; leave photographs at the default.
- reasons: design-critique/references/platform-defaults.md#hard-edged-images-scale-without-smoothing
- ledger: IMG-143
- status: live

### vault.rtl-fixed-icons
- applies-when: web-surface; every icon on a page in a right-to-left language, rendered with `dir="rtl"`
- question: In the right-to-left render, is every icon named as a clock, check mark, search glass, media control, slash or logo kept in its left-to-right form?
- answered-by: script
- writes: fixed icon mirroring
- yields-to: none
- source: Apple HIG, Right to left, Interface icons (as read Oct 2026): "Don't flip logos or universal signs and marks", avoid flipping real-world objects such as clocks, keep a slash; Material Design 1, Bidirectionality (m1.material.io): never mirror clocks or right-handed objects, and "Do not mirror media playback buttons and the media progress indicator"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: In right-to-left, keep logos, check marks, slashes, clocks, the search glass and media playback controls as they are.
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- parts: icon
- reasons: design-critique/references/platform-defaults.md#right-to-left-icons
- ledger: IMG-28
- status: live

### vault.rtl-icons
- applies-when: web-surface; every icon on a page in a right-to-left language, rendered with `dir="rtl"`
- question: In the right-to-left render, are icons showing reading direction or forward and back movement mirrored (back, next, previous, a text-lines icon, a volume slider), while logos, check marks, slashes, clocks and clockwise arrows, right-handed objects such as a search glass, and media playback buttons and their progress bar keep their left-to-right form?
- answered-by: builder
- writes: icon mirroring
- yields-to: vault.rtl-fixed-icons
- source: Apple HIG, Right to left, Interface icons and Controls (as read Oct 2026): flip icons for text or reading direction and forward or backward motion, "Don't flip logos or universal signs and marks", avoid flipping real-world objects such as clocks, keep a slash; Material Design 1, Bidirectionality (m1.material.io): mirror back and forward buttons and icons showing forward movement, never clocks, refresh, history, right-handed objects or slashes, and "Do not mirror media playback buttons and the media progress indicator"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: In right-to-left, mirror icons that show reading direction or forward and back; keep logos, check marks, slashes, clocks, right-handed tools and media playback controls as they are.
- parts: icon
- reasons: design-critique/references/platform-defaults.md#right-to-left-icons
- ledger: IMG-28
- status: live

### vault.rtl-images
- applies-when: web-surface; every photograph, illustration and piece of art on a page in a right-to-left language
- question: In the right-to-left render, does every photograph, illustration and piece of art show unflipped, with any image whose content follows reading direction drawn again rather than mirrored?
- answered-by: script
- writes: image mirroring
- yields-to: none
- source: Apple HIG, Right to left, Images (as read Oct 2026): "Avoid flipping images like photographs, illustrations, and general artwork. Flipping an image often changes the image's meaning"; for content tied to reading direction, "consider creating a new version"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: in the right-to-left render, the `transform`, `rotate` and `scale` of each `img`, `picture`, `video`, named `svg` outside a link or button, and the element directly holding one, declared icons aside
- output: mirrored → fail; an `svg` with no name, art set as a CSS background, and whether an image whose content follows reading direction was drawn again, are not read
- target: Never mirror a photograph or illustration for right-to-left; make a new version of one whose content follows reading direction.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- parts: image
- reasons: design-critique/references/platform-defaults.md#right-to-left-images
- ledger: IMG-146
- status: live

### vault.rtl-image-order
- applies-when: web-surface; every set of images in a meaningful order (chronological, ranked, numbered steps, a gallery's sequence) on a page in a right-to-left language
- question: In the right-to-left render, does an ordered image set run from right to left, its first item at the right?
- answered-by: script
- writes: image set order
- yields-to: none
- source: Apple HIG, Right to left, Images (as read Oct 2026): "Reverse the positions of images when their order is meaningful … chronological, alphabetical, or favorite"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Lay an ordered image set out in the page's direction, with flex or grid in source order, so right-to-left starts at the right.
- script: check-layout.py <page> --out <dir> --records
- parts: image
- reasons: design-critique/references/platform-defaults.md#right-to-left-image-order
- ledger: IMG-147
- status: live

### vault.video-captions
- applies-when: web-surface; every `video` element not marked `muted`
- question: Does every `video` that plays sound carry a captions track, a `track` with `kind="captions"` or `kind="subtitles"`?
- answered-by: script
- writes: video captions track
- yields-to: none
- source: WCAG 2.2 success criteria 1.2.2 Captions (Prerecorded), level A, and 1.2.4 Captions (Live), level AA; HTML Living Standard, the `track` element, its `kind` keywords `captions` and `subtitles`; strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: function
- target: Give every video that plays sound a `track kind="captions"`.
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/platform-defaults.md#captions-transcripts-and-audio-description
- ledger: IMG-154
- status: live

### vault.media-alternatives
- applies-when: web-surface; every video, audio clip and podcast the page plays, save one that is itself an alternative to text on the page and is labelled so
- question: Does every prerecorded video with sound carry captions and audio description (or a described version), every live video with sound carry captions, every prerecorded audio-only clip a transcript, and every prerecorded silent video a transcript or an audio track, with the transcript on the page beside the player or linked from it?
- answered-by: code
- writes: media text alternatives
- yields-to: vault.video-captions
- source: WCAG 2.2 success criteria 1.2.1 Audio-only and Video-only (Prerecorded), 1.2.2 Captions (Prerecorded) and 1.2.3 Audio Description or Media Alternative (Prerecorded), all level A, and 1.2.4 Captions (Live) and 1.2.5 Audio Description (Prerecorded), level AA; web.dev, Learn Accessibility, "Video and audio": transcript in context beside the player, or linked; strength: WCAG 2.2 AA
- era: timeless
- owner: vault
- stage: function
- target: Give prerecorded video captions and audio description, live video captions, audio-only a transcript, silent video a transcript or narration, and put each transcript beside its player or link to it.
- reasons: design-critique/references/platform-defaults.md#captions-transcripts-and-audio-description
- ledger: IMG-154
- status: live

### vault.flash-limit
- applies-when: web-surface or has-motion; every video, animation, canvas and image that flashes or strobes, and a motion asset
- question: Does nothing on the page flash more than three times in any one second, or does every faster flash stay below the general and red flash thresholds: no more than a quarter of any 10° field, about 341 × 256 px at 1024 × 768?
- answered-by: script
- writes: flashing
- yields-to: none
- source: WCAG 2.2 success criterion 2.3.1 Three Flashes or Below Threshold, and its glossary's general flash and red flash thresholds; Understanding 2.3.1, technique G15 (a tool such as PEAT); strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: function
- target: Keep every flash to three a second or fewer, or small enough to fall below WCAG's flash area; edit media that strobes.
- script: check-flow.py <page> --out <dir> --records [--parts <declaration>]; a screen where a video plays is not judged, and goes to the look critics
- reasons: design-critique/references/platform-defaults.md#flashing-stays-below-three-a-second
- ledger: IMG-157, MOT-95
- status: live

### vault.space-plays
- applies-when: web-surface; every video and audio player
- question: Does Space toggle play and pause while the player or its play button has focus, as a native `video` element with `controls` does, with no page-wide single-key shortcut that fires while focus is elsewhere?
- answered-by: script
- writes: play and pause key
- yields-to: level 2
- source: Apple HIG, Playing video, Best practices (as read Oct 2026): "people expect to press Space on a connected keyboard to play or pause", and a custom player follows the system player; measured on design-vault#276 (docs/research/platform-defaults.md), Chromium 149 only; WCAG 2.2 Understanding 2.1.4: a shortcut active only while its component has focus meets the criterion; strength: design-system guidance and a measurement
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- target: Use the browser's `<video controls>`, or a custom player whose focused player and play button toggle on Space; scope any single-key shortcut to the focused player.
- script: check-state.py, its space line
- parts: video
- reasons: design-critique/references/platform-defaults.md#space-plays-and-pauses
- ledger: NEW1-70
- status: live

### vault.background-image-role
- applies-when: web-surface; every element announced as an image: `role="img"`, or a name on an element with no role
- question: Does no element announced as an image draw its picture only as a CSS background?
- answered-by: script
- writes: announced image element
- yields-to: none
- source: WCAG 2.2 success criterion 1.1.1 Non-text Content, failure F3, conveying information "exclusively using CSS background images"; strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: function
- target: Draw every picture that is announced as an image as an `img`, `picture` or `svg`, never as a CSS background.
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/platform-defaults.md#content-images-are-elements
- ledger: NEW2-70
- status: live

### vault.content-image
- applies-when: web-surface; every image a visitor needs to understand the page: a product, a person, a place, a chart, a picture of text
- question: Is every image that carries content an `img`, `picture` or an `svg` with `role="img"`, with alt text, none of it only a CSS background?
- answered-by: code
- writes: image element
- yields-to: vault.background-image-role
- source: WCAG 2.2 success criterion 1.1.1 Non-text Content, failure F3, conveying information "exclusively using CSS background images"; MDN, Backgrounds and borders, accessibility (as read Oct 2026): background images "should be purely decorative. Any important content should be part of the HTML page"; strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: function
- target: Put every image that carries content in an `img` or `picture` with alt text; use `background-image` for decoration alone.
- reasons: design-critique/references/platform-defaults.md#content-images-are-elements
- ledger: NEW2-70
- status: live

### vault.illustration-detail
- applies-when: any; every illustration the asset draws or commissions
- question: Does each illustration use as few elements as carry its message, in flat fills from the palette or its tints, with no shadow or gradient save to show depth or a telling feature, and the same line widths, radii and colours across a set?
- answered-by: builder
- writes: illustration detail
- yields-to: level 2
- source: GOV.UK Design System, Images, "Creating illustrations" (as read Oct 2026): "Use as few visual elements as possible to communicate your message", "Use flat blocks of colour", "Avoid using shadows or gradients, except when needed to show a distinctive feature of an object or to communicate layering or depth", consistent "colours, line widths and border radiuses"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Draw illustrations with the fewest elements that carry the message, flat palette fills, no decorative shadow or gradient, and one set of line widths and radii.
- reasons: design-critique/references/interaction-and-forms.md#illustrations-stay-simple
- ledger: COL-35, IMG-80
- status: live

### vault.photo-text-fix
- applies-when: web-surface; every piece of text set over a photograph, gradient or other varied image
- question: Is the fix for text over an image chosen for the worst image the slot can hold and the worst place the text can land, by the lookup below, with a solid `background-color` set behind the image for when it fails to load?
- answered-by: builder
- writes: text-over-image fix
- yields-to: vault.text-on-photo, vault.contrast
- source: NN/g, "Text Over Images" (2015, updated 13 Jan 2026): plan for "the worst-case background image and text placement", a floor fade, blur or semi-opaque box, a box raised from 30% to 50% to pass; W3C technique G18, a halo or fog, and failure F83, measured at the darkest or lightest part of the image (WCAG 2.2, 2023); MDN Backgrounds and borders, a fallback `background-color` (28 Sep 2026); Apple HIG Image views, a text shadow or background layer; strength: design-system guidance over WCAG 2.2 AA
- era: timeless
- owner: vault
- stage: treatment
- inputs: whether the slot holds one fixed image or any image (a content-managed slot); where the text sits; the text's size
- output: one fixed image that clears the floor at its worst pixel, no fix; text on an image's lower part, a darkening floor fade; text over any image a slot can hold, a semi-opaque panel raised until the worst image clears, or a scrim over the whole image; a text shadow or halo alone only where the worst image then clears
- target: Pick the fix for the worst image the slot can take: a floor fade under text at the bottom, a panel or scrim for any image, a shadow only where the worst image clears with it; and set a solid background colour behind the image.
- reasons: design-critique/references/edges-and-contrast.md#edges-and-text-over-images
- ledger: COL-11
- status: live

### vault.edge-over-image
- applies-when: web-surface; every control, chip or icon set over a photograph or busy ground
- question: Does each control, chip or icon over a photograph sit on a solid or near-solid backing plate that holds 3:1 against every colour the image can put beside it, rather than on a hairline or a shadow alone?
- answered-by: script
- writes: control over an image
- yields-to: vault.control-edges, level 2
- source: Dannaway, "UI design tips", tip 7 (2026): an icon over a photo given a solid white backing so it passes "regardless of the photo"; W3C Understanding SC 1.4.11 (WCAG 2.2, 2023), 3:1 against every adjacent colour, and SC 2.4.13, "a solid box with a border to guarantee there is sufficient contrast across variations of background images" for a focus indicator; strength: expert writing, applying WCAG 2.2 SC 1.4.11
- era: timeless
- owner: vault
- stage: treatment
- inputs: whether an image is painted under the control's or chip's centre, the fills and covering gradients painted between the two, a sibling's and a positioned pseudo-element's included, each at its opacity and a gradient at its worst stop, its text colour; an icon outside a control is told from a drawing by eye and not judged, nor is an icon-only control's mark against its fill
- output: a fill between the control or chip and the image, on which its text holds 3:1 with the image all black and all white
- target: Put a control or chip that sits on a photo on its own solid or near-solid plate, not on a hairline or shadow.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/edges-and-contrast.md#edges-and-text-over-images
- ledger: SUR-43
- status: live

### vault.card-over-image
- applies-when: web-surface; every card set over a photograph, video or busy ground
- question: Does each card over an image take an opaque fill, rather than separating from the image by a hairline, a shadow, a blur or a translucent tint?
- answered-by: builder
- writes: card over an image
- yields-to: vault.text-on-photo, vault.contrast, vault.edge-over-image, level 2
- source: W3C Understanding SC 1.4.11 (WCAG 2.2, as read Nov 2026): a component whose "visible content (such as text ...)" identifies it needs no boundary, and a varied ground is tested at "the least contrasting area"; Apple HIG Materials (as read Nov 2026): "Thicker materials, which are more opaque, can provide better contrast for text", the regular variant "when background content might create legibility issues", and "a dark dimming layer of 35% opacity" over bright content; strength: design-system guidance, applying WCAG 2.2 SC 1.4.11
- era: timeless
- owner: vault
- stage: treatment
- target: Give a card that sits on a photo an opaque fill; don't rely on a blur, a hairline or a shadow to lift it off the image.
- parts: card
- reasons: design-critique/references/edges-and-contrast.md#edges-and-text-over-images
- ledger: SUR-43
- status: live

### vault.image-edge
- applies-when: web-surface; every photo, avatar and thumbnail whose own edge can match the ground it sits on
- question: Does such an image take a 1 px hairline in the text colour at about 8–15% alpha, flipped per theme, drawn inside it with `outline` and `outline-offset: -1px`, and solid in a high-contrast theme?
- answered-by: script
- writes: image hairline
- yields-to: level 2
- source: GitHub Primer Avatar, `box-shadow: 0 0 0 1px` at 15% alpha, the emphasis colour in high-contrast themes (@primer/primitives 11.10.0, Avatar.module.css 14 Oct 2024); Shopify Polaris Thumbnail, a 1px 8% inset ring on an overlay above the image (9 Jul 2024, archived); Krehel, "Details that make interfaces feel better" (on or before Mar 2026), a 1px 10% outline inset by `outline-offset: -1px`, black or white by mode; strength: design-system guidance
- era: dated 2027-10-19
- owner: vault
- stage: treatment
- inputs: each declared image's outline and the ground behind it
- output: the script does not judge whether an image's edge can match its ground, and reads the colour's lightness against the ground, not its match to the text colour
- target: Give photos, avatars and thumbnails a 1 px inset hairline of the text colour at about 10% alpha, flipped per theme, drawn with an outline so forced colours keeps it.
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- parts: image
- reasons: design-critique/references/edges-and-contrast.md#edges-and-text-over-images
- ledger: SUR-108
- status: live

### vault.icon-size
- applies-when: web-surface; every interface icon on the page
- question: Is each interface icon drawn at a size its set was drawn for, on a short list the page keeps to (16, 20 or 24 px for most icons, 12 px only for a chevron, a secondary icon or one inside a tag, badge or field message, and more than 24 px only beside display type or in a large space), rather than scaled to a size in between?
- answered-by: script
- writes: icon size
- yields-to: vault.icon-label-size, vault.icon-text-scale, level 2
- source: Atlassian, Iconography (as read Dec 2026): 16 px "use in most cases", 12 px "sparingly", since small icons "aren't as legible", among them for "Secondary actions"; Material Design 3, Icons (as read Dec 2026): 24dp standard, 20dp for dense desktop layouts, 40dp and 48dp for display type and larger screens; Carbon, Icons usage (as read Dec 2026): 16, 20, 24 and 32 px, "consistent throughout your product"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Pick two or three of the set's own sizes and use only those: 16, 20 or 24 px for most icons, 12 px for chevrons, icons in tags or field messages and icons meant to recede, 32 to 48 px only beside display type or in a large space.
- parts: icon
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#icon-sizes
- ledger: IMG-1
- status: live

### vault.icon-text-scale
- applies-when: web-surface; every icon that carries meaning, beside text or on a control
- question: With the browser's text size raised to 200%, does each icon that carries meaning grow with the text it belongs to?
- answered-by: script
- writes: icon growth with text
- yields-to: vault.text-resize, level 2
- source: Apple HIG, Typography (as read Dec 2026): "Increase the size of meaningful interface icons as font size increases"; web.dev, Learn Design, Icons (updated 9 Dec 2021), sizes an inline icon at 1em; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Size icons in em or rem, never px.
- parts: icon
- script: check-layout.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#icons-that-grow-with-text
- ledger: IMG-2
- status: live

### vault.icon-label-size
- applies-when: web-surface; an icon, or an icon tile, beside a text label
- question: Is each icon beside a label between the label's text size and 1.5 times it, and no taller than the label's line, save a 12 px icon `vault.icon-size` allows, a tile, which matches the height of the text block beside it, and, where no size `vault.icon-size` allows fits the text size and line, the nearest one it allows above 12 px?
- answered-by: script
- writes: icon size beside a label
- yields-to: level 2
- source: Carbon, Icons usage (as read Dec 2026): a 16 px icon for 14 px text and 20 px for 16 px; Material Design 3, Icons (as read Dec 2026): "Use the same size for your Material Symbols and text"; USWDS icon list code (as read Dec 2026): icon 1.5 times the text; Latin, "8 Tips for Remarkably Better Typography" (2 Sep 2023): "match and align the height of the icon to the line height"; Atlassian, Tile: size a tile by "the height of its adjacent content"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Take the icon size from the label's text size and line height, the nearest one `vault.icon-size` allows above 12 px where none fits both, and a tile's from the height of the text block beside it.
- inputs: the label's text size and line height, whether the icon sits in a tile, the sizes the icon set is drawn at
- output: icon size: the set's size nearest 1.2 times the text size (14 px text → 16 px, 16 px → 20 px), at least the text size, at most the line height; where `vault.icon-size` allows no size that fits both, the allowed size above 12 px nearest the text size and line height (25 px text on a 30 px line → 24 px); a tile: the height of the text block beside it; 12 px where `vault.icon-size` allows it
- parts: icon
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#an-icon-beside-its-label
- ledger: IMG-3
- status: live

### vault.icon-label-place
- applies-when: web-surface; an icon, or an icon tile, beside a text label or message
- question: Is each icon centred on its label's line, on the first line where a list item or paragraph wraps, on the whole message in a banner, and on the whole text block for a tile?
- answered-by: script
- writes: icon place beside its label
- yields-to: vault.optical-icon, level 2
- source: Carbon, Icons usage (as read Dec 2026): "center-align icons when they're next to text", never "baseline-align"; USWDS icon list code (as read Dec 2026): the icon sits against the first line; Baymard, Banner UI (18 Jun 2026): a banner's icon stays "vertically centered when text wraps"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Centre the icon on the label's line, never on its baseline; in a wrapping list item or paragraph centre it on the first line, in a banner on the whole message, and centre a tile on the text block beside it.
- parts: icon
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#an-icon-beside-its-label
- ledger: IMG-3
- status: live

### vault.avatar-gap
- applies-when: web-surface; an avatar, or an icon or tile taller than one line of its text, leading its content
- question: Is the gap between each leading avatar, large icon or tile and its content 12 to 24 px, the same in every like row?
- answered-by: script
- writes: gap after a leading avatar
- yields-to: vault.spacing-step, level 2
- source: Atlassian, Spacing (as read Dec 2026): 12 to 24 px for "Space between avatar/large icon and content"; Material Design 3, Lists specs (as read Dec 2026): 16dp before the label; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Leave 16 px between an avatar or large icon and its content, 12 px in a dense list and up to 24 px in a roomy one.
- parts: icon, image
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#the-gap-after-an-avatar
- ledger: IMG-4
- status: live

### vault.icon-stroke
- applies-when: web-surface; every line icon
- question: Is each line icon's stroke, as drawn on the page, about 1.5 px at 16 px and 2 px at 24 px, in proportion between them, and never under 1 px, save where the weight of the text beside it, a dark ground or the focus ring calls for another width?
- answered-by: script
- writes: icon stroke width
- yields-to: vault.stroke-weight, vault.icon-optical-size, level 2
- source: Atlassian, Iconography (as read Dec 2026): "1.5px stroke width" at 16 px, its 12 px icons "downscaled" from those; Devouring Details, Behind scenes (as read Dec 2026): 1.5pt at 16 and 1.75pt at 18; Material Design 3, Icons (as read Dec 2026): 2dp at 24dp; Lucide, Icon design principles (as read Dec 2026): 2 px at 24 px; WCAG 2.2 Understanding 1.4.11 (updated 16 Nov 2026): "particularly thin lines" may show "a much fainter color"; the 1 px floor is the house's; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Draw line icons with a 1.5 px stroke at 16 px and 2 px at 24 px, then move it only to match lighter or heavier text beside it.
- inputs: the icon's drawn size, the weight of the text beside it, the focus ring's width
- output: beside regular text: 1 to 1.25 px at 12 px where the set's 12 px drawing is thinner, else its 16 px stroke, 1.5 px at 16 px, 1.5 to 1.75 px at 18 to 20 px, 1.75 to 2 px at 24 px, and above that the width `vault.icon-optical-size` keeps; lighter or heavier text moves it by `vault.stroke-weight`; always under the focus ring's width, never under 1 px
- parts: icon
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#stroke-width
- ledger: IMG-5
- status: live

### vault.icon-ends
- applies-when: web-surface; every line icon
- question: Do all the line icons share one stroke finish, the ends all round or all square-cut and the corners all joined the same way?
- answered-by: script
- writes: icon stroke finish
- yields-to: vault.icon-style, level 2
- source: Atlassian, Iconography (as read Dec 2026): ends "squared off, not rounded"; Material Design 3, Icons (as read Dec 2026): "squared stroke terminals", no "inconsistent corner radii"; Lucide, Icon design principles (as read Dec 2026): "round line caps" and "round line joins"; Comeau, "An Interactive Guide to SVG Paths" (as read Dec 2026): Z joins the start and end "removing the line caps"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Keep the base set's caps and joins, give every icon you add the same ones, and end each closed outline with Z.
- parts: icon
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#stroke-ends-and-corners
- ledger: IMG-6
- status: live

### vault.icon-detail
- applies-when: web-surface; every interface icon, at the size it is shown
- question: At the size it is shown, does each icon read at a glance from a few simple shapes, with no inner gap closing up and no fine part blurring into a dark patch?
- answered-by: builder
- writes: icon detail
- yields-to: level 2
- source: Atlassian, Iconography (as read Dec 2026): "the minimum detail required to express a metaphor"; Apple HIG, Icons (as read Dec 2026): "Too many details can make an interface icon confusing or unreadable", with fewer parts in the smaller drawing; Lucide, Icon design principles (as read Dec 2026): at least 2 px between parts on a 24 px canvas, and a blur test for areas "that turn dark"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Cut each icon to the few shapes that make it recognisable, keep 2 px between parts at 24 px, and use a simpler drawing for a smaller size.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#detail-at-small-sizes
- ledger: IMG-8
- status: live

### vault.icon-view
- applies-when: web-surface; every interface icon
- question: Is each interface icon drawn flat, its object seen straight on or in full profile, with no 3D perspective or depth?
- answered-by: builder
- writes: icon viewpoint
- yields-to: level 2
- source: Atlassian, Iconography (as read Dec 2026): "straight on or from a full 90 degree profile"; Material Design 3, Icons (as read Dec 2026): "Don't tilt, rotate, or make icons appear dimensional"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Draw or choose icons seen from the front or the side, with no depth.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#flat-and-facing-front
- ledger: IMG-9
- status: live

### vault.icon-set
- applies-when: web-surface; a page with two or more interface icons
- question: Do all the page's interface icons match in stroke, corners, detail, viewpoint and visual size, none borrowed from a second set that shows?
- answered-by: builder
- writes: icon set consistency
- yields-to: vault.icon-fill, vault.current-icon, vault.icon-size, vault.icon-stroke, vault.icon-ends, level 2
- source: Apple HIG, Icons (as read Dec 2026): all icons, custom and system, need "a consistent size, level of detail, stroke thickness (or weight), and perspective"; Material Design 3, Icons (as read Dec 2026): "Avoid mixing styles for one icon set"; NN/g, "Using Imagery in Visual Design" (23 Jul 2023): icons share "stroke weight, height, width, type of corners"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Take every icon from one set; where it lacks one, draw it on that set's grid with its stroke and corners rather than borrowing from another.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#one-set
- ledger: IMG-10
- status: live

### vault.icon-style
- applies-when: web-surface; the icon set as a whole, beside the page's type and corners
- question: Does the icon set's style fit the page's type and corners, rounded icons with round corners or curved letterforms, sharp-cornered ones with square corners?
- answered-by: builder
- writes: icon style
- yields-to: vault.shape-family, level 2
- source: Material Design 3, Icons (as read Dec 2026): rounded symbols pair "with brands that use heavier typography, curved logos, or circular elements", sharp ones with "rectangular shapes"; Atlassian, Iconography (as read Dec 2026): rounded corners "to align with our typography and other rounded UI elements"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Choose the set after the type and the corner radius: rounded for round corners or a curved face, sharp for square corners, a plain outlined set where neither leads.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#a-style-that-fits-the-brand
- ledger: IMG-11
- status: live

### vault.icon-source
- applies-when: web-surface; every mark that does an icon's job
- question: Is each icon a drawing, with no emoji, arrow character or other text symbol standing in for one?
- answered-by: builder
- writes: icon source
- yields-to: vault.icon-vector, level 2
- source: Unicode, UTS #51 (as read Dec 2026): an emoji's shape "can vary significantly" between vendors; impeccable 4.5.0 `craft-floor`: "Icons are drawn, from a real library or authored SVG"; Comeau, "Squash and Stretch" (as read Dec 2026), builds an arrow from a Lucide SVG; strength: published standard, for the emoji half; named practitioners for the rest
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Use one open icon library's SVGs, or draw your own; type no emoji, arrow or tick character where an icon belongs.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#drawn-icons-not-emoji
- ledger: IMG-12
- status: live

### vault.icon-padding
- applies-when: any; every icon drawn or redrawn for the asset
- question: Does each icon keep its drawing inside one margin shared by the whole set, about 1 to 2 px on a 24 px box, with the space around the icon left to the layout?
- answered-by: builder
- writes: padding inside an icon's box
- yields-to: vault.icon-optical-centre, level 2
- source: Material Design 3, Icons (as read Dec 2026): a 20dp live area in 24dp, "2dp of padding"; Lucide, Icon design principles (as read Dec 2026): "at least 1 pixel of padding"; Atlassian, Icon usage (as read Dec 2026): icons are "spacing-neutral", so "Whitespace around an icon" belongs to the component; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Keep the base set's margin in every icon you draw, 1 to 2 px on a 24 px box, and set the gap to a label in the layout.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#padding-inside-the-box
- ledger: IMG-13
- status: live

### vault.icon-keylines
- applies-when: any; every icon drawn or redrawn for the asset
- question: Are square, round, tall and wide icons drawn to different outer sizes, so they look equally large side by side?
- answered-by: builder
- writes: icon outer size by shape
- yields-to: level 2
- source: Material Design 3, Icons (as read Dec 2026), keylines on a 24dp grid: square 18dp, circle 20dp, tall 16 by 20dp, wide 20 by 16dp; Atlassian, Iconography (as read Dec 2026): shapes set for "optical scale and balance", so taller ones "don't feel like a different scale"; Lucide, Icon design principles (as read Dec 2026): blur an icon beside a circle and a square to compare their weight; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: On a 24 px box draw a square 18 px, a circle 20 px, a tall shape 16 by 20 px and a wide one 20 by 16 px, in proportion on another box, then blur the set and even out any that look heavy.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#equal-size-by-eye
- ledger: IMG-14
- status: live

### vault.icon-pixel-grid
- applies-when: any; every icon drawn or redrawn for a screen
- question: Do each icon's straight edges fall on whole pixels at the size it is shown, save where that would harm its shape or balance?
- answered-by: builder
- writes: icon pixel fit
- yields-to: vault.icon-optical-centre, vault.icon-stroke, level 2
- source: Material Design 3, Icons (as read Dec 2026): "Position icons 'on pixel'"; Apple HIG, Images (as read Dec 2026): control points "at whole values" stay aligned at 2x and 3x; Lucide, Icon design principles (as read Dec 2026): off the grid, parts "may become blurry on low-density displays", but alignment must not "harm shape recognition, smooth curves, or visual balance"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Put straight edges on whole pixels at the shown size: centre a 2 px stroke on a whole pixel and a 1 px stroke on a half one.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#whole-pixels
- ledger: IMG-15
- status: live

### vault.icon-colour
- applies-when: web-surface; every interface icon, save a logo, a flag and a file-type icon with colours of its own
- question: Does each interface icon take its colour from the text around it or from a colour token (`currentColor` or a custom property), with no colour fixed inside the drawing?
- answered-by: script
- writes: how an icon gets its colour
- yields-to: vault.icon-gradient, level 2
- source: Carbon, Icons usage (as read Dec 2026): "match your icon color with your text color when pairing them"; web.dev, Learn Design, Icons and Theming (updated Dec 2021): an SVG in the page can be styled and follows the theme, one in an `img` cannot; Apple HIG, Image views (as read Dec 2026): an interface icon is a template whose drawn pixels "can receive color"; Fluent 2, Iconography (as read Dec 2026), for file-type icons in many colours; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Colour each icon from its parent through `currentColor`, or from a token, such as a status icon's, and leave no literal colour in the drawing.
- parts: icon
- script: check-dom.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/icon-drawing.md#colour-from-the-text
- ledger: IMG-17
- status: live

### vault.icon-gradient
- applies-when: web-surface; every interface icon, save a logo, a flag and a file-type icon with colours of its own
- question: Is each interface icon free of gradients, save one shown large as a picture in its own right?
- answered-by: builder
- writes: gradient in an icon
- yields-to: vault.gradient-function, level 2
- source: Apple HIG, SF Symbols (as read Dec 2026): gradients "look best at larger sizes"; Apple, WWDC25 session 337: they "render great at all scales and sizes, but really stand out in larger instances"; Carbon, Icons usage (as read Dec 2026): icons are "always a solid, monochromatic color"; strength: design-system guidance
- era: dated 2027-12-27
- owner: vault
- stage: treatment
- target: Draw interface icons in flat colour; keep a gradient for a large display icon the direction calls for.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#gradients-in-icons
- ledger: COL-72
- status: live

### vault.icon-level
- applies-when: web-surface; an icon that shows a level, such as signal, battery or volume
- question: Does each level icon show its value by how many of its steps are filled, lowest first, with the unfilled steps still visible, the parts that do not change left alone, and filled told from unfilled by more than hue?
- answered-by: builder
- writes: level shown in an icon
- yields-to: vault.rating-star, level 2
- source: Apple HIG, SF Symbols (as read Dec 2026): variable colour shows "capacity or strength" as layers fill at thresholds, and a part that does not change stays out; WCAG 2.2 Understanding 1.4.11 (updated 16 Nov 2026): a level shown by "a change of hue alone" is likely to fail Use of color; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Give the icon a few steps that fill in order, keep the unfilled ones as a faint or outlined shape, and write the value beside it where the exact figure matters.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#levels-in-an-icon
- ledger: COL-73
- status: live

### vault.icon-tile
- applies-when: web-surface; every icon set in a circle, square or tile
- question: Is each enclosed icon enclosed for a reason (a small icon filling a large space, legibility at a tiny size or over a picture, or a control's own shape), rather than a tile repeated above every heading?
- answered-by: builder
- writes: icon enclosure
- yields-to: vault.ai-look, vault.affordance, level 2
- source: Refactoring UI, "7 Practical Tips" (20 Feb 2018): icons drawn at 16 to 24 px look "chunky" blown up, so "try enclosing them inside another shape"; Atlassian, Iconography (as read Dec 2026): above 16 px, an icon tile; Apple HIG, SF Symbols (as read Dec 2026): an enclosing shape "can improve legibility at small sizes"; Apple HIG, Toolbars (as read Dec 2026): borders "aren't necessary" where the bar is the container; impeccable.style/slop (as read Dec 2026): "Icon tile stacked above heading"; strength: design-system guidance
- era: dated 2027-04-14
- owner: vault
- stage: treatment
- target: Leave icons bare; for a large space use an icon drawn for that size, or a small one in a tile, and never repeat a tile above each heading in a row of cards.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#bare-or-in-a-tile
- ledger: IMG-38
- status: live

### vault.icon-badge-align
- applies-when: web-surface; a column of icons where some carry a badge
- question: In a column of icons, do the icons themselves line up, with each badge hanging outside that line?
- answered-by: builder
- writes: alignment of badged icons
- yields-to: level 2
- source: Apple HIG, SF Symbols (as read Dec 2026): negative side margins "help you horizontally align a stack of folder symbols, some of which include a badge"; Fluent 2, Iconography (as read Dec 2026): a modifier is "always" placed "in the bottom right corner of the icon"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Position the badge over the icon's corner without adding to the icon's width, so badged and plain icons share one centre line.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#badges-in-a-column
- ledger: IMG-39
- status: live

### vault.icon-prominence
- applies-when: web-surface; an icon beside a text label
- question: Do each icon and its label look equally strong, neither drawing the eye first by size, weight or contrast, save where one is meant to lead?
- answered-by: builder
- writes: icon prominence beside text
- yields-to: vault.stroke-weight, vault.icon-label-size, level 2
- source: Dannaway, "UI design tips" 14 (1 Dec 2026): icon and text need "a similar visual prominence", shown by darkening the text beside a heavy icon; NN/g, "Using Imagery in Visual Design" (23 Jul 2023): match the icons' stroke to the typeface's; Apple HIG, Icons (as read Dec 2026): match weights "Unless you want to emphasize either the icons or the text"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Match the icon's stroke to the label first; if the icon still looks stronger, darken the text or lighten the icon; never lighten the text.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#icon-and-label-in-balance
- ledger: TYF-69
- status: live

### vault.icon-grade
- applies-when: web-surface; every icon shown on a dark ground, or made to stand out while active
- question: Where the icon set has a grade axis, is the grade lowered on the dark theme, and raised for an active icon only where no filled form marks it?
- answered-by: builder
- writes: icon grade
- yields-to: vault.stroke-weight, vault.icon-fill, vault.icon-stroke, level 2
- source: Material Design 3, Icons (as read Dec 2026): grade -25 "for a light icon on a dark background", and a positive grade for "an active icon state"; Google for Developers, Material Symbols guide (as read Dec 2026): grade 200 to highlight; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: With Material Symbols set grade -25 on dark and up to 200 for an active icon that has no filled form; a set with no grade axis keeps `vault.stroke-weight`'s lighter stroke on dark.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#thinner-on-dark-heavier-when-active
- ledger: NEW3-77
- status: live

### vault.icon-optical-centre
- applies-when: any; every asymmetric icon drawn or redrawn for the asset
- question: Is each asymmetric icon, such as a play triangle or a download arrow, centred by eye, with the shift saved inside the SVG's own box?
- answered-by: builder
- writes: icon centring in its box
- yields-to: level 2
- source: Apple HIG, Icons (as read Dec 2026): asymmetric icons "can look unbalanced when you center them geometrically", so include the shift "as padding"; Krehel, "Details that make interfaces feel better" (as read Dec 2026): "the best way to fix it is in the svg itself"; Lucide, Icon design principles (as read Dec 2026): "Symmetrical icons should remain geometrically centered"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Nudge an asymmetric icon inside its viewBox until it looks centred; leave symmetrical icons on the true centre.
- parts: icon
- reasons: design-critique/references/icon-drawing.md#centred-by-eye
- ledger: NEW3-79
- status: live

### vault.image-alt
- applies-when: web-surface; every image, inline or embedded
- question: Does every image give a text alternative, or an empty `alt` where it is decoration?
- answered-by: script
- writes: image text alternative presence
- yields-to: none
- source: WCAG 2.2 success criterion 1.1.1 Non-text Content; strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: treatment
- target: Give every `img` an `alt`, empty only where the image is decoration, and every SVG, object or `role="img"` element that shows a picture a name.
- script: check-markup.py
- reasons: design-critique/references/markup-and-navigation.md#controls-fields-images-and-frames-have-names
- ledger: IMG-27, IMG-93, IMG-170
- status: live

### vault.frame-title
- applies-when: web-surface; every embedded frame
- question: Does every embedded frame have an accessible name?
- answered-by: script
- writes: frame title presence
- yields-to: none
- source: WCAG 2.2 success criterion 4.1.2 Name, Role, Value, Understanding page: a frame's name, by its `title`; strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: treatment
- target: Give every `iframe` a `title` saying what it holds.
- script: check-markup.py
- parts: iframe
- reasons: design-critique/references/markup-and-navigation.md#controls-fields-images-and-frames-have-names
- ledger: OTH-63
- status: live

### vault.image-space
- applies-when: web-surface; each img and video in the page's flow
- question: Is the space of every image and video reserved before its file loads, by width and height or by CSS?
- answered-by: script
- writes: image space
- yields-to: level 2
- source: web.dev, "Optimize Cumulative Layout Shift": always include width and height on images and video, or reserve the space with CSS aspect-ratio (design-vault#804, R804-1); strength: platform guidance
- era: dated 2027-10-14
- owner: vault
- stage: value
- script: check-load.py <page> --files --out <dir>
- reasons: design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces
- ledger: IMG-134
- status: live
