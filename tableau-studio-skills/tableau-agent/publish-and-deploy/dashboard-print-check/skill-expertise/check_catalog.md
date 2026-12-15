# Check Catalog Reference
Locked reference file for dashboard-print-check's 4-check print catalog (DPC-SIZE-02, DPC-OVERFLOW-04, DPC-COLORSAFE-05, DPC-TEXTLEGIBLE-08). Cited by HC#3 and V1. Every finding maps to exactly one primary check; multi-check findings tier by highest severity. Every check below includes detection criteria, evidence pattern, threshold defense (where applicable), edge cases, and worked examples. The retired checks (DPC-PAGEBREAK-01, DPC-ORIENTATION-03, DPC-HEADFOOT-06, DPC-MARGINS-07) are not documented here and are never reported.

## Check Precedence

**Severity tiering.** Warning-tier checks take precedence over Info-tier when multi-check tagging fires. Order among Warning-tier: check ID ascending by numeric suffix (DPC-SIZE-02 before DPC-OVERFLOW-04). Order among Info-tier: the same.

**Multi-check tagging.** A dashboard can trigger multiple checks simultaneously (common example: DPC-SIZE-02 range-size plus DPC-OVERFLOW-04 content overflow both fire on a range-sized dashboard whose maximum size is larger than the page). Skill emits all triggered check IDs in `checks_triggered[]`; severity tier set by highest match.

**Fallback discipline.** When a check's dashboard-XML or worksheet-XML signal is unreadable, skill emits the `"unresolved"` sentinel for that specific check per HC#5. Rule is not treated as either true or false; user sees the sentinel and decides. No check reads print-config (File > Page Setup) values.

***

## DPC-SIZE-02: Fixed-Size vs Range-Size Sanity for Print

**Severity:** Warning
**Signal source:** dashboard XML
**Detection:** Two sub-checks on the dashboard `<size>` element.
1. **Sizing mode.** Fires if the dashboard declares `automatic` or `range` mode rather than `fixed`. Print rendering is unstable when the dashboard doesn't declare fixed pixel dimensions because page rendering scales unpredictably across page sizes.
2. **Aspect ratio.** Fires if width:height or height:width is 2:1 or more (for a range size, use the maximum width and height). Such a dashboard needs heavy scaling or cropping to fit a standard page in either orientation. Orientation itself is a File > Page Setup setting, not part of the dashboard size, so it is named in the fix rather than checked.

**Evidence pattern:** `dashboard_size_mode: "fixed"; dimensions: 1600 x 700; aspect: 2.29; sub_checks_fired: ["aspect-ratio"]`.

**Edge cases:**
- Dashboard uses `fixed` size with explicit width/height and an aspect below 2:1. Does NOT fire; clears.
- Dashboard uses `range` size but user has explicitly acknowledged print instability in the workbook caption. Still fires (Info-tier reclassification not supported; user handles per-fix).
- Dashboard uses `automatic` size. The sizing-mode sub-check fires; the aspect sub-check is skipped (no dimensions).

**Worked examples:**
- Dashboard `Executive Summary` uses range size (default in older workbooks). Fires DPC-SIZE-02 (sizing mode). Severity Warning. Desktop fix: "In the Dashboard pane, under Size, choose Fixed size and set the width and height."
- Dashboard `Sales Trend by Region` is fixed at 1600 x 700 (aspect 2.29). Fires DPC-SIZE-02 (aspect ratio). Severity Warning. Desktop fix: "Print it landscape (File > Page Setup > Page Orientation) and expect it to shrink to fit, or resize it toward a page shape such as 1100 x 850 for Letter landscape."

***

## DPC-OVERFLOW-04: Container Overflow at Print DPI

