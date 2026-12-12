window.VAULT_DATA = {
"gallery": {
  "schema_version": 3,
  "meta": {
    "owner": "Luc Moseley",
    "created": "2026-09-28",
    "imagesPath": "images/"
  },
  "dna": {
    "name": "House DNA",
    "description": "What runs under every brief that is not Manta's. Defaults, not absolute rules: the project's own brief lines win, and the DNA never relaxes a project's own stricter copy of a DNA ban. Lines marked AI look are the tells of AI-made design that Anthropic's frontend-design skill names (3 Sep 2026), reviewed every six months, next by 14 Apr 2027: add the tells it then names, and drop the ones it no longer names. Lines marked taste are taste bans the founder kept, borrowed rather than his own words: the three words from Manta's brand sheet, the colour line from Chase's taste-vault (mantahostels#3539). A critic reports any DNA miss at P2 at most (#183, #192, #223).",
    "constants": [],
    "never": [
      "AI look: a warm cream ground (near #F4F1EA) with a high-contrast serif display and a terracotta or warm-clay accent (near #D97757).",
      "AI look: a near-black ground with one bright acid-green or vermilion accent.",
      "AI look: a broadsheet layout of hairline rules, square corners and dense newspaper-like columns.",
      "AI look: the SaaS-card kit: content chopped into identical rounded cards, one corner radius on everything whatever its rank, the same soft grey shadow under each, and gradient washes as decoration.",
      "AI look: template chrome whatever the subject: a tracked-out all-caps eyebrow above every heading; meta strings joined by middle dots (A · B · C); labels built as \"WORD — fragment\"; tinted near-black (#0B0B0B, #111) standing in for black; a monospace face for small data labels; \"→\" appended to link and button text.",
      "AI look: a fade-and-slide-up entrance on every section, and a hover transition on every card.",
      "AI look: one word or phrase of a headline accented in italic, bold or another colour; all caps for labels; a label added above content that needs none.",
      "A stock photo of a smiling group; placeholder avatars.",
      "A stock photo used as found, neither chosen nor treated for this page.",
      "Emoji bullets; lorem ipsum.",
      "Fabricated proof, such as an invented testimonial or client logo: the design vault's gate question vault.proof.",
      "Taste: copy using \"Unlock\", \"Elevate\" or \"Seamless\".",
      "Taste: several colours at equal weight, none dominant."
    ]
  },
  "collections": [
    {
      "id": "monumental-editorial",
      "name": "Huge Type, Gallery Layout",
      "description": "Very large lettering and a lot of empty white space, with a few gallery-style pictures placed off-centre. The size of the type and the layout carry the look, not decoration.",
      "deployFor": "Architects, design studios, portfolios, galleries and arts brands — anyone whose work should look chosen with care.",
      "vocabulary": [
        "monumental sans typography",
        "staggered headline lines",
        "asymmetric editorial grid",
        "extreme negative space",
        "inset image gallery",
        "restrained accent"
      ],
      "risk": "Let a headline span most of the viewport while a small image interrupts its geometry",
      "accent": "#AD8969",
      "imageStyle": "editorial image of [SUBJECT], deliberate gallery crop, natural material detail, restrained palette, no typography; build the oversized type and white space in code",
      "styles": [
        "swiss-international",
        "magazine-print"
      ]
    },
    {
      "id": "product-led-minimalism",
      "name": "Clean Page, Product in Front",
      "description": "Clean, mostly white pages where the main picture is the product itself — a real screen from the app — set off by one accent colour or a soft background scene.",
      "deployFor": "Software and online tools — apps, dashboards and work tools that sell by showing what they do.",
      "vocabulary": [
        "clear sans hierarchy",
        "white space",
        "product screenshot as proof",
        "restrained page chrome",
        "contrasting CTA pair",
        "framed interface demonstration"
      ],
      "risk": "Let a single readable product interaction occupy most of the hero",
      "accent": "#FF671D",
      "imageStyle": "subtle atmospheric background for [SUBJECT], controlled accent palette and calm center, no UI or text; use real screenshots or code for product demonstrations",
      "styles": [
        "editorial-minimalism"
      ]
    },
    {
      "id": "technical-systems",
      "name": "Technical Maps and Data",
      "description": "Pages that look like precise instruments: maps, heat-camera and sensor pictures, grid lines and spec sheets, marked with small bright-orange labels, under very large headlines.",
      "deployFor": "Mapping, engineering, drones and robotics, scientific tools — any product whose story is measuring things precisely.",
      "vocabulary": [
        "monumental grotesk headings",
        "monospace telemetry",
        "coordinate grids",
        "sensor imagery",
        "specification rails",
        "signal-orange accents",
        "tracking brackets"
      ],
      "risk": "Build the page around an annotated visual field with a headline at architectural scale",
      "accent": "#FF5A00",
      "imageStyle": "aerial or sensor-style visualization of [SUBJECT], restrained cinematic contrast, texture and terrain readable, no text or measurements; implement instrument overlays separately in SVG or CSS",
      "styles": [
        "data-dense-pro"
      ]
    },
    {
      "id": "luminous-futurism",
      "name": "Glowing Light on Dark",
      "description": "Glowing light on a dark background: bright threads and halos of light, sometimes around a shimmering flower or tree, sometimes pure light with no subject at all.",
      "deployFor": "AI and creative-technology products, experimental studios, and launches that want to feel futuristic.",
      "vocabulary": [
        "luminous filaments",
        "deep navy negative space",
        "iridescent botanical subject",
        "blue and amber highlights",
        "optical bloom",
        "image-led composition"
      ],
      "risk": "Make one luminous organic subject the entire hero's focal point",
      "accent": "#2DAACB",
      "imageStyle": "[SUBJECT] illuminated by blue and warm amber light filaments on a deep navy ground, restrained luminous bloom, dimensional texture, deliberate dark copy space, no text",
      "styles": [
        "cinematic-dark"
      ]
    },
    {
      "id": "cinematic-still-life",
      "name": "Dark Studio Still Life",
      "description": "A real object photographed in dramatic studio light against near-black, with plenty of dark empty space and elegant type. The materials — polished wood, stone, leather — make it feel expensive.",
      "deployFor": "Premium physical products, craft makers, hospitality, clubs and luxury shops.",
      "vocabulary": [
        "low-key studio lighting",
        "tactile material contrast",
        "off-center object grouping",
        "deep negative space",
        "refined serif display",
        "cinematic foreground depth"
      ],
      "risk": "Let the physical subject and its lighting supply all of the page's decoration",
      "accent": "#97784C",
      "imageStyle": "premium studio still life of [SUBJECT], tactile natural materials, dramatic soft side lighting, deep dark backdrop, subject on one side and negative space on the other, no text",
      "styles": [
        "cinematic-dark",
        "quiet-luxury"
      ]
    },
    {
      "id": "print-tech-paper",
      "name": "Printed Paper Texture",
      "description": "Pages that pretend to be printed: a warm paper-coloured background, the fine dot pattern of old printing (halftone), printers' alignment marks and small typewriter-style data labels.",
      "deployFor": "Product sites that should feel crafted, careful and human — tools with a personality.",
      "vocabulary": [
        "halftone texture",
        "warm paper ground",
        "registration marks",
        "mono data callouts",
        "dashed grid rules",
        "single ember accent word",
        "archival imagery"
      ],
      "risk": "Render the hero image entirely in halftone dots with visible registration marks",
      "accent": "#C15F3C",
      "imageStyle": "[SUBJECT] rendered as a vintage halftone CMYK print: coarse visible dot grid, slight chromatic misregistration, warm cream paper ground, muted palette with one orange accent, generous soft-sky negative space for headline, flat print finish, no gloss",
      "styles": [
        "warm-editorial"
      ]
    },
    {
      "id": "dither-mono",
      "name": "Black-and-White Dotted Photo",
      "description": "Stark black and white, with the picture turned into coarse dots and grain like an old screen or photocopy (dithering). The page is split: a form and a strong headline in serif letters (letters with little feet) on one side, the picture on the other.",
      "deployFor": "Sign-in, sign-up and waiting-list pages, portfolios and agencies — anywhere holding back reads as confidence.",
      "vocabulary": [
        "bitmap dither",
        "stark B&W",
        "film grain",
        "serif display",
        "split-screen form + art",
        "giant cropped wordmark",
        "high contrast"
      ],
      "risk": "Dither the entire hero image to 1-bit and let a cropped wordmark run off the viewport",
      "accent": "#141414",
      "imageStyle": "[SUBJECT] as a stark black-and-white image with heavy 1-bit bitmap dither / coarse film grain, high contrast, dramatic single light source, dark studio or void background, no color, no midtone smoothness - texture must read as deliberate machine processing"
    },
    {
      "id": "vast-quiet-cinematic",
      "name": "Vast Misty Landscape",
      "description": "One huge landscape photo — mist, fog, dust or a dusk glow — filling the screen, with small, quiet lettering floating in its empty sky. The sheer size of the picture makes the brand feel calm and sure of itself.",
      "deployFor": "Brands that must feel serious and trustworthy — large companies, AI and the firms that run computer systems for others — and places or hospitality where the setting is the draw.",
      "vocabulary": [
        "monumental landscape photography",
        "mist and fog atmosphere",
        "dusk color grade",
        "tiny centered sans",
        "extreme negative space",
        "two-tone headline",
        "quiet CTA"
      ],
      "risk": "Let the landscape occupy 90% of the viewport and shrink the headline to whisper size",
      "accent": "#2E4A46",
      "imageStyle": "vast landscape photograph of [SUBJECT], heavy mist, fog or dust haze, cinematic colour grade (pale fog whites, deep teal dusk or warm golden haze), the upper part dissolving into pale featureless sky or into the page ground for headline space, epic scale, at most one tiny figure for scale, matte photographic finish, not painted or illustrated"
    },
    {
      "id": "data-as-texture",
      "name": "Pictures Made of Code Characters",
      "description": "Pictures built out of the computer's own letters and symbols — clouds and skies drawn in characters (ASCII art), scrambling text, scenes made of tiny blocks.",
      "deployFor": "AI and technical products that deserve a showpiece without generic 3D stock art.",
      "vocabulary": [
        "ASCII-rendered imagery",
        "binary texture",
        "data-as-material",
        "decrypt/scramble text",
        "monochrome 3D world",
        "mono labels",
        "amber-on-dark"
      ],
      "risk": "Rebuild the hero photo out of the product's own log output or characters",
      "accent": "#D9A441",
      "imageStyle": "[SUBJECT] constructed entirely from tiny monospace characters (binary digits, ASCII glyphs) varying in density to form the image, characters in amber or blue on a dark teal or white ground, photographic composition but data-native material, crisp legible glyphs up close",
      "styles": [
        "terminal-core"
      ]
    },
    {
      "id": "page-is-3d-world",
      "name": "The Page Is a 3D World",
      "description": "The page is a 3D scene you stand inside, drawn live in the browser. Scrolling, dragging or clicking moves you through it — flying over a painted peak, playing with the objects on a desk, travelling from place to place in a story — instead of moving a page down.",
      "deployFor": "Showpiece home pages for studios, games, stories and launches, where the feeling of being somewhere matters more than reading fast.",
      "vocabulary": [
        "real-time WebGL scene",
        "scroll-driven camera path",
        "full-viewport 3D environment",
        "objects that answer hover and click",
        "scene-to-scene transition through in-world elements",
        "sound as atmosphere",
        "single lit focal object",
        "minimal overlaid UI"
      ],
      "risk": "Replace page scroll entirely with a camera move through the scene, so every section is a place you travel to",
      "accent": "#4A6FA5",
      "imageStyle": "[SUBJECT] as a still frame from a real-time 3D scene: full-bleed environment with depth, soft global lighting, one focal object or landmark lit brighter than the rest, stylised materials (painted or low-poly), camera at eye level as if the viewer stands inside the scene, open area for a small overlaid title, no UI chrome, no text",
      "styles": [
        "immersive-3d"
      ]
    },
    {
      "id": "classical-remix",
      "name": "Old Masters Meet Tech",
      "description": "Old paintings, statues and engravings set inside a modern tech page, so the old art lends its weight and trust to something new. It comes in two versions. Light: a Renaissance-style painting on a soft sky-blue or white page, with elegant serif lettering (letters with little feet). Dark: a statue, engraving or temple on near-black, broken up by digital glitches, falling characters or a coarse dot pattern.",
      "deployFor": "Serious or intimidating fields — law, finance, psychology, crypto — and nightlife or culture brands that want old-world weight.",
      "vocabulary": [
        "classical painting, statue or engraving",
        "serif display with italic emphasis word",
        "light variant: soft sky palette, canvas grain, gold accents",
        "dark variant: near-black ground, single hot accent",
        "glyph rain or datamosh glitch over the artwork",
        "1-bit dither on a classical subject",
        "dot-matrix display type",
        "orbit-line diagram overlay"
      ],
      "risk": "Put a 500-year-old artwork behind a live product element — a chat input, a data stream — and let the machine visibly touch the art",
      "accent": "#8C6A3F",
      "imageStyle": "[SUBJECT] as a classical artwork (Renaissance or Baroque oil painting, marble statue or vintage engraving) in one of two treatments. LIGHT: soft sky-blue ground with rolling clouds, warm flesh tones and gold accents, flowing drapery, visible canvas grain, clear negative space on one side. DARK: near-black ground, the artwork corrupted by digital processing (cascading glyph rain, datamosh smears, chromatic aberration or coarse 1-bit dither), one saturated accent colour, dramatic single light. No text"
    },
    {
      "id": "illustrated-storybook",
      "name": "Painted Illustration",
      "description": "Painted pictures — landscapes, scenes and close-up portraits with visible brush strokes, like gouache (thick watercolour) or a digital oil painting — sometimes with chunky lettering the picture shows through. Warm, human and a little magical, without looking childish.",
      "deployFor": "Consumer brands selling warmth, curiosity and delight; fantasy, games and stories; and any page that wants painted background art.",
      "vocabulary": [
        "painterly illustration",
        "visible brushwork",
        "chunky display wordmark",
        "type-masked imagery",
        "storybook scene",
        "digital-oil portrait with single saturated key light",
        "saturated but graded palette",
        "split illustration panel"
      ],
      "risk": "Mask the entire brand wordmark over the illustrated scene so letters become windows",
      "accent": "#2F5233",
      "imageStyle": "[SUBJECT] as a painterly illustration: gouache, animation-background or digital-oil style with visible brushwork, saturated but cohesively graded palette, soft painted light, wondrous but not childish, cinematic composition with a clear calm zone (sky, water or soft painted ground) for type, no text"
    },
    {
      "id": "flat-poster",
      "name": "Flat Poster",
      "description": "Travel-poster pictures made of flat shapes: a clean line where land meets sky, sky and sea drawn as stripes of solid colour, only a handful of colours, soft rounded outlines. The place is the star; simple shapes do the job a photo would.",
      "deployFor": "Travel, places and holidays — brands that want warmth and a sense of somewhere, without using photos.",
      "vocabulary": [
        "flat-vector scene",
        "banded sky and sea",
        "crisp horizon line",
        "limited flat palette",
        "organic curved silhouettes",
        "poster framing"
      ],
      "risk": "Let the poster scene carry the whole hero with no photograph anywhere on the page",
      "accent": "#E07A5F",
      "imageStyle": "[SUBJECT] as a flat-vector travel poster: one recognisable landmark or landscape, crisp horizon, banded sky and water in flat fills, five colours or fewer, organic curved silhouettes, receding layers stepping paler toward the sky, no gradients or texture, open sky band left empty for a headline"
    },
    {
      "id": "soft-hazy-landscape",
      "name": "Soft Hazy Landscape",
      "description": "Painted landscapes with few colours, soft edges and little detail that fade into a haze of the page's own background colour, so the picture melts into the page instead of sitting on it in a frame. Far-off shapes turn paler step by step until they nearly match the background.",
      "deployFor": "Background art behind a page's words — travel, places, calm or wellbeing brands — wherever the art should set a mood without competing with the text.",
      "vocabulary": [
        "atmospheric perspective in stepped value layers",
        "limited analogous palette",
        "lost edges where shapes share a colour",
        "haze fading into the page ground colour",
        "low-detail silhouettes",
        "brightest empty zone reserved for content",
        "matte grain finish"
      ],
      "risk": "Give the art's top and bottom edges the exact colours of the sections around it, so the page scrolls into the scene and out with no visible border",
      "accent": "#D4A373",
      "imageStyle": "[SUBJECT] as a soft painted landscape: few colours in one analogous family, soft and lost edges where neighbouring shapes share a colour, detail and contrast draining with distance, far layers stepping paler until they match [PAGE GROUND COLOUR], the brightest emptiest area left where content will sit, fine matte grain, no hard frame edge, no text"
    },
    {
      "id": "mascot-illustration",
      "name": "Mascot Illustration",
      "description": "One character or creature as the whole picture, drawn in any style — porcelain, dots, watercolour, patterned ink lines, a starry fill. The character carries the personality; the background stays plain.",
      "deployFor": "Brands with a mascot or animal symbol, and any page that needs one friendly figure to hold it together.",
      "vocabulary": [
        "single character subject",
        "silhouette-led composition",
        "idiom-rendered fill",
        "quiet plain ground",
        "figure at full scale",
        "pattern-within-silhouette"
      ],
      "risk": "Render the brand character in a material idiom (porcelain, ink, stars) instead of its usual flat drawing",
      "accent": "#2B6CB0",
      "imageStyle": "[SUBJECT] as a single character illustration rendered in [IDIOM], full figure centred with generous margin, plain untextured ground, fill detail densest at the edges and thinning toward the centre, no text",
      "styles": [
        "playful-color"
      ]
    },
    {
      "id": "ink-botanical",
      "name": "Ink Brush on Bare Paper",
      "description": "Black ink brushwork on plain pale paper — a few loose strokes, or a soft ink-wash painting (ink thinned with water), in the style of Japanese ink painting (sumi-e). Most of the paper stays empty; each mark sits exactly where the eye needs it and the viewer fills in the rest.",
      "deployFor": "Handmade, natural, calm or heritage brands, and tech pages that want black and white to feel rich without any texture effects.",
      "vocabulary": [
        "sumi-e brush stroke",
        "ink-wash gradation",
        "dry-brush edge",
        "sparse marks on dominant empty ground",
        "black ink on pale paper",
        "two-tone ink and paper"
      ],
      "risk": "Paint the hero subject in fewer than ten brush strokes and leave the rest of the frame bare paper",
      "accent": "#1F2933",
      "imageStyle": "[SUBJECT] painted in black sumi-e ink on bare pale paper: a few loose, confident brush strokes or soft ink-wash gradations, dry-brush edges, most of the frame left as empty paper, no colour or one muted wash, no pattern fill, no text",
      "styles": [
        "japanese-minimalism"
      ]
    }
  ],
  "page_parts": [
    {
      "id": "navigation",
      "name": "Navigation",
      "gloss": "The menu bar"
    },
    {
      "id": "hero",
      "name": "Hero",
      "gloss": "The opening screen"
    },
    {
      "id": "features",
      "name": "Features",
      "gloss": "Blocks that explain the product"
    },
    {
      "id": "how-it-works",
      "name": "How it works",
      "gloss": "Steps that show how the product is used"
    },
    {
      "id": "logos",
      "name": "Logos",
      "gloss": "A row of client logos"
    },
    {
      "id": "testimonials",
      "name": "Testimonials",
      "gloss": "Quotes from customers"
    },
    {
      "id": "stats",
      "name": "Stats",
      "gloss": "Numbers and data callouts"
    },
    {
      "id": "pricing",
      "name": "Pricing",
      "gloss": "Price cards or a price table"
    },
    {
      "id": "comparison",
      "name": "Comparison",
      "gloss": "Options or rivals set side by side"
    },
    {
      "id": "faq",
      "name": "FAQ",
      "gloss": "Common questions and their answers"
    },
    {
      "id": "call-to-action",
      "name": "Call to action",
      "gloss": "A block that asks the visitor to act"
    },
    {
      "id": "sign-up",
      "name": "Sign-up and login",
      "gloss": "A form to join or sign in"
    },
    {
      "id": "gallery",
      "name": "Gallery",
      "gloss": "A strip or grid of pictures"
    },
    {
      "id": "blog",
      "name": "Blog",
      "gloss": "A list of articles or posts"
    },
    {
      "id": "about",
      "name": "About and team",
      "gloss": "Who is behind it: the story and the people"
    },
    {
      "id": "case-study",
      "name": "Case study",
      "gloss": "A card about one project"
    },
    {
      "id": "contact",
      "name": "Contact",
      "gloss": "A way to get in touch: a form, an address or a map"
    },
    {
      "id": "footer",
      "name": "Footer",
      "gloss": "The bottom of the page"
    },
    {
      "id": "error-page",
      "name": "Error page",
      "gloss": "The page shown when a link is broken or nothing is found"
    },
    {
      "id": "page-layout",
      "name": "Page layout",
      "gloss": "How sections sit and join down a page"
    },
    {
      "id": "buttons-forms-cards",
      "name": "Buttons, forms and cards",
      "gloss": "The interface pieces themselves: buttons, inputs, chips and cards"
    },
    {
      "id": "art-only",
      "name": "Art only",
      "gloss": "A picture with no page around it"
    }
  ],
  "motion_kinds": [
    {
      "id": "scroll",
      "name": "Scroll",
      "gloss": "Moves as you scroll, stops when you stop"
    },
    {
      "id": "pointer",
      "name": "Pointer",
      "gloss": "Answers the mouse: hover, point, click"
    },
    {
      "id": "ambient",
      "name": "Plays by itself",
      "gloss": "Loops on its own; nobody sets it off"
    },
    {
      "id": "scene",
      "name": "Scene change",
      "gloss": "A click starts a timed move to the next scene"
    },
    {
      "id": "entrance",
      "name": "Plays once as it appears",
      "gloss": "Runs once when a part loads or scrolls into view"
    }
  ],
  "design_words": [
    {
      "word": "hero",
      "means": [
        "opening screen",
        "opening section",
        "top section"
      ]
    },
    {
      "word": "fold",
      "means": [
        "opening screen",
        "hero"
      ]
    },
    {
      "word": "nav",
      "means": [
        "navigation",
        "menu"
      ]
    },
    {
      "word": "navbar",
      "means": [
        "navigation",
        "menu"
      ]
    },
    {
      "word": "navigation",
      "means": [
        "menu"
      ]
    },
    {
      "word": "header",
      "means": [
        "navigation",
        "menu",
        "top of the page"
      ]
    },
    {
      "word": "cta",
      "means": [
        "call to action"
      ]
    },
    {
      "word": "signup",
      "means": [
        "sign-up",
        "sign up"
      ]
    },
    {
      "word": "signin",
      "means": [
        "sign in",
        "log in",
        "login"
      ]
    },
    {
      "word": "price",
      "means": [
        "pricing"
      ]
    },
    {
      "word": "prices",
      "means": [
        "pricing"
      ]
    },
    {
      "word": "review",
      "means": [
        "testimonial"
      ]
    },
    {
      "word": "reviews",
      "means": [
        "testimonial"
      ]
    },
    {
      "word": "404",
      "means": [
        "error page"
      ]
    },
    {
      "word": "loading",
      "means": [
        "load"
      ]
    },
    {
      "word": "loader",
      "means": [
        "load"
      ]
    },
    {
      "word": "animation",
      "means": [
        "motion",
        "moves",
        "scroll",
        "pointer",
        "plays by itself",
        "scene change",
        "plays once as it appears"
      ]
    },
    {
      "word": "animated",
      "means": [
        "motion",
        "moves",
        "scroll",
        "pointer",
        "plays by itself",
        "scene change",
        "plays once as it appears"
      ]
    },
    {
      "word": "animate",
      "means": [
        "motion",
        "moves",
        "scroll",
        "pointer",
        "plays by itself",
        "scene change",
        "plays once as it appears"
      ]
    },
    {
      "word": "motion",
      "means": [
        "moves",
        "scroll",
        "pointer",
        "plays by itself",
        "scene change",
        "plays once as it appears"
      ]
    },
    {
      "word": "hover",
      "means": [
        "pointer",
        "point at"
      ]
    },
    {
      "word": "cursor",
      "means": [
        "pointer",
        "mouse"
      ]
    },
    {
      "word": "mouse",
      "means": [
        "pointer",
        "cursor"
      ]
    },
    {
      "word": "interaction",
      "means": [
        "pointer",
        "hover",
        "point at",
        "click"
      ]
    },
    {
      "word": "micro-interaction",
      "means": [
        "pointer",
        "hover",
        "point at"
      ]
    },
    {
      "word": "parallax",
      "means": [
        "scroll"
      ]
    },
    {
      "word": "scroll-driven",
      "means": [
        "scroll"
      ]
    },
    {
      "word": "scrollytelling",
      "means": [
        "scroll"
      ]
    },
    {
      "word": "ambient",
      "means": [
        "plays by itself",
        "loop"
      ]
    },
    {
      "word": "ambient-loop",
      "means": [
        "plays by itself",
        "loop"
      ]
    },
    {
      "word": "transition",
      "means": [
        "scene change"
      ]
    },
    {
      "word": "page-transition",
      "means": [
        "scene change"
      ]
    },
    {
      "word": "reveal",
      "means": [
        "plays once as it appears",
        "entrance"
      ]
    },
    {
      "word": "intro",
      "means": [
        "plays once as it appears",
        "entrance"
      ]
    },
    {
      "word": "noise",
      "means": [
        "grain",
        "speckle"
      ]
    },
    {
      "word": "grainy",
      "means": [
        "grain"
      ]
    },
    {
      "word": "grayscale",
      "means": [
        "monochrome",
        "black and white"
      ]
    },
    {
      "word": "greyscale",
      "means": [
        "monochrome",
        "black and white"
      ]
    },
    {
      "word": "b&w",
      "means": [
        "monochrome",
        "black and white"
      ]
    },
    {
      "word": "ocean",
      "means": [
        "seascape"
      ]
    },
    {
      "word": "sunrise",
      "means": [
        "dawn"
      ]
    }
  ],
  "projects": {
    "manta": {
      "name": "Manta",
      "rules": "docs/brand/brand-sheet.md in lucmoseley/mantahostels",
      "groups": [
        {
          "id": "hero-art",
          "name": "Hero art — pictures that could become the homepage hero scene",
          "header": "Pictures the founder saved as candidates for Manta's marketing hero: a turquoise ground carrying a bounded ink wave with the mascot at full size (§8). Organic curves, crisp horizon; flat colour and the ≤5-colour count are open until the background-art trials settle them (lucmoseley/mantahostels#3059). A reference here answers how a hero scene composes, never what colour it is; a homepage screenshot is found by Page part Hero instead. Colour note: `peach #eab998` comes from a frangipani photograph of unrecorded provenance (lucmoseley/mantahostels#3086); §3 confines `peach` to illustration and hero art."
        },
        {
          "id": "page-background-art",
          "name": "Page background art — ambient illustration behind the working area",
          "header": "Ambient illustration behind the working area, on the sand-page ground where colour carrying no information does not appear (§3). lucmoseley/mantahostels#3057 (the page-background-art ruling) decides whether the surface exists at all, and lucmoseley/mantahostels#3057 Q6 drafts the eight leading examples as `adapt` pending it; the other references here are judged on their own terms. Colour note: the founder's `#FBF3E4` sand is liked but is not a token — it is a near-miss of `sand-page #FBF6EA`, which supersedes it (lucmoseley/mantahostels#3037 Q4)."
        },
        {
          "id": "destination-art",
          "name": "Destination art — poster scenes of a place, for guide pages",
          "header": "Poster scenes of a place: crisp horizon, wave bands, organic curves; flat colour and the ≤5-colour count are open until the background-art trials settle them (lucmoseley/mantahostels#3059). Feeds guide-page heroes and empty states."
        },
        {
          "id": "footer-scene",
          "name": "Footer scene — pictures that could become the night sea scene in the footer",
          "header": "Pictures that could become Manta's footer art: the ink night ground as a sparse sea scene, small highlights rather than detail, text white, secondary copy muted-night (§3, the night pattern). A footer layout is found by Page part Footer instead."
        },
        {
          "id": "mascot-renderings",
          "name": "Mascot renderings — the manta in other idioms",
          "header": "The manta in other idioms — porcelain, zentangle, galaxy, ink. A rendering here is a mood to borrow for illustration (§8), never a logo variant."
        }
      ],
      "verdicts": [
        "on-brand",
        "adapt",
        "off-brand"
      ]
    },
    "mmm-infra": {
      "name": "MMM Infra",
      "rules": "docs/brand/brand-sheet.md in lucmoseley/mmm-infra",
      "groups": [],
      "verdicts": [
        "on-brand",
        "adapt",
        "off-brand"
      ]
    },
    "health-and-fitness": {
      "name": "Health plan",
      "rules": "docs/brand/brand-sheet.md in lucmoseley/health-and-fitness",
      "gate": "docs/brand/fit-gate.md in lucmoseley/health-and-fitness",
      "desktop": "1536x1024",
      "verdicts": [
        "on-brand",
        "adapt",
        "off-brand"
      ],
      "groups": []
    }
  },
  "keywords_allowed": [
    "flat-vector",
    "organic-curve",
    "ink-line",
    "engraved",
    "grain",
    "photographic",
    "hand-lettered",
    "geometric",
    "dense",
    "pastel",
    "saturated",
    "night",
    "dawn",
    "seascape",
    "tropical",
    "retro-poster",
    "3d",
    "glass",
    "halftone",
    "dither",
    "ascii",
    "glitch",
    "painterly",
    "light-trails",
    "monochrome",
    "dark"
  ],
  "keyword_families": {
    "Look and finish": [
      "flat-vector",
      "organic-curve",
      "ink-line",
      "engraved",
      "grain",
      "photographic",
      "hand-lettered",
      "geometric",
      "dense",
      "retro-poster",
      "3d",
      "glass",
      "halftone",
      "dither",
      "ascii",
      "glitch",
      "painterly",
      "light-trails"
    ],
    "Colour": [
      "pastel",
      "saturated",
      "monochrome",
      "dark"
    ],
    "Scene": [
      "night",
      "dawn",
      "seascape",
      "tropical"
    ]
  },
  "entries": [
    {
      "id": "manta-porcelain",
      "title": "Porcelain manta, blue-and-white with gold seams",
      "collection": "mascot-illustration",
      "page_parts": [
        "art-only"
      ],
      "description": "A manta seen from above, made as a blue-and-white porcelain piece in the Dutch Delft style: a white body, cobalt-blue flower and scale patterns packed most densely along the wing edges, dark dots scattered down the middle of the back, and thin gold lines where cracks have been mended (the Japanese kintsugi repair style).",
      "note": "Decorate a creature in a blue-and-white porcelain-style pattern, with thin gold lines like mended cracks, and let how dense the pattern is describe the shape: packed tight along the outline, thinning to scattered dots toward the centre.",
      "keywords": [
        "dense",
        "ink-line"
      ],
      "mood": [
        "precious",
        "calm"
      ],
      "vocabulary": [
        "blue-and-white porcelain glaze",
        "cobalt underglaze ornament",
        "kintsugi gold seams",
        "density gradient edge to centre",
        "floral and scale motifs",
        "top-down specimen view",
        "isolated on white",
        "bilateral symmetry"
      ],
      "origin": "ai-generated",
      "source": "Adobe Firefly, text-to-image, per the file's C2PA manifest",
      "licence": "Founder-owned under Adobe's Generative AI Product Specific Terms (21 Apr 2026, output owned by the user, commercial use permitted, not usable as a trademark). The manifest records a reference image fed in; what it was is unrecorded and ownership is assumed (lucmoseley/mantahostels#3086).",
      "added": "2026-09-05",
      "file": "manta-inspiration.png",
      "image_recipe": "A manta ray from above rendered as blue-and-white porcelain: white glazed body, cobalt floral and scale motifs crowding the wing edges and fading to scattered dots on the back, a dotted dark spine line, fine gold repair seams, plain white background, no text.",
      "composition": "Centred, symmetrical specimen on plain white: the wings span nearly the full width across the upper half and the tail runs to the bottom edge, leaving the lower corners either side of the tail as the only open zones.",
      "fit": {
        "manta": {
          "groups": [
            "mascot-renderings"
          ],
          "verdict": "adapt",
          "take": "The restraint of a single drawing colour on a single background colour, which a version of the mascot could keep. Not the gold: it is a third colour, outside the brand's palette (brand sheet §3).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A decorated sea creature is a mascot piece, and Mark's site has no mascot: the aqueduct logo is its only mark (brand sheet §4).",
          "sheet_section": "§4"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "An art-only creature in porcelain pattern and gold seams gives a functional reference page nothing to use: every visual difference must mark a task difference, not decorate (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-visiblecuration",
      "title": "Top picture zooms in as you scroll away; title holds, then leaves",
      "collection": "monumental-editorial",
      "page_parts": [
        "hero"
      ],
      "description": "A student research site about the Art of Korea gallery at the Metropolitan Museum. The top section is a looping video of layered paper-cut arches, pine sprigs and wave bands in pale blue and grey, under a big white heading ('ART OF KOREA'), a yellow handwritten title and two round buttons, one with a small video of a magpie perched on it. Below come three moon-jar links to the project's parts, a blue 'Be the curator / Share your perspective' band, and a strip of gallery photographs that slides sideways on its own.",
      "note": "Make leaving the opening feel like leaning into it: as you scroll away, the opening picture grows slowly and evenly instead of just sliding off, and its words part ways — most scroll off with the page, but the title holds still mid-screen while the picture slides out from under it, and lets go only when the next section's heading rises to meet it. Scroll-driven, so it goes at your pace. Here the picture grows to half as big again by the time it has gone, the held title is handwritten, and further down two lines of a band slide in from opposite sides the first time they come into view.",
      "founder_note": "for location hero pages, I like the way the hero enlarges as you scroll down away from it",
      "keywords": [],
      "mood": [
        "quiet",
        "studious"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://visiblecuration.vercel.app",
      "still": "site-visiblecuration.jpg",
      "motion": {
        "kinds": [
          "scroll",
          "entrance"
        ],
        "trigger": "scroll (scrubbed, framer-motion useScroll/useTransform + a scrollY listener); secondary: a once-only in-view entrance on the CTA band",
        "range": "hero zoom: scrollY 0 → 1 viewport (hero is 100svh; useScroll target=hero, offset ['start start','end start']). Title hold: position:fixed with top=0 until scrollY = 1.02·vh − 230 (688px at 900px tall, 631px at 844px; the code's section[class*='pt-48'|'pt-56'] lookup misses, so the fallback 1.4vh − 0.38vh − 230 applies), then top = threshold − scrollY. The hero section itself is NOT pinned: it scrolls 1:1.",
        "property": "transform: scale on the hero <video> (transform-origin center); top on a position:fixed title layer; opacity + translateX on the CTA headlines",
        "from_to": "video scale 1 → 1.5, linear in scroll (measured 1.222 at 400px, 1.444 at 800px, clamped 1.5 from 900px); title text box stays at ~324px from the viewport top (±3px from an 8 s SMIL 'breathing' of its two textPath arcs, sag 280↔268 in a 1000×600 viewBox) until 688px, then moves 1:1 with the page; 'ART OF KOREA' h1 and the two 110px circles move 1:1 (no parallax); CTA headlines x −80px→0 and +80px→0, opacity 0→1",
        "duration": "zoom and hold: scrubbed; CTA slide-in 1800 ms (delays 300/450 ms); hero text entrance 1200 ms; hover circle colour flood 750 ms; gallery strip is a separate 20 s linear infinite CSS loop, not scroll-linked",
        "easing": "zoom and hold: linear (scrubbed, no spring); CTA slide-in cubic-bezier(0.16, 1, 0.3, 1); hover flood cubic-bezier(0.4, 0, 0.2, 1)",
        "purpose": "delight",
        "purpose_note": "the hero picture zooming in as you scroll away from it while the handwritten title holds mid-screen until the next section meets it — for location hero pages",
        "band": "marketing",
        "reduced": "no reduced-motion handling: under prefers-reduced-motion: reduce the zoom (1.222 at 400px), the title hold and the 20 s strip loop all run unchanged",
        "evidence": "OBSERVED",
        "capture": "site-visiblecuration.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Worth trying on each location's page: the destination scene behind the hero zooms in slowly as the visitor scrolls away, while the place name holds still mid-screen until the first section of content arrives, then scrolls on with it. Zoom only the scene, not the ink wave band and mascot in front of it (§8). Because it follows the scroll rather than running on a timer, it does not fight the brand sheet's quick-motion rules (§10); leave out the site's timed slide-ins (1.8 s) and hover colour flood (0.75 s), which run far longer than the sheet's 120–180 ms.",
          "sheet_section": "§10"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A way to leave the opening without a second animation: once the aqueduct is built, scrolling away makes its arches grow slowly while \"MMM Infra\" holds still until the first section reaches it, all at the reader's own pace. Not the handwritten yellow title, the magpie video button or the gallery strip that slides on its own, which are the kind of busyness Mark disliked on MacGeorge's site (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A scroll-driven hero with a handwritten title delays the task the page opens on; each guide opens on what Luc came for, with nothing before it (§6 rule 2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-dock",
      "title": "A still hillside where only the grass, mist and one bird move",
      "collection": "product-led-minimalism",
      "page_parts": [
        "hero"
      ],
      "description": "Product page for CoolDock, a Mac app that adds a second Dock of live widgets. The top of the page is a wide landscape of green rolling hills in hazy sunrise light, melted into the pale page at top and bottom, under a heavy black headline, with two large boulders in the foreground and a Mac screen mock-up rising between them. The landscape is a six-second looping video in which almost everything stays still; hovering a boulder makes moss spread over it where the pointer passes.",
      "note": "Make a scene a living picture rather than a video: most of it stays perfectly still — often the parts further away — while only the few things that would really move in that place move on their own, small and natural, with quiet gaps between. Because so little moves, you notice each movement a moment late, so the picture feels alive rather than like a film playing. Here it is a still hillside where only the near grass sways, a puff of mist drifts across the foot of a hill, and once a loop a bird flies in towards you; soft fades at top and bottom melt the scene into the page, so it has no frame.",
      "founder_note": "home and hero pages could have a tiny bit of animation to make it feel alive. Maybe wind gently rustling elements, a bird flying across the sky, or the manta logo swimming.",
      "keywords": [
        "photographic"
      ],
      "mood": [
        "confident",
        "plain"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://dock.cool",
      "still": "site-dock.jpg",
      "motion": {
        "kinds": [
          "ambient",
          "pointer"
        ],
        "trigger": "autoplay loop while the hero is in view and the tab visible (IntersectionObserver); nothing is scrolled or hovered",
        "range": "hero only: a 1440×800px video band starting 150px from the page top, object-fit cover, blended into the page colour by a 454px top and a 350px bottom gradient; the same video plays again behind the footer; no scroll link",
        "property": "pre-rendered footage (H.264 1280×720, scene-optimized.mp4; below 810px a 960×540 scene-mobile.mp4 with the same content); the page itself animates nothing in the scene",
        "from_to": "camera locked (phase-correlation shift 0px across the loop); sky and far hills static (mean frame difference ≤ 3.6/255, compression noise); near-slope grass (lower left) sways continuously; a mist puff forms at the left foot of the middle hill ~1.5–2 s, drifts right and thins by ~5.5 s (mean difference up to 22/255 there); one dark bird of prey enters left at ~2.5 s (x≈240, y≈376 of 1280×720), climbs to y≈290 and exits right at 6.0 s, its size growing ~15× and its speed rising from ~50 to ~800 px/s as it flies towards the viewer",
        "duration": "6.03 s loop; the video fades in over 1 s (cubic-bezier(0.16, 1, 0.3, 1)) on load",
        "easing": "none declared: natural motion in the footage; the loop seam cuts the bird at the right edge, then ~2.5 s of empty sky",
        "purpose": "delight",
        "purpose_note": "a still landscape with a few living parts — grass swaying, mist drifting, one bird crossing — so the page feels alive without playing like a film",
        "band": "marketing",
        "reduced": "prefers-reduced-motion: reduce (also prefers-reduced-data, Save-Data, or a 2g/3g connection) pauses the video and shows the still poster (data-cd-media-mode=static)",
        "evidence": "OBSERVED",
        "capture": "site-dock.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "For the home and destination heroes: keep most of the illustrated scene still — usually the parts further away — and let two or three things that would really move there move on their own: grass or palm fronds stirring, a bird crossing now and then, the manta swimming along inside the ink wave band (§8) — with long quiet gaps between. The brand sheet's motion rules (§10) only cover hover and press, so a small ambient loop nobody triggers needs its own line there, and it should stop when a visitor has asked for reduced motion, as this site does.",
          "sheet_section": "§10"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The kind of video Mark likes, made calm: behind the homepage, a mostly still picture of real infrastructure (a bridge, a dam, a viaduct) where only water, cloud or a far vehicle moves, with long quiet gaps, so the page feels alive without playing like a film. A short looping clip of this kind is Kling 3.0's job (brand sheet §7). Not the app-store chrome: the heavy black headline, the black download buttons and the screen mock-up between boulders sell a product, not a person.",
          "sheet_section": "§7"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A living landscape hero is decoration on a marketing page; this app has no hero and every visual difference marks state, rank or a warning (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-izanami",
      "title": "Misty forest darkens and dissolves into a glass pavilion as you scroll",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "page-layout"
      ],
      "description": "Home page of Izanami, a company built around Japanese ideas of harmony, with a school, a craft line and retreats, and offices in Dubai and Tokyo. It opens on a full-screen photo of a misty pine forest with one line, 'Remember who you are', a logo top left, a language switch and menu top right, and two live clocks (Dubai and Tokyo) along the bottom. Scrolling down, the forest dims to near-black and a photo of a glass pavilion in a misty garden comes up out of the dark; the same fade to dark later carries the pavilion into a dark list of the three projects.",
      "note": "Move from one scene to the next so gradually that there is never a moment when one picture replaces another: the first scene barely moves and fades out in place while the next is already waiting underneath, and the two are chosen or drawn to share a colour where they overlap, so for a moment you see both at once. Nothing slides over the top and there is no edge — one setting simply turns into the other, which feels natural rather than like an effect. Here a misty forest dims towards near-black over a glass pavilion whose dark ceiling lines up with the forest's dark lower half, so the trees show faintly through the roof before only the pavilion is left.",
      "founder_note": "the way that the above page fades as you scroll is nice",
      "keywords": [
        "photographic",
        "dark"
      ],
      "mood": [
        "still",
        "reverent"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://izanami-official.com",
      "still": "site-izanami.jpg",
      "motion": {
        "kinds": [
          "scroll"
        ],
        "trigger": "scroll (scrubbed; Lenis smooth scroll at default lerp 0.1 on the wheel), drawn in a three.js r182 WebGL canvas",
        "range": "desktop 1440×900: forest photo (a 1440×1440 square, DOM top 0) fades from scrollY 540 (its bottom at the viewport bottom) to 1440 (its bottom at the viewport top) — u_fadeProgress = clamp(1 − rect.bottom/innerHeight); the pavilion photo (DOM top 3317) is drawn at 0.2× scroll speed so it is on screen from ~y 750; second fade (pavilion → projects list) runs ~y 3900–4700 by the same rule; nothing is pinned",
        "property": "fragment-shader fade of the forest texture to transparent (mix(tex, vec4(0), u_fadeProgress)) over a #0a0801 page and the pavilion plane beneath (forest renderOrder 1 above it); both planes translated at 0.2× scroll (mesh y offset by −0.8·lenis.animatedScroll); two white mist layers (WebP, alpha ≤ 24% / 12%) translated down by 0.5 × their scroll progress, plus a CSS sideways drift",
        "from_to": "forest alpha 1 → 0 across exactly one viewport of scroll (900px); forest and pavilion features move 30px per 150px scrolled (measured); screen luminance (0–255, rows 350–550) 139 at y0 → 9 at y1350 → 70 at y2400 (measured) — dims to near-black, then the pavilion brightens in; mist drifts ~67 px/s sideways (cloudMove 100 s linear, −200% of a 233.75vw-wide image), running only while in view",
        "duration": "scrubbed; title 'Remember who you are' fades out over 500 ms (cubic.out) once scroll passes 5% of the viewport; forest intro on load: 3 s quart.out lens-bulge and red/blue split settling (code, not isolated in capture)",
        "easing": "linear in scroll position, smoothed by Lenis (lerp 0.1)",
        "purpose": "preventing-jarring-change",
        "purpose_note": "one scene fading out in place over the next, both nearly still, through a colour the two photos share where they meet — no edge, nothing sliding over",
        "band": "marketing",
        "reduced": "no prefers-reduced-motion handling: the string appears in neither the JS bundle nor the CSS",
        "evidence": "OBSERVED",
        "capture": "site-izanami.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "For moving between scenes on the home page or a destination page (say, beach to town): let the first picture fade out in place as the visitor scrolls, over the next one already sitting behind it, both moving slowly, and draw the two so they share a colour where they meet — for Manta a sky, sea or sand tone rather than this site's darkness. Because the fade follows the scroll rather than running on a timer, it fits the brand sheet's motion rules (§10).",
          "sheet_section": "§10"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The model for Mark's own idea of a dissolve to the homepage (brand sheet §6): the finished aqueduct fades out in place over a homepage already waiting beneath it, the two sharing a colour where they meet, such as the white or legal-pad ground, so there is never a cut. Not the darkness the fade passes through, and not the two live clocks along the bottom, the same clutter that made MacGeorge's site \"much too busy\".",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Dark, cinematic scene-to-scene fades suit a story page, not a calm light reference tool scanned for one task (§1 tone lines; §6 rule 3).",
          "sheet_section": "§1"
        }
      }
    },
    {
      "id": "site-flyward",
      "title": "Flyward — map-island reveal, coastline section edges, a gold trail drawn by scrolling",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero",
        "page-layout"
      ],
      "description": "Flyward is a travel-management company's home page. It opens on a sunset terrace photo seen through an island-shaped hole in a white page ruled with faint map lines, and scrolling widens the hole until the photo fills the screen. Further down, each section's picture meets the next along a torn, coastline-like edge, and a winding gold line draws itself between four numbered photos as you scroll.",
      "note": "Three ideas that make scrolling feel like travelling. Open on a shape that first reads as a flat pattern or texture, then grow it as you scroll until it becomes a window onto a full scene that makes sense — a small, pleasant surprise. Let sections meet along organic, natural-looking edges instead of straight lines. And draw a path that fills in as you scroll, winding like a trail between the stops on the page rather than running straight down. Here the shape is an island cut out of a white page ruled like a map, the edges are torn like coastlines, and the path is a thin gold trail between four numbered photos — choices that suit a travel company; another site would pick a shape, an edge and a path that fit its own story.",
      "founder_note": "the way scrolling zooms you in, and then the whole scrolling and section transition system is beautiful. Do this with a manta ray on an ink sea scene for my home page? Maybe also in transitioning from cards to hostels' individual pages: the card enlarges and becomes the page. Section borders and transitions could be good for our about and guide pages.\n^ use /scroll-world skill for this (needs Higgsfield MCP)?",
      "keywords": [
        "photographic",
        "organic-curve"
      ],
      "mood": [
        "expensive",
        "wide"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://flyward.com",
      "still": "site-flyward.jpg",
      "motion": {
        "kinds": [
          "scroll"
        ],
        "trigger": "scroll — native page scroll, smoothed by Lenis (lerp 0.1)",
        "range": "island reveal: scroll 0 → ~600px at 1440×900, inside a hero pinned with position: sticky until ~900px while the headline and a second text block scroll up over the photo; gold path: from when the path's top reaches 40% of the viewport to when its bottom reaches 70% (measured y ≈ 2,600 → 4,350); edge images drift as each section passes",
        "property": "width of .hero_mask-inner — a full-screen white SVG with an island-shaped hole (evenodd path) — via Webflow Interactions; scale of two stacked photo layers (sea-and-mountain backdrop, cut-out terrace with the two women) plus translateY on the backdrop; stroke-dashoffset of SVG path #draw-path via GSAP ScrollTrigger (scrub: true, ease: none); translateY on section photos and cream strips whose ragged top edges are baked into the image's transparency (AVIF with alpha), overlapped onto the previous section with negative margins (−12rem to −13rem)",
        "from_to": "hole 100vw → 750vw wide (at 390px phone width it starts already at 300vw and ends at 1200vw, so the island is cropped); photo layers scale 1.2 → 1.0 while the hole grows, then tilt a fraction of a degree (rotateX); path dashoffset 5,246 → 0 — a 5px #D1C2AB stroke 5,246px long, so the line draws about three times faster than the page moves; edge layers e.g. +3rem → −3rem (dark 'Travel designed around you' band), 5rem → 0 (sunset 'Experience you can rely on' section), 3rem → 0 (closing tree-and-pool layer)",
        "duration": "scrubbed to scroll position; the page's hover transitions run 200 ms",
        "easing": "linear to scroll for the path (ease: none); the reveal is scrubbed by Webflow Interactions; Lenis smooths the scroll itself",
        "purpose": "spatial-consistency",
        "purpose_note": "the way scrolling zooms you in, and the whole scrolling and section-transition system — the map-shaped hole that opens into a scene, edges shaped like coastlines rather than straight lines, and a trail drawn between the pictures as you go; a manta gliding into an ink sea could open the home page, a hostel card could grow into that hostel's page, and the section borders would suit the about and guide pages",
        "band": "marketing",
        "reduced": "plays unchanged under prefers-reduced-motion: reduce (tested: the hole still grows and the path still draws)",
        "evidence": "OBSERVED",
        "capture": "site-flyward.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "All three ideas carry, drawn Manta's way: an opening shape that first reads as a pattern and grows into a full scene as you scroll (a manta outline filled with sea texture that opens into the sea, say, or a hostel card that grows into that hostel's page); section edges drawn as a wave or shoreline, like the wave band the hero already ends in, rather than straight lines; and a path that fills in between destinations as you scroll, winding like a route rather than running straight down. Not a long pinned opening, and not in the hero (the big opening section at the top of the home page) until lucmoseley/mantahostels#2989 decides whether a reveal there draws too much attention to itself.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The window that opens as you scroll, drawn from Mark's own mark: the aqueduct's arches as the opening through which a photograph of real infrastructure shows, widening until it fills the screen, which ties the opening animation to the homepage instead of adding another show. Not the torn coastline edges or the gold trail, which tell a travel company's story, and not a long pinned opening that keeps a busy reader from the page (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A scroll-as-journey system of reveals, torn edges and drawn trails is decoration that stands between Luc and the task the page opens on (§6 rules 2 and 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-everswap",
      "title": "EverSwap — flying over a painted peak into the valley behind",
      "collection": "page-is-3d-world",
      "page_parts": [
        "page-layout"
      ],
      "description": "EverSwap's home page is one painted 3D landscape filling the whole screen: sharp green peaks under a blue sky, with the name in large thin serif letters standing in the scene. The page itself never scrolls; the mouse wheel, a finger drag or the arrow keys move a camera along a set route — up over the peak and down into the valley behind it, over rivers seen from above, then across a lake toward a range of peaks — while each part's words fade in and out over the scenery. Five small diamonds on the left edge (along the bottom on a phone) mark the parts.",
      "note": "Move the viewer through the scene instead of moving the page: scrolling carries you around the thing in front to reach what is behind it, as if you were physically there. It feels real rather than like a cheap effect when everything a real journey changes, changes together — near things sweep past faster than far ones and uncover what is behind them, something passes close in front, distant parts go soft in haze, the light shifts as you go, and a slight sway keeps it from feeling like a ride on rails. The other thing worth keeping is the full-page painted art style. Here a camera rises toward a painted peak, the site's 3D name and a bird pass the lens, and the view tilts over the ridge and drops into the valley behind, across one hand-painted landscape that fills the screen edge to edge.",
      "founder_note": "perhaps a too-complicated version of above, but I like the idea of going around a front page object to reach the page physically behind. Also, I like this full-page aesthetic art style for the home page as an option.",
      "keywords": [
        "3d",
        "saturated",
        "painterly"
      ],
      "mood": [
        "dreamlike",
        "showy"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://everswap.com",
      "still": "site-everswap.jpg",
      "motion": {
        "kinds": [
          "scroll",
          "pointer"
        ],
        "trigger": "mouse wheel, touch drag or keyboard (arrow keys ±100px, Page Up/Down one screen) driving a virtual scroll — body overflow is hidden and the document is one screen tall",
        "range": "about 14,800px of virtual scroll across seven sections (hero, Everblade, Evernet, Everyone, Relayers, Pool, Join); continuous with momentum, no snapping; five diamond markers show position",
        "property": "WebGL (three.js, built by Lusion) camera position, rotation, focal length and focus distance, read frame by frame from baked camera animations (SC_01_CAMERA.buf, SC_03_CAMERA.buf) at the scroll ratio; a top-down camera slid across the river map for the middle scene; sky colour, fog, clouds, light trails and water effects keyed to scroll; post-processing depth of field (bokeh) and camera motion blur (0.35); on the DOM, copy fades in with blur, opacity and translate",
        "from_to": "intro: camera dollies in (translateZ −200 → 0, field of view +5° → 0 over the first ~2 s after load); scene 1: from in front of the peak, past the 3D title and a bird on its own flight path, banking over the ridge into the valley, sky #ADD8E6/#6495ED → dimmed #536970/#081733; a lavender flash and blur hand over to scene 2, a straight-down view sliding along painted rivers; a diamond-shaped wipe opens onto purple rippled water, then scene 3's camera path crosses a lake toward the peaks; at the end the view closes into a diamond on dark green",
        "duration": "scroll-paced with momentum (friction 2.1 → 1.9, wheel ease coefficient 12); intro dolly ~1.8 s cubic ease-out",
        "easing": "camera samples are linearly interpolated between baked frames (position lerp, rotation slerp); pointer-look eases at 0.1 per frame with ±0.01 rad reach; Brownian drift position amplitude 0.5 at 0.15 Hz, rotation 0.003 at 0.3 Hz",
        "purpose": "spatial-consistency",
        "purpose_note": "going around the front-page object to reach the page physically behind it, done as a real camera moving through real depth — probably too complicated as built, but the painted full-page scenery could be a home-page look on its own",
        "band": "marketing",
        "reduced": "no prefers-reduced-motion check found in the site's script or stylesheet, so the flight presumably plays unchanged (INFERRED from code)",
        "evidence": "OBSERVED",
        "capture": "site-everswap.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow what makes the movement feel physical, in a lighter form: as you scroll, near shapes slide past faster than far ones, something passes close in front, and far hills soften into haze — so the home page feels like moving into a place rather than sliding a picture up the screen. Also the painted full-page scenery as a home-page look to trial, which you named as an option (lucmoseley/mantahostels#3059). Not the full 3D camera flight, which you called perhaps too complicated, and not taking over the scroll wheel, which clashes with the brand sheet's rule that motion never announces itself (§10).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The one move worth keeping is going through the thing in front to reach what lies behind it: a short film that starts on the built logo and glides through one of the aqueduct's arches onto the homepage, a camera-glide job for Seedance, which can start exactly on the logo (brand sheet §7). Not the scroll wheel taken over for a 3D flight, the painted fantasy peaks or the crypto \"Launch App\" button: a reader judging Mark in a few minutes should never have to ride anything.",
          "sheet_section": "§7"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A painted full-screen 3D camera flight is pure spectacle; the app's pages carry only differences that matter to the task (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-khufus",
      "title": "Khufu's — a living, dust-hazed desert scene that melts into the page",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A restaurant site at the Giza pyramids. Past its opening text screen, the home page is a full-screen film, looping every 10 seconds, of the pyramids in a sandstorm haze, with a camel and its handler walking slowly across a dune beneath a large line of thin capitals. The film's lower third melts into a flat sand colour that the next section carries on; further down, the background drifts from sand to white, and then from white to dark brown as you scroll through the closing section.",
      "note": "Make a scene feel faded and almost dreamlike with haze that is alive: dust, mist or cloud drifting slowly through a mostly still picture, colours kept pale with no true darks, and the bottom of the scene fading into the page's own background colour so it has no edge. If the scene is a short loop, restart it at its quietest, haziest moment so the jump never shows. Here it is a 10-second film of the pyramids in drifting sandstorm dust, with a camel and its handler slowly swallowed by it, under a faint warm veil that melts into the sand colour of the next section — and the page keeps fading after it, sand to white to dark brown as you scroll.",
      "founder_note": "great fade on the home page (after you get past the intro)",
      "keywords": [
        "photographic"
      ],
      "mood": [
        "ceremonial",
        "warm"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://khufus.com",
      "still": "site-khufus.jpg",
      "motion": {
        "kinds": [
          "ambient",
          "scroll",
          "entrance"
        ],
        "trigger": "none for the film — it autoplays muted and loops from page load; the headline lines rise in once the opening screen ends or is skipped (a 4 s fallback when it never showed)",
        "range": "the first screen (0–900 px at 1440×900); the film scrolls away with the page, no scroll-linked change to it. Separately, the closing section (#khCtaReveal, 2160 px tall with a 900 px sticky panel) maps scroll progress to its background colour",
        "property": "video frames (the haze and the walk are in the footage); a static overlay on the film; transform and opacity on the headline lines; background-color on the closing section's sticky panel",
        "from_to": "Film: 10.04 s H.264 loop, 1788×1156, object-fit: cover, no CSS filter. Camel and handler travel ≈120 px right at 1440 w (≈12 px/s) while the dust veils them (dark-pixel count falls ≈85% over ≈6.5 s); the loop cuts back ≈145 px with them at their faintest; horizon haze brightens and dims by ≈1–2% luminance; film luminance p1 107 / p50 197 / p99 234 (no darks), mean saturation 0.24. Overlay: ::before linear-gradient(rgba(155,124,103,.18) 67%, #DAB79F 100%) — an 18% warm-brown veil over the top two-thirds ramping to solid #DAB79F, exactly the next section's background (bottom row renders rgb(218,183,159)). Next section after that: linear-gradient(#DAB79F 10%, #fff 100%) over 834 px. Closing section: #ffffff → #1e120c, text rgb(61,41,28) → #fff, inner scale 0.94 → 1.04. Headline: translate3d(0,115%,0) rotateZ(.9deg), opacity 0 → none, 1",
        "duration": "film loop 10.04 s; headline 820 ms per line with 70 ms and 200 ms delays; Elementor's stylesheet declares a 1 s opacity transition on the video layer when it finishes loading (read in the CSS, not isolated on screen)",
        "easing": "film: none (baked into footage); headline cubic-bezier(.18,1,.25,1); closing section: scroll progress smoothed 10% per frame (eased += (p − eased) × 0.10) then an ease-in-out quad",
        "purpose": "delight",
        "purpose_note": "the whole faded feel of everything, with moving clouds/mist/fade that gives an almost ethereal feel",
        "band": "marketing",
        "reduced": "the film keeps playing under prefers-reduced-motion: reduce (emulated in Chrome: currentTime advanced 1.19 → 3.21 s over 2 s); only the headline lands finished (opacity 1, transform none, animation none)",
        "evidence": "OBSERVED",
        "capture": "site-khufus.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take the faded, living haze for background art and the opening of destination pages: a mostly still scene with mist, cloud or spray drifting slowly through it, colours kept pale, and the lower edge melting into the page's own sand instead of stopping at a line — close to your own wish that background art sit behind a haze of the sand colour. If it loops, restart at the haziest moment so the join never shows. Not on the home page's opening, which the brand sheet sets as a saturated turquoise ground (§2). Worth trying in the background-art trials (lucmoseley/mantahostels#3059); a moving scene needs a still version for people who turn motion off, which Khufu's lacks.",
          "sheet_section": "§10"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The pale, living haze is the calm kind of video Mark likes: a mostly still film of real infrastructure in morning mist (a reservoir, a viaduct), colours kept pale, its lower edge melting into the page's own ground so it has no frame. Not the luxury-restaurant manner, the thin spaced capitals and the \"ceremonial\" polish, which is the polished, reserved voice Mark rejects (brand sheet §5); and unlike Khufu's, the film stops for visitors who turn motion off.",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A hazy, dreamlike hero film in sand tones is mood decoration off the one blue palette (§2) and before the task (§6 rule 2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-eaglesnest",
      "title": "Eagle's Nest — footer links step aside for a growing dot",
      "collection": "monumental-editorial",
      "page_parts": [
        "footer"
      ],
      "description": "The footer of a concept site for a yoga and dance retreat on Lake Atitlán, Guatemala: a deep bottle-green panel with the address top left, a column of eight menu links in a large serif in the middle, social links top right, and \"EAGLE'S NEST\" across the full width at the bottom in cream. Pointing at a menu link grows a small cream dot at its left while the word slides a short way right to make room; the social links and the credit only dim slightly. As you scroll into it, the footer stays still and the cream page above slides up off it.",
      "note": "Make a link physically make room when you point at it: a small mark grows in at the start of the line and the word slides aside to clear space for it, both together on a fast-then-settling curve, and both slide back when you leave. Because the word keeps its shape and only moves, it feels like an object being nudged rather than text being restyled; keeping everything around it quiet lets that one movement read clearly. Here, in a dark green footer, a cream dot grows beside each menu word while the word steps right by about a letter's width, mostly there within a sixth of a second.",
      "founder_note": "great footer interactions",
      "keywords": [
        "dark"
      ],
      "mood": [
        "grown-up",
        "earthy"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://eaglesnest.sergesyutkin.com",
      "still": "site-eaglesnest.png",
      "motion": {
        "kinds": [
          "pointer"
        ],
        "trigger": "pointer enter and leave on a footer menu item (a.footer_menu_item) — pure CSS :hover from an embedded style block; no Webflow interaction or script targets the footer",
        "range": "no range for the hover — a two-state change. The footer's arrival is scroll-driven by layout alone: .section_footer { position: sticky; bottom: 0; min-height: 100vh; z-index: 2 } inside .footer_wrapper { margin-top: -100vh } after a 100vh .spacer, so the footer holds still while the section above scrolls off it",
        "property": "transform (scale) and opacity on .footer_menu_dot_wrap; transform (translateX) on .menu_link; opacity on .menu_link.social and the credit link",
        "from_to": "dot: scale(0), opacity 0 → scale(1), opacity 1, growing from its centre — a 0.75vw circle (10.8 px at 1440 w), #fffae7, absolutely positioned at the item's left edge, vertically centred on the word, where the first letter sits at rest. Label: translate(0) → translate(1.5vw, 0) = 21.6 px at 1440 w; the box stays 165 px wide with identical glyphs (PP Pangaia 38 px). Social links and credit: opacity 1 → 0.7. Address, wordmark (PP Pangaia 216 px) and the other menu items: unchanged",
        "duration": "500 ms on both dot and label, in and out (symmetric); measured ≈90% complete at ≈140 ms and settled by ≈450 ms, dot and label in lockstep; 200 ms on the social dim",
        "easing": "cubic-bezier(.19, 1, .22, 1) (expo-out) on dot and label; ease on the social dim",
        "purpose": "feedback",
        "purpose_note": "the footer interactions: the word moving aside to make way for the growing dot",
        "band": "ui",
        "reduced": "plays unchanged under prefers-reduced-motion: reduce — the site has no reduced-motion rule; with reduce emulated the transition was caught mid-way ≈60 ms after hover in two runs (dot scale 0.48 and 0.60)",
        "evidence": "OBSERVED",
        "capture": "site-eaglesnest.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Manta's footer sits on the ink night ground (brand sheet §2), so this maps straight across: a footer link can answer the pointer with a small turquoise or amber dot growing in while the word steps aside, on top of the underline the night pattern gives links. The brand sheet's hover rule is a tint or lightening of a ground (§10), so this adds to that rule rather than following it. Run it at the standard 180 ms on the §10 curve, which feels about as fast as Eagle's Nest's 500 ms because that curve does almost all its work in the first 150 ms. It needs a mouse, so phones simply don't get it.",
          "sheet_section": "§10"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A quiet hover for the few menu links a brochure site has: a small dot grows in and the word steps aside, kept short, with nothing else on the page moving. Not the name set huge across the whole footer: that makes the business the brand, where Mark wants himself to be (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take only the small mark that grows beside a list item, as the shell bar's sign of which page Luc is on (§1 shell task 3), in `primary` on the light bar; cut the dark green ground, cream ink and display serif (§2, §3) and the word-nudge on hover, since a difference must mark state, not play (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-growon",
      "title": "GROWON — a home-screen desk scene you play with; the record player plays music",
      "collection": "page-is-3d-world",
      "page_parts": [
        "hero"
      ],
      "description": "A Korean web studio's home page that is one 3D scene of a desk floating on a dusky blue background: a monitor, a record player, a mug, a notebook and pencil, a leather office chair, a potted plant and a floor lamp. While it loads (\"Setting the scene…\") the objects drop onto the desk one after another. The page does not scroll: a two-line headline sits bottom left, a sound button top left and a menu top right, and every object in the scene reacts when you point at it or click it.",
      "note": "Make the home-page picture something to play with: the objects people would naturally reach for answer when you point at them or click them, with a small movement or a sound, so the picture feels like a little real place rather than a flat image — and one object can switch the page's music on and off. Pick those objects with care: if everything reacted, the scene would feel cluttered and confusing. Here it is a 3D desk scene where every object reacts: the record player's arm swings onto the record and a song fades in, the lamp switches the room to night, the chair swivels, the pencil rolls off the desk, the whole scene leans slightly toward the mouse, and some objects double as the menu.",
      "founder_note": "long-term road map item to let you interact with art in the home screen. Maybe even copy the idea to click the art of a music-related item and site starts background music",
      "keywords": [
        "3d",
        "night"
      ],
      "mood": [
        "nocturnal",
        "crafted"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://growon.kr",
      "still": "site-growon.jpg",
      "motion": {
        "kinds": [
          "pointer",
          "entrance"
        ],
        "trigger": "the pointer — its position turns the scene, hovering an object lifts it, clicking an object sets off that object's reaction; page load drops the objects in",
        "range": "no scroll link — the page does not scroll (a 2 px scroll trap stops overscroll)",
        "property": "scene rotation around the vertical axis (up to ±10° with the cursor's x) and camera tilt (up to ±5° with its y); per object: small lift on hover, a TV-static glow on the monitor and a lifting cover on the notebook on hover; on click the chair's tilt, the plant's sway, the tonearm's swing (−25°) and the record's spin, the room's light levels (lamp), the pencil's roll/fall/jump, the camera's position (monitor, notebook, mug)",
        "from_to": "objects fall from above and settle with a small overshoot; the scene leans toward the cursor; tonearm rest → on the record, then the record spins up and the song loops; lamp: daylight → dark room with a warm lamp pool, and back; pencil: desk → floor → back on the desk",
        "duration": "drop-in 800 ms per object, 120 ms apart; chair rock and plant sway 700 ms; pencil jump 650 ms; camera glide into a menu panel 400 ms; music fade-out 500 ms; the lean, hover lift, lamp and tonearm ease a fixed share of the way each frame rather than over a set time",
        "easing": "back-out overshoot on the drop-in; per-frame smoothing on the lean, lift, lamp and tonearm; a power-2.6 curve on the camera glide",
        "purpose": "delight",
        "purpose_note": "the home-screen art as something you can play with — the record player starts the music",
        "band": "marketing",
        "reduced": "read from the code, not seen: under reduced motion the drop-in, lean, hover lift and chair/plant wobble are skipped and the camera, lamp and tonearm jump straight to their end state; sounds and music still play",
        "evidence": "OBSERVED",
        "capture": "site-growon.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "The idea, not the look: make the home-page art something you can poke. Only the few objects people would naturally reach for answer a click, with a small movement or sound, while the rest stay still so the scene never feels cluttered or confusing; and one music-related object (a ukulele, a beach speaker, a radio) can start and stop soft background music, off until clicked. Keep each answer short and plain per the brand's motion rules (brand sheet §10: quick, no bounce), so not GROWON's bouncing drop-in or springing pencil; and drawn in Manta's own illustration style rather than realistic 3D on a dark ground. A later roadmap item, as you said.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A 3D desk toy that plays music on click is bespoke software, which a brochure site Angélique must keep up rules out (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A dark 3D desk scene to play with, with sound, is a toy; the app is calm, light and ordered for one task (§1 tone lines; §6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-kellywallace",
      "title": "Kelly Wallace — grainy crayon travel drawings that float without frames",
      "collection": "illustrated-storybook",
      "page_parts": [
        "page-layout"
      ],
      "description": "A travel illustrator's website: a speckled, oatmeal-paper background with sage-green bands and photos of her studio and travels. Her own drawings sit through the page as small unframed pictures — a mountain valley above the opening headline, a rock arch above \"Welcome to Basecamp\", a pair of rolled patterned rugs, a mud-brick town, a world map in the footer, and a large copy of the valley set in the pale sky of a rug-market photo — with framed city prints (Bangkok, Antalya, Cape Town, Paris) in a shop row. The drawings themselves never move.",
      "note": "Artwork with a handmade, travel-journal feel: pictures built from soft, grainy crayon-like strokes with no black outlines, in warm earthy colours, and never boxed in — each drawing trails off at its edges so it floats on the page. The colour and the grain do the drawing, and it feels calm and personal without moving at all. Here the drawings are travel scenes — a mountain valley, a rock arch, rolled rugs, a mud-brick town — set on a speckled, paper-like page and in the pale sky of a photo.",
      "founder_note": "has a great feel to the artwork",
      "keywords": [
        "hand-lettered",
        "pastel",
        "grain"
      ],
      "mood": [
        "handmade",
        "warm"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://kellywallacecreative.com",
      "still": "site-kellywallace.jpg",
      "motion": {
        "kinds": [],
        "trigger": "none on the artwork — the drawings are still images; the site's entrance animations fire when some headings and one photo scroll into view",
        "range": "no scrub — each entrance fires once; the drawings and photos scroll together with no parallax",
        "property": "opacity and transform (fold, float, tilt, grow, shutter, arc, glide) on eight text blocks and one photo — none on a drawing",
        "from_to": "headings such as \"Welcome to Basecamp\", \"Hi, I'm Kelly!\" and \"new travel companion\" fade, fold or tilt into place; the portrait photo floats in",
        "duration": "840–1200 ms",
        "easing": "cubic-bezier(0.25, 0.46, 0.45, 0.94) and similar per animation",
        "purpose": "delight",
        "purpose_note": "the motion is not what he liked; the artwork itself is still",
        "band": "marketing",
        "reduced": "the entrance animations sit inside a prefers-reduced-motion: no-preference rule, so they do not run",
        "evidence": "OBSERVED",
        "capture": "site-kellywallace.webm"
      },
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "The handling, not her palette: drawings made of soft grainy strokes with no outlines, whose edges trail off into the sand page instead of sitting in a box — close to your own wish that background art feel behind a haze of the sand colour and use a slight paint texture. A strong candidate for the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A handmade ground that suits the legal pad, one of the four grounds Mark floated: a speckled paper page on which drawings sit unframed and trail off at their edges, so the aqueduct could look sketched straight onto the pad rather than placed on it (brand sheet §2). Not her handwritten and typewriter lettering or her warm craft palette, which read as an illustrator's shop, not an advisor's.",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Handmade crayon travel drawings and a script face are decoration off the one blue palette and Source Sans 3 (§2, §3; §6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "site-makemepulse",
      "title": "Nomadic Tribe — a narrated journey where each place flows into the next",
      "collection": "page-is-3d-world",
      "page_parts": [
        "page-layout"
      ],
      "description": "An interactive new-year story by the studio makemepulse (2019). A narrator tells how a tribe leaves the island it tended for a year, says goodbye at a waterfall, flies across the ocean at night on the backs of giant birds, and lands at dawn on a bare sandy island where the first flower blooms. It plays in four full-screen illustrated 3D scenes inside a drawn frame, with spoken narration and subtitles, background sound for each place and music; each scene asks one small action before a Next button appears, and the page never scrolls.",
      "note": "A feel built from travelling rather than from the drawing style: move between places by passing through something from the scene itself instead of cutting, let sound carry half the atmosphere, and go at a slow, one-thing-at-a-time pace where each place asks one small, clearly named action. Moving the mouse shifts the view a little, so each place feels like somewhere you are standing. Here it is a four-chapter story: the camera tips into a bush, rolling clouds or a sand dune to reach the next place, a narrator and the sounds of each place play, the music adds a layer each chapter, and the cursor names the one gesture — Drag, Click or Hold.",
      "founder_note": "has a great feel even if the art style isn't mine",
      "keywords": [
        "3d"
      ],
      "mood": [
        "hushed",
        "illustrated"
      ],
      "origin": "third-party",
      "source": "founder's note of ten sites",
      "licence": "live site — capture private",
      "added": "2026-09-05",
      "url": "https://2019.makemepulse.com",
      "still": "site-makemepulse.jpg",
      "motion": {
        "kinds": [
          "scene",
          "pointer"
        ],
        "trigger": "a click on the title disc opens it; in each scene one gesture (drag, click, or a 2.5 s hold) unlocks a Next button, and Next starts the move to the next scene; the pointer's position pans the view throughout",
        "range": "no scroll link — the page does not scroll",
        "property": "WebGL camera: a 20-unit vertical move through a drawn transition layer (bushes, clouds, clouds and sand) that hides the scene swap at the midpoint; camera rotation following the pointer; on the landing, a canvas-drawn disc's radius, the title's scale and position, and the frame panels' translateX",
        "from_to": "garden → (bushes) → waterfall and crystals → (clouds roll down) → night flight over the ocean → (clouds, then a sand dune) → dawn beach → ending card; on the landing, a cream disc on slate blue grows to fill the screen, the title drops to the bottom and the frame panels slide in from both sides",
        "duration": "1.75 s per scene change; landing disc 0.9 s, frame panels 1 s each, 0.15 s apart; the flight counts as done after a 2.5 s hold",
        "easing": "Power3.easeInOut on scene changes; Power4.easeIn on the disc; a custom fast-out curve on the frame panels",
        "purpose": "delight",
        "purpose_note": "the feel of the whole piece — travelling from place to place with sound and a slow pace — not its drawing style",
        "band": "marketing",
        "reduced": "no prefers-reduced-motion handling in main.js or main.css, so the motion plays unchanged",
        "evidence": "OBSERVED",
        "capture": "site-makemepulse.webm"
      },
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "The journey feel, not the drawing style: moving between places by passing through something drawn from the place itself — a wave, rice-field grass, cloud off a volcano — instead of a cut; and a quiet, optional sound layer of the place, off until the visitor turns it on. The brand's motion rule (brand sheet §10: quick, never announces itself) covers the working area; a scene-scale transition would belong only in the hero/marketing zone (§2), and never gate the search behind a gesture or a narrated wait (§1: energy never costs a search).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A narrated story that makes the reader drag, click or hold before it lets them on is a wait and a piece of bespoke software, where a brochure site gives a busy reader Mark at once (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A narrated, sound-led, one-place-at-a-time illustrated journey is the opposite of a page Luc scans for one task and leaves (§1 how he uses it; §6 rule 2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "algarve",
      "title": "Pink cliffs fading into cream haze above a sand-coloured beach",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "art-only"
      ],
      "description": "A painted cove seen from above: striped rose-pink cliffs with a pine on top, a rock stack beyond, a turquoise wave curling onto a wide pale beach, and one small figure carrying a green surfboard. The paint is dry and grainy (streaky on the cliffs and sea, speckled on the sand) and there are almost no drawn lines. The sky runs from pale blue at the top to an almost white pink at the horizon.",
      "note": "Let art live in the page it sits on: keep almost the whole picture in the page's own pale background colour, repeat far shapes in paler and paler versions until the farthest is nearly that colour, and let shapes thin out at their base so they melt into the ground instead of ending at a hard edge. Texture can then do the work of lines. Here pink cliffs step back into cream haze above a beach that is simply sand-coloured space, painted in dry, streaky strokes with no outlines inside the shapes — and the beach-and-surfer subject is itself one of the feelings Manta should give off.",
      "keywords": [
        "organic-curve",
        "grain",
        "pastel",
        "seascape"
      ],
      "mood": [
        "still",
        "warm",
        "spacious"
      ],
      "vocabulary": [
        "dry-brush gouache texture",
        "speckled paper grain",
        "collage-cut flat shapes",
        "atmospheric perspective toward cream",
        "base fade / low mist",
        "sand-keyed palette",
        "high vantage point",
        "layered cliff strata",
        "sweeping shoreline curve",
        "lone figure for scale",
        "portrait crop"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "algarve.jpg",
      "image_recipe": "A cove seen from above in dry, grainy gouache with a collage feel: rose-pink cliffs with horizontal dry-brush strata and an umbrella pine on the ridge, a second paler cliff and a rock stack behind it, each further shape repeated in a paler pink until the far headland is nearly cream (#F5E6E7); the stack fades to cream at its base as if low sea mist sat on the water; a broad turquoise wave with streaky brush texture and white foam curling onto a wide speckled pale-sand beach (#EADBCA–#E0CEAF) that fills the lower half; one small figure carrying a patterned green surfboard; sky pale blue (#C7E3E4) at top fading to near-white pink (#F6F1F1) at the horizon; no outlines on the landscape, no text.",
      "composition": "Portrait crop from a high vantage: cliffs fill the upper left, the wave curves from right-centre to bottom-right, and the lone figure walks the lower left on open sand; the pale sky at top right and the broad beach at lower left stay clear for text.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the fade-to-sand: a picture that already sits almost entirely in the page's own pale sand, its far shapes fading into it and thinning out at their base, so it seems to rise out of the page rather than sit on it. The beach-and-surf subject is on-message too, one of the feelings Manta should give off. The dry, streaky paint texture is worth trying in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A painted holiday beach with a surfer says leisure travel, and the site's pictures are to be refreshed from Mark's own, possibly his LinkedIn posts, not from holiday art (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only painted scene; the app carries no illustration, since every visual difference marks a task difference (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "cambodia",
      "title": "Temple face at dawn, jungle palms fading step by step into sky",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "A carved stone face tower of the kind found at Angkor fills the centre-left against an apricot dawn sky with a pale sun disc. A broadleaf tree with a red trunk stands on the left; on the right, palms and jungle recede in paler and paler layers into a misty grey-green, with a few small white birds. The stone is painted in flat lit and shadow shapes, with dark cut lines for block joints and carvings.",
      "note": "Name a place with one landmark's outline and build everything else from silhouettes that step back into the air: each layer further away is paler and closer to the sky colour, so a few simple shapes give real depth. Let the light do the romancing — warm at the top, cool at the bottom, with the landmark catching both. Here a carved temple face tower says 'Angkor' from across a room, while palms and jungle beside it fade step by step into a misty dawn.",
      "keywords": [
        "flat-vector",
        "dawn",
        "tropical"
      ],
      "mood": [
        "reverent",
        "hazy",
        "warm"
      ],
      "vocabulary": [
        "flat vector planes",
        "faceted stone shading",
        "warm-cool colour split",
        "gradient dawn sky",
        "pale sun disc",
        "atmospheric mist layer",
        "silhouetted palms",
        "vintage travel poster"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "cambodia.jpg",
      "image_recipe": "A carved stone face tower (Angkor style) at dawn in a painted travel-poster style: stone built from flat lit planes (peach at the sunlit crown, #D2B585) and hard dark shadow shapes, cooling to blue-grey at the base (#808B77); apricot sky (#F5C78E) fading to misty grey-green near the ground (#A2B6AD) with a pale sun disc top right; left, a broadleaf tree with a red trunk and dappled canopy; right, receding silhouette layers — a large palm, a dark teal jungle hill, a smaller paler palm, then a cloud-shaped canopy nearly the sky colour (#ADBBA8) — with a few white birds; no text.",
      "composition": "Near-square crop with the face tower filling the centre-left from the bottom edge almost to the top; the sun disc sits top right in the only open sky; the right third holds the receding palm and jungle layers that fade into mist; the bottom is carved stone steps with a small seated figure, not mist.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the jungle and the landmark together: palms and forest as plain silhouettes that pale step by step into the sky suit Indonesian jungle and temple scenes, and one landmark, such as a Balinese temple gate, names the place. Try the landmark both ways, as an outline alone and with its carved detail: how much detail background art can carry is for the trials to show, and so is the sky fading from one colour into another (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A tourist poster of a temple face at dawn; the only landmark this site names is its own aqueduct, and Mark's pictures are to come from his own work (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only travel-poster scene; nothing on a functional reference page is decoration (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "dribbble1",
      "title": "Pink stag drawn without a single line, shaped by grainy shading",
      "collection": "mascot-illustration",
      "page_parts": [
        "art-only"
      ],
      "description": "A pale pink stag stretched upward with its head thrown back and its legs trailing, as if mid-leap, over a fan of spiky teal and mint leaves around a dark teal disc, on plain white. The stag has no outlines: its body is shaped by soft, speckled shading from pale pink to coral, and the eye is only a faint pink mark.",
      "note": "A creature, or any iconic subject, can read at a glance with no drawn lines at all: its outline plus soft shading, from light to shadow through a fine grain, does all the work, and the grain adds a faint paint texture for free. Setting the smooth body against spiky shapes makes it feel softer still. Here it is a pink stag mid-leap over a fan of spiky teal leaves, with no eye, mouth or leg lines drawn.",
      "keywords": [
        "organic-curve",
        "grain",
        "pastel"
      ],
      "mood": [
        "poised",
        "graceful"
      ],
      "vocabulary": [
        "grain-textured shading",
        "circular foliage burst",
        "angular leaf shapes",
        "teal and blush complementary palette",
        "die-cut silhouette on white",
        "diagonal leaping pose",
        "figure breaking the frame"
      ],
      "origin": "third-party",
      "source": "Dribbble, saved as `dribbble1.jpg` into the founder's `brand_assets` folder; the shot and its author are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "dribbble1.jpg",
      "image_recipe": "A pink deer leaping with its head thrown back, smoothly airbrushed, over a radiating fan of angular dark-teal and mint leaf shapes with a stippled edge, plain white background, no outlines, no text.",
      "composition": "Near-square spot illustration on white: the stag leaps on a diagonal from lower right to upper left across a centred dark-teal disc, with no open background zones, so it sits beside text rather than behind it.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take it as a model for drawing the creatures and landmarks in Manta's art — the manta, and the other animals and scenes a destination calls for: one smooth outline, no inner lines, and form from a soft, grainy shift of tone, so each reads at a glance but stays quiet. Its pale-peach-and-teal pairing is already close to Manta's peach and turquoise. Leave the white ground and the dark disc, which make it a sticker rather than a scene. The grainy shading is worth trying in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A decorative leaping stag is a spot illustration with no place on a site whose one mark is the aqueduct logo (brand sheet §4).",
          "sheet_section": "§4"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only grainy creature illustration with no page to take from (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "jon-juarez-home",
      "title": "Steam rising into a sky of soft, rounded cloud shapes",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "An illustration of a rust-and-ochre geothermal plain with steam vents, a rope-fenced path and a small figure in red holding a staff, seen from behind. Steam from the vents rises into a turquoise sky piled with rounded, scalloped clouds drawn with thin outlines. The ground is busy with mottled colour and outlined pebbles; the sky, which fills nearly half the picture, is far calmer.",
      "note": "Make a calm sky from soft, rounded shapes with no sharp corners, and join sky and ground with one element that turns from one into the other. Keeping the sky's lines hair-thin and close to the sky's colour lets it stay quiet above a busier ground. Here steam leaves the vents with no outline and gains thin outlines as it climbs, until it becomes the lobed clouds; a small figure on the path, back to you, gives the scale and puts you on the walk.",
      "keywords": [
        "ink-line",
        "saturated",
        "dense",
        "organic-curve"
      ],
      "mood": [
        "expansive",
        "eerie",
        "quiet"
      ],
      "vocabulary": [
        "fine contour linework",
        "tinted hairline outlines",
        "mottled watercolour fills",
        "scalloped cumulus lobes",
        "unlined steam merging into outlined cloud",
        "turquoise and rust complementary palette",
        "receding roped path",
        "lone figure for scale",
        "portrait crop"
      ],
      "origin": "third-party",
      "source": "Jon Juarez (illustrator), saved as `jon-juarez-home.jpg`; the page it came from is not recorded.",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "jon-juarez-home.jpg",
      "image_recipe": "A geothermal plain under a towering sky, in fine-line comic illustration: the upper half is a turquoise sky (#78F2F1) of stacked, rounded, scalloped cloud lobes with small bubble circles, outlined in hair-thin darker-teal lines (not black), with faint vertical streaks under the darker cloud bank; steam plumes rise from vents on the ridge as soft pale sage shapes (#B0DFCB) with no outline and gain outlines as they merge into the clouds; below the horizon (about 56% down), a rust, ochre and violet plain with mottled watercolour-like fills, outlined pebbles, turquoise water channels, rope fencing on posts and a small figure in red with a staff, seen from behind on the path; no text.",
      "composition": "Portrait crop with the horizon just below the middle; the upper half is cloud, lighter but line-textured (type needs a scrim), the figure stands dead centre on the path, and the busy rust-and-blue foreground fills the bottom third.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the sky: rounded, lobed cloud and steam shapes for the upper part of a page, and the idea of one element, such as the steam from Bromo's or Ijen's crater, flowing up into the sky. Try the detailed ground and its fine outlines too: how much detail, and how many colours, background art can carry is for the trials to show (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A comic-book fantasy landscape in saturated turquoise and rust, far from the calm site Mark wants for development-bank staff (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only comic landscape; the app has no illustration slot and takes no decoration (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "yosemite",
      "title": "Sunlit valley whose far end dissolves into a sand-coloured glow",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "art-only"
      ],
      "description": "A painted mountain valley with the sun low at its far end: a tall rock spire and cliffs lit warm on the left, a sheer wall in blue-grey shadow on the right, water and trees on the valley floor, and long streaks of peach and grey cloud overhead. It is painted in broad, flat brush strokes with visible edges and no drawn lines.",
      "note": "Make art fade into the page with light: put the brightest, emptiest part of the scene where the content will sit, make that glow the page's own background colour, and let everything grow darker and more detailed only toward the edges. Detail drains away with distance as well as contrast, and the place is romanticised by the glow rather than recorded. Here the sun sits in the gap at the far end of a valley, each cliff lighter and flatter than the last, until the gap is almost exactly a pale sand colour.",
      "keywords": [
        "pastel",
        "dawn",
        "painterly"
      ],
      "mood": [
        "vast",
        "still",
        "golden"
      ],
      "vocabulary": [
        "painterly brushwork",
        "visible brush edges",
        "backlit golden hour",
        "repoussoir framing",
        "atmospheric perspective",
        "peach and slate palette",
        "streaked cloud sky",
        "widescreen crop"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "yosemite.jpg",
      "image_recipe": "A wide mountain valley backlit by a low sun sitting in the gap at its far end, painted in broad, flat, angular brush strokes with visible edges: a tall spire and cliffs on the left lit warm, a sheer wall on the right in cool blue-grey shadow (#3D4449), water and trees on the valley floor, long horizontal peach and grey cloud streaks; cliffs step lighter, warmer and flatter with distance (#615452 → #9C8A82 → #DBAB94 → #FACE9E) until the gap is sand-cream (#FBF5E5) with almost no internal contrast; no outlines, no text.",
      "composition": "Widescreen crop with a low horizon in the bottom quarter; dark cliffs frame both edges, the low sun and brightest haze sit centre-right, and the pale upper-middle sky is the open zone for type.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the glow as a way to make art fade into the page: put the brightest, emptiest part of a scene where the content sits, let that part be the page's own sand, and have the land step darker only toward the edges. The loose painted brushwork is a style to try; your own list names painterly styles (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A romantic painted canyon at sunset is game concept art, not a picture that helps a reader judge Mark, whose images are to come from his own work (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only painted valley; glow-to-background art has no place on pages that open straight on the task (§6 rules 2 and 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "phillip-island",
      "title": "Boardwalk starting at your feet, sky made of flat pink stripes",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "art-only"
      ],
      "description": "A boardwalk with wooden railings starts at the bottom edge and bends through long green grass and pink flowers toward a green-topped headland, a small pinkish beach and a blue sea. The sky is one flat turquoise with flat pink cloud strips that crowd into a solid pink band along the horizon; two small birds fly across it. It is painted as flat colour shapes without outlines.",
      "note": "Three ideas. Start a path at the viewer's feet and bend it away into the scene, so the eye walks in and you feel already on the way. Make a soft, hazy horizon without any blending: flat stripes of a pale colour that get thicker and closer together until they merge into a solid band. And build every surface from visible brush-stroke shapes in flat paint, so the picture feels hand-painted yet stays clean. Repeating one colour near and far ties it together. Here a boardwalk starts at the bottom edge and bends through grass toward the sea, under a flat turquoise sky whose pink cloud strips crowd into a pink band on the horizon; the grass is layered blades in three or four greens and the flowers are single pink dabs.",
      "keywords": [
        "flat-vector",
        "pastel",
        "seascape",
        "organic-curve"
      ],
      "mood": [
        "breezy",
        "welcoming"
      ],
      "vocabulary": [
        "flat-colour landscape",
        "gouache-style flat strokes",
        "leading-line boardwalk",
        "curving path into the scene",
        "stripe-built horizon haze",
        "banded stratus sky",
        "colour echo (pink repeated near and far)",
        "pastel coastal palette",
        "vertical poster format"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "phillip-island.jpg",
      "image_recipe": "A wooden boardwalk with slim railings starting at the bottom edge and bending left then right through long green grass and pink flowers toward a green-topped headland, a small pinkish beach and a mint-to-blue sea; sky one dead-flat turquoise (#9BDEE6) with flat pale-pink cloud strips (#F8DDE2) that thicken and crowd together into a solid pink band on the horizon; the same pink repeated in the boardwalk planks, beach and flowers; two small birds; flat colour shapes with crisp edges, grass as flat stroke shapes in three or four greens, no outlines, no gradients, no text.",
      "composition": "Portrait frame with the horizon at roughly one-third height from the top; the boardwalk enters bottom-centre and leads to a mid-right headland, leaving the banded sky across the top third as the clear text zone.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take all three. The flat-stripe haze gives a soft, hazy horizon with no blending. The path — a walkway or jetty that starts at the viewer and leads toward the destination — suits a page's lower edge, kept simple behind the cards. And the painted finish, every surface built from visible brush-stroke shapes, grass as layered blades and flowers as single dabs, is a clean, hand-painted look worth trying in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A seaside boardwalk travel print in turquoise and pink says holiday, and the site's pictures are to be refreshed from Mark's own (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only flat-paint travel scene; decoration the app's function-first rule excludes (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "mountain-landscape",
      "title": "Blue valley in seven layers, each paler until it meets the sky",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "art-only"
      ],
      "description": "A painted mountain valley in blues: dark conifers and grey boulders at the front, then ridge after ridge in paler blues, up to snowy peaks almost the colour of the pale sky. A waterfall drops from a gap at the centre, where white mist fills the valley, and a thin river winds from it toward the viewer. A patch of bright green meadow at the lower left is the only other colour.",
      "note": "Build depth from many layers of one colour family, each a simple silhouette a step paler than the one in front, until the farthest nearly matches the sky, and let detail drop away with distance too. It shows how many steps of haze a scene needs and how to space them, and one bright point gives the eye somewhere to rest. Here about seven layers of blue run from near-black pines to pale peaks, forest turns to streaks and then to bare slopes, and a misty waterfall at the centre is the bright point.",
      "keywords": [
        "dense",
        "pastel",
        "painterly",
        "monochrome"
      ],
      "mood": [
        "cool",
        "receding",
        "calm"
      ],
      "vocabulary": [
        "atmospheric perspective",
        "stacked depth planes",
        "monochrome blue palette",
        "conifer silhouettes",
        "winding river leading line",
        "soft painted edges",
        "value gradation to horizon"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "mountain-landscape.jpg",
      "image_recipe": "An alpine valley in one blue family built from about seven stacked silhouette layers that go paler toward a flat pale-blue sky (#DBF1FE): near-black conifer spires and grey boulders at the front corners (#082022–#1D3030), ridges at #376C99, #5C94B3, #6AB4D0, a tall right-hand wall #58A1CE, far snow peaks #C1E6FB with white dab highlights; mid-slope forest reduced to vertical paint streaks, far slopes treeless; a waterfall dropping from a misty white gap at the centre, a thin pale river winding from it toward the viewer, one bright green meadow patch lower left; soft painted edges, no outlines, no text.",
      "composition": "Landscape frame with peaks filling the upper half and a V-shaped valley converging at lower centre; the pale sky strip at top-left and the washed-out peaks give the only low-contrast zone for text, and the dark conifer corners frame the bottom.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the layer count and the rule that detail drops with distance; in Manta's scenes the far layers would fade into the sand page rather than a blue sky. Try the soft painted edges, and a version with each layer as one flat shape beside it (lucmoseley/mantahostels#3059). Use the near-black front trees with care behind listings, where your principles put the cards first and suggest exploring low contrast.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "If the aqueduct is built in a setting, the valley an aqueduct crosses can be drawn this way: a few layers of one colour family, each paler than the one in front, until the farthest is almost the page's ground, with the logo's grey arches as the one firm shape before them (brand sheet §6). Not the snowy fantasy peaks, the waterfall or the near-black pines in front, which would fight the arches for the eye.",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only, and its blue haze layers are scenery, not states; the app's blues mark the current item and states only (§2; §6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "normandie",
      "title": "Fisherman poster where shapes melt into the sand and sea",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "art-only"
      ],
      "description": "A poster-style picture of a bearded man in a navy smock, cap and white trousers leaning on a pole in the left foreground; behind him are a pale beach with two boats, two small figures running along the shore, and white chalk cliffs topped by a tiny house. It is built from a few large flat shapes with soft, airbrushed fades and no outlines. There is no horizon line: the sea and sky run together in one blue with soft pale streaks.",
      "note": "Economy and lost edges: build figures and places from a few large shapes, and let neighbouring shapes share colours so their borders disappear — no outline where one thing meets another, not even a horizon line between sea and sky. A few soft, rounded shapes can stand for a whole surface. Here a fisherman's face is two orange shapes and a beard with no eye drawn, his white trousers fade into the pale sand, and rounded pools and one long shadow say 'wet sand' without detail — romantic in the way of an old holiday poster.",
      "keywords": [
        "flat-vector",
        "retro-poster",
        "seascape"
      ],
      "mood": [
        "sturdy",
        "sunlit",
        "nostalgic"
      ],
      "vocabulary": [
        "mid-century travel poster",
        "lost edges",
        "shared-colour shape merging",
        "no horizon line",
        "airbrushed soft fades",
        "flat colour blocking",
        "large cropped foreground figure",
        "rounded tide-pool shapes",
        "navy, orange and sand palette",
        "chalk-cliff backdrop"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "normandie.jpg",
      "image_recipe": "A mid-century travel-poster scene: a bearded man in a navy smock (#1F304F), flat cap and white trousers leaning on a pole in the left foreground, face as two flat orange planes and a navy beard with no eye drawn; behind him a warm pale beach (#FEDEAF) with a white-and-blue boat and an orange rowing boat, two small figures running along the shore, white chalk cliffs with a green top, a thin zigzag path and a tiny house; sea and sky one blue with soft pale streaks and no horizon line; rounded blue tide pools and a long flowing cast shadow on the sand; large flat shapes with soft airbrushed fades where shapes meet (white trousers melting into the sand), no outlines, no text.",
      "composition": "Portrait frame with the figure filling the left half from head to knee; the beach, bathers and cliffs sit small on the right, and the upper-left sky beside the figure's cap is the only open zone for text.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the lost edges and the soft, rounded pool-and-shadow shapes: art that fades into the sand page where it meets it instead of ending at a hard border, with shapes kept to a few large pieces. The airbrushed fades are worth trying (lucmoseley/mantahostels#3059). Behind a results page keep any person small, like the two on the shore: a big foreground figure pulls the eye from the cards.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A nostalgic seaside poster of a fisherman; the person this site shows is Mark himself, in real photographs (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only holiday poster; nothing in it marks a task difference (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "dribbble2",
      "title": "One warm colour family, one temple tower on a dune",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "art-only"
      ],
      "description": "A near-empty desert scene: one smooth dune curving across the lower half, a small stepped temple tower peeking over its ridge, and a pale sun disc in an apricot sky. Everything is in one warm family of sand and apricot tones; the only strong dark is the shaded side of the tower. The dune has a faint paper texture with fine fibres in it, and a sparkle of tiny dots runs along the ridge where the light catches the sand.",
      "note": "A picture calm enough to sit behind a page: nearly everything in one warm colour family, sky and ground so close in brightness it looks seen through haze, and the only strong dark given to the one thing that names the place — one landmark over one simple curve is enough. A faint texture finishes it: a paper grain over everything and a sparkle of fine dots where the light catches an edge. Here a small temple tower peeks over a single dune under an apricot sky, and the sparkle runs along the dune's ridge.",
      "keywords": [
        "flat-vector",
        "grain",
        "monochrome"
      ],
      "mood": [
        "sparse",
        "hot",
        "quiet"
      ],
      "vocabulary": [
        "minimal flat-vector",
        "single dune curve",
        "single warm tonal family",
        "low value contrast",
        "one dark accent on the landmark",
        "rim light",
        "stipple highlight along ridge",
        "paper-fibre texture",
        "pale sun disc with glow",
        "negative space"
      ],
      "origin": "third-party",
      "source": "Dribbble, saved as `dribbble2.jpg` into the founder's `brand_assets` folder; the shot and its author are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "dribbble2.jpg",
      "image_recipe": "A minimal desert scene in one warm tonal family: a smooth sand dune curve across the lower half, a small stepped temple tower just breaking the ridge, its shadowed face the only dark value in the picture and a thin pale rim of light along its sunlit edges, a pale sun disc with a soft glow in the upper right, a flat apricot sky, a faint paper-fibre texture on the dune and a fine stipple sparkle along the ridge line, no outlines, no text.",
      "composition": "Landscape frame with the dune curve rising from left and falling right at roughly mid-height, the tower small at centre on the ridge and the sun top-right; the upper-left sky and the flat dune foreground both stay empty for text.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the low contrast and the single landmark: art in one warm colour family, pale enough to sit behind cards, with one Indonesian landmark (a temple gate or a volcano, say) as the only strong shape. Its apricot sky is warmer and darker than the page sand (sand-page, brand sheet §3), so it would be lightened toward it. The faint paper grain is worth trying in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A calm stage for the opening animation on the muted ground Mark floated (brand sheet §2): nearly everything in one quiet colour family, sky and ground close in brightness, a fine paper grain over all, and the only strong dark given to the aqueduct as it is built. Not the temple tower, the sun disc or the hot apricot: Mark has chosen no colour yet, and the arches are the logo's grey.",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only warm desert picture, off the one blue palette (§2) and decorative (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "dribbble3",
      "title": "River seen from straight above: one boat on a colour fade",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "art-only"
      ],
      "description": "A wooden boat seen from directly overhead, just left of centre in the lower half, with one rower in a conical hat and blue top pushing an oar. The rest is open water, shown only as a smooth fade from gold at the top to olive-green at the bottom, with no ripples drawn. A soft dark shadow of the boat shows under the surface, and a scatter of pale specks spreads from the oar blade.",
      "note": "A quiet, matte style: smooth colour fades softened by a fine grain, with small, cleanly drawn subjects shaded in the same grain, so the whole picture feels soft and calm rather than glossy. It suits looking straight down, where water has no horizon and one fade can fill the picture, given a few small clues — something floating, its soft shadow, a little spray. Here a lone rowing boat, small and off-centre, sits on a gold-to-olive river with a spray of pale specks at the oar.",
      "keywords": [
        "organic-curve",
        "grain"
      ],
      "mood": [
        "solitary",
        "still"
      ],
      "vocabulary": [
        "top-down aerial view",
        "single small subject",
        "vertical colour gradient ground",
        "olive-to-gold palette",
        "stipple spray detail",
        "fine grain texture",
        "negative space"
      ],
      "origin": "third-party",
      "source": "Dribbble, saved as `dribbble3.jpg` into the founder's `brand_assets` folder; the shot and its author are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "dribbble3.jpg",
      "image_recipe": "A wooden sampan seen from directly overhead, just left of centre in the lower half of the frame, one rower in a conical hat and blue top pushing a long oar; the rest of the frame is open water drawn only as a smooth vertical fade from warm gold at the top to olive-green at the bottom, no ripples; a soft, blurred dark shadow of the boat under the surface, offset below it; a small spray of pale speckles where the oar blade meets the water; fine grain, no outlines, no text.",
      "composition": "Landscape frame with the boat set diagonally just left of centre in the lower half; the entire upper half and the right third are unbroken water, clear for text.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the overhead view and the matte, fine-grained style: seen from above, water has no horizon, so a soft colour fade can fill the whole area behind a results list while one small subject names the place — your own example of swimming with manta rays is this picture with a manta gliding under the surface in place of the boat. The grainy fade is worth trying in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A rowing boat on a river is a travel vignette with nothing to say about Mark or his work (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only matte illustration with no page part to take (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "mountains",
      "title": "Soft painted lake scene in muted teal, cream and peach",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A painting of snow peaks behind a still river, dark blue-green pines on the left, a peach-coloured tree on the right, dusty peach and plum-brown scrub on both banks, and a muted teal sky with cream and peach clouds. The brushwork is loose and dabbed with no drawn lines; the peaks are two tones, light and shade, and the far treeline fades into a pale haze.",
      "note": "A soft, loosely painted landscape with every colour turned down, so even cool against warm stays gentle: far shapes fade into pale haze, forms are just light and shade, and no lines are drawn, so it stays calm and romantic rather than busy. Here it is snow peaks over a still river, with deep blue-green pines, peach foliage and a greyed teal sky.",
      "keywords": [
        "saturated",
        "organic-curve",
        "painterly"
      ],
      "mood": [
        "crisp",
        "autumnal",
        "calm"
      ],
      "vocabulary": [
        "loose digital brushwork",
        "painterly landscape",
        "muted teal, cream and peach palette",
        "plum-brown shadows",
        "low saturation throughout",
        "two-tone mountain forms",
        "atmospheric haze in the distance",
        "edge-framing trees",
        "river leading line",
        "billowing cumulus sky"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "mountains.png",
      "image_recipe": "A loosely painted mountain lake scene with every colour muted: two snow peaks in the middle distance painted in two tones (white light, pale blue-grey shade), a still pale aqua river running toward the viewer with a soft vertical light streak and a few horizontal ripple dashes, dark blue-green pines on the left bank, a peach-coloured tree on the right, dusty peach and plum-brown scrub on both banks, a greyed teal sky with large cream and peach cloud masses, the far treeline fading into a pale haze, dabbed brushwork with broken edges, no drawn lines, no text.",
      "composition": "Square frame with snow peaks just below centre, trees framing left and right, and the river running from bottom-centre up to the peaks; the upper third of cloud-filled sky is the only zone for text and would need a scrim given its texture.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Its colours sit close to the brand's own, turned down: the peach almost matches the brand's peach, the pines sit near ink, and the sky is a greyed version of lagoon, so it previews how the palette could look dimmed behind a page. The soft painted style is one to try in the background-art trials; your own list names painterly styles (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A soft autumn lake painting is decor, not a picture of Mark or real infrastructure, and the site's images are to come from his own (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only painted landscape; decoration the app's function-first rule excludes (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "wanderwell2",
      "title": "Desert band whose sky and ground match the page around it",
      "collection": "soft-hazy-landscape",
      "page_parts": [
        "page-layout"
      ],
      "description": "A wide flat-colour desert illustration on the Studio Wanderwell home page (studiowanderwell.com, loaded 29 Sep 2026; the image file is named 'Roadtrip'): a dark green cactus at the left with its shadow, a terracotta dune with a white road running to a half-set apricot sun, a cream sky and a pink foreground. It is a still image placed between two page sections. Its sky is the same cream as the section above it, and its pink foreground the same pink as the section below, where the heading 'What makes us different' begins.",
      "note": "Make an illustration part of the page rather than a picture placed on it: give its top edge the exact colour of the section above and its bottom edge the exact colour of the section below, so as you scroll you pass into the scene and out again without crossing an edge. The picture needn't move; the matched colours do the work. After that, a quiet picture of a journey, a road running off toward the sun, and simple flat shapes in warm colours. Here a desert band between two sections has a cream sky matching the section above, a pink foreground matching the one below, and a white road running off to a setting sun.",
      "keywords": [
        "flat-vector",
        "pastel"
      ],
      "mood": [
        "warm",
        "spare",
        "editorial"
      ],
      "vocabulary": [
        "flat-vector section band",
        "four-colour flat palette",
        "no outlines",
        "long cast shadow",
        "white road leading line",
        "half-risen sun disc",
        "caption below art"
      ],
      "origin": "third-party",
      "source": "Screenshot from the founder's `brand_assets` folder, saved as `wanderwell2.jpg`; the site is inferred as studiowanderwell.com from the wordmark in the shot, not from a recorded URL.",
      "site_url": "https://www.studiowanderwell.com/",
      "licence": "No licence held — a private screenshot kept as a layout reference. Never published or reproduced on a Manta surface.",
      "added": "2026-09-06",
      "file": "wanderwell2.jpg",
      "image_recipe": "A wide flat-vector desert band: a flat cream sky, a half-set apricot sun on the skyline, a terracotta dune with a white road narrowing toward the sun, a thin paler band where the dune meets a flat pink foreground, one dark green cactus at the left with a soft shadow; the sky colour must equal the page section above and the foreground colour the section below, so the band has no visible top or bottom edge; four or five flat colours, no outlines, no text.",
      "composition": "Full-width band 1440×630 on the live page (image 1440×508 natural, object-fit cover), horizon at about 40% height, cactus cropped at the left edge, road cutting diagonally to the right edge; the top quarter is flat cream matching the section above (#F8E7C9) and the bottom third is flat pink matching the section below (#F7CBC0), so both edges disappear. The heading sits in the next section, about 60px below the image, not on the art.",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the join: a scene whose sky is the colour of the section above and whose ground is the colour of the section below, so art can sit between two parts of a page with no frame, border or overlay. For Manta, a scene with a ground of the page sand (sand-page, brand sheet §3) would melt into the working area the same way. The pink and terracotta are theirs, not ours.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A travel studio's cactus-and-dune band in pink and terracotta; the edgeless join it teaches is already covered by the dissolve to the homepage, so nothing here is new for this site (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "An illustrated band joining two sections is decoration on a page that must open on and keep to the task (§6 rules 2 and 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "canyonlands",
      "title": "Canyon seen from the rim, a river winding off into pale distance",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "A canyon seen from high on its edge: striped red rock walls stand at both sides, and a pale blue river winds from the bottom of the picture across an orange valley floor dotted with small blue-green shrubs. The colours fade from deep red and orange close by to pale lilac and blue on the far flat-topped hills, under a blue sky of rounded cream clouds that trail off into thin streaks. There is no text.",
      "note": "Give a picture miles of depth with colour alone: strong, warm colours close by, paler and cooler ones further away. A route winding away from the viewer adds the sense of a trip still ahead, and a bold, sunny travel-poster look makes it feel open and adventurous. Here red canyon walls give way to an orange valley floor and pale lilac hills, and a river starts wide at the bottom edge and narrows as it winds away.",
      "keywords": [
        "flat-vector",
        "retro-poster",
        "saturated",
        "geometric"
      ],
      "mood": [
        "bold",
        "sunbaked",
        "open"
      ],
      "vocabulary": [
        "retro travel poster",
        "atmospheric perspective by colour: saturated warm near, desaturated cool far",
        "overlook viewpoint from the rim",
        "canyon-wall framing at both edges",
        "winding river leading line, widening toward the viewer",
        "terraced strata drawn as contour strokes",
        "scalloped cumulus trailing into streak lines",
        "saturated warm palette",
        "vertical poster format"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "canyonlands.jpg",
      "image_recipe": "A canyon landscape in flat vector poster style: banded red and orange rock walls framing left and right, a winding blue river through a terraced orange floor scattered with small blue-green shrubs, layered purple mesas on the horizon, turquoise sky with flat white cloud shapes, hard edges, no outlines, no text.",
      "composition": "Portrait frame with the horizon at about 40% from the top, rock walls cropping both side edges and the river winding up from bottom-centre; the cloud-banded sky in the top third is the text zone.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "on-brand",
          "take": "Take the depth made from colour: near shapes strong and warm, far shapes paler and cooler, which lets a picture of a volcano or a bay of islands feel huge with only a few colours. It is also the one scene in this group with no building at all, the place told by its landform alone, which is how many guide pages will have to work.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A bold, sunbaked national-park poster is adventure travel, louder than the calm personal site Mark wants (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only bold travel poster, off the one blue palette (§2) and decorative (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "chinagreatwall",
      "title": "Standing on the Great Wall, its warm path winding off ahead",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "A portrait travel print: the Great Wall starts at the bottom edge as a paved walkway and winds right and up past watchtowers with curved red roofs to a far peak, while blue ridges edged with thin pale yellow-green lines fall away on the left under a teal sky and cream clouds. A white margin under the picture carries the words 'CHINA / THE GREAT WALL'.",
      "note": "Put the viewer on the path: start the route at the bottom edge, where you would stand, and let it wind off toward the place, making it the one warm thing in a cooler picture so the eye follows it without trying. Draw layered hills as flat shapes with only the sunlit top edge picked out in a thin pale line, and rock and buildings as bold, crisp poster shapes with a hard split between light and shadow, so they feel solid and dramatic; a neat place name beneath finishes it as a travel print. Here the Great Wall's walkway winds up past red-roofed watchtowers toward a far peak, its bricks drawn as small lit blocks, the cliffs as dark jagged planes with rounded teal tree clumps clinging to them.",
      "keywords": [
        "flat-vector",
        "retro-poster",
        "saturated"
      ],
      "mood": [
        "cinematic",
        "airy"
      ],
      "vocabulary": [
        "retro travel poster",
        "first-person path from the bottom edge",
        "S-curve leading line",
        "warm accent path in a cool field",
        "receding ridge layers with rim-lit crest lines",
        "stylised cumulus trailing into streaks",
        "saturated teal and brick palette",
        "caption plate below image"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "chinagreatwall.jpg",
      "image_recipe": "A travel poster of the Great Wall seen from on the walkway: a warm brick-and-cream paved path starting at the bottom edge centre, winding right and up past crenellated watchtowers with curved red roofs to a far peak; layered blue ridges receding to the left, each with a thin pale yellow-green line along its crest; cream cumulus with mauve shading and trailing streaks in a teal sky; dark maroon rocks with red edges framing both lower corners; warm colour only on the path, towers and rock edges, everything else cool blue and teal; flat vector shapes, no text.",
      "composition": "A portrait poster with the wall rising from bottom-centre to a peak at upper right and valleys receding at left; the sky's upper-left third is the open zone, and the title sits on a white plate below the art.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "on-brand",
          "take": "Take the path at your feet: a guide-page picture that begins on the trail, boardwalk or temple steps and leads off into the place makes the visitor feel already on their way, and a warm path through a cool scene leads the eye with no arrow needed. Take the drawing too: layered hills as flat shapes with one thin lit edge, and rock and buildings, such as temples and cliffs, as bold poster shapes with a hard split of light and shadow.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Though its subject is a great built structure, this is a tourist print with a souvenir caption, and the site's pictures are to be refreshed from Mark's own work (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only travel print; nothing on a reference page is decoration (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "fujiskyline",
      "title": "Red sun, snowy Fuji and a pagoda, like an old worn print",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "A small image (194 by 259 pixels) of a Japanese scene: a big red sun behind the snowy peak of Mount Fuji, a tall tiered pagoda with warmly lit windows on the right, a pine on the left, and red and orange autumn trees along the bottom. A pale band of mist lies between the mountain's foot and the trees. It is all in muted red, ochre and grey-teal on paper that looks worn and scratched, darker at the edges and in the top-right corner.",
      "note": "Tell a place with two or three shapes everyone knows, stacked one behind another, each drawn the way that place would draw it, so even the shapes feel local. An old printed-keepsake finish, faded inks on worn paper, makes it feel like a treasured souvenir. Here Japan is a red sun set right behind a snowy Fuji, echoing the flag, with a pagoda in front, every shape reading as Japanese. The saved image is tiny, so only the overall look carries.",
      "keywords": [
        "retro-poster",
        "grain",
        "engraved",
        "dense"
      ],
      "mood": [
        "antique",
        "still"
      ],
      "vocabulary": [
        "vintage screen-print poster",
        "stacked national icons: sun disc, volcano, pagoda",
        "large red sun disc behind the peak",
        "mist band separating middle ground from foreground",
        "lit windows as warm accents",
        "distressed paper texture, darkened edges",
        "muted brick, ochre and grey-teal palette",
        "ukiyo-e influence"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "fujiskyline.jpg",
      "image_recipe": "A vintage Japanese travel print: a large red sun disc, deeper red at its rim, sitting behind a snow-capped volcanic cone; a tall tiered pagoda at right with warm cream light in its window openings; a pine silhouette at left; a pale mist band across the mountain's foot; dense red and orange autumn foliage filling the bottom third; muted brick red, ochre and grey-teal inks on worn, scratched paper darkened at the edges and top-right corner; no text.",
      "composition": "Portrait frame with the sun disc and peak in the upper-left half and the pagoda rising along the right third; the foliage fills the lower third densely, leaving only the textured sky strip at the top for text.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Take the stacking: two or three shapes anyone recognises for the place, layered front to back and each drawn so it feels unmistakably of that place, which is also your idea that each destination's icon be 'something that represents that destination'. The worn paper and faded inks are worth trying as a texture in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A Japanese travel keepsake in faded red and ochre on scratched paper says holiday souvenir, not an advisor to development-bank staff (brand sheet §1); its worn paper is not one of the grounds Mark floated.",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only worn-print poster with a saturated red sun, against both the function rule and the no-jarring-red rule (§6 rules 3 and 7).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "greece",
      "title": "Clear turquoise channel between sunlit village houses",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "A narrow channel of water between village houses: rocks and cream-and-white houses with orange roof edges on the left, taller sunlit houses with balconies on the right, and two small boats moored along the right-hand rocks. The channel runs back to a small bay with boats and a far shore under a blue mountain. The water fills the lower half, drawn as interlocking flat patches of deep teal, bright aqua and pale mint, mixed with the warm colours of the houses reflected in it.",
      "note": "Draw water with no lines at all: puzzle-like flat patches in several blues and greens, broken by streaks of the colours around it, read as clear, gently rippling water. Seen from low at the water's edge it invites you in, and the whole feels like a hot, bright summer day with water clear enough to jump into. Here it is a channel between sunlit village houses, looking up it to the open bay.",
      "keywords": [
        "flat-vector",
        "saturated",
        "seascape",
        "tropical"
      ],
      "mood": [
        "bright",
        "holiday",
        "calm"
      ],
      "vocabulary": [
        "paint-by-numbers flat shapes",
        "broken reflections as interlocking flat patches",
        "warm sunlit walls with cool blue shadow faces",
        "low water-level viewpoint",
        "channel vanishing point to an open bay",
        "whitewash and terracotta architecture",
        "saturated turquoise water",
        "vertical poster format"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "greece.jpg",
      "image_recipe": "A Mediterranean harbour inlet in flat vector style: whitewashed houses with terracotta roofs on both banks, small moored boats at the right, grey rocks framing the water, a broad turquoise channel running to a distant blue mountain, white cloud streaks in a deep blue sky, hard-edged shadow shapes, no outlines, no text.",
      "composition": "Portrait frame with buildings walling both sides and the inlet running to a horizon just above centre; the sky in the top quarter is the only open zone, and the reflective water fills the lower half.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "on-brand",
          "take": "Take the water: flat patches in a few blues and greens are how a picture without blending can still show clear, moving sea, and the water is where the brand's turquoise can sit without the logo or rating icon ever landing on it (§2).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A bright holiday harbour painted in turquoise patches sells a summer break, which nothing on a calm site for development-bank staff needs (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only saturated painted scene; decoration the app excludes (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "luxembourg",
      "title": "Sunset old town with a shadow skyline behind it",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "Luxembourg's old town at sunset: a big pale-yellow sun in a flat orange sky, the cathedral's tall dark spires rising into it, and cream, white and yellow houses with dark slate roofs on a ridge between two dark green tree masses. Behind them a second skyline of towers and roofs is cut out in an orange a shade deeper than the sky, and a brick viaduct with nine dark arches runs the full width across the front above a band of teal water. Flat colour throughout, with no texture.",
      "note": "How little it takes: one colour for the whole sky, a sun and a handful of recognisable shapes, and a place is still unmistakable. A second skyline behind the first, cut out in a colour only a shade deeper than the sky, makes the place feel bigger without adding detail, and one warm colour over everything gives a quiet storybook evening. Here it is a town of roofs, spires and arches under a single orange sky, with a deeper-orange skyline behind.",
      "keywords": [
        "flat-vector",
        "geometric",
        "retro-poster"
      ],
      "mood": [
        "ceremonial",
        "warm"
      ],
      "vocabulary": [
        "flat-vector poster",
        "large sun disc with landmark tip rising into it",
        "tone-on-tone shadow skyline behind the lit subject",
        "monochrome orange sky with faint arcs",
        "full-width foreground band",
        "arched viaduct rhythm",
        "wedge-streaked flat water",
        "no texture"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "luxembourg.jpg",
      "image_recipe": "A European old town at sunset in flat vector style: a large pale-yellow sun disc centred near the top of a flat orange sky with faint broad curved arcs a shade darker; tall dark cathedral spires rising into the sun; cream, white and yellow houses with dark slate roofs massed on a ridge; behind them a second skyline of towers and roofs cut out in an orange one shade deeper than the sky; dark green tree masses at both sides; a brick viaduct with nine dark arches spanning the full width in front; a teal water band with pointed lighter streaks at the foot; about eight flat colours, no gradients, no texture, no outlines, no text.",
      "composition": "Portrait frame with the sun upper-centre, the town mass centred at mid-height, and the viaduct spanning the full width across the lower quarter above a thin teal river strip; the orange sky around the sun is the open text zone.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "on-brand",
          "take": "Take the shadow skyline: more town, hills or temples behind the main subject, cut out in a colour a shade off the sky, the nearest thing in this group to your wish that art sit 'behind a haze of the same colour' (lucmoseley/mantahostels#3057). Take too the band across the foot of the picture as the destination-art version of the hero's ink wave (§8).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The brick viaduct across the foot: a row of arches drawn as a few flat shapes, with no texture, is how the aqueduct could stand in the opening animation and still read at once as the logo's arches (brand sheet §4). Not the orange sunset, the storybook town or the sun: Mark has chosen no such colour (§2 is open) and the opening is about the aqueduct alone.",
          "sheet_section": "§4"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Art-only flat storybook poster in one hot orange, off the one blue palette (§2) and decorative (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "rome",
      "title": "St Peter's at golden hour, doubled in a long pool",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "St Peter's Basilica at the far end of a long, straight approach, lit gold, with white rays and a pale glow spreading from behind the dome into a teal sky of gold and cream clouds. Ochre palaces and tall cypress trees line both sides and small figures walk along the paths. A long rectangular pool with stone edges runs down the middle toward you, holding the dome's upside-down reflection in wavering gold patches.",
      "note": "Make the picture an arrival: a symmetrical view where every line runs to the one famous thing, so you feel you are walking straight up to it, bathed in warm light at the best hour of the day. A reflection at your feet, showing it a second time, adds to it. Here the pool's edges, the paths and the rows of cypress all lead to a great dome in golden light, reflected upside down in the pool.",
      "keywords": [
        "flat-vector",
        "saturated",
        "retro-poster",
        "dense"
      ],
      "mood": [
        "grand",
        "golden",
        "symmetrical"
      ],
      "vocabulary": [
        "retro travel poster",
        "one-point perspective",
        "bilateral symmetry",
        "reflecting pool",
        "sunburst halo",
        "gold and teal palette",
        "framing cypress wings"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "rome.jpg",
      "image_recipe": "A domed basilica centred at the end of a long straight approach, lit gold, with white rays and a pale glow spreading from behind the dome; gold and cream cloud banks in a teal sky; ochre palaces and tall cypress trees lining both sides symmetrically; small walking figures on the paths; a long rectangular reflecting pool with grey stone rims running from the bottom edge to the basilica, holding the dome's inverted reflection in wavering gold and cream patches; flat vector shapes, no text.",
      "composition": "Portrait frame with the dome centred just above mid-height, buildings walling both edges, and the reflecting pool filling the lower third; the teal-and-gold sky in the top third is the open zone, though busy with cloud.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Take the arrival view: a straight approach, such as a jetty, a temple stairway or a path between rice terraces, leading to the one landmark makes a guide page feel like getting there. Leave the sunburst rays behind, which lucmoseley/mantahostels#3148 called 'sunburst theatre'.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A golden-hour tourist poster with sunburst rays is grand and theatrical, the opposite of the plain, approachable personal advisor (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a warm painted travel poster is decoration, and the app draws no visual difference that does not mark state, rank or a warning (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "vietnam",
      "title": "One pagoda under a big sun, ghost temples in the hills",
      "collection": "flat-poster",
      "page_parts": [
        "art-only"
      ],
      "description": "A tall red tiered pagoda, which looks like Hanoi's Tran Quoc pagoda, stands dead centre with its tip rising into a big pale-yellow sun on a peach and pink sky, with small white seated figures in its arched openings. A palm is silhouetted on the left; behind, layered teal hills hold faint outlines of another tower and a curved gate roof, crossed by a pale band of mist, with lime-green banks fading to darker green in front. Across the bottom run a dark red shore line and bands of teal and sage water with pointed streaks and faint reflections.",
      "note": "Tell a place simply: one landmark you would know at once, standing straight up into a big soft sun, one plant to say the climate, and nothing else competing. Let the colours do the rest: a warm sky over cool land, with the landmark in the warmest colour set right against the coolest, so it glows. Faint outlines of more landmarks in the hills, a shade lighter than the hills, hint there is more to find without clutter, and the same style could serve every place. Here a red-orange pagoda rises from teal-green hills into a peach-pink sky with a pale yellow sun, a palm beside it and yellow-green bushes along the water.",
      "keywords": [
        "flat-vector",
        "tropical",
        "geometric",
        "grain"
      ],
      "mood": [
        "serene",
        "tropical",
        "warm"
      ],
      "vocabulary": [
        "flat-vector poster",
        "centred vertical landmark rising into the sun disc",
        "large pale sun disc",
        "tone-on-tone ghost silhouettes in the middle ground",
        "translucent mist band",
        "horizontal wedge-streaked water bands",
        "layered karst hill silhouettes",
        "peach and teal palette",
        "soft gradients and faint grain"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "vietnam.jpg",
      "image_recipe": "A red multi-tiered pagoda centred from the lower quarter to the upper third, its spire tip rising into a large pale-yellow sun disc on a peach-to-pink sky with faint broad arcs; a dark palm silhouette at left; layered teal karst hills behind holding faint lighter-teal ghost silhouettes of a tiered tower and a curved gate roof, crossed by a translucent pale mist band; lime-yellow banks fading to green; a dark maroon shore line and horizontal teal and sage water bands with pointed lighter streaks and faint hill reflections across the bottom fifth; flat shapes with soft gradients and faint grain, no outlines, no text.",
      "composition": "Portrait frame with the pagoda dead centre from lower quarter to upper third, the sun disc behind its spire, and flat water bands across the bottom fifth; the peach sky either side of the sun is the text zone.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "on-brand",
          "take": "Take the one-landmark portrait: a single shape that says the place, the temple, volcano or surfboard of your destination-icon idea, standing tall against a big sun, with flat water bands across the bottom; and its colour, a warm sky over cool land with the landmark in the warmest colour against the coolest. The soft colour fades on the banks and sky, and the light grain, are worth trying too (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A tropical pagoda poster in peach and pink is travel art for a holiday, with no place on a calm site for development-bank staff (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a scenic landmark poster in warm peach and red-orange is decoration outside the one blue palette (§2, §6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "local-waterfall",
      "title": "Weir and pool where every stroke shows the water moving",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A landscape-format painting of a river weir: a wide curtain of water pours over it and tumbles through coral-orange boulders into a turquoise pool, with smaller falls on the right below a stone cottage on a walled bank. Behind, a person walks a small dog along a path under trees, against lime and yellow fields. Big leaves and a leafy sprig are cut off by the bottom edge, and everything is hand-drawn in crayon-like strokes in very bright colour.",
      "note": "Make water look alive in a still picture by letting the strokes follow how it moves: straight down where it falls, long sweeping curves where it spreads, tight loops where it foams, so you can almost hear it. Bold, bright colour makes it a lively summer day, and framing it from the bank behind big leaves puts you there, looking in. Here it is a waterfall into a turquoise pool between coral rocks and lime fields.",
      "keywords": [
        "saturated",
        "dense",
        "tropical",
        "grain",
        "painterly"
      ],
      "mood": [
        "lush",
        "loud",
        "inviting"
      ],
      "vocabulary": [
        "gouache-style digital painting",
        "crayon stroke texture",
        "directional mark-making: vertical strokes on falls, sweeping arcs on the pool, scribble loops for foam",
        "high-chroma complementary palette: coral against turquoise",
        "foreground foliage crop",
        "tiny figure with dog for scale",
        "weir and cascade",
        "dense layered landscape"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "local-waterfall.jpg",
      "image_recipe": "A river weir spilling into a turquoise swimming hole over coral-orange boulders, a small stone cottage with a red roof on the right bank, acid-green rolling fields behind with a walker and a dog, large dark tropical leaves cropping the foreground corners, crayon and gouache texture, high chroma, no text.",
      "composition": "Landscape frame with the weir spanning the middle band, foliage cropping the bottom-left corner and right edge, and a cottage upper right; there is no calm zone for text — every area is detailed.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Take the strokes that follow the water: a guide page for a waterfall could show falling water as upright slivers and the pool as sweeping curves, so a still picture feels like it moves. The crayon texture is worth trying in the background-art trials (lucmoseley/mantahostels#3059); the turned-up colour would need calming behind listings, where your principles put the cards first.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Loud crayon colour in every corner of the picture is the busyness Mark turned down on MacGeorge's site (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: saturated painterly scenery is decoration with no task job on a reference page (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "behance1",
      "title": "Sitting in the shade, looking out at a glittering bay",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A bay seen from under trees on a beach: three leaning trunks split the picture and a fourth cuts across the bottom-right corner. A small figure in a blue cap sits against the middle trunk with their back to us, reading, while boats sit out on a teal sea with a scatter of soft white glints on the left. The whole picture has a fine speckled grain, and the far hills are softened by haze.",
      "note": "Put the viewer in the scene rather than in front of it: frame the view from the shade, looking out at the bright part, so you feel you are sitting there rather than looking at a postcard. Let the light glow: soft sparkles of sun on the water, the only glowing thing in a soft, grainy, slightly hazy picture. The overall feel is a lazy, sun-warmed afternoon. Here the view looks out from among dark tree trunks at bright sand and sea; the person reading there is incidental.",
      "keywords": [
        "grain",
        "seascape",
        "tropical",
        "organic-curve"
      ],
      "mood": [
        "shaded",
        "idle",
        "warm"
      ],
      "vocabulary": [
        "textured digital illustration",
        "fine speckled grain",
        "stamped broken-edge foliage",
        "figure seen from behind (Rückenfigur)",
        "shade-to-sun value step: dark foreground, bright middle ground",
        "framing tree trunks",
        "soft glowing sun glints with star flares",
        "atmospheric haze on distant headlands",
        "soft sea-to-sand fade",
        "landscape format"
      ],
      "origin": "third-party",
      "source": "Behance, saved as `behance1.jpg`; the project and its author are not recorded.",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "behance1.jpg",
      "image_recipe": "A beach seen from the shade beneath three leaning tree trunks that split the frame, with a fourth trunk entering from the bottom-right corner; a small figure in a blue cap seen from behind, sitting against the middle trunk reading; a dark, broken-edged shade band across the foreground and bright pale sand beyond; a teal sea fading softly into the sand, moored boats and hazy distant headlands; a scatter of soft glowing white glints with small star flares on the left of the sea; olive leaf masses with broken, stamped edges; fine speckled grain overall; no outlines, no text.",
      "composition": "Landscape frame with the horizon at about 30% from the top, trunks splitting the centre and right, and sea and sand as horizontal bands; the upper-left sky and the left half of the sea are the open zones, though the glitter sits there.",
      "fit": {
        "manta": {
          "groups": [
            "destination-art",
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the viewpoint for a guide page: the place seen from a spot a traveller would actually sit, shade in front and the view beyond, which is your 'sitting in a picturesque rice field while they peruse hostel listings' drawn out, with no one in the scene. The grain, the haze and the glowing glints are worth trying in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A lazy afternoon on a beach sells leisure, not the experience and judgement of an advisor to development banks (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an atmospheric grainy scene adds mood, not state or rank, which the app's pages forbid (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "turtles1",
      "title": "Two turtle hatchlings heading for the surf, in a few brush strokes",
      "collection": "ink-botanical",
      "page_parts": [
        "art-only"
      ],
      "description": "Two sea-turtle hatchlings seen from behind, heading up the picture toward a few loose black brush strokes that stand for surf. Scattered ink dots read as wet sand, curved dashes behind them as their flipper tracks, and a small striped shape at top left is most likely a seashell. Black ink on off-white only; roughly nine-tenths of the picture is bare paper.",
      "note": "A scene made of a few sparse marks rather than more detail: leave most of the picture empty and put each small mark exactly where the eye needs it, so the viewer fills in the rest, with just two colours, ink and paper. It feels light, alive and quick, and a first journey makes a warm subject. Here a handful of black brush strokes on bare white paper give surf, wet sand, tracks and two tiny hatchlings setting off for the sea.",
      "keywords": [
        "ink-line",
        "seascape",
        "painterly",
        "monochrome"
      ],
      "mood": [
        "sparse",
        "alive",
        "quiet"
      ],
      "vocabulary": [
        "sumi-e brush stroke",
        "black ink on cream",
        "single-stroke marks",
        "ink spatter flecks",
        "monochrome",
        "high negative space",
        "dry-brush texture"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "turtles1.jpg",
      "image_recipe": "Two sea-turtle hatchlings seen from behind, crawling away from the viewer up a plain off-white ground toward a few loose horizontal dry-brush strokes that stand for surf, a small striped seashell at top left, scattered round ink dots for wet sand, short curved dashes behind each hatchling for flipper tracks, loose black sumi-e brush strokes with dry-brush edges, black ink only, about ninety per cent bare ground, no wash, no text.",
      "composition": "Two hatchlings sit in the lower-left and centre third climbing toward a band of surf strokes across the top quarter, leaving the right edge and upper corners of cream ground open for text; no hard horizon, the surf strokes stand in for one.",
      "fit": {
        "manta": {
          "groups": [
            "footer-scene"
          ],
          "verdict": "adapt",
          "take": "This is the brief you wrote for the footer (the strip at the bottom of each page): a few sparse marks, in just two colours, that turn a dark blue-green block into a scene. Flip it: white strokes on the dark blue-green background rather than black on white paper (brand sheet §3, its night pattern).",
          "sheet_section": "§3"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The restraint: a few black ink strokes on bare off-white paper, with most of the page left empty, is how a hand-drawn aqueduct could sit on the white or legal-pad ground Mark floated and still feel personal rather than polished (brand sheet §2). Not the turtles or the beach: the subject here is the aqueduct and Mark's work.",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a brush-ink drawing has no place in pages where every mark carries task meaning (§6 rule 3), and the app has no art or marks of its own (§4).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "decorative-manta",
      "title": "The mascot's own outline, filled with watercolour sea",
      "collection": "mascot-illustration",
      "page_parts": [
        "art-only"
      ],
      "description": "The mascot's exact outline (laid over the logo's shape, the two match almost perfectly) with no eyes or markings, filled with a watercolour wash: bright turquoise at the head, deepening to dark teal at the wingtips and tail, with soft cauliflower-shaped blooms (marks left where wet paint spreads) across the wings. A thin darker line, where the paint pooled, traces the edge. It lies on a flat warm sand background with one paler wavy band at the top left. Made in Adobe Firefly in two passes, each from a reference image.",
      "note": "A watercolour finish where the paint bleeds and blooms into itself, gathers in soft blotches and pools into a thin dark rim at the edge gives a character a gentle, hand-made feel, and cool blues set on a warm sand ground glow. Here the mascot's outline is filled with watery blues, bright at the head and deep teal at the wingtips, on warm sand. The plain outline filled with sea colour is incidental: it came from testing fills for that shape.",
      "keywords": [
        "organic-curve"
      ],
      "mood": [
        "soft",
        "oceanic",
        "handmade"
      ],
      "vocabulary": [
        "watercolour wash",
        "wet-in-wet blooms",
        "cauliflower edges",
        "hard-edged silhouette",
        "teal-to-deep-green gradient",
        "flat apricot ground",
        "complementary warm-cool contrast",
        "top-down view"
      ],
      "origin": "ai-generated",
      "source": "Adobe Firefly, text-to-image, per the file's C2PA manifest (lucmoseley/mantahostels#3086 measured it).",
      "licence": "Founder-owned under Adobe's Generative AI Product Specific Terms (21 Apr 2026, output owned by the user, commercial use permitted, not usable as a trademark). The manifest records a reference image fed in; what it was is unrecorded and ownership is assumed (lucmoseley/mantahostels#3086).",
      "added": "2026-09-06",
      "file": "decorative-manta.png",
      "image_recipe": "The MantaHostels mascot's exact outline seen from directly above (raised rounded head fins, wide wings with hooked tips, a tapering tail), with no eyes, gills or spots, filled with a wet watercolour wash running from bright turquoise at the head to deep teal-green at the wingtips and tail, soft cauliflower blooms across the wings, a thin darker pooled-paint rim along the edge, on a flat warm sand background with one paler wavy band at the top left, no drawn outline, no text.",
      "composition": "A symmetrical creature fills the centre from top edge to near the bottom, wingtips almost touching both sides, with only a faint cloud band at top left; the sand ground around the wings and below the tail is the only open space for text.",
      "fit": {
        "manta": {
          "groups": [
            "mascot-renderings"
          ],
          "verdict": "adapt",
          "take": "Take the watercolour finish: paint that bleeds and blooms inside the mascot's outline, and the mascot's blues set against warm sand, for places where the mascot is decoration rather than the logo, such as an empty state or a page background. The colours are already the brand's family (the tail is almost exactly lagoon-text), and the watercolour is worth trying (lucmoseley/mantahostels#3059). Its sand is darker and more orange than the page sand (sand-page, §3).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Another project's mascot in watercolour; this site's only mark is the aqueduct logo, which stays as it is (brand sheet §4).",
          "sheet_section": "§4"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a watercolour mascot fill is another project's character art; the app has no mark (§4) and no decoration (§6 rule 3).",
          "sheet_section": "§4"
        }
      }
    },
    {
      "id": "rating-or-bkg-art",
      "title": "Botanical manta: a small underwater garden inside the outline",
      "collection": "mascot-illustration",
      "page_parts": [
        "art-only"
      ],
      "description": "A photographed watercolour on white paper: a manta banking across the page, its eye and a strip of cream underside showing along the lower edge, its long whip tail rising to the top right. Inside the outline, large wine-red seaweed leaves run along the body from head toward tail, fine rose-red fronds and small orange five-petal flowers fill the wings, and a plum wash flecked with white runs along the wing edges. Thin gaps of bare paper separate the pieces.",
      "note": "Fill an outline with a whole little world, so the shape reads at a glance and then rewards a closer look, and keep the busy fill readable with thin gaps of bare background between the pieces, like the lead lines in stained glass. Pose it with life: tilted so a sliver of the pale underside shows. Here a manta holds an underwater garden: seaweed leaves along the body like a spine, fronds and tiny flowers in the wings, and a plum wash flecked with white along the wing edges like a real manta's spots. It was also kept to test whether its outline could be a rating icon; at rating size it cannot (see For Manta).",
      "keywords": [
        "dense",
        "organic-curve",
        "grain",
        "painterly"
      ],
      "mood": [
        "intricate",
        "botanical",
        "delicate"
      ],
      "vocabulary": [
        "silhouette fill",
        "botanical pattern",
        "watercolour on white paper",
        "speckle and salt texture",
        "wine and plum palette",
        "negative-space ground",
        "three-quarter view"
      ],
      "origin": "unattributed",
      "source": "Tracked in `docs/brand-assets/`, where it stays (lucmoseley/mantahostels#3170 decoupled the tracked path from the authorship claim). The founder confirmed on 6 Sep 2026 that he neither made nor commissioned it. No C2PA manifest and no recorded provenance (lucmoseley/mantahostels#3086 scanned all four PNGs); who made it is unknown and the founder does not need to know.",
      "licence": "Rights unknown. It must not ship on a live surface until authorship is established.",
      "added": "2026-09-06",
      "file": "rating-or-bkg-art.png",
      "image_recipe": "A manta ray banking across white watercolour paper, seen from above at an angle so its eye and a strip of cream underside show along the leading edge, a long whip tail rising to the top-right corner; inside the silhouette, large wine-red seaweed leaves running along the body's midline from head toward tail, fine rose-red branching fronds, small orange five-petal blossoms and umbel flower clusters across the wings, a plum wash flecked with white salt-like speckles along the wing edges; thin gaps of bare paper separating every element; no drawn outline, no background, no text.",
      "composition": "The creature banks across the left and centre with its whip tail rising to the top-right corner, leaving the right half below the tail and the lower-right corner of white paper empty for text.",
      "fit": {
        "manta": {
          "groups": [
            "mascot-renderings"
          ],
          "verdict": "adapt",
          "take": "Keep the outline holding a small scene, recoloured for a page background or another large place where the mascot has room, in brand colours since wine and plum are nowhere in the brand sheet (§3). Not as the rating icon: drawn five in a row at the rating's 13, 15 and 17 pixels in lagoon on white, sand and ink, this tilted outline reads as a lopsided wedge — its tail vanishes and the tilt squashes the wings — while the current straight-on shape (§7) still reads as a manta; the rating's half-filled state was not drawn. Who made it is unknown, so the picture itself cannot ship.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "An ornate botanical fill inside another project's mascot has nothing for a site whose one mark is the aqueduct logo (brand sheet §4).",
          "sheet_section": "§4"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dense botanical fill in plum and red is decoration outside the blue palette (§2, §6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "galaxy-manta",
      "title": "Galaxy manta: a manta with a face, caught mid-swoop",
      "collection": "mascot-illustration",
      "page_parts": [
        "art-only"
      ],
      "description": "A painting by @artofbianca (her watermark runs across the middle) of a blue and violet manta swooping on a diagonal through bright clouds of yellow, green, violet and pink, dotted with white stars ringed by faint circles. The manta has cartoon eyes with white highlights, rounded head fins, a glowing pale rim around its whole outline, and a long thin tail sweeping in an arc to the lower left.",
      "note": "Give a character personality through pose and a clear edge: catch it mid-movement rather than lying flat, give it eyes with a small highlight, let its trailing parts sweep behind it like a trail of movement, and ring the whole outline with a glowing rim so it stays clear against a busy background. Bright, joyful colour adds to the energy. Here a manta rolls on a diagonal mid-swoop through a rainbow sky full of stars.",
      "keywords": [
        "saturated",
        "night"
      ],
      "mood": [
        "dreamlike",
        "playful",
        "cosmic"
      ],
      "vocabulary": [
        "acrylic paint",
        "wet-in-wet nebula",
        "full-spectrum saturated palette",
        "backlit halo",
        "star sparkles",
        "diagonal subject",
        "cartoon character rendering"
      ],
      "origin": "third-party",
      "source": "@artofbianca, watermarked 'Galaxy Manta ray' across the image itself.",
      "licence": "No licence held, and the file carries the artist's visible watermark — private reference only, never published or reproduced.",
      "added": "2026-09-06",
      "file": "galaxy-manta.jpg",
      "image_recipe": "A blue and violet cartoon manta ray swooping on a diagonal, body rolling so both wing surfaces show in broad flat planes of blue and violet, two cartoon eyes with white catchlights at the base of rounded head fins, a glowing pale yellow-white rim light around the entire outline, a long thin luminous tail sweeping in an arc to the lower left, set in wet-blended painted cloud masses of yellow, green, violet and pink with small white four-point stars ringed by faint concentric circles, no text.",
      "composition": "The creature occupies the upper-left half on a diagonal with its tail sweeping to the lower-left corner; the right and lower zones are dense coloured cloud with no calm area for text.",
      "fit": {
        "manta": {
          "groups": [
            "mascot-renderings"
          ],
          "verdict": "off-brand",
          "take": "Take the pose and the personality: the mascot already has eyes with highlights (brand sheet §6), and a turning, swooping version of it would suit the large places §6 names for personality, such as empty states, rewards and the 404 page. The rainbow colours sit outside the brand's palette (§3), so the verdict stays off-brand for the picture as a whole.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A cartoon creature in a rainbow galaxy is playful fantasy art, the opposite of a calm, experienced advisor (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a loud rainbow character painting is the opposite of the calm, ordered tone every page's row sets (§1, §6 rule 3).",
          "sheet_section": "§1"
        }
      }
    },
    {
      "id": "zentangle-manta",
      "title": "Zentangle manta: blue patterns that flow along the wings",
      "collection": "mascot-illustration",
      "page_parts": [
        "art-only"
      ],
      "description": "A manta gliding down to the right, its whole body filled with doodled repeating patterns (zentangle): long strokes streaming out along the wings toward the tips, teardrop and paisley shapes on the body, dots on the head and chevrons below it. The lines are white gaps left in dark blue, in navy, cobalt and pale blue on white with a touch of aqua at the top wingtip, and a long thin tail curls up to the upper left. Saved as a screenshot on 19 Jul 2026; the artist is not recorded.",
      "note": "Let decoration follow the animal: draw the pattern along the body — long strokes streaming out to the wingtips, smaller shapes gathered at the head — so the fill itself shows the shape and the movement. The hand-drawn, tattoo-like doodle style is worth keeping in its own right, for any subject. Here it is a manta in doodled blue patterns on white.",
      "keywords": [
        "dense",
        "ink-line",
        "organic-curve",
        "monochrome"
      ],
      "mood": [
        "ornate",
        "flowing"
      ],
      "vocabulary": [
        "zentangle pattern",
        "ornamental line fill",
        "monochrome blue range",
        "navy to pale blue",
        "white-gap linework",
        "silhouette on white",
        "high detail density"
      ],
      "origin": "third-party",
      "source": "Screenshot taken by the founder on 19 Jul 2026 (`Screenshot 2026-07-19 082018.png`); the artwork and its author are not recorded.",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "zentangle-manta.png",
      "image_recipe": "A manta ray gliding diagonally down to the right, head and curled head fins at the lower right, one wingtip at the top-right corner and the other at left-centre, a long thin tail curling up toward the top left; the body filled edge to edge with zentangle patterning drawn as white lines cut into dark blue: long strokes streaming along the wings to their tips, teardrop and paisley motifs on the body, dot fields on the head, chevrons beneath it; navy, cobalt and pale blue with a hint of aqua at the top wingtip, on plain white, no background, no text.",
      "composition": "The creature spans the frame on a diagonal, one wingtip at the top-right corner and the other at left-centre, tail curling toward the top-left; the upper-left and lower-left corners of white stay open.",
      "fit": {
        "manta": {
          "groups": [
            "mascot-renderings"
          ],
          "verdict": "adapt",
          "take": "Take the flowing pattern: decoration that streams along the mascot's body out to the wingtips, kept to one family of blues so a busy fill stays calm and close to the brand's own colours. The doodled, tattoo-like style itself is for other projects rather than Manta.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A doodled, tattoo-like mascot belongs to another brand; this site's one mark is the aqueduct logo, which stays (brand sheet §4).",
          "sheet_section": "§4"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: even in blue, a doodled pattern fill is ornament, and the app has no mark or illustration to dress (§4, §6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "wanderwell1",
      "title": "Studio Wanderwell's jungle: calm hills stacked in shades of green",
      "collection": "flat-poster",
      "page_parts": [
        "hero",
        "page-layout"
      ],
      "description": "The top of the 'Conscious experiences' page of studiowanderwell.com, a travel-planning studio: jungle hills made of flat, soft-edged shapes in several greens, blob-shaped trees, palms and red-orange flowers, under a pale blue sky, with the menu and name in white on top. The picture is a still image with no movement. On the live page the front green of the picture carries straight on as the background behind the page title and opening paragraph.",
      "note": "A calm, lush scene with almost no detail: depth from stacked layers, each a slightly different shade, darkest in front and palest near the sky; trees as single rounded shapes with no leaves drawn; and a few shapes painted only a shade darker than what is behind them, as if half-lost in mist. One bright warm accent pulls the eye across, and the picture's lowest colour runs straight on into the page below, so the title sits on the scene's own ground. Here it is a green tropical hillside with palms and bright orange flowers.",
      "keywords": [
        "flat-vector",
        "tropical"
      ],
      "mood": [
        "lush",
        "composed",
        "premium"
      ],
      "vocabulary": [
        "flat vector",
        "layered hill silhouettes",
        "tonal green range",
        "complementary orange accent",
        "flat tree canopies",
        "pale sky band",
        "white serif wordmark",
        "full-bleed hero"
      ],
      "origin": "third-party",
      "source": "Screenshot from the founder's `brand_assets` folder, saved as `wanderwell1.jpg`; the site is inferred as studiowanderwell.com from the wordmark in the shot, not from a recorded URL.",
      "site_url": "https://www.studiowanderwell.com/conscious-experiences",
      "licence": "No licence held — a private screenshot kept as a layout reference. Never published or reproduced on a Manta surface.",
      "added": "2026-09-06",
      "file": "wanderwell1.jpg",
      "image_recipe": "A full-width hero illustration of layered jungle hills in a tonal range of greens, dark teal in front to pale sage near a pale blue sky, flat blob-shaped tree canopies each with a slightly lighter offset back layer and thin brown trunks, a few dark palm clusters, faint ghost fronds only a shade darker than the hill behind them, a cluster of two red-orange hibiscus at lower left and one small one at centre-right, the flat foreground green continuing below the art as the section ground, white serif wordmark and nav across the sky, no outlines, no texture.",
      "composition": "The sky band holds the top quarter behind the nav; hills and trees fill the middle half; a flat green foreground runs across the bottom third as the ground for a centred page title crossing the lower edge.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art"
          ],
          "verdict": "adapt",
          "take": "Build depth this way: a few bands of one colour family, darker in front and paler behind, each a soft shape with no lines inside. If the scene wants one warm spot like these flowers, make it peach, the colour kept for illustration; on the homepage, orange-red belongs to the search button alone (brand sheet §3).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A whole top image in one muted colour family, with its front colour running on as the page's own ground, is one way to try the muted background Mark floated, and lets the opening animation's last frame become the homepage rather than cut to it (brand sheet §2). Not the jungle, palms or orange flowers: the scene should be the aqueduct, and Mark has chosen no colour yet (§2 is open).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an illustrated marketing hero stands ahead of the task, which each page must open on (§6 rule 2), and its scenery is decoration (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "wanderwell3",
      "title": "Studio Wanderwell's snow scene: a slope that becomes the white page",
      "collection": "flat-poster",
      "page_parts": [
        "hero",
        "page-layout"
      ],
      "description": "The top of the 'Our story' page of studiowanderwell.com as it looked when he saved it in July 2026. Pale blue flat mountains, a white snowfield sweeping up from the left to the right edge, a row of small dark-green fir trees shrinking along the left, and the menu and name in white across the sky. The snow is the same pure white as the page below, so the picture has no bottom edge; two thin grey ski tracks are the only marks on it. The live 'Our story' page now opens on a safari scene instead, so this one can only be checked in his screenshot.",
      "note": "Crisp, quiet and airy: a whole scene kept to one family of pale colours with a single darker accent, and soft, rounded mountain shapes. It ends by running its lightest area into the page's own colour with no edge, with one small clue telling you what that empty area still is. Here a snowy slope curves down into the white page, and two faint ski tracks are all that say the white is still snow; the soft peaks could as easily be volcanoes.",
      "keywords": [
        "flat-vector",
        "geometric",
        "monochrome"
      ],
      "mood": [
        "cold",
        "clean",
        "quiet"
      ],
      "vocabulary": [
        "flat vector",
        "mountain silhouettes",
        "monochrome periwinkle range",
        "seamless hero-to-page join",
        "sweeping foreground curve",
        "small dark conifer accent",
        "white serif wordmark"
      ],
      "origin": "third-party",
      "source": "Screenshot from the founder's `brand_assets` folder, saved as `wanderwell3.jpg`; the site is inferred as studiowanderwell.com from the wordmark in the shot, not from a recorded URL. On 29 Sep 2026 the live 'Our story' page showed a different scene, a pink safari with giraffes, so the snow scene survives only in this screenshot.",
      "site_url": "https://www.studiowanderwell.com/our-story",
      "licence": "No licence held — a private screenshot kept as a layout reference. Never published or reproduced on a Manta surface.",
      "added": "2026-09-06",
      "file": "wanderwell3.jpg",
      "image_recipe": "A wide hero illustration of pale periwinkle mountain silhouettes with soft curved peaks in four or five tones of one blue, a white snowfield rising in one long curve from lower left to the right edge, a row of small rounded dark-green conifers with one lighter highlight stripe each, shrinking in size along the left edge, one thin white track line on the far slope and a pair of thin grey ski tracks curving across the white, the white snow identical to the page white below so the art has no bottom edge, white serif wordmark and nav across the sky, no outlines, no texture.",
      "composition": "Mountains fill the top two-thirds behind a centred nav, a white snowfield rises from lower left to the right edge and merges with the page, and conifers stay small at the left edge, leaving the lower third white for content.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art"
          ],
          "verdict": "on-brand",
          "take": "A device for the big top images of destination pages and for artwork inside sections, not the homepage: Manta's homepage top image ends in a dark blue-green band over the pale sand page colour (brand sheet §8), a visible join on purpose.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A scene in pale blues whose nearest area is the same white as the page, with no edge, is a ready answer to Mark's 'dissolve to the homepage' on a white ground: the aqueduct's foreground could simply become the page (brand sheet §6). Not the mountains, firs or ski tracks; and the pale blues would need checking against the logo blue (§2).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the pale blue family is close to the app's, but a scenic hero band ahead of the task breaks §6 rule 2 and the bleed-into-page trick is decoration (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "wanderwell4",
      "title": "Studio Wanderwell's beach at sunset, words on plain sky",
      "collection": "flat-poster",
      "page_parts": [
        "hero"
      ],
      "description": "The top of the home page of studiowanderwell.com, still live on 29 Sep 2026. A coral-pink sky over a blue bay, a pale half-set sun, brown headlands on the left mirrored as a darker patch on the water, a yellow beach with one striped umbrella, and a dark green palm leaf reaching in from the bottom-right corner. The headline 'Creators of incredible time off' is real text on the plain sky just above the horizon, with an outlined 'GET STARTED' button on the plain sea below. The picture is a still image; its lowest band is the same sand colour as the page beneath, so the beach carries on under the text that follows.",
      "note": "Warm, easy and unhurried, the end of a day out, drawn in a handful of flat colours. The picture makes room for words: the headline sits on empty sky and the button on empty water, while the scenery crowds the edges, and one leaf in the near corner puts you on the beach, looking out. Here it is a beach at the end of the day, framed by headlands and a palm leaf.",
      "keywords": [
        "flat-vector",
        "seascape",
        "pastel"
      ],
      "mood": [
        "warm",
        "spacious",
        "confident"
      ],
      "vocabulary": [
        "flat vector",
        "crisp horizon",
        "banded sky and sea",
        "coral-pink sky",
        "setting sun disc",
        "cropped foreground frond",
        "ghost button",
        "centred sans headline"
      ],
      "origin": "third-party",
      "source": "Screenshot from the founder's `brand_assets` folder, saved as `wanderwell4.jpg`; the site is inferred as studiowanderwell.com from the wordmark in the shot, not from a recorded URL.",
      "site_url": "https://www.studiowanderwell.com/",
      "licence": "No licence held — a private screenshot kept as a layout reference. Never published or reproduced on a Manta surface.",
      "added": "2026-09-06",
      "file": "wanderwell4.jpg",
      "image_recipe": "A wide hero illustration: flat coral-pink sky, a pale half-set sun disc on a crisp horizon, three brown and rust headlands at the left with a darker blue reflection shape on the water below them, a flat blue bay with lighter blue bands of shallow water curving onto a yellow sand spit, one tiny navy-and-white striped parasol with a flat shadow, one dark green palm frond cropped into the lower-right corner, a pale cream shore band and the page's sand colour as the lowest band, a centred white geometric sans headline on the plain sky and a thin double-ruled ghost button on the plain sea, no outlines, no texture.",
      "composition": "Horizon sits just above centre with the headline on plain sky directly above it and the ghost button on plain sea below; headlands occupy the left edge, beach and a cropped palm frond the lower right.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art"
          ],
          "verdict": "on-brand",
          "take": "The closest thing in the folder to brand sheet §8 as written: flat shapes, a crisp horizon, a small set of flat colours, and a headline easy to read on a plain background rather than over detail. Take the layout as a whole; the colours are theirs.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The layout that makes room for words: one line on empty sky and one quiet outlined button on empty water, with the picture kept to the edges, is how the homepage could ask its one thing, to get in touch with Mark, after a calm opening (brand sheet §1). Not the coral sunset and beach, which sell a holiday, and not a slogan like 'Creators of…', which speaks as a firm, not as Mark (§5).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a sunset marketing hero with a headline and Get Started button is a salesy register wrong for a one-reader tool (§1) and puts scenery before the task (§6 rule 2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "squirrel",
      "title": "Tiny hooded figure meets a giant squirrel in golden light",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A digital painting: a huge red squirrel on the right lowers its nose toward a tiny figure in a pale hooded suit, who holds a dark, pine-cone-like object up to it. Behind them are an orange autumn field, grey-blue cliffs and a bare tree at the left edge, all in broad, flat, angular strokes like paint spread with a knife. Almost everything is warm ochre, orange and rust. The saved file is small (728 × 420 pixels), and its artist is not recorded.",
      "note": "Warm golden light over a whole scene, late-afternoon and storybook-like, painted in rough, knife-like strokes whose texture carries as much of the feel as the colour. Here it is a golden scene with a giant squirrel; the small person meeting it is incidental, and scenes without people are preferred.",
      "keywords": [
        "saturated",
        "dense",
        "painterly"
      ],
      "mood": [
        "wry",
        "warm",
        "cinematic"
      ],
      "vocabulary": [
        "palette-knife brushwork",
        "digital painting",
        "exaggerated scale contrast",
        "warm ochre and rust palette",
        "cool grey backdrop",
        "gaze line",
        "golden-hour light"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "squirrel.jpg",
      "image_recipe": "A huge red squirrel on the right of the frame lowering its nose toward a tiny figure in a pale hooded suit at lower centre-left, who holds a dark pine cone up to it, an orange autumn field, grey-blue cliffs behind, a bare dark-red tree cutting in at the left edge, broad flat angular palette-knife strokes, warm ochre, orange and rust palette with cool grey-blue only in the backdrop, golden late-afternoon light, no outlines, no text.",
      "composition": "The creature fills the right half, the small figure stands at lower centre-left, and a tree frames the left edge; the upper-left sky area is the only relatively calm zone for text.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art"
          ],
          "verdict": "adapt",
          "take": "Take the warm golden storybook light and the rough, knife-like painted texture, both worth trying in the background-art trials (lucmoseley/mantahostels#3059). Leave the person out: you prefer scenes without people.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A storybook fantasy scene with a giant squirrel has nothing for a calm, personal advisor's site for development-bank staff (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a golden storybook painting is decoration with no task job (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "dribbble4",
      "title": "Girl in a breeze, flat shapes with a fine speckle",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A girl with short purple hair and closed eyes holds a bunch of orange-red tulips. One white rabbit sits on her shoulder holding a single tulip, and another peeks out of the bouquet. Her hair and a red ribbon stream to the right as if in a breeze. Everything is built from soft flat shapes with no outlines, each filled with a fine grain, with tiny coloured flecks scattered over a pale blush-pink background.",
      "note": "Soft, happy and light, a moment of contentment caught mid-breeze, finished with flat shapes filled with a fine speckled grain and tiny flecks scattered over everything, adding warmth without adding detail. Here a figure with eyes closed, hair and ribbon blowing one way and little flecks drifting off, sits with two rabbits; the stag picture saved two minutes earlier, one of the top background examples, has a similar finish.",
      "keywords": [
        "pastel",
        "grain",
        "dense"
      ],
      "mood": [
        "gentle",
        "whimsical"
      ],
      "vocabulary": [
        "textured flat shapes",
        "speckled grain",
        "spatter flecks",
        "pastel palette",
        "blush ground",
        "red-orange accent",
        "character illustration"
      ],
      "origin": "third-party",
      "source": "Dribbble, saved as `dribbble4.jpg` into the founder's `brand_assets` folder; the shot and its author are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "dribbble4.jpg",
      "image_recipe": "A girl with short purple bobbed hair and closed eyes in a soft pink coat with a puffed sleeve, holding a bunch of orange-red tulips with long green leaves, one small white rabbit sitting on her shoulder holding a single tulip and another peeking out of the bouquet, hair and a red ribbon streaming to the right in a breeze, flat shapes with no outlines filled with fine speckled grain, scattered white and rust flecks drifting across a pale blush background, no text.",
      "composition": "The figure stands right of centre and is cropped at the bottom edge, the bouquet fans to the upper left, leaving the left strip and top edge of blush ground open.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art"
          ],
          "verdict": "adapt",
          "take": "What could carry over is the finish: flat shapes with a fine speckle inside them and a few flecks drifting over, worth trying in the background-art trials (lucmoseley/mantahostels#3059). The pastel colours and the person at the centre stay theirs.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A whimsical pastel figure with rabbits and tulips is gentle children's-book art, not the voice of an experienced infrastructure advisor (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a speckled character illustration in pink and orange is decoration outside the blue palette (§2, §6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "dribbble5",
      "title": "Three-ink moth: a mirrored winged creature packed with pattern",
      "collection": "print-tech-paper",
      "page_parts": [
        "art-only"
      ],
      "description": "A moth seen from directly above on cream paper, its two halves mirror images, printed in three inks: red, blue and a dark plum. Blue shapes carry a fine white dot pattern, red areas fade out in a sprayed speckle, and where blue lies over red it turns purple. Thin dark veins with round dot tips fan out across the lower wings, and the body carries zigzag patterns.",
      "note": "Bold, crafted and a little retro, like a hand-printed poster: a few inks overlap, each with its own texture of dots or spray, and the overlaps make new colours. A winged creature seen from above, wings spread and filled edge to edge with pattern, suits it. Here it is a moth printed in three inks.",
      "keywords": [
        "flat-vector",
        "geometric",
        "grain",
        "halftone"
      ],
      "mood": [
        "graphic",
        "bold",
        "crafted"
      ],
      "vocabulary": [
        "risograph",
        "overprint",
        "halftone stipple",
        "three-ink palette",
        "bilateral symmetry",
        "cream paper ground",
        "flat vector shapes",
        "misregistration grain"
      ],
      "origin": "third-party",
      "source": "Dribbble, saved as `dribbble5.jpg` into the founder's `brand_assets` folder; the shot and its author are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "dribbble5.jpg",
      "image_recipe": "A symmetrical moth seen from above on a cream ground, wings blocked in red, blue and near-black flat shapes with dotted halftone overlays where colours cross, thin dark veins ending in small round tips radiating from a patterned body, risograph print texture with slight misregistration, no outlines, no text.",
      "composition": "A centred symmetrical subject fills almost the whole frame, wingtips near both edges, leaving only thin cream margins and the V between the upper wings open.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art"
          ],
          "verdict": "off-brand",
          "take": "Not for Manta: in your words, 'I don't think this should be used for mantahostels at all.' Kept for other projects.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A loud three-ink moth packed with pattern is decorative poster art with nothing for a calm site built around an aqueduct (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a three-ink print with saturated red is decoration, and saturated red is one of the jarring fills Luc ruled out (§6 rules 3 and 7).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "painterly-fantasy",
      "title": "Painted portrait in dappled sunlight under leaves",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A digital painting of a young woman with braided rose-red hair and a pointed, elf-like ear with a gold leaf-shaped cuff, holding a leafy sprig of small oval leaves close to her face. The background is almost white with light, and leaves hang in from the top left and crowd the right edge. Soft round patches of sunlight fall across her arm. The artist is not recorded; his own file name for it was 'painterly_fantasy'.",
      "note": "A sample of a painting style: bright, warm and dreamy, smooth painted forms in glowing light. Within it, sunlight falling through leaves in soft round patches, leaves in the sun turning warm yellow-green and those in shade cool blue-green, with leaves framing the edges. Here it is a painted portrait under leaves; the portrait itself is incidental.",
      "keywords": [
        "saturated",
        "dense",
        "painterly"
      ],
      "mood": [
        "romantic",
        "luminous"
      ],
      "vocabulary": [
        "digital oil painting",
        "rim light",
        "blown-out background",
        "foliage framing",
        "smooth blending",
        "warm skin against cool shadow",
        "close crop"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "painterly-fantasy.jpg",
      "image_recipe": "A close portrait of a young woman with long braided rose-red hair and a pointed elf ear with a gold leaf-shaped cuff, holding a bendy sprig of small oval green leaves with tiny blue-grey buds near her face, a dark blue-teal cloak, a blown-out near-white background, willow-like leaves hanging in from the top left and blue-green foliage crowding the right edge, soft round dappled sunlight patches on her forearm, cyan rim light where her hair meets the bright background, smooth blended digital oil rendering, no text.",
      "composition": "The face sits in the upper-right third with arm and cloak filling the lower half and leaves cropping the left and right edges; the bright top area above the head is the only open zone.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art",
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Not the portrait: the painting style, which your file name marks as a sample, is one of the painterly styles your list says to try (lucmoseley/mantahostels#3059). The idea inside it is sunlight through leaves: paler, soft-edged patches on the ground under a tree, warm where lit and cool in shade.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A fantasy portrait with an elf's ear has nothing for a personal advisor's site; the person this site shows is Mark, in real photographs (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a painted portrait style has no use on reference pages where every visual difference marks task meaning (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "painterly-normal",
      "title": "Painted portrait, eyes closed, fading into grey-blue strokes",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A small (399 × 501 pixel) digital painting of a young woman with her eyes closed, freckles across her cheeks and nose, and a coral mouth. The face is carefully finished, while her brown hair and the grey-blue background around it are left as loose, visible brush strokes that blur into each other. The artist is not recorded; his own file name for it was 'painterly_normal'.",
      "note": "A sample of a loose painting style: calm, quiet brushwork that finishes the one focal point with care and lets everything around it melt into a few relaxed strokes, as if seen through a haze. Here the face is the finished part and the rest dissolves into grey-blue brushwork; its file name, 'painterly_normal', marks it as one of three painting-style samples.",
      "keywords": [
        "painterly"
      ],
      "mood": [
        "calm",
        "intimate"
      ],
      "vocabulary": [
        "digital oil painting",
        "visible brush strokes",
        "focus falloff",
        "grey-blue ground",
        "muted palette",
        "coral accent",
        "head-and-shoulders crop"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "painterly-normal.jpg",
      "image_recipe": "A head-and-shoulders portrait study of a woman with her eyes closed, freckled skin, a coral mouth and long brown hair dissolving into the background, loose grey-blue brush strokes around the edges, soft light from the front, no text.",
      "composition": "The face is centred in the upper half with hair falling to the bottom edge; grey-blue ground fills narrow strips at both sides with no real text zone.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art",
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Not the portrait: the loose painting style is one to try (lucmoseley/mantahostels#3059), and so is where it spends its detail — finished at the one point the eye should land (on Manta, the mascot or a landmark) while the surroundings soften into a few loose shapes.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A painted portrait of a stranger is a style sample with no use here: the face on this site is Mark's own, from his photographs (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a painted portrait style is decoration on a functional reference tool (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "painterly-purple",
      "title": "Painted portrait split in hot magenta and cool blue",
      "collection": "illustrated-storybook",
      "page_parts": [
        "art-only"
      ],
      "description": "A digital painting of a young woman looking straight out, hand under her chin, her face lit from two sides: one half hot magenta, the other pale cool blue. Her dark hair is painted in fast wet strokes with scribbled lines, drips, spatter and a streak of gold across the top, over a violet-to-pink brushed background. A small boxed monogram signature sits at lower right; the artist is not otherwise recorded, and his own file name for it was 'painterly_purple'.",
      "note": "Loud, energetic colour, lit so the subject splits cleanly into one warm side and one cool side, with fast, scribbly brushwork, drips and streaks keeping everything lively. Here a violet-and-pink portrait divides down the nose into hot pink and cool blue, with a gold streak around it.",
      "keywords": [
        "saturated",
        "dense",
        "painterly"
      ],
      "mood": [
        "dramatic",
        "electric"
      ],
      "vocabulary": [
        "split lighting",
        "magenta and cold blue",
        "digital painting",
        "gestural brush strokes",
        "violet-to-pink ground",
        "gold accent flecks",
        "tight portrait crop"
      ],
      "origin": "third-party",
      "source": "Founder's `brand_assets` folder; the original artist and the page it was saved from are not recorded (lucmoseley/mantahostels#3042 sorted the folder without provenance).",
      "licence": "No licence held — private reference only. Never published, reproduced or shipped on a Manta surface.",
      "added": "2026-09-06",
      "file": "painterly-purple.jpg",
      "image_recipe": "A three-quarter portrait of a woman lit from two sides, one half of the face in hot magenta and the other in cold blue-white, dark hair painted in loose wet strokes with gold flecks through it, a violet-to-pink brushed background, visible brush marks throughout, no text.",
      "composition": "The face fills the centre from top to bottom with hair spreading to both upper corners; only thin violet margins at the far left and right are open.",
      "fit": {
        "manta": {
          "groups": [
            "hero-art",
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Not the portrait: the warm-and-cool split is the idea that carries, lighting a subject with one warm side and one cool side. The loud, scribbled painting is a style to try for the loud places, such as the home page's opening or rewards, rather than behind listings, where your principles put the cards first (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A loud magenta-and-blue portrait with drips and scribbles is the opposite of calm, and the face on this site is Mark's own, from his photographs (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: loud magenta-and-blue brushwork is the opposite of each page's calm tone line (§1, §6 rule 3).",
          "sheet_section": "§1"
        }
      }
    },
    {
      "id": "atelo-interior-gallery",
      "title": "ATELO - Interior Gallery",
      "collection": "monumental-editorial",
      "page_parts": [
        "hero",
        "gallery"
      ],
      "description": "A warm cream page with a row of five interior photos across the top: a living room, a kitchen, a wall of shelving, a dining area with kitchen, and a bedroom. The middle photo is larger and in full colour; the two on each side are washed out and pale. Below, a short paragraph and a \"VIEW CASE STUDY\" link sit on the right with lots of empty space around them, above a small \"Melbourne, AU | Est. 2015\" line and a huge two-line headline, \"DESIGNED TO / STAND APART\", in a bold plain modern font, dark brown with \"STAND\" in tan.",
      "note": "Use a strip of images as a preview of the work, then let a giant headline, its two lines offset, hold down the bottom half of the page. The middle image stands out most; a screenshot alone doesn't prove the strip scrolls like a slideshow.",
      "keywords": [
        "photographic"
      ],
      "vocabulary": [
        "staggered five-image gallery",
        "enlarged central photograph",
        "faded peripheral images",
        "cream ground and bronze accent",
        "oversized offset sans headline",
        "asymmetric whitespace",
        "underlined case-study link"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of ATELO",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "atelo-interior-gallery.png",
      "image_recipe": "architectural editorial photograph of [SUBJECT: a contemporary interior with warm timber cabinetry and pale stone], soft daylight, restrained cream and walnut palette, realistic material detail, straight verticals, no text or graphics",
      "composition": "five separate interior images across the upper page with a larger central frame; use code for opacity differences, image sizing, bronze details, and oversized lower headline",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow the two-line headline, its second line pushed right, at that giant size, and a small strip of images above it as the page's preview. Not the cream-and-bronze luxury look or the big empty spaces, which the brand sheet refuses as too precious (brand sheet §1); Manta's opening section is loud, on turquoise.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Cream and bronze, a giant slogan and 'Est. 2015' make a polished studio the brand, which is the established-consultancy voice Mark turned down (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an image strip over a giant offset headline is a portfolio hero that puts branding before the task (§6 rule 2) and keeps none of the screen for content.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "zuno-orange-workspace",
      "title": "Zuno - Orange Workspace",
      "collection": "product-led-minimalism",
      "page_parts": [
        "hero",
        "features",
        "buttons-forms-cards"
      ],
      "description": "A white landing page with a bold black headline, a grey line of text under it, and two buttons (one outlined, one solid orange with small square marks at its corners) above a large screenshot of the product in a soft peach-to-orange gradient frame. The screenshot is a project-management dashboard: a menu of icons and labels down the left, four number cards, an orange line chart and a recent-activity list. Orange is the main accent, against black text, white and grey surfaces and light grey card edges; the number cards also carry small green and purple icons.",
      "note": "Back up a short promise with one big view of the real product; the warm frame makes the dashboard stand out while the page itself stays white.",
      "keywords": [
        "flat-vector"
      ],
      "vocabulary": [
        "centered two-line sans headline",
        "orange corner-mark buttons",
        "generous white space",
        "dashboard as hero proof",
        "peach gradient image frame",
        "rounded application window",
        "lightweight sidebar and metrics"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Zuno",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "zuno-orange-workspace.png",
      "image_recipe": "soft peach and orange atmospheric texture with a subtle fine grain and brighter center, used behind [SUBJECT: a workspace dashboard], no interface, no text, no logos",
      "composition": "center headline and paired CTAs above a wide dashboard built in code or supplied as a real screenshot; place only the warm texture behind the dashboard frame",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow a short promise above one real view of the product, with the compare table as the proof in the opening section. Not a single orange element: orange backgrounds and the peach frame are the Hostelworld look the brand sheet walls off (§12), and the buttons with little corner marks break its corner rounding (§10).",
          "sheet_section": "§12"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Software-product chrome, a dashboard, 'Start Free' and 'Log In', has no place on a brochure site with no bespoke software (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take only the product view inside the frame: a left page list with the current item in a soft fill, and a row of figure tiles above a chart and a dated list, a shape the shell and the food-suspects page can use at 1536 px. Cut the marketing headline and buttons ahead of it (§6 rule 2), the orange frame and accents for the blue tokens (§2), and the green up-arrows unless they mark a real change (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "royal-gambit-chess",
      "title": "Royal Gambit - Chess Still Life",
      "collection": "cinematic-still-life",
      "page_parts": [
        "hero"
      ],
      "description": "A dark opening section for a chess club: a photo of wooden chess pieces, dark and light, on a chequered board, dramatically lit against near-black, with one dark piece knocked over on its side. A large old-style headline (letters with little feet), \"The Home of Modern Chess Masters\", sits on the dark left side, with a short paragraph in a plain font, two buttons (one outlined, one filled white), and a row of three figures at the bottom right (members, tournaments, grandmasters trained). A thin plain menu and an outlined \"Sign Up\" button run along the top.",
      "note": "Let the photo of the object fill the whole section, and keep the left half dark so the text can sit there. The contrast between materials — polished wood against black — is what makes it feel expensive.",
      "keywords": [
        "photographic",
        "dark"
      ],
      "vocabulary": [
        "low-key teal-black photography",
        "wood and ivory chess pieces",
        "oversized white serif headline",
        "subject clustered on right",
        "outline and solid rectangular CTAs",
        "foreground perspective",
        "serif statistics with thin dividers"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Royal Gambit",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "royal-gambit-chess.png",
      "image_recipe": "low-key studio still life of [SUBJECT: wooden and ivory chess pieces on a dark chessboard], pieces clustered on the right including one fallen piece, dramatic soft side light, deep teal-black background, shallow depth of field, tactile wood grain, left half mostly dark negative space, no text",
      "composition": "full-bleed background with white serif heading and paired CTAs on the left; reserve a quiet lower-right band for statistics rendered in HTML",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Dark luxury photography is a look the brand sheet refuses (brand sheet §1). The piece worth taking: the three figures separated by thin lines along the bottom edge of the opening section, used as a line of facts.",
          "sheet_section": "§1"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Dark luxury photography with a 'Sign Up' button and a row of big counts is polished and corporate, and this site holds no counts and may invent none (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dark cinematic full-bleed photo hero is the inverted block on a tinted page that Luc ruled jarring (§6 rule 7) and puts mood before the task (§6 rule 2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "sakura-studio-art-gallery",
      "title": "Sakura Studio - Art Gallery",
      "collection": "monumental-editorial",
      "page_parts": [
        "hero",
        "stats",
        "gallery",
        "page-layout"
      ],
      "description": "A white page for an art school, with a pink flower logo, a top menu and a pink rectangular \"Sign Up\" button. Four figures stack down the left side (500+ Students Trained, 20+ Expert Instructors, 50+ Weekly Workshops, 1000+ Artworks Created); on the right sit three small illustrated landscapes (a pagoda by a canal, a mountain valley, a temple garden, heavy with pink-purple blossom) with a black \"Explore More\" button under the third. After a big white gap, a huge heavy black headline, \"CREATIVE SPACE / FOR ARTISTS\", runs across two lines, with a short grey line of text tucked under the first line on the left.",
      "note": "Separate the colourful strip of art from the giant headline with an unusually large white gap. The pictures feel like a storybook, while the page's layout feels grand and magazine-like.",
      "keywords": [
        "flat-vector",
        "saturated",
        "painterly"
      ],
      "vocabulary": [
        "massive staggered black headline",
        "three colorful artwork panels",
        "pink accent CTA",
        "vertical statistics rail",
        "extreme white space",
        "asymmetric content blocks",
        "small gallery metadata"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Sakura Studio",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "sakura-studio-art-gallery.png",
      "image_recipe": "painterly animation-background illustration of [SUBJECT: a Japanese canal town in cherry-blossom season], pastel pink trees, turquoise water, delicate architecture, cohesive soft daylight, gallery-quality square composition, no text; create separate companion scenes with the same painting treatment",
      "composition": "three square illustrations in a row at upper-right, statistics rail at far left, and a large staggered two-line headline across the bottom; all typography and statistics remain in code",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Borrow three square place illustrations in a row as a strip that indexes the guides, with one button under the strip. Not the grand black headline or the extreme white gap. The painterly pictures are a style to try in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Pastel storybook landscapes, a pink Sign Up button and a rail of boast figures (500+, 1000+) speak to hobby artists, not development-bank staff, and Mark holds no counts to fill such a rail (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a big white gap and giant headline push content off the first screen, the tiny-content fault §6 rule 1 names, and the vivid art strip is decoration (§6 rule 3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "synthos-ai-workspace",
      "title": "Synthos - AI Workspace",
      "collection": "product-led-minimalism",
      "page_parts": [
        "features",
        "page-layout",
        "buttons-forms-cards"
      ],
      "description": "A white software landing page puts a large black headline (\"The AI Workspace That Never Misses a Detail\") beside a paragraph, two buttons, a row of overlapping profile photos and a star rating. Below, a wide band with rounded corners is filled with flowing streaks of shimmering purple-to-peach light, and holds three floating app panels (Project Overview in white, AI Insights in dark, Upcoming Focus in white) joined by dotted arrows.",
      "note": "Use a wide lower band to explain how the product works in three steps. The purple and peach are a deliberate choice in this reference; keep them when you are explicitly copying this look, even though the vault's general never-list discourages purple gradients.",
      "keywords": [
        "saturated"
      ],
      "vocabulary": [
        "split headline and supporting copy",
        "white page ground",
        "black primary buttons",
        "rounded luminous image stage",
        "three connected UI panels",
        "purple-to-peach light ribbons",
        "dark center analytics card"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Synthos",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "synthos-ai-workspace.png",
      "image_recipe": "abstract flowing light ribbons and fine particles behind [SUBJECT: three workspace panels], muted violet on the left transitioning to soft peach on the right, gentle luminous depth, low-detail central zones, no interface, text, charts, or logos",
      "composition": "headline left and explanation with CTAs right above a wide rounded artwork panel; build three contrasting product cards and their connecting arrows separately in code",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "The purple-to-peach glow is the generic startup look, refused by the brand sheet (brand sheet §1) and by the House DNA never-list. The piece worth taking: three connected panels explaining a three-step flow (search, compare, hand over).",
          "sheet_section": "§1"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Sign-up and log-in buttons, a star rating from \"1000+ reviews\" and purple AI-dashboard panels are software-product chrome; a brochure site has no accounts, and Mark has no reviews to show (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take only the cards: a stat row of labelled counts and a short list where each row carries a named rank tag (High, Medium, Low), the shape-and-word marking §6 rule 4 asks for, fit for the gym and routine pages' today and next states. Cut the purple gradient backdrop (§2), the dark middle card as an inverted block (§6 rule 7), and the hero headline, reviews and buttons ahead of the task (§6 rule 2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "ambientica-shaping-spaces",
      "title": "AMBIENTICA - Shaping Spaces",
      "collection": "monumental-editorial",
      "page_parts": [
        "hero"
      ],
      "description": "A white page for an interior design studio. A huge bold two-line headline, \"SHAPING / SPACES\", has a single small photo of a warm-toned living room sitting to the right of the first line, with the second line pushed right beneath it. A small \"INTERIOR DESIGN STUDIO\" label sits above the headline and a plain capitals menu runs along the top; a short paragraph and a black rectangular button sit at the bottom left. The location and founding year sit in small thin capitals just below the second line, on the right.",
      "note": "Give the photo a deliberate gap beside the headline instead of using it as a background. The big lettering carries the identity; the warm room is the only real colour.",
      "keywords": [
        "photographic"
      ],
      "vocabulary": [
        "oversized staggered sans headline",
        "single inset interior photograph",
        "white gallery ground",
        "extreme negative space",
        "small location metadata",
        "asymmetric grid",
        "wide rectangular consultation CTA"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of AMBIENTICA",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "ambientica-shaping-spaces.png",
      "image_recipe": "editorial photograph of [SUBJECT: a contemporary living room with sculptural cream seating, copper pendant lights and warm recessed lighting], natural materials, warm neutral palette, soft daylight, straight architectural perspective, no text",
      "composition": "single rectangular interior image upper-right next to the first oversized headline line; second line offset right below; small supporting copy and a wide black CTA at lower-left",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow one photo set into a deliberate gap beside the first headline line, with the second line offset beneath it. Not the white gallery-like background, the extreme empty space or the plain modern font; Manta sets it in Quicksand (the brand's rounded font) on turquoise.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "One photograph set beside the headline on a white page, with one plain button at the bottom, is the shape for a homepage that leads with Mark: his photo where the room is, \"Get in touch\" where \"Book a consultation\" is (brand sheet §5). Not the giant capitals \"SHAPING SPACES\": a slogan that big speaks as a studio, not as one man introducing himself (§5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a page-wide display headline with one photo spends the first screen on branding, not the task (§6 rule 2), and its type is not Source Sans 3 (§3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "stardust-pixel-light",
      "title": "Stardust - Pixel Light",
      "collection": "luminous-futurism",
      "page_parts": [
        "hero",
        "case-study",
        "buttons-forms-cards"
      ],
      "description": "A dark opening section filled with diagonal streaks of warm orange and cool blue light, seen through a coarse grid of square pixels, like a blurred photo at low resolution. Small typewriter-style text (every letter the same width) and a huge headline in the same style (\"Infrastructure for AI Intelligent Systems\") sit at the bottom left over the darkest part, with a menu along the top and an outlined case-study card, holding a small picture of a glowing flower, floating at the upper right. The colour is all hot orange against cold blue-black, with every button and label in white on see-through.",
      "note": "Use the same pixel texture on both the picture and the big lettering. Put the case-study card in a quieter upper-right patch of the sweeping light.",
      "keywords": [
        "geometric",
        "dark",
        "light-trails"
      ],
      "vocabulary": [
        "diagonal orange and blue light trails",
        "visible square pixel texture",
        "near-black full-bleed background",
        "large bitmap-style headline",
        "lower-left copy stack",
        "outlined floating case-study card",
        "thin rectangular CTA borders"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Stardust",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "stardust-pixel-light.png",
      "image_recipe": "abstract long-exposure light trails suggesting [SUBJECT: energy moving through a network], bright amber-orange diagonals and cool blue streaks on a near-black ground, visible fine square pixel-grid texture, luminous bloom, quieter lower-left zone for type and upper-right zone for a card, no text or UI",
      "composition": "full-bleed pixel-textured artwork; set headline and copy lower-left and one compact case-study card upper-right in HTML; keep border and type rendering crisp",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Pixel-textured light trails on black is processed, AI-made atmosphere, on a dark night background used without the limits the brand sheet sets for night grounds (§2). The piece worth taking: the outlined floating case-study card in the quiet corner.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Pixelated orange-and-blue light on black is AI-startup atmosphere, far from any background Mark floated (white, a muted colour, blueprint paper or a legal pad), despite its \"Infrastructure\" headline (brand sheet §2).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dark, glowing marketing hero with pixel-texture type is decoration that marks no state or rank, against §6.3, and leaves the one blue palette of §2.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "drone-mapping-os",
      "title": "DRONE - Mapping OS",
      "collection": "technical-systems",
      "page_parts": [
        "hero"
      ],
      "description": "A dark page for a drone-technology company, with a huge white \"MAPPING-OS\" name across the top and, below it, a night-vision style image of a glowing person beside a vehicle, lit by a bright cone of light. Around the image are cockpit-instrument style markings: a height ruler down the left, orange crosshair lines with latitude and longitude readouts, the outline of a country's coast, and a status line with \"ACTIVE\" in orange. A \"Geospatial Awareness\" heading with a ® mark and a paragraph sit at the bottom right.",
      "note": "Treat the map, the photo and the instrument markings as one single picture. This is a design reference; its place names and sensor labels are made-up sample content.",
      "keywords": [
        "photographic",
        "night"
      ],
      "vocabulary": [
        "huge white sans title",
        "dark olive dot grid",
        "orange coordinate crosshairs",
        "thermal-style scene fragment",
        "thin map contour outline",
        "monospace telemetry",
        "vertical measurement ruler"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of DRONE",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "drone-mapping-os.png",
      "image_recipe": "stylized thermal-camera image of [SUBJECT: a vehicle and standing figure in a dark landscape], near-black olive shadows with bright white heat silhouettes and subtle sensor grain, subject concentrated lower-left, no measurements, map labels, grids, or text",
      "composition": "huge heading across top; thermal artwork lower-left, vector map contour through center-right, and compact explanation lower-right; implement grid, rulers, coordinates and crosshairs in SVG or CSS",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Dark instrument panel, typewriter-style readout text (every letter the same width) and orange crosshairs: the brand has no such font (brand sheet §4), the orange sits close to the line the brand sheet walls off (§12), and the dark night background is used without limit. The piece worth taking: nothing beyond the headline running the full width above the picture.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Night-vision surveillance, crosshairs and coordinate readouts read as defence technology, a cold machine look against a site where the individual is the brand (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the dark instrument-style picture and giant headline are decoration with made-up readouts, against §6.3's rule that every visual difference marks something the task needs.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "drone-thermal-specimen",
      "title": "DRONE - Thermal Specimen",
      "collection": "technical-systems",
      "page_parts": [
        "stats",
        "page-layout"
      ],
      "description": "A black-and-white thermal-camera photo of a desert landscape fills most of the page, with bracket boxes marking glowing human heat shapes (labelled with an ID, distance in km and compass bearing) and a crosshair in the middle. Huge black headlines frame the image: \"( THERMAL RECONNAISSANCE )\" above and a giant \"TRS-01\" model name below. A specs table on a pale grey panel runs down the left (System, Sensor, Platform, Mode, Target and so on) and a column of system tags runs down the right. The page is white with black type; the photo carries white overlay text (\"Observation System\"), and an orange button sits below at the bottom right.",
      "note": "Frame a large sensor-style picture with magazine-like columns of specifications. Keep the order of importance and the measurement wording, but don't treat the mock-up's specs as real facts.",
      "keywords": [
        "photographic",
        "geometric",
        "monochrome"
      ],
      "vocabulary": [
        "oversized parenthesized headline",
        "left specification rail",
        "grayscale thermal landscape",
        "monospace annotation labels",
        "right vertical legend",
        "cropped giant product identifier",
        "single safety-orange CTA"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of DRONE",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "drone-thermal-specimen.png",
      "image_recipe": "grayscale infrared-style visualization of [SUBJECT: a rugged desert valley with a few distant bright silhouettes], dark rocky terrain, high-contrast white thermal signatures, subtle camera grain, elevated wide view, no brackets, captions, measurements, or interface",
      "composition": "large central landscape panel between a pale specification sidebar and narrow right legend; headline above and cropped product identifier below; create all labels and markers in code",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow the left specification column — a table of labels and values on thin lines — as the model for the facts column of the comparison view. Not the black-and-white sensor imagery, the typewriter-style font or the safety-orange button.",
          "sheet_section": "§7"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The specs table on a pale panel, labels left and values right on thin rules, is a calm way to show Mark's record at a glance (roles, institutions, sectors, regions), all taken from his CV and none invented (brand sheet §5). Not the rest: the thermal surveillance photo, the crosshairs, the typewriter-style lettering and the orange button make it defence hardware, not a person (§5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take only the ruled label-and-value spec table as a pattern for a move's or a suspect's facts beside the main pane, using the 1536 px width (§6.1). Cut the giant display type, the photo, the orange button and the monospaced caps: one blue palette and Source Sans 3 only (§2, §3), and nothing decorative (§6.3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "rooted-textile-landscape",
      "title": "ROOTED - Textile Landscape",
      "collection": "print-tech-paper",
      "page_parts": [
        "hero",
        "logos",
        "buttons-forms-cards"
      ],
      "description": "A white page for a reforestation charity: a small label marked with a green square (\"GLOBAL REFORESTATION INITIATIVE\") above a large bold headline on the left, and a short paragraph with an olive button on the right. A row of seven grey partner logos sits above a wide photo of a sunlit mountain range falling into pine forest, printed with a visible woven-canvas texture and with its bottom-right corner cut off diagonally.",
      "note": "Give nature pictures a surface you can almost feel, like fabric, then repeat the picture's cut-off corner on the button. Closest to the Printed Paper Texture collection, because of that printed, touchable look.",
      "keywords": [
        "photographic",
        "grain",
        "dawn",
        "geometric"
      ],
      "vocabulary": [
        "split headline and mission copy",
        "olive clipped-corner CTA",
        "muted partner-logo row",
        "ochre mountain landscape",
        "visible woven-canvas texture",
        "clipped image corner",
        "clean white editorial ground"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of ROOTED",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "rooted-textile-landscape.png",
      "image_recipe": "landscape of [SUBJECT: a mountain ridge above dense forest] reproduced on coarse woven natural canvas, visible linen weave across sky and terrain, ochre sunlight and deep olive forest, warm muted earth palette, wide composition, no words or logos",
      "composition": "wide landscape panel below a split headline-and-copy row and muted partner strip; clip the bottom-right corner with CSS to echo the CTA geometry",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Borrow the top of a guide page: headline and text split left and right above a wide picture of the place, and one button, with the picture redrawn in Manta's own illustration style. Not the cut-off corner or the olive button; the canvas texture is one to try in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A wide, warm photograph of a real place under a split headline, printed with a faint canvas grain so it feels like a print rather than a stock photo, suits the refreshed images Mark wants, with a real project site or one of his own LinkedIn photographs in place of the mountains (brand sheet §6). Not the row of partner logos, since Mark holds none and none may be invented, and not the \"global movement\" mission voice, which tips into the advocacy Mark rules out (§6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a textured landscape photo, logo strip and cut-corner button are brand mood with no task function, against §6.3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "sakura-cosmic-tree",
      "title": "SAKURA - Cosmic Tree",
      "collection": "luminous-futurism",
      "page_parts": [
        "hero"
      ],
      "description": "A wide picture panel, framed by white margins, shows a single blossoming cherry tree on a dark rocky mound, wrapped in glowing blue and amber light trails and drifting pink petals against a black night sky. Below it, a large old-style headline (letters with little feet), \"Create Smarter With Intelligent AI Assistance\", sits on the left with the words \"Intelligent AI\" in pink, and a short paragraph and an outlined \"VIEW CASE STUDIES\" button sit on the right. The top menu on white is simple: a black name and links in the same old-style font, and an outlined button with pink corner marks.",
      "note": "Pair a lavish glowing plant picture with a restrained white, magazine-like frame. The headline sits below the artwork, so the generated image doesn't need a headline built into it.",
      "keywords": [
        "photographic",
        "3d",
        "night",
        "saturated",
        "light-trails"
      ],
      "vocabulary": [
        "luminous pink blossom tree",
        "blue and peach energy trails",
        "black image stage on white page",
        "serif navigation and display",
        "pink headline accent",
        "corner-bracket CTA",
        "image-first editorial hierarchy"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of SAKURA",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "sakura-cosmic-tree.png",
      "image_recipe": "cinematic fantasy artwork of [SUBJECT: a flowering cherry tree rooted on a small rock], pink luminous blossoms and drifting petals, blue and peach light filaments crossing deep navy space, intricate bark, centered composition, no words, labels, or interface",
      "composition": "large inset wide image directly below the navigation; serif headline below-left and supporting copy with a bracketed CTA below-right; pink accents stay in HTML and CSS",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A glowing AI-made plant picture is flat, textureless computer-render junk, and old-style lettering with little feet fails the brand's font rules (brand sheet §4). The piece worth taking: picture first, headline below it — a guide-page order where the scene leads.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A glowing AI-made cherry tree in streaks of light on black is the startup glow none of Mark's floated backgrounds (white, muted, blueprint, legal pad) comes near (brand sheet §2).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a glowing generated-art hero with a pink accent and serif display type is decoration outside the one blue palette and Source Sans 3 (§2, §3, §6.3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "bloomy-paris-builder",
      "title": "Bloomy.ai - Illustrated Paris",
      "collection": "illustrated-storybook",
      "page_parts": [
        "navigation",
        "hero",
        "sign-up",
        "buttons-forms-cards"
      ],
      "description": "A painterly illustration of Paris — blossom trees, a stone bridge, the Seine and a hazy Eiffel Tower, in lavender, pink and cyan — fills the page behind a rounded menu bar across the top, a large old-style headline (\"Create Smarter With Intelligent AI Assistance\", with \"Intelligent AI\" in violet), a one-line description and a rounded input box with drop-down menus for app type and AI model. The colours are pastel throughout, with a black pill-shaped \"Build Free\" button and other black buttons for contrast.",
      "note": "Let an illustrated city set the scene while a real input box floats in its open sky. The particular pastel colours are a deliberate choice for this reference.",
      "keywords": [
        "pastel",
        "organic-curve",
        "dawn",
        "painterly"
      ],
      "vocabulary": [
        "pastel illustrated cityscape",
        "cherry blossoms and turquoise river",
        "open pale sky for copy",
        "centered serif headline",
        "translucent prompt composer",
        "pill navigation bar",
        "lavender accent typography"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Bloomy.ai",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "bloomy-paris-builder.png",
      "image_recipe": "pastel animation-background painting of [SUBJECT: Paris along the Seine with bridges and the Eiffel Tower], cherry blossoms framing the left edge, turquoise river, lavender and powder-blue buildings, soft cream sky covering the upper half, dreamy spring daylight, no words or interface",
      "composition": "full-bleed city illustration anchors the bottom and edges; centered headline and a real translucent input panel sit in the calm upper-middle sky; keep navigation and all controls in code",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow the homepage's opening section in one frame: an illustrated place scene rising from the bottom, the search box floating in its open sky, the water turquoise. Not the pastel-lavender colours, the painterly rendering or the pill-shaped menu — Manta's menu is a dark blue-green bar (brand sheet §2).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A pastel painted Paris behind an AI app-builder prompt box, a Sign In link and a Build Free button is software-product chrome on a fairy-tale picture; a brochure site has no accounts or input tools (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an illustrated pastel scene behind a sign-up box is marketing atmosphere, outside the blue palette of §2 and against §6.3.",
          "sheet_section": "§2"
        }
      }
    },
    {
      "id": "nebula-luminous-flower",
      "title": "NEBULA - Luminous Flower",
      "collection": "luminous-futurism",
      "page_parts": [
        "hero"
      ],
      "description": "A dark blue-green opening section holds a large glassy flower on the right, lit in blue and amber, with streaks of shimmering light crossing the frame diagonally. On the left, a short paragraph sits above a white headline in a plain modern font, \"Create Smarter With Intelligent AI Assistance\", with \"Intelligent AI\" in slanted cyan old-style lettering; a simple menu runs along the top and an outlined \"GET STARTED\" button sits in the corner.",
      "note": "Use one recognisable living subject to give abstract light trails something to focus on. Keep the dark lower-left area for all the text.",
      "keywords": [
        "3d",
        "glass",
        "dark",
        "light-trails"
      ],
      "vocabulary": [
        "iridescent flower on right",
        "blue and amber light filaments",
        "deep navy negative space",
        "lower-left oversized heading",
        "cyan italic serif accent",
        "corner-mark outline CTA",
        "full-bleed luminous artwork"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of NEBULA",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "nebula-luminous-flower.png",
      "image_recipe": "cinematic close view of [SUBJECT: one iridescent flower on a slender stem], translucent metallic petals glowing warm amber at the center, blue and peach light filaments crossing a deep navy void, flower on right, left and lower-left dark and quiet for text, no words or interface",
      "composition": "full-bleed image with the flower right; supporting copy above the large lower-left headline; navigation and corner-mark CTA overlay the dark top edge",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Dark glowing threads of light are the AI-glow look the brand sheet refuses as generic startup (brand sheet §1). The piece worth taking: one living subject on the right that gives the whole picture a focal point — the mascot's job in the wave of the opening section.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A glassy glowing flower in light streaks on a near-black ground is AI-product atmosphere, nowhere near the white, muted, blueprint or legal-pad grounds Mark floated (brand sheet §2).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dark cinematic art hero is pure decoration, against §6.3, and the app opens on the task, not a picture (§6.2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "root-soil-golden-fields",
      "title": "ROOT&SOIL - Golden Fields",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A landing page for a soil-health farming brand: a pale blush-pink top area fades into a photo, running to the page edges, of golden rolling hills, scattered rust-orange autumn trees and a hazy dusk sky. A large centred headline, \"Every Harvest Begins With Healthy Soil\" (with \"Healthy Soil\" in burnt orange), sits above two outlined buttons with bracket marks at their corners, with a small label and the menu above. A row of partner logos runs along the bottom edge over the grass.",
      "note": "Use the sky as the page background, so the landscape flows into the text with no visible edge to the picture. A warm countryside version of the Vast Misty Landscape collection.",
      "keywords": [
        "photographic",
        "saturated",
        "dawn"
      ],
      "vocabulary": [
        "golden rolling grassland",
        "low horizon and pale peach sky",
        "centered black sans headline",
        "terracotta text accent",
        "corner-bracket CTAs",
        "autumn trees as scale markers",
        "partner marks over foreground"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of ROOT&SOIL",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "root-soil-golden-fields.png",
      "image_recipe": "wide cinematic photograph of [SUBJECT: rolling golden grassland with scattered autumn trees], terracotta foliage and amber grasses, soft hazy peach sky covering the upper half, warm low-angle sunlight, gentle layered hills and quiet center sky, no text or logos",
      "composition": "full-bleed landscape with horizon below the centered heading and paired CTAs; softly blend the sky into the warm page ground and place real partner marks along the lower foreground",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Borrow the sky becoming the page background so the scene has no top edge, and one warm word in the headline as the only accent colour. Not the photo, which would be redrawn as illustration, nor the buttons with corner brackets, which break the brand sheet's corner rounding (§10).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A pale warm ground that melts into the picture with no edge is a calm way to land after the opening animation: the aqueduct's landscape could dissolve into the page this way, with one quiet line above it (brand sheet §6). Not the row of partner logos, since Mark holds none and none may be invented, and not two bracketed buttons: one plain \"Get in touch\" is the single action (§6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a warm landscape marketing hero with an orange accent leaves the blue palette (§2) and puts a picture before the task (§6.2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "drone-see-to-sea",
      "title": "DRONE - See to Sea",
      "collection": "technical-systems",
      "page_parts": [
        "hero",
        "page-layout"
      ],
      "description": "A drone-surveillance page with a black text menu on white and a huge black \"SEE TO SEA\" name across the width (with a ® mark and \"Geospatial Awareness\" at the right), then a wide aerial photo of a grey warship on dark ocean under an orange line. Overlays in white and orange typewriter-style text (every letter the same width) mark up the photo: tracking brackets, coordinates, confidence percentages, a \"SWARM MESH\" diagram of linked points, and a large \"99.6%\" track-continuity figure. Below, three numbered features (01, 02, 03) in big bold plain numerals each introduce a short heading and text.",
      "note": "Set an enormous magazine-style headline against a busy, labelled sea photo. Group it with the other DRONE references as another section of the same design.",
      "keywords": [
        "photographic",
        "geometric",
        "seascape"
      ],
      "vocabulary": [
        "monumental black headline",
        "aerial ocean photograph",
        "thin orange image border",
        "white tracking brackets",
        "monospace corner telemetry",
        "small node-link diagram",
        "oversized numbered body sections"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of DRONE",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "drone-see-to-sea.png",
      "image_recipe": "top-down aerial photograph of [SUBJECT: a large vessel crossing deep teal open water], long white wake trailing to the right, crisp textured ocean, vessel stretching horizontally through center, no reticles, labels, diagrams, or text",
      "composition": "huge headline above a wide ocean image; put orange rules, white tracking brackets, corner metadata, and a compact SVG relationship diagram over it; numbered body sections sit below",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow the numbered sections under the image — 01, 02, 03, each with a title and one plain line — as the structure of the how-we-rank page. Not the labelled aerial photo, the tracking brackets or the typewriter-style readout text.",
          "sheet_section": "§11"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A warship under tracking brackets, lock-on labels and a 99.6% figure is military surveillance, cold and impersonal, the opposite of meeting Mark (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the enormous headline and labelled photo spend the first screen on display, where §6.2 wants the task first; the orange rule leaves §2's palette.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "drone-thermion-heatmap",
      "title": "DRONE - Thermion Heatmap",
      "collection": "technical-systems",
      "page_parts": [
        "hero",
        "page-layout"
      ],
      "description": "A white product page for a drone-mounted heat camera (TRS-01), split left and right: on the left, a pale grey \"[TRS-01]\" label, a bold headline (\"Every degree is data\"), a paragraph and an orange button; on the right, a large aerial heat map of buildings shading from blue to red, with scanner-style overlays — boxes around structures, coordinates, readouts, a compass and a scale bar. Below, a huge black \"THERMION\" name runs across beside a cropped close-up of the heat image showing a confidence percentage. Small typewriter-style capital labels and orange tags mark the buildings and people found on the map.",
      "note": "Put the colourful analysis picture beside a quiet white column of explanation. Reuse the DRONE lettering and orange accents, while the heat map brings in colour that carries meaning.",
      "keywords": [
        "geometric",
        "dense",
        "saturated"
      ],
      "vocabulary": [
        "left narrative and CTA rail",
        "false-color aerial heatmap",
        "white outlined scan regions",
        "monospace status metadata",
        "orange clipped-corner CTA",
        "giant cropped product wordmark",
        "map scale and compass"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of DRONE",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "drone-thermion-heatmap.png",
      "image_recipe": "stylized false-color thermal map of [SUBJECT: a cluster of buildings and surrounding terrain seen from above], deep blue shadows, cyan transitions, green and yellow midtones, orange-red warm regions, fine sensor texture, no actual measurements, labels, markers, or interface",
      "composition": "left white column with description and orange CTA; large heatmap right; build region outlines, compass, scale, telemetry and cropped bottom wordmark in code",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "The fake-colour heat map, the orange block button and the typewriter-style status text break both the orange line the brand sheet walls off (§12) and its font rules (§4). The piece worth taking: a calm white column of explanation beside a loud picture is the brand sheet's loud-and-calm split (§1), done as a layout.",
          "sheet_section": "§12"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A heat-camera map of buildings with people tagged inside, a Shop button and readout text sells surveillance hardware, nothing a personal advisor's brochure can borrow (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "For the suspect page, take the layout of a wide graph beside a narrow column that says what it shows, with a label-and-value readout, so the model's treatment of the data is plain (§6.6). Cut the rainbow heat colours, the orange button, the giant wordmark and the HUD marks: one blue palette (§2), nothing decorative (§6.3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "drone-from-above",
      "title": "DRONE - From Above",
      "collection": "technical-systems",
      "page_parts": [
        "hero"
      ],
      "description": "A full-page aerial photo of a desert canyon with military-style vehicles kicking up dust, overlaid with a faint grid of lines, an orange aiming bracket around one vehicle and an orange \"TARGET LOCKED\" tag. A huge white headline in a plain modern font, \"FROM ABOVE / TO AHEAD\", sits across the terrain with its second line pushed right, below a menu (DRONE / PRODUCTS / ABOUT / CAREERS / SEARCH). A typewriter-style data list (DATUM / PROJECTION / TERRAIN) and a \"Terrain Intelligence\" section sit below, and a large \"G-01\" model name anchors the bottom right corner.",
      "note": "Lay the giant headline on the same grid as the terrain photo and the instrument markings. Keep this with the DRONE map, heat-camera and sea references as one matching family.",
      "keywords": [
        "photographic",
        "geometric",
        "dense"
      ],
      "vocabulary": [
        "full-bleed aerial desert imagery",
        "fine rectangular coordinate grid",
        "massive staggered white headline",
        "orange focus brackets",
        "monospace map metadata",
        "small lower explanatory block",
        "cropped product identifier"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of DRONE",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "drone-from-above.png",
      "image_recipe": "oblique aerial photograph of [SUBJECT: vehicles traveling along a winding road through rugged arid hills], muted brown terrain, dark cinematic exposure, distinct road running diagonally, spacious upper-right terrain for white headline, no grid, markers, labels, or text",
      "composition": "full-bleed terrain image with large staggered headline across upper-right; overlay thin CSS/SVG grid and a small orange annotation; add compact lower copy and cropped product ID in HTML",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Full-page aerial photography with a grid on top: the brand sheet keeps photos to listings only (brand sheet §9). The piece worth taking: the giant headline, its lines offset, laid on the picture's own grid.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Armoured vehicles in a canyon with a \"TARGET LOCKED\" tag is a defence page; for staff at development banks it reads as threat, not as a calm, experienced advisor (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dark photo hero with a filled orange 'target locked' label breaks §6.7's no-jarring-block rule and §6.2's task-first rule.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "stillpage",
      "title": "Stillpage",
      "collection": "print-tech-paper",
      "page_parts": [
        "navigation",
        "hero"
      ],
      "description": "A warm off-white page with faint dashed grid lines and a paper-grain texture holds a bold headline in a plain modern font, \"The AI workspace for one thing at a time\", with \"workspace\" in orange. Below it, latitude and longitude figures in typewriter-style text sit at the left and right edges, and a tree on a rolling hill stands in the middle of the lower half, printed in halftone (the tiny-dot texture of old newspaper photos) with red, green and yellow dots, as if the colour printing had slipped out of line. A white rounded menu box, a dark logo mark, a dark pill-shaped \"Get Started\" button and a row of grey partner logos (Coinbase, OpenAI, Public, Perp) complete the layout.",
      "note": "The template for the whole collection: paper, coordinates, one word in a hot, ember-like colour.",
      "keywords": [
        "photographic",
        "grain",
        "geometric",
        "halftone"
      ],
      "vocabulary": [
        "halftone CMYK dot texture",
        "warm paper ground",
        "mono coordinate labels",
        "dashed grid rules",
        "single orange accent word",
        "lone-tree halftone imagery",
        "pill nav"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Stillpage",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "stillpage.png",
      "image_recipe": "a lone [SUBJECT: tree with autumn foliage] on a grassy hill, rendered as a vintage halftone CMYK print with coarse visible dot grid and chromatic misregistration in greens/oranges/magentas, warm cream paper sky occupying the upper two-thirds as negative space, flat vintage print finish, subtle paper grain",
      "composition": "full-bleed page ground; halftone sky occupies the top two-thirds as the text zone; nav floats in a white pill over it",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Borrow the warm paper background, close to the pale sand page colour; the headline on the pale upper area with the scene rising from the bottom edge; one accent word. Not the typewriter-style coordinates or the orange. The halftone dots are one to try in the background-art trials, kept faint enough to disappear behind the text, as your background principles ask (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The warm off-white paper with a faint grain and thin dashed rules is the nearest thing in this batch to the paper grounds Mark floated, and could be tried as a quieter cousin of the legal pad or blueprint paper (brand sheet §2). Not the orange accent word, since Mark has chosen no such colour, nor the typewriter-style coordinates, the AI-product wording or the partner logos he does not hold (§2).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the halftone paper art and ember-coloured word are brand texture outside the one blue palette (§2) and mark nothing the task needs (§6.3).",
          "sheet_section": "§2"
        }
      }
    },
    {
      "id": "spade",
      "title": "SPADE",
      "collection": "print-tech-paper",
      "page_parts": [
        "hero",
        "stats",
        "buttons-forms-cards"
      ],
      "description": "A pale sage-green panel on a white page carries a large bold black headline, \"The data & AI platform for modern finance\", with a drawing of what looks like a coffee-cup lid, made of lines like the height lines on a relief map, overlapping its bottom. Two outlined boxes of typewriter-style data (a transaction ID, and an address with latitude and longitude) sit on the left, and a white transaction card with a Starbucks logo, time stamp and dollar amount overlaps the drawing on the right. Thin ruler tick marks run down both page edges; centred body text in dark green-black sits below.",
      "note": "Use little margin notes of data — a transaction ID, coordinates — as decoration that also states real facts.",
      "keywords": [
        "ink-line"
      ],
      "vocabulary": [
        "pale sage ground",
        "topographic line illustration",
        "mono data callouts",
        "transaction-ID chips",
        "film-strip ticks",
        "grotesk display"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of SPADE",
      "site_url": "https://spade.com/",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "spade.png",
      "image_recipe": "[SUBJECT: an arrowhead-shaped stone] illustrated purely with fine topographic contour lines, single dark-green ink on pale sage-green paper, engraving-like line density describing 3D form, generous empty paper around it, technical-drawing precision, no shading fills",
      "composition": "isolated illustration placed center-right within a pale sage page, surrounded by mono data-callout chips; page ground matches the paper color so it floats in the layout, not in a frame",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Borrow an illustration floating on the page background with no frame, with small fact labels around it — a guide-page device. Not the relief-map line drawing, the engraved style the brand sheet closed when the logo was chosen (§8), nor the sage background or the typewriter-style labels.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The thin ruler ticks running down both page edges: a quiet drafting-table detail that could frame a blueprint-paper background, one of the grounds Mark floated (brand sheet §2). Not the rest: the AI-finance headline, the sage panel, the contour drawing and the transaction cards are software-product chrome, and the data labels would add the clutter Mark called \"much too busy\" (§6).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take the small boxed field, a short label above a real value, as a way to show a log code with its filled-in example and what each part means (§5). Cut the decorative data and the line-art figure (§6.3) and any white card on the tinted page (§6.7).",
          "sheet_section": "§5"
        }
      }
    },
    {
      "id": "sails-collage",
      "title": "Halftone Sails Collage",
      "collection": "print-tech-paper",
      "page_parts": [
        "art-only"
      ],
      "description": "A grid of unequal panels mixes two photo crops of tall-ship sails against grey sky with halftone panels (the tiny-dot texture of old newspaper photos: black dots on cream, cream dots on black, and dark dots on tan), a solid dark block holding one white triangle, and a warm tan strip along the bottom with ruler ticks and numbers. One sail photo has a technical drawing on top — a circle, crossing lines and a small ring, like a rigging diagram. The colours are sepia, cream, near-black and warm tan; the only type is small typewriter-style numbers and corner alignment marks.",
      "note": "A pure old-print-style collage: the texture itself is the design.",
      "keywords": [
        "photographic",
        "seascape",
        "grain",
        "geometric",
        "halftone"
      ],
      "vocabulary": [
        "halftone dot fields",
        "cream and black blocks",
        "archival sailing photography",
        "ruler ticks",
        "crop marks",
        "compass overlay"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of an unrecorded site",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "sails-collage.png",
      "image_recipe": "archival photograph of [SUBJECT: schooner sails against sky] arranged as a print collage: photo panels alternating with fields of pure halftone dots in cream and near-black, hard rectangular blocks, muted sepia-slate palette, thin compass/geometry line overlay on the photo, vintage newspaper reproduction quality",
      "composition": "the collage IS the page ground - full-bleed blocks; text sits on the cream fields between photo panels",
      "fit": {
        "manta": {
          "groups": [
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "Take the cream blocks and dark blue-green blocks as the only two backgrounds. The old-print collage texture, which is the whole design here, is one to try in the background-art trials (lucmoseley/mantahostels#3059).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A wall of halftone blocks, photo crops and ruler numbers is exactly the stacked, busy surface Mark rejected in MacGeorge's site, with no room for Mark himself (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an art-only texture collage has no page part, and texture as the design is what §6.3 rules out.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "monolith",
      "title": "MONOLITH",
      "collection": "classical-remix",
      "page_parts": [
        "hero",
        "footer"
      ],
      "description": "A dark studio site: a bold white headline in a plain modern font, \"Every Great Structure Begins with a Blueprint\", on the left with a white \"Schedule a call\" button below it, and a black-and-white photo of a classical Greek temple's columns and roof, made of fine scattered dots, filling the right side of a rounded dark-grey panel. A footer below carries a small logo, a one-line tagline and three columns of links, then an oversized \"MONOLITH\" name cut off by the bottom of the page. The colours are only black, white and mid-grey, with visible grain across the photo.",
      "note": "A classical subject, a machine-made dot texture, and a name running off the edge of the page.",
      "keywords": [
        "photographic",
        "grain",
        "halftone",
        "dither",
        "monochrome"
      ],
      "vocabulary": [
        "dithered Parthenon imagery",
        "giant cropped footer wordmark",
        "stark studio dark",
        "clean sans body",
        "high contrast"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of MONOLITH",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "monolith.png",
      "image_recipe": "[SUBJECT: Parthenon-style classical temple facade] emerging from darkness, rendered in heavy black-and-white bitmap dither, dramatic side light raking across columns, right side of frame lit / left dissolving to pure black, monumental low-angle composition, machine-processed texture",
      "composition": "right-half hero against black; left half stays near-black as the headline column; giant wordmark overlaps the bottom edge",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow the giant name cut off by the footer's bottom edge, in white on the dark blue-green night background. Not the dotted Parthenon, the studio-black opening section or a page that is dark all the way down.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "One plain headline about structures beside one picture of old stonework, with a single \"Schedule a call\" button as the only ask: close to Mark's aqueduct and his one action. Not the black studio page and dotted grain, which are colder than any ground Mark floated (white, muted, blueprint, legal pad; brand sheet §2), and not the giant name cut off by the footer, which makes the firm the brand (§5).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dark marketing hero and an oversized name off the page edge are display, not function (§6.3), and the app has no name or mark to run large (§4).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "castle",
      "title": "Castle",
      "collection": "dither-mono",
      "page_parts": [
        "hero",
        "sign-up",
        "buttons-forms-cards"
      ],
      "description": "A split waitlist page on an off-white background: on the left, a logo, a large old-style headline (letters with little feet), \"The waitlist is now open\", a line of text under it, an email field and a dark \"Join Waitlist\" button. On the right, a tall castle tower (it also reads as a chess rook) made of coarse black-and-white dots, cut out against the same off-white and running off the top, right and bottom edges.",
      "note": "A waitlist cut down to the essentials; the dotted picture carries all the personality.",
      "keywords": [
        "grain",
        "photographic",
        "halftone",
        "dither",
        "monochrome"
      ],
      "vocabulary": [
        "1-bit bitmap castle illustration",
        "huge serif display",
        "stark two-field layout",
        "black CTA block"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Castle",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "castle.png",
      "image_recipe": "[SUBJECT: medieval stone castle tower] as a 1-bit bitmap illustration, pure black pixels on white, coarse ordered-dither shading, chunky pixel-art edges at high resolution, isolated on white with hard silhouette, woodcut-meets-Macintosh energy",
      "composition": "isolated illustration on the right half of a white page; form column left; the hard silhouette gives text clean air",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A picture made of pure black-and-white dots carries the whole personality, far from the brand's colours (§3). The piece worth taking: a waitlist cut down to one field and one button — the single form field whose wording says what you get (brand sheet §12a).",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The calm split: an old-style headline and one action on an off-white page, with one strong picture on the other half running off the edges, which could be Mark's photograph or the aqueduct. Not the coarse black-and-white dot picture, and not the email waitlist box: the one action is getting in touch with Mark, not joining a list (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a waitlist form whose personality is a dotted picture and a serif headline is decoration in a second family, against §3 and §6.3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "asterisk-login",
      "title": "Asterisk Login",
      "collection": "dither-mono",
      "page_parts": [
        "sign-up",
        "page-layout",
        "buttons-forms-cards"
      ],
      "description": "A login page: a white card on the left, set in from the edges on a dark grainy background, holds an asterisk mark above an old-style \"Welcome Back!\" heading (letters with little feet), email and password fields, a black Login button, and Google and X buttons. The right side is a heavily grained black-and-white photo of a person sitting on a grassy slope under a bright, cloudy sky, with a coarse grain and dot texture throughout.",
      "note": "Treat the login like a magazine spread: form on the left, picture on the right.",
      "keywords": [
        "grain",
        "photographic",
        "dither",
        "monochrome"
      ],
      "vocabulary": [
        "split-screen form + art",
        "grainy inverted B&W photo",
        "serif display",
        "asterisk glyph mark",
        "stark white panel"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Asterisk",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "asterisk-login.png",
      "image_recipe": "grainy black-and-white photograph of [SUBJECT: a person seated beneath a large tree], tonally inverted/solarized so foliage glows white against black sky, heavy film grain and noise, surreal negative-image mood, single human figure small in frame",
      "composition": "right panel of a split-screen login; left form panel is pure white; image cropped hard at the split",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Borrow the login as a two-page spread: white form panel on the left, picture panel on the right cut off sharply at the split, with the picture in Manta's own illustration style. Not the grainy inverted photo, the old-style font or the asterisk mark.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A sign-in page has no place on a brochure site with no accounts, shop or bespoke software (brand sheet §6), and the grainy black-and-white photo of a stranger says nothing about Mark.",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the app has no login, and a white form panel on a dark picture is the white block §6.7 forbids.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "dark-login-rock",
      "title": "Dark Login (Floating Rock)",
      "collection": "dither-mono",
      "page_parts": [
        "sign-up",
        "page-layout",
        "buttons-forms-cards"
      ],
      "description": "A dark login page split in two. The left half is charcoal, with a four-pointed sparkle logo, a \"Welcome Back!\" heading in old-style lettering (with little feet on the letters), Google and Apple sign-in buttons, email and password boxes, and a light \"Log In\" button. The right half is a grainy black-and-white photo of a figure in a long coat standing on a rock, looking up at a huge chunk of rock floating in the air with plants growing on it, with mist along the bottom.",
      "note": "The same half-form, half-picture login layout works in a dark version: a strange, dreamlike photo carries the whole mood so the form can stay plain.",
      "keywords": [
        "grain",
        "photographic",
        "dark",
        "monochrome"
      ],
      "vocabulary": [
        "grainy surreal B&W photography",
        "floating monolith imagery",
        "serif welcome display",
        "charcoal form panel",
        "split-screen"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of an unrecorded site",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "dark-login-rock.png",
      "image_recipe": "surreal black-and-white photograph: a massive [SUBJECT: inverted pyramid boulder] floating above a small human figure standing on a rock, heavy film grain, glowing white foliage spilling down dark cliff behind, single soft key light, dreamlike gravity-defying stillness",
      "composition": "right panel of a split-screen on charcoal; centered subject with vignette; form panel left",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A charcoal login page is a dark night-time background, and the brand sheet (§2) names no place for one; the dreamlike black-and-white photo breaks brand sheet §9. The one piece worth keeping: the same split layout the asterisk-login reference has.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A charcoal sign-in page with a dreamlike floating rock: a sign-in form the brochure site will never have (brand sheet §6), in a fantasy mood far from a practical infrastructure lawyer.",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the app has no login, and a dreamlike photo carrying the mood is decoration against §6.3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "ctgt-hero",
      "title": "CTGT (hero)",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A full-width aerial photo of a dark, jagged mountain ridge, with a pale, misty white sky filling the top half. The black headline \"The New AI Standard\" in a plain modern font sits centred in the empty sky, with a small \"Learn more\" link under it. The \"CTGT\" name and a small many-sided logo sit centred at the bottom edge, over the rock.",
      "note": "One huge picture and very few words: the sheer size of the image makes the company feel important and sure of itself.",
      "keywords": [
        "photographic",
        "monochrome"
      ],
      "vocabulary": [
        "vast B&W mountain photography",
        "mist atmosphere",
        "tiny centered sans",
        "extreme whitespace",
        "logo as anchor"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of CTGT",
      "site_url": "https://www.ctgt.ai/",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "ctgt-hero.png",
      "image_recipe": "vast aerial photograph of [SUBJECT: a jagged mountain ridge] in desaturated slate tones, surrounding peaks fading into pale mist, upper half of frame pure fog-white sky for headline space, epic quiet scale, no people, matte cinematic grade",
      "composition": "full-bleed; fog-white upper half is the headline zone with tiny centered type; ridge fills the lower half",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Small centred text over a vast black-and-white misty scene is exactly the cold, clinical, look-how-serious-we-are feel the brand sheet (§1) names as the enemy. The one piece worth keeping: the logo alone, anchoring the bottom of the opening screen.",
          "sheet_section": "§1"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A vast, cold mountain under a few words is built to make a company look big and sure of itself: the established-firm voice Mark rejects, with nothing of the man in it (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a huge picture with few words spends the first screen on mood, where §6.2 wants each page to open on its task.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "ctgt-alt",
      "title": "CTGT (alt hero)",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A full-width photo of a green, rocky mountain ridge rising to the right, with its peaks disappearing into white fog at the top and the bottom of the page fading to black. On the left, in the pale fog, is a headline whose first words are black and the rest grey, a short paragraph, and one black rectangular button. A small line-drawn logo sits top left and a few menu links and an outlined button sit top right.",
      "note": "A headline can stress its key words by making them darker and the rest lighter, without making anything bigger.",
      "keywords": [
        "photographic"
      ],
      "vocabulary": [
        "two-tone headline black-to-gray",
        "fog gradient",
        "small black CTA block",
        "left-aligned column",
        "green-graded crags"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of CTGT",
      "site_url": "https://www.ctgt.ai/",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "ctgt-alt.png",
      "image_recipe": "moody photograph of [SUBJECT: sharp green mountain crags] with fog pouring over ridgelines, deep green-slate grade, left third of frame dissolving to soft white fog for text column, bottom fading to near-black, alpine gravitas",
      "composition": "full-bleed; left third dissolves to fog-white for the text column; image darkens toward the bottom",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take the two-tone headline, stressing words by darker and lighter colour rather than size, which Manta already does in its wordmark and can do in the dark blue-green and lagoon text on the pale sand page colour. Not the photograph, the fade into fog, or the darkening at the bottom.",
          "sheet_section": "§4"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The two-tone headline, which could be set in the logo's own pair: the key words in logo blue or site text grey, the rest in the lighter panel grey (brand sheet §2, still open). Not the misty mountain, the fade to black, the spaced capitals in the menu or the Fortune 500 copy, which speaks as a firm (§5).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take stress by tone at one size: key words in ink, the rest in muted (§2's tokens), to rank a row's words without enlarging them, a difference that marks rank (§6.3). Cut the mountain photo, the fog and the black button.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "nexora",
      "title": "Nexora",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A full-width photo of sea cliffs at sunset: a teal sky and sea, one glowing orange-red strip on the horizon, and a lone dark figure standing in a field of red flowers looking out to sea. A bold white headline, \"AI That Works Like Your Best Team Member\", sits on the left in the upper sky, with a short paragraph, a white rounded button and a \"Watch Demo\" link below it. A slim menu bar with logo, links and a rounded \"Get Started Free\" button runs along the top; three short feature labels with double-arrow markers and a \"Scroll to Down\" prompt run along the bottom edge.",
      "note": "The colour tint of the whole photo can be the brand: one cool colour everywhere, broken by a single warm glow.",
      "keywords": [
        "photographic",
        "seascape",
        "dawn"
      ],
      "vocabulary": [
        "teal-graded coastal photography",
        "ember sunset accent",
        "clean white sans",
        "scroll cue marginalia",
        "footer feature ticker"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Nexora",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "nexora.png",
      "image_recipe": "cinematic photograph of [SUBJECT: coastal cliffs meeting the sea] at dusk, entire scene graded deep teal, single ember-red sun glow at the horizon line, field of dark wildflowers with red blooms in foreground, lone distant silhouette optional, heavy atmospheric haze, matte film finish",
      "composition": "full-bleed dusk scene; headline sits top-left on the darkened sky; feature ticker runs along the bottom",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "A teal world with one glowing warm horizon shows brand sheet §3's rule, warm colours for doing and cool colours for reading, in a single picture, with the sunset sitting where the coral button goes. Not the photograph, and not white text on teal (brand sheet §2: the dark blue-green on turquoise). The row of feature labels along the bottom is a second thing worth taking.",
          "sheet_section": "§3"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A stock-style AI product opening, a stranger at sunset with \"Get Started Free\" buttons and a feature ticker, says nothing about Mark, and the lone-figure-at-the-cliff mood is a sales pitch, not a person (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a tinted photo as the brand with a warm glow is a picture hero outside the blue palette (§2) that marks nothing (§6.3).",
          "sheet_section": "§2"
        }
      }
    },
    {
      "id": "prompting-company",
      "title": "The Prompting Company",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A full-screen photo of the top of an orange Golden Gate Bridge tower rising out of fog into a hazy blue sky. Above the headline sits a small \"Backed by Y Combinator\" line with an orange Y badge; below it are a centred headline in large old-style lettering (with little feet on the letters), \"Get discovered & used by ChatGPT\", a plain subheading, and one rounded \"Start free trial\" button. Menu links and two more buttons sit in a slim top bar, and a small label floats near the bottom over the fog.",
      "note": "A softer take on the big-photo opening screen: elegant old-style lettering and gentle fog in place of plain type and harsh rock.",
      "keywords": [
        "photographic"
      ],
      "vocabulary": [
        "SF fog photography",
        "centered serif display",
        "airy pastel sky",
        "pill CTAs",
        "small-caps masthead"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of The Prompting Company",
      "site_url": "https://promptingcompany.com/",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "prompting-company.png",
      "image_recipe": "soft photograph of [SUBJECT: suspension bridge towers] emerging from a sea of fog, airy pastel blue-pink sky occupying upper two-thirds, warm rust-red structure as the only saturated element, gentle morning light, serene monumental calm",
      "composition": "full-bleed; pastel sky upper two-thirds carries a centered serif headline; subject rises from the bottom edge",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take a warm-coloured subject rising from the bottom edge into a pale sky that holds the centred headline: one warm object in a cool setting. Not the old-style lettering, the photo fog, or the rounded buttons.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A real piece of infrastructure rising from the bottom edge into a calm, muted sky that holds one centred old-style headline and one button: the same arrangement could hold a photograph from Mark's projects, or the aqueduct once the opening animation has built it. Not the Y Combinator badge, the sign-in and free-trial buttons or the startup copy, which are product chrome on a site that sells nothing (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a big-photo opening with old-style serif lettering puts mood before the task (§6.2) and adds a second family against §3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "climora",
      "title": "Climora",
      "collection": "data-as-texture",
      "page_parts": [
        "hero"
      ],
      "description": "An opening screen with a dark teal sky. On the left sit a five-star \"Accuracy & Reliability\" line, a white headline in a plain modern font, \"Real-time climate intelligence for every smart decision.\", a short paragraph, and two buttons (solid amber and dark grey). Orange sunset clouds fill the whole bottom of the screen and rise highest on the right, covered in a fine grid of tiny number-like characters so the clouds look like they are made of data. A menu bar with logo, links, a \"Sign In\" and an amber \"Get Started\" button runs across the top.",
      "note": "The clouds are the data: the texture of the picture itself tells the story of what the product does.",
      "keywords": [
        "photographic",
        "night",
        "dawn",
        "ascii"
      ],
      "vocabulary": [
        "clouds rendered from amber binary characters",
        "dark teal sky",
        "data-as-material",
        "golden accent CTAs",
        "star-rating chip"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Climora",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "climora.png",
      "image_recipe": "towering cumulus [SUBJECT: clouds] at golden hour against a dark teal sky, cloud surfaces rendered from thousands of tiny amber monospace binary digits (0s and 1s) varying in density with the light, photographic composition, data-as-material texture readable up close, dark moody upper sky for headline",
      "composition": "full-bleed dark sky; headline left on the darkest area; data-clouds fill the lower right",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Amber clouds on a dark teal sky are the brand's night colours, the dark blue-green with amber, so this fits only as the background of a rewards screen (brand sheet §2, §3: amber is for rewards only). Not the texture of tiny characters, the golden button or the five-star badge.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Clouds made of tiny numbers, a five-star badge, a sign-in button and amber \"Get Started\" buttons are data-product chrome, busy where Mark wants calm (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dark photo hero with orange buttons is decoration ahead of the task, against §6.3 and the one blue palette of §2.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "ascii-web-section",
      "title": "ASCII Web Section",
      "collection": "data-as-texture",
      "page_parts": [
        "features",
        "page-layout",
        "buttons-forms-cards"
      ],
      "description": "A white finance web page, shown as a screen recording on a black frame. Under a heading in old-style lettering (with little feet on the letters), \"Custom Market Predictions across the globe\", the left side holds a large globe drawn entirely from tiny blue 0s and 1s, and the right side holds a paragraph, an on/off switch, and a dotted panel with small profile photos and a \"See the complete market analysis\" link. Below a row of category tabs, rows of cards repeat the same tiny-character drawings (a swirling circle, an eye-like shape, a head and shoulders, an S-shaped ribbon), next to cards with old-style titles, 1D/7D/1M time buttons and \"Expand\" or \"Copy link\" buttons.",
      "note": "Proof that the trick works on a white page too: pictures built out of tiny typed characters (ASCII art) used as the product's own artwork.",
      "keywords": [
        "ink-line",
        "ascii"
      ],
      "vocabulary": [
        "blue ASCII-character illustrations",
        "white editorial ground",
        "serif headlines",
        "card grid with expand chips",
        "globe-as-characters"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of an unrecorded site",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "ascii-web-section.png",
      "image_recipe": "[SUBJECT: a globe] illustrated entirely from small blue monospace characters on pure white, character density forming continents and shading, sparse and airy, technical-poetic, crisp legible glyphs, generous white margin",
      "composition": "inline illustration inside a white editorial card grid - NOT a background; the art floats beside copy at partial width",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "An illustration set beside the text at part width inside a calm white grid of cards, for screens with nothing in them yet and for feature cards, never as a background. Not the tiny-character drawings or the old-style headings.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The white grid of hairline-ruled cards with old-style titles could carry Mark's 24 articles and presentations as a quiet list Angélique adds a card to (brand sheet §6). Not the pictures made of 0s and 1s, the time buttons, the tabs or the toggle: finance-product chrome that adds the busyness Mark rejected.",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: typed-character artwork marks no state, rank or warning (§6.3), and its serif display type departs from the one family in §3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "igloo",
      "title": "IGLOO",
      "collection": "page-is-3d-world",
      "page_parts": [
        "hero"
      ],
      "description": "A full-screen 3D computer image of an igloo on a snowy mountain slope, all in cold blue-greys except for bright white light glowing through the blocks at the top and back of the igloo. A chunky, pixel-style \"IGLOO\" name and a couple of short lines of text sit in the empty top-left corner. The igloo sits right of centre, leaving most of the picture as open, empty mountainside.",
      "note": "One lit object, done as a live 3D scene in the browser: a single glowing thing in a world of one colour pulls every eye to it.",
      "keywords": [
        "3d",
        "dither",
        "monochrome"
      ],
      "vocabulary": [
        "monochrome 3D ice world",
        "glowing translucent material",
        "decrypt scramble text",
        "mono labels",
        "single hero object"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of IGLOO",
      "site_url": "https://www.igloo.inc/",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "igloo.png",
      "image_recipe": "monochrome 3D render of [SUBJECT: an igloo of glowing ice blocks] on an endless snow plain, translucent blocks lit from within (cool white glow), overcast gray-blue palette, soft volumetric snow haze, distant dunes of snow, single hero object composition, photoreal CG finish",
      "composition": "full-bleed monochrome scene; single glowing object right-center; headline and mono labels sit top-left in the haze",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A one-colour 3D computer render: not illustration, and not Manta's colours. Only the idea of one lit object in an otherwise empty world carries over.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A single built structure, made of visible blocks, as the only lit subject in a quiet one-colour scene: the place the opening animation could end, with the finished aqueduct standing alone before the dissolve to the homepage. Not the live 3D scene, the snow world or the pixel lettering: the build that must land exactly on the logo stays hand-built SVG (brand sheet §7), and a 3D engine is bespoke software on a brochure site (§6).",
          "sheet_section": "§7"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a full-screen 3D scene puts a picture before the task the first screen must open on (§6.2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "juris",
      "title": "Juris",
      "collection": "classical-remix",
      "page_parts": [
        "hero",
        "sign-up",
        "buttons-forms-cards"
      ],
      "description": "The right half of the page is an old oil-painting figure of Lady Justice in flowing pink and cream robes, holding scales and a sword, against a painted blue sky with clouds. The left half, on the same blue, has a small \"New: Multi-Jurisdiction Support\" label, a white headline \"Legal intelligence for Everyone.\" with the last word in slanted old-style lettering, a short paragraph, and a white chat box with an attach button, a location tag, a microphone and a dark round send button. The menu links sit in a pale see-through strip at the top, with a black \"Start With Juris\" button.",
      "note": "A centuries-old painting makes a legal AI product feel human, and lends it that old art's weight and trust.",
      "keywords": [
        "photographic",
        "hand-lettered",
        "painterly"
      ],
      "vocabulary": [
        "Renaissance Lady Justice painting",
        "soft sky blue ground",
        "serif italic emphasis word",
        "rounded glass input",
        "gold scale details",
        "badge chip"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Juris",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "juris.png",
      "image_recipe": "Renaissance oil painting of [SUBJECT: an allegorical robed figure holding golden scales and sword], standing among soft cumulus clouds on a cornflower-blue sky, warm flesh tones, flowing cream-and-coral drapery, gold accents, visible canvas texture, left half of sky kept clear for text",
      "composition": "right two-thirds of the hero; the painting's sky continues into the page background so the left text column sits on the same blue; input bar overlaps the bottom",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take the painting's sky carrying on into the page background so the text column sits on the same blue, and the search box overlapping the lower edge of the opening screen. Not the Renaissance figure, the frosted-glass input box, or white text on blue (brand sheet §2).",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Lady Justice beside an AI chat box is a legal product's cliché, not a person: Mark's legal background should show in him and his words, not in borrowed allegory (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an old painting lending trust is decoration in a functional reference tool (§6.3), and the serif italic breaks §3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "break-the-pattern",
      "title": "Break the Pattern",
      "collection": "classical-remix",
      "page_parts": [
        "hero"
      ],
      "description": "Michelangelo's two almost-touching hands from \"The Creation of Adam\" fill a dusty slate-blue screen, with a visible canvas-cloth texture and clouds along the bottom. Thin dashed circles, one inside another, are centred on the meeting fingertips. Below the hands, centred, a small \"Neuroscience-Backed\" label sits over a large headline in old-style lettering (with little feet on the letters), \"Break the Pattern. Rebuild Your Life.\", with some words white and some grey, then a subheading and two rounded buttons in typewriter-style lettering.",
      "note": "A famous old painting marked up with thin circles like a technical diagram, so the ancient image reads as something being studied.",
      "keywords": [
        "photographic",
        "grain",
        "engraved",
        "dawn",
        "painterly"
      ],
      "vocabulary": [
        "Creation of Adam crop",
        "canvas grain texture",
        "serif + mono type mix",
        "orbit-line overlay",
        "dusty blue palette"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of an unrecorded site",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "break-the-pattern.png",
      "image_recipe": "tight crop of [SUBJECT: two Renaissance-painted hands reaching toward each other] in Michelangelo fresco style, dusty slate-blue sky ground, heavy canvas/linen grain over everything, thin white dashed orbit lines and a small node circle annotating the gap between fingertips, muted clouds below",
      "composition": "full-bleed and slightly dimmed; centered serif headline sits directly on the canvas grain in the gap between the hands",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A classical painting under a canvas texture with circles drawn over it: the brand sheet (§8) has ruled out the old engraved-print look, and §9 leads with illustration. The one piece worth keeping: the headline placed in the empty gap inside the picture.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Michelangelo's hands under \"Break the Pattern. Rebuild Your Life.\" and a free-training button is a self-help campaign, the slogan-led tone Mark called an advocacy platform rather than a marketing vehicle (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the diagram circles over a painting are ornament, not a marked difference (§6.3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "marble",
      "title": "MARBLE",
      "collection": "illustrated-storybook",
      "page_parts": [
        "hero",
        "sign-up",
        "buttons-forms-cards"
      ],
      "description": "A full-screen painted picture of a bright blue sky with white clouds, a small rocky island with a lighthouse, and a child in a red kayak paddling across a deep blue sea. Huge chunky white letters spelling \"MARBLE\" fill the sky, with the island's rocky peak rising in front of them. Below, an old-style subheading (with little feet on the letters) reads \"An interactive world built to keep kids curious, not quiet\", above a sign-up form with see-through name and email boxes and a red \"Join our beta\" button; the colours are sky and sea blues, white lettering and red for the kayak and button.",
      "note": "The letters of the name can act as windows onto the illustrated world behind them.",
      "keywords": [
        "organic-curve",
        "saturated",
        "seascape",
        "hand-lettered",
        "painterly"
      ],
      "vocabulary": [
        "giant chunky wordmark masking sky",
        "storybook sea illustration",
        "serif subline",
        "red pill CTA",
        "type-as-window"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of MARBLE",
      "site_url": "https://withmarble.com/",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "marble.png",
      "image_recipe": "storybook illustration of [SUBJECT: a rocky island with a lighthouse] in a bright blue sea, towering cumulus clouds, a child in a red kayak paddling toward it, Ghibli-adjacent painted style, saturated blues with red accent, wide calm water foreground for UI elements",
      "composition": "full-bleed illustration; a giant wordmark masks into the sky; the calm water at the bottom holds form inputs",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take a blue sea-and-island world with one red thing in it (the kayak, the main button), and the sign-up form sitting on calm water at the bottom. The painted storybook look is one to try in the background-art trials (lucmoseley/mantahostels#3059); not the name's letters used as windows onto the picture, which brand sheet §5 forbids.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A children's storybook world with a giant bubbly name and a beta sign-up is the opposite of an experienced advisor speaking to development-bank staff (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an illustrated marketing hero with a saturated red button, which §6.7 forbids.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "vitra",
      "title": "Vitra",
      "collection": "illustrated-storybook",
      "page_parts": [
        "hero",
        "sign-up",
        "page-layout"
      ],
      "description": "A waitlist page split down the middle. The left half is pale grey fading to blue at the top, with a dark-green logo, a large dark-green headline in a plain modern font, \"Good things are on the way.\", a short line of text, an email box, a dark-green \"Join Waitlist\" button, and a row of five small profile photos with \"Join 1200+ others\". The right half is a warm painted picture of a young man in a blue shirt looking at his phone among tropical leaves and orange flowers, with a pale apartment building behind him that carries on faintly across the join into the left half.",
      "note": "A picture on one side and calm, simple text on the other gives a page warmth without clutter.",
      "keywords": [
        "flat-vector",
        "organic-curve",
        "tropical",
        "saturated",
        "painterly"
      ],
      "vocabulary": [
        "painterly lush illustration",
        "deep green display sans",
        "split panel layout",
        "avatar social proof row",
        "warm florals"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Vitra",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "vitra.png",
      "image_recipe": "painterly illustration of [SUBJECT: a person reading on a balcony] surrounded by lush tropical foliage and orange flowers, warm evening light on a pale apartment building behind, gouache animation-background style, saturated greens with coral accents, composed for a right-side vertical panel",
      "composition": "right vertical panel of a split layout; left panel is flat pale ground with text; illustration crops at the panel edge",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Take the split: a flat, pale text panel on the left and a picture panel on the right cut off at the page edge, with warm flowers as the accent, as art for first-time setup screens and screens with nothing in them yet. Not the large dark-green plain lettering, or the row of customer faces used as proof that others have joined; the painted look is one to try (lucmoseley/mantahostels#3059).",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The building in the picture carrying on faintly across the join into the plain text panel: the aqueduct, or a photograph of one of Mark's projects, could fade behind his words the same way. Not the waitlist box or the row of faces with \"Join 1200+ others\": the one action is getting in touch with Mark (brand sheet §1), and no counts or endorsements may be invented.",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: half the width goes to an illustration, where §6.1 wants the width for the task's columns, and its green breaks the blue palette (§2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "linq",
      "title": "linq",
      "collection": "illustrated-storybook",
      "page_parts": [
        "hero"
      ],
      "description": "A full-screen hazy painted landscape (a misty lake, trees, a distant city skyline and glowing clouds) is darkened and fades to near-black at the bottom. A dark rounded phone-style panel showing a text-message chat with a voice note floats in the middle, above a large bold white headline in a plain modern font with dark boxes of highlight behind some of its words. A slim menu runs across the top, and a light \"Try sandbox\" button and a \"Talk to an Expert\" link sit at the bottom.",
      "note": "A storybook painting turned dark: a painted world dimmed so the product's own screens stand out in front of it.",
      "keywords": [
        "dawn",
        "painterly"
      ],
      "vocabulary": [
        "painterly dusk landscape",
        "dimmed vignette",
        "centered phone UI",
        "highlight-boxed headline words",
        "muted city silhouette"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of linq",
      "site_url": "https://linqapp.com/",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "linq.png",
      "image_recipe": "painterly dusk landscape of [SUBJECT: a park lake with a distant city skyline], heavy storm clouds with warm light breaks, muted greens and grays, entire scene dimmed 40% as if behind a dark veil, storybook detail in trees and water, calm melancholy mood",
      "composition": "full-bleed but dimmed ~40% behind a centered UI mockup; headline overlays the darkest lower zone",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A painted world dimmed by about forty percent behind a picture of the product, on a dark page that runs on with no frame: the opposite of the loud, bright daytime opening screen in brand sheet §2. The one piece worth keeping: headline words with boxes of highlight behind them.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A dimmed painted landscape behind a phone chat mock-up and \"Try sandbox\" buttons is developer-product chrome for software Mark does not sell (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dimmed painting behind a dark marketing hero is decoration on a dark page, against §6.3 and the light palette of §2.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "nightlife-refined",
      "title": "Nightlife, Refined",
      "collection": "classical-remix",
      "page_parts": [
        "hero"
      ],
      "description": "A dark cocktail-bar web page, captured from a video (a \"0:02\" timer shows bottom left). The left side is near-black, with a small \"Rated 5 stars by 2,000+ guests\" badge, a large white headline, \"Nightlife, Refined.\", in lettering built from dots like an old electronic display, a short paragraph, a white rounded \"Reserve a Table\" button and a plain \"Book Now\" link. On the right, in front of a red-orange panel, a classical statue of a bearded man lit green holds a martini glass, with glowing orange and yellow letters and symbols scattered over his body like falling data.",
      "note": "Dot-matrix lettering (letters built from dots) and a statue dusted with digital symbols: an ancient figure wired into a nightclub.",
      "keywords": [
        "photographic",
        "night",
        "dense",
        "saturated",
        "ascii"
      ],
      "vocabulary": [
        "green classical statue holding cocktail",
        "deep red-black ground",
        "dot-matrix display type",
        "glyph rain overlay on figure",
        "pill CTAs",
        "avatar rating chip"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of an unrecorded site",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "nightlife-refined.png",
      "image_recipe": "a weathered [SUBJECT: classical marble statue with verdigris patina holding a cocktail glass], dramatic deep-red and black nightclub lighting, cascading amber ASCII glyphs and numerals overlaying the figure like digital rain, near-black left half for text, moody cinematic key light",
      "composition": "right-half figure against the red glow; left half falls to near-black for the headline; glyph rain bleeds toward center",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A deep red-and-black background counts as a warm background, the one thing brand sheet §12 flatly forbids, and dot-matrix lettering breaks brand sheet §4. The one piece worth keeping: nightlife is one of the night settings §2 names, so a nightlife opening screen on the dark blue-green is allowed — with the mascot, not a statue.",
          "sheet_section": "§12"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A cocktail bar's red-and-black page, dot-matrix lettering and a statue holding a martini have nothing to say to development-bank staff choosing an advisor (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a dark page with a saturated red-orange block, the jarring fill §6.7 forbids.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "yieldstream",
      "title": "YieldStream",
      "collection": "classical-remix",
      "page_parts": [
        "hero"
      ],
      "description": "A near-black opening screen, captured from a video (a \"0:05\" timer shows bottom left). On the right is an old engraving-style drawing of a muscular winged angel with a halo, coloured in warm skin tones and blue, broken up by clusters of tiny typed characters and rainbow-edged glitch streaks. On the left sit a large off-white headline in old-style lettering (with little feet on the letters), \"Yield aggregation reimagined from first principles\", a short line of text and a rectangular outlined \"Launch App\" button, with small ringed planets in the lower left.",
      "note": "An old engraving broken up with a digital glitch effect (datamosh: deliberately smeared, broken-up video), so the angel is literally \"streaming\".",
      "keywords": [
        "engraved",
        "dark",
        "hand-lettered",
        "dither",
        "ascii",
        "glitch"
      ],
      "vocabulary": [
        "vintage engraved angel illustration",
        "datamosh glitch streaks",
        "terminal digit clusters",
        "serif display on near-black",
        "tiny planet renders",
        "ghost-button CTA"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of YieldStream",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "yieldstream.png",
      "image_recipe": "vintage colored engraving of [SUBJECT: a winged angel in motion], hand-etched linework and muted flesh tones, corrupted by horizontal datamosh glitch streaks and scattered terminal digit clusters, near-black ground, small holographic planets floating below, chromatic aberration on the wing edges",
      "composition": "right-half figure on near-black; serif headline owns the left; glitch streaks may cross into the text zone sparingly",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "An engraving plus a glitch effect: the engraved look is one the brand sheet closed when the logo was chosen (§8), and the glitch piles a second heavy effect on top. Nothing here is worth keeping.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A glitch-streaked angel on black for a crypto yield app is the crypto chrome and visual noise furthest from a calm personal-advisor site (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a glitched engraving on black is decoration (§6.3), with serif display type against §3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "cogni",
      "title": "Cogni",
      "collection": "luminous-futurism",
      "page_parts": [
        "hero"
      ],
      "description": "A near-black opening screen with glowing bands of light sweeping in curves from the upper left down to the lower right, shading from green through white to blue. A small line, \"AI-native. Built for what's next\", sits above a large centred headline: \"Intelligence That Moves\" in a plain modern font, then \"You Forward.\" in slanted old-style lettering that shades from green to blue. An old-style logo and plain menu links run across the top; a cream \"See Our Work\" button and a \"Learn More\" text link sit below the subheading.",
      "note": "Swap the landscape for pure light: you get mood and atmosphere without showing any real place.",
      "keywords": [
        "dark",
        "saturated",
        "light-trails"
      ],
      "vocabulary": [
        "long-exposure light streak photography",
        "green-to-blue gradient trails",
        "dark botanical ground",
        "serif italic emphasis words",
        "cream pill CTA",
        "centered column"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Cogni",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "cogni.png",
      "image_recipe": "long-exposure photograph of [SUBJECT: sweeping light trails] flowing diagonally across a near-black ground, luminous green-to-cyan gradient streaks with soft bloom, deep shadow upper half for headline, elegant motion energy, no objects, cinematic contrast",
      "composition": "full-bleed; light trails sweep the lower-left; upper half stays near-black for a centered headline",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Streaks of light on black, like a long-exposure photo, are the same glowing \"AI\" look as the nebula and stardust references. The one piece worth keeping: the cream rounded button standing out as the only light object on a dark background.",
          "sheet_section": "§9"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Glowing green-to-blue light streaks on black under \"AI-native\" are AI-product chrome, the polished-agency look Mark set himself against (brand sheet §5).",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: light streaks on black set a mood and mark nothing (§6.3); the green serif italic breaks §2 and §3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "visora",
      "title": "Visora",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A cream-coloured page, most of it empty pale sky, with a large black headline in a plain modern font, \"A Unified Platform for All Your Operations.\", a short line of text and a small flat grey \"Request a Demo\" button in the upper left. A dark desert dune runs along only the bottom fifth of the screen, with a single silhouetted figure in a long dress or coat and a hat walking along its ridge. A menu bar runs across the top, and three social links sit on the dune in the bottom right.",
      "note": "One figure, one dune, one headline: the sheer sense of size does all the work.",
      "keywords": [
        "photographic"
      ],
      "vocabulary": [
        "cream desert dunescape",
        "lone walking silhouette",
        "giant near-black sans headline",
        "vast empty sky",
        "flat gray CTA block",
        "footer social row"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Visora",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "visora.png",
      "image_recipe": "minimal photograph of [SUBJECT: a lone figure walking along a desert dune ridge] at dusk, vast cream-white empty sky filling the top 70% for typography, dune shadows in deep brown-black, tiny human scale against emptiness, warm muted grade, meditative stillness",
      "composition": "full-bleed; cream empty sky fills the top 70% as the text zone; dune and figure run along the bottom edge",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take the cream empty sky as the space for text, with the scene along the bottom edge and one figure for scale; this cream only nearly matches the pale sand page colour. Not the photograph or the flat grey button. The brand's opening-screen background is turquoise, so this is the layout for a destination's opening screen, not the homepage.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "A warm cream ground, close to the muted colour or legal-pad yellow Mark floated, left mostly empty for the headline, with one low horizon along the bottom where the aqueduct could stand once it is built. Not the \"Request a Demo\" button, the log-in link or the platform copy, which speak as a software firm, not as Mark (brand sheet §5).",
          "sheet_section": "§2"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a mostly empty photo first screen is the opposite of opening on the task (§6.2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "stillness-voxel",
      "title": "Stillness",
      "collection": "data-as-texture",
      "page_parts": [
        "hero"
      ],
      "description": "An off-white page with a large black headline in old-style lettering (with little feet on the letters), \"Meditation without the mysticism. Just the science. Just the practice.\", with \"the mysticism.\" in sage green, then a grey subheading and two rounded-corner buttons (dark green and outlined). The lower half of the first screen is a wide landscape built from small 3D blocks: blue back ridges, white peaks with coral bands, a blue river and clusters of green trees, running to the bottom and side edges. The menu is a plain logo, five text links and a dark green \"Sign In\" button.",
      "note": "A calm meditation landscape built out of little digital blocks (voxels, like Minecraft): a digital material for a peaceful subject.",
      "keywords": [
        "3d",
        "geometric",
        "pastel"
      ],
      "vocabulary": [
        "voxel-rendered landscape",
        "pixel mountains and river",
        "serif headline with green emphasis",
        "clean white ground",
        "muted blue-coral-green palette",
        "soft product buttons"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Stillness",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "stillness-voxel.png",
      "image_recipe": "[SUBJECT: a serene mountain landscape with river and pine trees] built entirely from small 3D voxels, Minecraft-diorama style at high fidelity, STRICT muted palette: slate-blue and dusty navy with white snow, coral-salmon accent patches, sage-green foliage, no bright greens, no browns, soft even studio light, isolated diorama on a clean white ground with generous empty space above for typography",
      "composition": "isolated diorama occupying the lower half of a white page; headline sits in the clean white above; page background matches the white so the asset floats in the layout",
      "fit": {
        "manta": {
          "groups": [
            "destination-art",
            "page-background-art"
          ],
          "verdict": "adapt",
          "take": "A little model landscape floating on a white page, using only blue, coral and green. Not the 3D blocks, the old-style lettering or the muted green button; redraw the mountains in Manta's own illustration style.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "An old-style headline with one phrase in a muted colour on an off-white page, and a scene filling the lower half of the first screen: the finished aqueduct could take that lower half. Not the 3D blocks, the meditation-app copy or the Sign In button, which is software chrome on a brochure site (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: the voxel landscape is decoration (§6.3) in red and green the one blue palette does not hold (§2).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "roamfield",
      "title": "Roamfield",
      "collection": "print-tech-paper",
      "page_parts": [
        "navigation",
        "hero"
      ],
      "description": "A travel-booking page with a floating white rounded menu bar (logo, links and a black \"Book a trip\" button) over a full-screen old-fashioned landscape picture of an autumn valley with a winding river, printed entirely in coarse coloured halftone (the tiny-dot texture of old newspaper photos). A large centred black headline in a plain modern font, \"Made for travelers who'd rather drift than rush.\", and grey text sit in the pale sky, followed by a black rounded \"Find your stay\" button. The colours are warm autumn orange, yellow and green below a pale blue-white dotted sky, with a paper grain over everything.",
      "note": "The same trick as the Stillpage reference, stretched edge to edge: the whole scene is printed in halftone dots.",
      "keywords": [
        "engraved",
        "grain",
        "retro-poster",
        "saturated",
        "halftone"
      ],
      "vocabulary": [
        "halftone landscape illustration",
        "autumn palette dots",
        "serif display headline",
        "floating pill nav",
        "black pill CTA",
        "cream sky ground"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Roamfield",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "roamfield.png",
      "image_recipe": "pastoral landscape of [SUBJECT: autumn trees along a winding river], rendered as a vintage halftone print with coarse visible CMYK dots, warm oranges and greens against a cream paper sky, dot density fading toward the top for text space, nostalgic postcard composition",
      "composition": "full-bleed halftone scene; the cream sky at center holds the serif headline; pill nav floats on top",
      "fit": {
        "manta": {
          "groups": [
            "destination-art"
          ],
          "verdict": "adapt",
          "take": "Take the pale sky holding the headline, with the whole scene below done in one consistent style; redrawn in Manta's own illustration style it becomes the opening screen of a guide. Not the headline font; the halftone is one to try (lucmoseley/mantahostels#3059); the wording is a lodging brand's, so no words are borrowed.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A halftone-printed autumn valley under \"Book a trip\" is a leisure-travel mood, far from staff at development banks deciding whether to call an infrastructure advisor (brand sheet §1).",
          "sheet_section": "§1"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: an edge-to-edge halftone scene is texture for mood, not function (§6.3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "dualite",
      "title": "Dualite",
      "collection": "classical-remix",
      "page_parts": [
        "hero"
      ],
      "description": "A white page with a large black headline in old-style lettering (with little feet on the letters), \"A masterpiece needs more than tools. It needs a master.\", with \"masterpiece\" slanted, above a grey subheading, a blue rounded \"Book a call\" button and a white \"How it works\" button. The right half holds a large, grainy classical-style painting of a bearded man in blue and red robes reading a book, cut off by the right and bottom edges, over faint thin circles and lines in the background. A grey \"Trusted by\" line and five grey partner logos sit at the bottom left.",
      "note": "An old master figure on a light, white page: the bearded scholar sells the product just by being shown reading.",
      "keywords": [
        "photographic",
        "grain"
      ],
      "vocabulary": [
        "grainy classical philosopher illustration",
        "serif italic emphasis word",
        "white ground with thin orbit lines",
        "blue pill CTA",
        "trust logo row",
        "warm red-blue drapery"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of Dualite",
      "site_url": "https://dualite.dev/partner",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "dualite.png",
      "image_recipe": "grainy vintage color illustration of [SUBJECT: a bearded philosopher in blue robe and red drapery reading a book], engraved-poster texture, isolated on a clean white ground with faint thin orbit lines behind, warm classical palette, right-side placement leaving left half empty for text",
      "composition": "right-half figure on white; faint orbit lines continue behind the left text column; logo row runs below",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take a figure at full size on the right half with the text on the left on a white background: the same layout as the mascot's opening screen. Not the classical engraving-style figure, the slanted old-style lettering, or the circling lines.",
          "sheet_section": "§8"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The arrangement with Mark in the scholar's place: a real photograph of him at full height on the right, his own words in an old-style headline on a white page on the left, and one blue \"Book a call\" button close to the logo blue (brand sheet §5). Not the classical painted figure or the orbit lines, and not the \"Trusted by 100k+ users\" logo row: no counts or client logos are held, and none may be invented.",
          "sheet_section": "§5"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a painted figure selling by association is decoration (§6.3), with serif display type against §3.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "journey-ascii-login",
      "title": "Begin Your Journey",
      "collection": "data-as-texture",
      "page_parts": [
        "sign-up",
        "page-layout",
        "buttons-forms-cards"
      ],
      "description": "A login page split in two. The left half is white, with a folded-map icon, the heading \"Begin Your Journey\" in squared-off, techy lettering, labelled email and password boxes, a dark \"INITIALIZE ACCESS\" button, a \"Continue with Google\" button and small legal links. The right half is one full-height picture of a hooded figure seen from behind against a pale sky, drawn entirely in rows of small dark-grey typed characters on white (ASCII art).",
      "note": "The whole right half is a single picture drawn in typed characters, so texture is the only decoration the page needs.",
      "keywords": [
        "ink-line",
        "geometric",
        "ascii",
        "monochrome"
      ],
      "vocabulary": [
        "full-bleed ASCII art panel",
        "grayscale character-density image",
        "techno display font",
        "split-screen form + art",
        "letterspaced CTA",
        "monochrome restraint"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of an unrecorded site",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "journey-ascii-login.png",
      "image_recipe": "[SUBJECT: a sailboat on calm water under a crescent moon] rendered entirely as grayscale ASCII art, thousands of monospace characters varying in density to form the image, black characters on white, crisp legible glyphs, full-bleed vertical panel composition",
      "composition": "right panel of a hard vertical split - full-bleed ASCII art; white form panel left",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Widely spaced, techy capital letters on every control break brand sheet §4's rules on capitals and fonts, and the character art is the only decoration. The one piece worth keeping: the same split login layout the asterisk-login reference has.",
          "sheet_section": "§4"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A sign-in page with \"INITIALIZE ACCESS\" in techy capitals and character art has no place on a brochure site with no accounts (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: giving half the screen to texture wastes the width §6.1 wants used for the task.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "crix-dreamscape-product",
      "title": "CRIX - Dreamscape Product",
      "collection": "product-led-minimalism",
      "page_parts": [
        "pricing",
        "footer",
        "page-layout",
        "buttons-forms-cards"
      ],
      "description": "A full web page for a project and task-management tool, shown as two long columns of sections laid over a soft photo of misty pastel mountains and a flower field. The sections run through an opening screen with a dashboard picture, a statement paragraph, three numbered cards, feature cards, a dark \"How the Platform Works\" section, a white pricing section with three plan cards (the middle one tagged as recommended, with a black button), a testimonial on white, a dark closing section with a sign-up card, and a footer with huge faint \"CRIX\" letters over the landscape. Headlines are bold, plain modern lettering in black and grey, and the product is shown as light dashboard screenshots.",
      "note": "Let one dreamlike landscape set the mood, then reuse it behind the product cards and the footer to tie the whole page together. It shows full page sections, pricing, a testimonial and a closing call to action, but its wording and endorsements are mock-up content, not real facts to reuse.",
      "keywords": [
        "photographic",
        "dawn"
      ],
      "vocabulary": [
        "pastel sunrise above cloud-covered mountains",
        "surreal architectural portal",
        "floating dashboard over landscape",
        "white fog fade into page content",
        "black-to-gray headline hierarchy",
        "rounded white cards with soft deep shadows",
        "alternating white and charcoal sections",
        "oversized translucent footer wordmark"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of CRIX",
      "licence": "No licence held — private reference only",
      "added": "2026-09-08",
      "file": "crix-dreamscape-product.png",
      "image_recipe": "dreamlike cinematic landscape of [SUBJECT: layered mountain peaks above a sea of clouds], soft peach and pale pink sunrise with powder-blue shadows, delicate alpine flowers at the lower edges, one minimal pale stone rectangular portal on the horizon, airy atmospheric depth and soft natural light, matte photographic treatment, upper third fading into almost-white open sky for headline space, central lower area kept calm for a separately composited product screenshot, no text, no logos, no dashboard or interface elements",
      "composition": "wide landscape behind a real HTML product screenshot centered in the lower half; headline sits upper-left in the pale sky with a separate CTA on the right; landscape and dashboard fade through white mist into the body. Reuse the landscape treatment in feature-card art and the footer; keep interface text, cards, and wordmark in code. This reference is a two-column presentation of a long page, not a two-column live-page layout.",
      "fit": {
        "manta": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Switching between white and charcoal sections puts a dark night-style background on a section just because, exactly what brand sheet §2 forbids, and on a busy software product page. The one piece worth keeping: the landscape fading through white mist into the page content.",
          "sheet_section": "§2"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "off-brand",
          "take": "A long software page of dashboards, pricing plans, alternating dark sections and a testimonial is the stacked, busy layout Mark rejected, on a site that sells nothing (brand sheet §6).",
          "sheet_section": "§6"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: a marketing page whose dark inverted bands are the blocks §6.7 forbids on a tinted page.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "sumi",
      "title": "SUMI",
      "collection": "ink-botanical",
      "page_parts": [
        "hero"
      ],
      "description": "A white page with a small spaced-out capitals line, a large black headline in a plain modern font, \"Order from Chaos\", a short grey subheading and a black rectangular \"REQUEST BETA ACCESS\" button. Below, a wide black-and-white ink-wash painting (brush and watered-down ink, as in Japanese sumi-e) of low hills and pine trees, with a starry mist rising between them, and one tiny human figure standing below it in the centre. Small menu words in capitals run across the top and a small status line and version number sit at the bottom of the otherwise empty white page.",
      "note": "An ink-wash painting makes black and white look rich without any dotted texture, and fits a whole galaxy of stars inside the brushstrokes.",
      "keywords": [
        "organic-curve",
        "monochrome"
      ],
      "vocabulary": [
        "sumi-e ink wash landscape",
        "galaxy speckle within ink clouds",
        "tiny lone figure",
        "vast white ground",
        "mono status marginalia",
        "small caps nav"
      ],
      "origin": "third-party",
      "source": "cth9191/taste-vault, Chase's screenshot of SUMI",
      "licence": "No licence held — private reference only",
      "added": "2026-07-20",
      "file": "sumi.png",
      "image_recipe": "sumi-e ink wash painting of [SUBJECT: mountain ridges with pine trees] dissolving into a starry galaxy cloud, black ink gradients with white star speckle, tiny lone human silhouette below, vast empty white paper above and around, meditative negative space, single accent nowhere - pure monochrome",
      "composition": "centered illustration in the lower two-thirds of a white page; headline centered above; vast white margins all around",
      "fit": {
        "manta": {
          "groups": [
            "footer-scene"
          ],
          "verdict": "adapt",
          "take": "Take the sparse brushed landscape with a lone figure and a speckle of stars: flipped to white marks on the dark blue-green night background, it is exactly what the footer brief asks for. Not the ink-wash painting style, the small computer-style status line, or the white page.",
          "sheet_section": "§3"
        },
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "One brushed ink scene in greys on a wide white page, with a single small figure for scale: the aqueduct could be drawn this way in the logo's grey, with Mark's words centred above it (brand sheet §4). Not the galaxy of stars, the spaced capitals, the \"Request beta access\" button or the status line, which are software chrome (§6).",
          "sheet_section": "§4"
        },
        "health-and-fitness": {
          "groups": [],
          "verdict": "off-brand",
          "take": "Nothing to take: ink-wash hero art sets a mood and marks no state or warning (§6.3).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "macgeorge-and-co",
      "title": "MacGeorge & Co.",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero",
        "page-layout",
        "contact"
      ],
      "description": "A dark, dimmed photo of a man fills the top screen, with three rounded translucent dark panels over it holding a serif name heading, a handwritten quote, a list of article headlines and a list of recent client requests. Below, a solid royal-blue band holds a centred serif heading, a short paragraph and a simple contact form with pill-shaped buttons in white and blue.",
      "note": "Mark likes the videos on this site: the darkened film that plays behind the opening screen (seen here as a still) and the short \"30+ years in 2 minutes\" introduction. But he finds the site \"much too busy\". Kept for the video, not the layout.",
      "keywords": [
        "photographic",
        "dark",
        "monochrome"
      ],
      "vocabulary": [
        "full-bleed darkened photo background",
        "translucent dark card overlay",
        "rounded-corner panels",
        "serif display heading paired with sans body",
        "handwritten script accent",
        "uppercase letter-spaced eyebrow label",
        "pill buttons",
        "solid cobalt blue contact band",
        "centred single-column form"
      ],
      "origin": "third-party",
      "source": "https://www.macgeorge.co.nz/",
      "site_url": "https://www.macgeorge.co.nz/",
      "licence": "No licence held — private reference only",
      "added": "2026-10-04",
      "file": "macgeorge-and-co.png",
      "project": "mmm-infra",
      "image_recipe": "Moody desaturated documentary portrait photograph, [SUBJECT: an older man in a business setting, face partly cropped and out of focus], heavily darkened with a charcoal overlay, soft low-contrast grey-brown tones, shallow depth of field, quiet and serious, with space left for text panels",
      "composition": "The photo runs full-bleed behind the whole opening screen, dimmed so it acts as texture, and the person sits half-hidden behind the right-hand text panels rather than being framed as a portrait.",
      "fit": {
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The video: a quiet film behind the opening screen, and a short film of the man himself introducing his career. Not the layout: three stacked see-through panels, a subscribe-and-sign-in box and a live clock are what make it \"much too busy\" (brand sheet §6).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "infralegal",
      "title": "Infralegal",
      "collection": "monumental-editorial",
      "page_parts": [
        "hero"
      ],
      "description": "A full-width hero shows a cable-stayed bridge tower photographed from below, tinted entirely in burnt orange, with a fan of thin cables radiating across the frame. A light-weight white sans-serif headline and short tagline sit bottom-left, a small logo and plain text menu sit across the top, and a flat charcoal band starts below the hero.",
      "note": "Mark named this as the site of another individual doing similar work: a one-person infrastructure law firm in Australia. He did not say what he likes about it. The likely interest is how a one-person practice presents itself with confidence (\"Top tier advice, without the big firm baggage\").",
      "keywords": [
        "photographic",
        "monochrome",
        "saturated"
      ],
      "vocabulary": [
        "duotone colour wash",
        "low-angle worm's-eye view",
        "radiating line pattern",
        "full-bleed hero photograph",
        "light-weight grotesque sans-serif",
        "left-aligned headline over negative space",
        "single-hue burnt orange palette",
        "dark charcoal section break"
      ],
      "origin": "third-party",
      "source": "https://www.infralegal.com.au/",
      "site_url": "https://www.infralegal.com.au/",
      "licence": "No licence held — private reference only",
      "added": "2026-10-04",
      "file": "infralegal.png",
      "project": "mmm-infra",
      "image_recipe": "Full-bleed low-angle photograph looking straight up at [SUBJECT: a cable-stayed bridge pylon with radiating stay cables], graded as a monochrome burnt-orange duotone with deep brown shadows and soft glowing orange highlights, subtle out-of-focus lens flare bokeh, strong diagonal perspective lines, one side of the frame left calm for text",
      "composition": "The photo fills the whole hero edge to edge, with its heavy structure on the right and the sparser cable lines on the left leaving room for the white headline.",
      "fit": {
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "How a one-person practice presents itself: one confident line over one strong photograph of real infrastructure, with no claims to be a big firm (brand sheet §5). Not the saturated orange tint: Mark has not chosen any such colour (§2 is open).",
          "sheet_section": "§5"
        }
      }
    },
    {
      "id": "richard-threlfall",
      "title": "Richard Threlfall",
      "collection": "vast-quiet-cinematic",
      "page_parts": [
        "hero"
      ],
      "description": "A slim white bar carries the name in bold spaced capitals, four plain capital links, and a live countdown (years, months, days, h:m:s) on the right. Below it a full-width video of Earth's curved horizon against black star-filled space fills the screen, with a blurred, nearly invisible two-line headline fading in over the dark sky.",
      "note": "Mark likes the video on this site: a 30-second film of the Earth from space that opens the homepage (seen here as its opening still, because the screenshot browser could not play it). But its author is \"more of a climate change advocate than a consultant\", and Mark reads the site as \"an advocacy platform as opposed to a marketing vehicle\". Kept for the opening film, not the message.",
      "keywords": [
        "photographic",
        "night",
        "dark"
      ],
      "vocabulary": [
        "full-bleed hero video",
        "orbital horizon",
        "curved planet limb",
        "black negative space",
        "blurred fading headline",
        "bold sans-serif capitals",
        "wide letter-spacing",
        "minimal white top bar",
        "live countdown timer"
      ],
      "origin": "third-party",
      "source": "https://www.richardthrelfall.org/",
      "site_url": "https://www.richardthrelfall.org/",
      "licence": "No licence held — private reference only",
      "added": "2026-10-04",
      "file": "richard-threlfall.png",
      "project": "mmm-infra",
      "image_recipe": "Photorealistic orbital view of [SUBJECT: Earth's curved horizon with a thin glowing blue atmosphere line, clouds and coastlines below], set against pure black space with sparse small white stars, high dynamic range, cinematic wide 16:10 crop, the planet filling the lower 40% and empty black sky above",
      "composition": "The image spans the full width below a thin nav bar, with the planet's curve across the lower half and a large empty black sky above that holds a centred, blurred two-line headline.",
      "fit": {
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "The opening film: one calm, full-screen moving picture before any text asks for anything. Not the advocacy: the campaign slogans and the countdown clock in the menu bar make it a campaign, not a marketing site (brand sheet §6).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "mmm-infra-current-site",
      "title": "MMM Infra (current site)",
      "collection": "monumental-editorial",
      "page_parts": [
        "hero",
        "page-layout"
      ],
      "description": "A plain white top bar holds a blue arched-bridge logo with small-caps serif wordmark on the left and a row of small grey sans-serif links on the right. Below it the opening screen splits in half: a photo of an older man in glasses and a pinstripe suit at a podium microphone, against a deep purple backdrop, sits on the left. On the right, on flat mid-grey, is a large white serif heading, an italic sans-serif tagline and a single white 'Get in Touch' button, and a darker grey band begins beneath.",
      "note": "Mark's current site, built on Wix in 2019. He finds it \"rather tired\" and wants it refreshed: new images, possibly from his LinkedIn posts, and any structural improvements worth making. He wants it to feel like a personal, experienced advisor rather than a firm.",
      "keywords": [
        "photographic",
        "monochrome"
      ],
      "vocabulary": [
        "50/50 split hero",
        "full-bleed portrait photograph",
        "high-contrast serif display heading",
        "italic sans-serif subhead",
        "flat neutral grey panel",
        "single solid button",
        "generous negative space",
        "small-caps serif logotype"
      ],
      "origin": "third-party",
      "source": "https://www.mmminfra.com/",
      "site_url": "https://www.mmminfra.com/",
      "licence": "the client's own material, used for their project",
      "added": "2026-10-04",
      "file": "mmm-infra-current-site.png",
      "project": "mmm-infra",
      "image_recipe": "Documentary-style editorial portrait photograph, [SUBJECT: a senior professional speaking at a podium with a microphone, mid-conversation, wearing glasses and a dark pinstripe suit with a red tie], shot on a flat deep aubergine-purple backdrop, soft even frontal lighting, shallow depth of field, slightly desaturated natural skin tones, cropped from the chest up and filling the full height of the left half of the frame.",
      "composition": "The portrait fills the full left half of the opening screen edge to edge, with the subject facing right toward the text panel, which holds the heading and button on a flat grey half.",
      "fit": {
        "mmm-infra": {
          "groups": [],
          "verdict": "adapt",
          "take": "Keep the logo, which the opening animation builds, and a real photograph of Mark beside one clear \"Get in Touch\" button (brand sheet §4). Not the dated grey panels, and not the tagline \"A Global Consulting Firm…\", which speaks as a firm, not as Mark (§5).",
          "sheet_section": "§5"
        }
      }
    },
    {
      "id": "gov-uk-design-system-warning-text",
      "title": "GOV.UK Design System — Warning text",
      "collection": "technical-systems",
      "page_parts": [
        "buttons-forms-cards"
      ],
      "description": "A documentation page with a solid blue header bar holding the GOV.UK crown wordmark and a white search field, above a pale blue tab row with an underlined active \"Components\" item. Below sit a left sidebar of blue text links and a main column with breadcrumbs, a large bold sans-serif \"Warning text\" heading, a bordered example box showing a black circled exclamation mark beside bold text, and plain black body copy on white.",
      "note": "A warning the eye finds by its icon and bold words, with no red block: Luc found the app's red \"jarring\" (health-and-fitness#384) and wants the design \"optimised for functionality\" (#380). For the routine and gym stops and the physio red flags.",
      "keywords": [
        "flat-vector",
        "geometric"
      ],
      "vocabulary": [
        "documentation layout",
        "left sidebar navigation",
        "high-contrast black on white",
        "bold grotesque sans-serif",
        "bordered example frame",
        "underlined link affordance",
        "solid colour header band",
        "icon-plus-text warning callout"
      ],
      "origin": "third-party",
      "source": "https://design-system.service.gov.uk/components/warning-text/",
      "site_url": "https://design-system.service.gov.uk/components/warning-text/",
      "licence": "No licence held — private reference only",
      "added": "2026-12-12",
      "file": "gov-uk-design-system-warning-text.png",
      "project": "health-and-fitness",
      "fit": {
        "health-and-fitness": {
          "groups": [],
          "verdict": "on-brand",
          "take": "Add the heading that names the exception (\"Stop\", \"See a doctor\") above the bold line, which this one-sentence example lacks (§6.4); the icon may take the `alert` or `caution` token, whose jobs are a stop and a doctor note (§2), since shape and word already carry it. Cut the bordered white example frame: no white block on the tinted page (§6.7).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "u-s-web-design-system-uswds-process-list",
      "title": "U.S. Web Design System (USWDS) – Process list component",
      "collection": "technical-systems",
      "page_parts": [
        "how-it-works",
        "buttons-forms-cards"
      ],
      "description": "A three-column documentation page: a bordered left sidebar list of component names, a central column with a large bold sans-serif \"Process list\" heading, a green \"Passed WCAG 2.1 AA\" badge and a solid blue \"Component preview\" bar, and a right \"On this page\" link rail. Below the bar a numbered step list shows circled numerals joined by a pale blue vertical line, with bold step titles and body text, under a dark navy header with a search box, outlined gold and white buttons and a tab-style secondary nav with a blue underline on the active item.",
      "note": "Numbered steps on one rail, read top to bottom: Luc said \"I just need to know what exercises I'm doing on a day, whenever I happen to open the file\" (health-and-fitness#380). For the routine's list of moves.",
      "keywords": [
        "flat-vector",
        "dense"
      ],
      "vocabulary": [
        "three-column documentation layout",
        "left sidebar navigation",
        "sticky on-this-page rail",
        "circled step numerals",
        "vertical connector line",
        "solid blue accordion header bar",
        "status badge",
        "high-contrast sans-serif"
      ],
      "origin": "third-party",
      "source": "https://designsystem.digital.gov/components/process-list/",
      "site_url": "https://designsystem.digital.gov/components/process-list/",
      "licence": "No licence held — private reference only",
      "added": "2026-12-12",
      "file": "u-s-web-design-system-uswds-process-list.png",
      "project": "health-and-fitness",
      "fit": {
        "health-and-fitness": {
          "groups": [],
          "verdict": "on-brand",
          "take": "Take the circled numerals on one rail, and give today, next, done and held steps distinct marks on it, so the rail carries state rather than order alone (§6.3). Cut the docs page around it: the narrow central column with side rails (§6.1), the green badge and the solid blue preview bar.",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "gov-uk-design-system-details-component",
      "title": "GOV.UK Design System — Details component",
      "collection": "technical-systems",
      "page_parts": [
        "buttons-forms-cards"
      ],
      "description": "A documentation page with a solid blue header bar holding the crown logo and a white search field, a pale blue tab strip below with an underlined active tab, and a left sidebar list of component links with the current one marked by a thick blue bar. The main column has breadcrumbs, a heavy black sans-serif \"Details\" heading, a lead sentence, and a hairline-bordered example box with a blue disclosure triangle and underlined link, then a bold subheading and body text on white.",
      "note": "Detail hidden until asked for, so the list stays short: Luc said the old page meant \"I need to do lots of scrolling to read anything\" (health-and-fitness#380), and reads the list first, the cues and videos only when unsure (#383). For a move's videos and form notes, and the reasons on what to log.",
      "keywords": [
        "flat-vector",
        "dense"
      ],
      "vocabulary": [
        "left sidebar navigation",
        "active-state bar indicator",
        "hairline border",
        "bold grotesque heading",
        "underlined links",
        "breadcrumb trail",
        "disclosure triangle",
        "high-contrast black on white"
      ],
      "origin": "third-party",
      "source": "https://design-system.service.gov.uk/components/details/",
      "site_url": "https://design-system.service.gov.uk/components/details/",
      "licence": "No licence held — private reference only",
      "added": "2026-12-12",
      "file": "gov-uk-design-system-details-component.png",
      "project": "health-and-fitness",
      "fit": {
        "health-and-fitness": {
          "groups": [],
          "verdict": "on-brand",
          "take": "Take the plain triangle-and-link toggle in `primary` (§2). Cut the docs page's narrow centred column and empty margins, which §6.1 calls a fault at 1536 px; the toggle sits on the app's tinted `bg`, never in a white example frame (§6.7).",
          "sheet_section": "§6"
        }
      }
    },
    {
      "id": "workout-logging-app-multi-device-mockup",
      "title": "Hevy — set-by-set workout log",
      "collection": "product-led-minimalism",
      "page_parts": [
        "buttons-forms-cards"
      ],
      "description": "A white-background product shot of two overlapping smartphones and a smartwatch. The front phone shows a 'Log Workout' screen with a Bench Press set table (SET, PREVIOUS, KG, REPS, RPE columns), a blue Finish button and a blue exercise title in a clean sans-serif. Two set rows are lifted out of the screen as pale-green floating cards with green check buttons, while the second phone shows a line chart and the watch shows a weight and reps stepper.",
      "note": "One row per set with the same columns (set, last time, load, reps, tick) and the rest time on each exercise: Luc asked of the gym page \"You don't indicate how long to rest for between sets\" and wants \"an easy workout routine for me to follow\" (health-and-fitness#921). For the gym page's set-by-set session.",
      "keywords": [
        "flat-vector",
        "pastel"
      ],
      "vocabulary": [
        "multi-device mockup",
        "floating UI cards",
        "overlapping layers",
        "soft drop shadow",
        "pale green highlight",
        "white space",
        "rounded corners",
        "data table rows",
        "sans-serif UI type"
      ],
      "origin": "third-party",
      "source": "https://www.hevyapp.com/features/",
      "site_url": "https://www.hevyapp.com/features/",
      "licence": "No licence held — private reference only",
      "added": "2026-12-12",
      "file": "workout-logging-app-multi-device-mockup.png",
      "project": "health-and-fitness",
      "image_recipe": "Clean product mockup on a pure white background: a front-facing modern smartphone, a second phone angled behind it and a dark smartwatch at lower left, all showing a light-themed fitness app UI in [SUBJECT: workout logging screen with set rows]. Key table rows pulled forward as translucent pale-green cards with soft shadows and green check buttons. Soft diffuse studio shadows, crisp UI detail, blue accent for primary actions.",
      "composition": "The devices are centred and stacked in depth, with the watch overlapping at lower left and the highlighted rows breaking out of the phone's left and right edges.",
      "fit": {
        "health-and-fitness": {
          "groups": [],
          "verdict": "adapt",
          "take": "Take only the set table on the phone screen: one row per set under fixed columns, with the rest time beside the exercise name. Cut the device mockup, the floating shadowed cards and the pale-green done fill: a set is ticked with the `primary` tick box (§2), and green is outside the palette.",
          "sheet_section": "§2"
        }
      }
    }
  ]
},
"styles": {
  "description": "Reference styles - the standard aesthetic families of the modern web. Borrowed vocabulary for looks your own inspo doesn't cover yet. Family name in a brief carries fifty decisions.",
  "styles": [
    {
      "id": "editorial-minimalism",
      "name": "Editorial Minimalism",
      "recognize": ["calm neutral grounds, near-black ink", "tight-tracked sans, medium weights", "generous whitespace", "one muted accent, used rarely"],
      "vocabulary": ["restraint", "tight tracking", "quiet confidence", "keyboard-first", "muted accent", "small type allowed"],
      "canonical": [{"name":"linear.app","url":"https://linear.app"},{"name":"stripe.com","url":"https://stripe.com"},{"name":"vercel.com","url":"https://vercel.com"}],
      "deployFor": "Developer tools, B2B SaaS, buyers who distrust marketing",
      "imageStyle": "minimal product UI screenshot floating on a calm near-white ground, soft single shadow, no scene, no decoration",
      "risk": "Shrink the headline below what feels safe and let whitespace carry the page"
    },
    {
      "id": "warm-editorial",
      "name": "Warm Editorial",
      "recognize": ["cream / clay / terracotta palette", "serif body text, not just headlines", "soft rounded buttons", "human illustration or none"],
      "vocabulary": ["warm paper", "humanist serif", "clay accent", "bookish", "unhurried"],
      "canonical": [{"name":"anthropic.com","url":"https://www.anthropic.com"},{"name":"notion.com","url":"https://www.notion.com"},{"name":"are.na","url":"https://www.are.na"}],
      "deployFor": "Knowledge tools, reading products, depth-over-speed brands",
      "imageStyle": "[SUBJECT] as a warm minimal illustration on cream paper ground, terracotta and clay tones, soft edges, book-plate composition",
      "risk": "Set the entire body in serif, not just display",
      "warning": "Cream + serif + terracotta is now an AI-default cluster - legitimate family, dangerous reflex"
    },
    {
      "id": "terminal-core",
      "name": "Terminal-Core",
      "recognize": ["monospace as primary voice", "phosphor green/amber on near-black", "CLI metaphors: prompts, flags, logs", "density welcomed"],
      "vocabulary": ["monospace", "phosphor", "CLI metaphor", "utilitarian", "dense", "log-line rhythm"],
      "canonical": [{"name":"warp.dev","url":"https://www.warp.dev"},{"name":"raycast.com","url":"https://www.raycast.com"},{"name":"ollama.com","url":"https://ollama.com"}],
      "deployFor": "Dev tools, infra - buyers who live in a terminal",
      "imageStyle": "[SUBJECT] rendered as glowing phosphor-green ASCII art on a near-black terminal screen, subtle scanlines, CRT glow",
      "risk": "Make the hero an actual live terminal session typing itself"
    },
    {
      "id": "swiss-international",
      "name": "Swiss / International",
      "recognize": ["mathematical grid, visible logic", "neo-grotesque sans, huge, flush-left", "black/white + single primary red", "asymmetric balance, zero decoration"],
      "vocabulary": ["grid logic", "neo-grotesque", "flush-left", "asymmetric", "objective", "single red accent"],
      "canonical": [{"name":"grillitype.com","url":"https://www.grillitype.com"},{"name":"helvetica lineage","url":"https://www.helveticanow.com"}],
      "deployFor": "Portfolios, foundries, institutions - clarity as product",
      "imageStyle": "flat geometric composition: black bars and one red square on white, mathematical grid alignment, no texture, no depth",
      "risk": "One typeface, three weights, one red square - nothing else"
    },
    {
      "id": "brutalist-raw",
      "name": "Brutalist (Raw Web)",
      "recognize": ["system serifs, underlined blue links", "visible borders, tables, hrs", "no grid system, no imagery", "speed and honesty as flex"],
      "vocabulary": ["raw HTML", "default styles", "anti-design", "visible structure", "text-first"],
      "canonical": [{"name":"craigslist.org","url":"https://www.craigslist.org"},{"name":"danluu.com","url":"https://danluu.com"}],
      "deployFor": "Personal sites, engineering blogs, ironic luxury",
      "imageStyle": null,
      "risk": "Ship default Times New Roman and let content be the only design"
    },
    {
      "id": "neo-brutalism",
      "name": "Neo-Brutalism",
      "recognize": ["thick black outlines on everything", "hard offset shadows, zero blur", "saturated flat fills: yellow, pink, lime", "chunky type, unapologetic buttons"],
      "vocabulary": ["hard shadow", "3px outline", "flat loud fills", "chunky", "cartoon physics"],
      "canonical": [{"name":"gumroad.com","url":"https://gumroad.com"},{"name":"figma.com","url":"https://www.figma.com"},{"name":"poolsuite.net","url":"https://poolsuite.net"}],
      "deployFor": "Creator tools, indie products, friendly energy without corporate polish",
      "imageStyle": "[SUBJECT] as a flat sticker-style illustration with thick black outlines, saturated flat fills, hard offset shadow, white or loud solid background",
      "risk": "Give every element a hard 8px offset shadow and zero border-radius"
    },
    {
      "id": "neon-brutalist",
      "name": "Neon Brutalist / Editorial Chaos",
      "recognize": ["single saturated hue on black/white", "deliberate typeface clashing", "hard edges, aggressive crops", "zine DNA, editorial density"],
      "vocabulary": ["type clash", "single screaming hue", "zine energy", "aggressive crop", "controlled ugly"],
      "canonical": [{"name":"theverge.com","url":"https://www.theverge.com"},{"name":"pitchfork.com","url":"https://pitchfork.com"}],
      "deployFor": "Media brands, culture products, liner-notes audiences",
      "imageStyle": "[SUBJECT] photo with harsh duotone treatment in magenta and black, aggressive crop, halftone grain, zine-xerox quality",
      "risk": "Pair a condensed all-caps grotesque with an italic serif in the same headline"
    },
    {
      "id": "data-dense-pro",
      "name": "Data-Dense Pro",
      "recognize": ["dark UI ground, tight spacing", "tabular numerals, mono for data", "charts as first-class brand assets", "semantic state color"],
      "vocabulary": ["tabular nums", "chart-as-hero", "tight spacing", "semantic state", "density"],
      "canonical": [{"name":"clickhouse.com","url":"https://clickhouse.com"},{"name":"posthog.com","url":"https://posthog.com"},{"name":"sentry.io","url":"https://sentry.io"}],
      "deployFor": "Analytics, observability, fintech - density = competence",
      "imageStyle": "dense dark dashboard UI with glowing sparkline charts, amber and green state colors, tabular data grids, dark blue-gray panels",
      "risk": "Make a live chart the hero image - real data, no illustration"
    },
    {
      "id": "cinematic-dark",
      "name": "Cinematic Dark",
      "recognize": ["near-black ground, atmospheric gradients", "ultra-light oversized display type", "letterspaced uppercase whispers", "scroll-triggered reveals, media-heavy"],
      "vocabulary": ["oversized thin type", "atmosphere", "scroll theater", "letterspaced caps", "vignette"],
      "canonical": [{"name":"runwayml.com","url":"https://runwayml.com"},{"name":"nvidia.com","url":"https://www.nvidia.com"},{"name":"ferrari.com","url":"https://www.ferrari.com"}],
      "deployFor": "Launches, hardware, AI/creative tools - desire before spec sheet",
      "imageStyle": "[SUBJECT] emerging from near-black darkness, single dramatic rim light, atmospheric haze, film-grade contrast, cinematic 2.35:1 crop energy",
      "risk": "Weight 100 display type at 8rem with .3em letterspacing"
    },
    {
      "id": "glass-soft-futurism",
      "name": "Glass / Soft-Futurism",
      "recognize": ["backdrop blur, translucent surfaces", "pastel gradient atmospheres", "large radii, layered soft shadows", "SF-adjacent geometric sans"],
      "vocabulary": ["frosted blur", "translucency", "soft depth", "pastel atmosphere", "rounded warmth"],
      "canonical": [{"name":"apple.com","url":"https://www.apple.com"},{"name":"arc.net","url":"https://arc.net"}],
      "deployFor": "Consumer apps, OS-adjacent products - mass-market premium",
      "imageStyle": "[SUBJECT] behind frosted glass panels, soft pastel gradient atmosphere (blue-lilac-peach), translucent layered depth, gentle studio light",
      "risk": "Stack three translucent layers deep and let content blur through them"
    },
    {
      "id": "playful-color",
      "name": "Playful Color / Illustrated",
      "recognize": ["high-saturation multi-color palette", "illustration and mascots first-class", "fully rounded buttons, bouncy motion", "no sharp corners"],
      "vocabulary": ["saturated", "mascot-led", "bounce motion", "rounded-full", "confetti moment"],
      "canonical": [{"name":"duolingo.com","url":"https://www.duolingo.com"},{"name":"canva.com","url":"https://www.canva.com"},{"name":"headspace.com","url":"https://www.headspace.com"}],
      "deployFor": "Consumer education, wellness - anywhere anxiety is the enemy",
      "imageStyle": "[SUBJECT] as a friendly flat illustration with rounded shapes, high-saturation palette on white, subtle paper-cut depth, cheerful character energy",
      "risk": "Give the product a mascot and let it react to user actions"
    },
    {
      "id": "y2k-retro-futurism",
      "name": "Y2K / Retro-Futurism",
      "recognize": ["chrome and liquid-metal type", "aqua/cyan glows, scan lines", "wireframe horizons, orbs, stars", "the future as imagined in 1999"],
      "vocabulary": ["chrome type", "scan lines", "aqua glow", "wireframe horizon", "liquid metal", "CD-ROM nostalgia"],
      "canonical": [{"name":"poolsuite.net","url":"https://poolsuite.net"},{"name":"y2k.institute","url":"https://www.cameronsworld.net"}],
      "deployFor": "Music, culture drops, playful dev tools - audiences fluent in irony",
      "imageStyle": "[SUBJECT] as a chrome liquid-metal 3D render on black, aqua and magenta rim glow, subtle scan lines, wireframe grid horizon behind, 1999 CGI optimism",
      "risk": "Set the logo in actual chrome-gradient type with a lens flare and mean it"
    },
    {
      "id": "japanese-minimalism",
      "name": "Japanese Minimalism (Ma)",
      "recognize": ["negative space as the material", "asymmetric single-object placement", "off-white warmth, ink neutrals", "one small red moment"],
      "vocabulary": ["ma / negative space", "asymmetry", "ink on washi", "single red accent", "silence as luxury", "vertical rhythm"],
      "canonical": [{"name":"muji.com","url":"https://www.muji.com"},{"name":"kenyahara lineage","url":"https://www.ndc.co.jp/hara/en/"}],
      "deployFor": "Craft brands, premium tools, anything selling calm and intention",
      "imageStyle": "single small [SUBJECT] placed low-right on a vast warm off-white ground, soft natural shadow, 80% empty space, one tiny red seal accent, washi paper texture barely visible",
      "risk": "Leave 85% of the viewport empty and place the product at the golden-ratio point"
    },
    {
      "id": "quiet-luxury",
      "name": "Quiet Luxury",
      "recognize": ["light-weight serif, wide tracking", "ivory / taupe / bone palette", "tiny uppercase labels everywhere", "product photography as still life"],
      "vocabulary": ["wide-tracked serif", "ivory and taupe", "still-life photography", "small caps labels", "apothecary restraint", "no exclamation"],
      "canonical": [{"name":"aesop.com","url":"https://www.aesop.com"},{"name":"therow.com","url":"https://www.therow.com"}],
      "deployFor": "Premium DTC, fashion, skincare, high-ticket services - price never mentioned first",
      "imageStyle": "[SUBJECT] as a muted still-life photograph on an ivory seamless background, soft north-window light, taupe shadows, apothecary calm, no props beyond one natural element",
      "risk": "Whisper the entire page - light serif, generous tracking, and no word louder than the product"
    },
    {
      "id": "tactile-skeuomorph",
      "name": "Tactile / Skeuomorph Revival",
      "recognize": ["real materials: aluminum, rubber, paper", "knobs, dials, switches as UI", "inset shadows, machined edges", "hardware-manual typography"],
      "vocabulary": ["machined aluminum", "physical controls", "inset shadow", "rubber keycap", "hardware manual", "orange safety accent"],
      "canonical": [{"name":"teenage.engineering","url":"https://teenage.engineering"},{"name":"panic.com","url":"https://panic.com"}],
      "deployFor": "Hardware, audio, dev tools with physical soul - products you want to touch",
      "imageStyle": "[SUBJECT] as a precision product render in machined aluminum and rubber, visible knobs and switches, soft studio light, cream background, orange accent detail, industrial-design catalog quality",
      "risk": "Make every button look pressable - real depth, real materials, no flat anything"
    },
    {
      "id": "immersive-3d",
      "name": "Immersive 3D / WebGL Scroll",
      "recognize": ["3D scene IS the page", "scroll drives camera, not layout", "loader as first impression", "type floats inside the world"],
      "vocabulary": ["scroll-scrubbed camera", "hero mesh", "volumetric light", "loader moment", "type-in-world", "post-processing grain"],
      "canonical": [{"name":"lusion.co","url":"https://lusion.co"},{"name":"activetheory.net","url":"https://activetheory.net"}],
      "deployFor": "Launches, agencies, award-bait - when the site itself must be the proof of craft",
      "imageStyle": "[SUBJECT] as a single glowing 3D hero object in a dark volumetric scene, cinematic haze, floor reflection, film grain post-processing, one cool key light - composed for WebGL hero recreation",
      "risk": "One continuous camera flight, no cuts, the whole story in a single scroll"
    },
    {
      "id": "bento-grid",
      "name": "Bento Grid",
      "recognize": ["feature story told in tiles", "mixed tile sizes, one hero cell", "each cell a self-contained demo", "generous gaps, soft radii"],
      "vocabulary": ["bento tiles", "hero cell", "mixed spans", "cell-as-demo", "soft radii grid", "tile hierarchy"],
      "canonical": [{"name":"apple.com events","url":"https://www.apple.com"},{"name":"linear.app features","url":"https://linear.app"}],
      "deployFor": "Feature-dense products needing scannable storytelling - the honest icon-grid replacement",
      "imageStyle": "product feature collage as a bento grid: mixed-size rounded tiles on a neutral ground, each tile containing one real UI detail or stat, one large hero tile, consistent inner shadows and gaps",
      "risk": "Make every tile a real working demo, not a screenshot - the grid as proof",
      "warning": "Rapidly becoming a default itself - execute with real content or skip"
    },
    {
      "id": "magazine-print",
      "name": "Magazine / Print DNA",
      "recognize": ["masthead, columns, column rules", "drop caps and pull quotes", "serif body, justified text", "issues, editions, folios"],
      "vocabulary": ["masthead", "drop cap", "pull quote", "column rhythm", "print authority"],
      "canonical": [{"name":"nytimes.com features","url":"https://www.nytimes.com"},{"name":"a24films.com","url":"https://a24films.com"},{"name":"criterion.com","url":"https://www.criterion.com"}],
      "deployFor": "Longform content, newsletters, culture brands - words are the product",
      "imageStyle": "[SUBJECT] as an archival editorial photograph, muted print reproduction quality, slight ink-on-newsprint texture, composed for a three-column broadsheet layout",
      "risk": "Open the page with a full masthead and a drop cap like a Sunday edition"
    }
  ]
}
};
