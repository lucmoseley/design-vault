# Gaps between text columns: source checks (#824)

The sources behind `vault.text-tracks`. Read 30 Dec 2026; dates are each page's own.

| Source | What it says | What it sets |
|---|---|---|
| Material Design 2, "Responsive layout grid" (undated, rendered in Chromium), https://m2.material.io/design/layout/responsive-layout-grid.html | "Gutters are the spaces between columns"; "Margins are the space between content and the left and right edges of the screen"; "Within the same breakpoint, gutter and margin widths can be different from each other", its example 32dp margins and 8dp gutters; "Don't make gutters too large or the same width as the columns" | No limit on a gutter against its margin |
| IBM Carbon, "2x Grid", overview and usage (25 Sep 2026), https://carbondesignsystem.com/elements/2x-grid/overview/ | "The margins at the outer edge of the grid are always a fixed size within a breakpoint"; "a total gutter of 32 pixels", over margins of 0 to 24 px | No limit; its gutter is wider than its margin |
| Müller-Brockmann, "Grid Systems in Graphic Design" | Unread: a paid book, no free quotation found | Nothing |

No source read holds a gap between text columns to the side margin, or a text column's track to its measure. Both are the founder's ruling (health-and-fitness#1011), which governs over Carbon's wider gutter.