**Severity:** Warning (Info under the HC#12 conditions)
**Signal source:** dashboard XML
**Detection:** Compare the dashboard's width and height (range size: the maximum) with the Phase 0 print target at 100 px per inch, the scale Tableau's own paper-size presets use (Letter Landscape 1100 x 850, Letter Portrait 850 x 1100, A4 Landscape 1169 x 827, A4 Portrait 827 x 1169; custom targets: inches x 100). Fires when either dimension exceeds the page by more than 0.1 in (10 px). Also fires when a floating zone's x + w or y + h is larger than the root zone's w or h (it sits partly outside the canvas). XML-signal-based only; does not render print preview per HC#12.

**Evidence pattern:** `print_target: Letter landscape (1100 x 850 px); dashboard: 1400 x 900; overflow: width 300 px (3.0 in), height 50 px (0.5 in); routing_offered.dashboard_preflight: true`.

**Edge cases:**
- Overflow of 10 px (0.1 in) or less on both axes. Does NOT fire; considered clean.
- Automatic size (no dimensions). Emit `"unresolved"` per HC#5; DPC-SIZE-02 carries the finding.
- Device layouts present. Compare the Default layout only and note that device layouts were not checked.
- Container-nesting soundness is out of scope for this check. Routes to `dashboard-preflight` via HC#11 for deeper analysis.

**Worked example:**
Dashboard `Detail Report` is fixed at 1400 x 900 and the print target is Letter landscape (1100 x 850 px). Width overflows by 300 px (3.0 in) and height by 50 px (0.5 in). Fires DPC-OVERFLOW-04. Severity Warning. `routing_offered.dashboard_preflight: true`. Desktop fix: "Set the dashboard to Letter Landscape (1100 x 850) in the Dashboard pane Size list, or keep the size and set File > Page Setup > Print Scaling to fit one page wide by one page tall, knowing text shrinks with it."

***

## DPC-COLORSAFE-05: Color-Safe Check for Black-and-White Printing

**Severity:** Info
**Signal source:** worksheet XML
**Detection (numbered checklist for reproducibility per HC#7):**

1. Enumerate worksheets referenced on the dashboard via `get-xml` (`kind: dashboard`) zone list.
2. For each worksheet, read shelf composition via `get-xml` (`kind: worksheet`).
3. Check if `Color` shelf has any pill placement (measure or dimension).
4. Check if `Shape`, `Size`, and `Label` shelves are all empty (no redundant encoding).
5. If both conditions hold (Color populated AND all redundancy shelves empty), the worksheet fires DPC-COLORSAFE-05 for that dashboard.
6. Dashboard-level result: fires if any worksheet on the dashboard triggers steps 3-5.

**Evidence pattern:** `worksheets_with_color_sole_encoding: [{name: "Category Breakdown", color_field: "Category", shape_empty: true, size_empty: true, label_empty: true}]`.

**Edge cases:**
- Worksheet uses accessibility-safe palette (e.g., ColorBrewer schemes designed for grayscale distinguishability). Still fires; skill doesn't distinguish accessibility-safe palettes. User acknowledges per-fix.
- Worksheet XML is unreadable on some dashboard-bound sheets (a known platform gap). Emit `"unresolved"` sentinel per HC#5.
- Worksheet has Color plus Label populated (redundant encoding present). Does NOT fire; clears.
- Worksheet is a data app (or possible data app). Not applicable: its colors live in the extension, so an empty Color shelf is not a pass. Leave it out of step 1 and record it in `not_applicable[]`. A shelf-less worksheet whose content is not readable emits `"unresolved"` per HC#5 (`data_apps.md`).
- Color pill is continuous (field reference ends in `:qk`) with a sequential palette. Does NOT fire: a lightness ramp stays distinguishable in grayscale. A palette whose name contains "diverging", or one whose type can't be read, is checked as usual, because both ends of a diverging ramp can print as the same gray.

**Worked example:**
Dashboard `Regional Detail` has worksheet `Category Breakdown` with SUM(Sales) on Rows, Category on Color, and Shape/Size/Label all empty. Fires DPC-COLORSAFE-05. Severity Info. Desktop fix: "Add Category to Label or Shape shelf on Category Breakdown worksheet for redundant encoding."

***

## DPC-TEXTLEGIBLE-08: Text-Object Legibility at Print DPI

**Severity:** Warning
**Signal source:** worksheet XML + dashboard XML
**Detection:** Any dashboard text object (dashboard XML) or worksheet title/caption (worksheet XML, read in Phase 1) declares a font size below the Phase 0 threshold (default 8 points).

**Threshold defense:** A point is a physical size (1/72 in), so 8pt prints the same at any printer DPI when the page prints at 100% scale; shrinking the dashboard to fit the page (File > Page Setup > Print Scaling) makes it smaller. 8-point print text is commonly cited in print-typography guidance as roughly the readable floor for standard body text (e.g., Wheildon's Type & Layout work and Ars Typographica both treat sub-8pt body/callout text as a legibility risk, though exact effort-penalty figures vary by source and aren't independently verified here). Below 8pt, print quality also degrades on consumer printers due to ink bleed and pixel-quantization effects on font hinting. 8pt is treated as the defensible authoring floor; anything smaller is flagged as a print-legibility risk, not an absolute defect.

**Evidence pattern:** `sub_legible_text_objects: [{location: "worksheet:Sales Detail:caption", declared_size: "6pt", threshold: "8pt"}]`.

**Edge cases:**
- Text object declares size in a non-point unit (px, em). Skill normalizes to points (1pt ≈ 1.33px at 96 dpi) before threshold comparison.
- Text object is hidden or has `display: none` equivalent. Does NOT fire; skill only evaluates visible text.
- Font size inherited from workbook default (not explicitly declared). Emit `"unresolved"` sentinel per HC#5 unless inherited value can be resolved via workbook XML.
- Dashboard-level text object (in a zone, not a worksheet). Same rule applies; skill checks dashboard XML text-object declarations.
- Data app sheet. Its title and caption are still checked. Text drawn inside the app isn't in the XML: not applicable, recorded in `not_applicable[]` (`data_apps.md`).

**Worked example:**
Dashboard `Sales Detail` has a worksheet caption declared at 6pt font. Fires DPC-TEXTLEGIBLE-08. Severity Warning. Desktop fix: "Increase caption font size to at least 8pt in worksheet caption editor."

***

## Failure Modes This Reference Prevents

- **Fabricating print-config defaults** — no check reads or assumes File > Page Setup values; unreadable XML gets the `"unresolved"` sentinel per HC#5. No assumed Tableau defaults.
- **DPC-OVERFLOW-04 without a page basis** — the page size comes from the Phase 0 print target at 100 px per inch, with a 0.1 in tolerance.
- **Silent DPC-OVERFLOW-04 without routing** — HC#11 requires `routing_offered.dashboard_preflight: true` on this specific check.
- **DPC-COLORSAFE-05 false positive on redundant encoding** — 3-step check (Color populated AND all redundancy shelves empty) prevents flagging worksheets that use Color plus Label/Shape/Size; continuous sequential palettes are exempt.
- **DPC-TEXTLEGIBLE-08 without threshold defense** — the 8pt floor is grounded in print typography research (Wheildon, Ars Typographica).
- **Rule ambiguity on multi-signal cases** — precedence tie-breaks are locked (severity tier → check ID ascending by numeric suffix).
- **Treating a screenshot as a print preview** — DPC-OVERFLOW-04 and DPC-TEXTLEGIBLE-08 are XML-signal-based per HC#12; the HC#12 conditions decide when they tier as Info.
