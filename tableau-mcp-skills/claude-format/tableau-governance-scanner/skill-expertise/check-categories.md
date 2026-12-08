# Check Categories Catalog

The full catalog of the seven governance check domains, with logic, patterns, and per-check severity.

### Domain 1: Staleness

**What:** Two different signals, reported separately:
- **Not republished (content maintenance):** workbook and view `updatedAt` is the last republish, not the age of the data. A live-connection dashboard can show current data while its `updatedAt` is old. Name these findings "Not republished in N days".
- **Stale data (extracts only):** a datasource with `hasExtracts: true` whose datasource `updatedAt` exceeds the threshold may have stopped refreshing. Live-connection datasources are never called stale data.

**Logic:**
- Views: use `updatedAt`. Workbooks: use MAX(`updatedAt`) of their views, or the server-side `updatedAt` filter on list-workbooks. Datasources: use datasource `updatedAt`.
- Flag content that exceeds the threshold (false-positive rules: SKILL.md, Finding Severity Scale).
- **Not republished — base severity:** MEDIUM.
  - Plus high usage (see the definition in SKILL.md) and `updatedAt` within 365 days: HIGH ("maintenance overdue on popular content").
  - Plus high usage and `updatedAt` over 365 days: HIGH ("legacy-popular, likely dormant").
  - With `totalViewCount` = 0: LOW (clutter). If Domain 2 already flags it as a ghost workbook or zero-view view, report only the Domain 2 finding (zero usage counts once).
  - Never CRITICAL on republish age alone.
- **Stale data (extract datasource) — base severity:** MEDIUM. HIGH when its observed downstream WBs (sampled) meet the preset threshold. CRITICAL only when it is observed upstream (sampled, Phase 4) of a workbook with high usage ("people relying on data that may have stopped refreshing"). Without an observed link it caps at HIGH. The Domain 3 special rule (uncertified, undescribed, at the downstream threshold) is separate and also requires an observed count. Note that a quarterly extract schedule can look stale.

**Recency nuance:** `totalViewCount` is cumulative. A view with 500 lifetime views and `updatedAt` 2 years ago is historically popular, not necessarily relied on now.

### Domain 2: Usage & Adoption

**What:** Content nobody is using, or content with suspicious engagement patterns.

**Checks:**
- **Zero-view views** — Views with totalViewCount = 0. Candidates for archival.
- **Ghost workbooks** — Workbooks where ALL views have totalViewCount = 0. Entire workbook is unused.
- **Low-traffic content** — Views with totalViewCount ≤ threshold (Standard/Strict) that were created >30 days ago.
- **Legacy-popular dormant** — Views with totalViewCount > 100 but updatedAt more than 365 days ago. Report it once, under Domain 1 ("legacy-popular, likely dormant"); do not add a Domain 2 finding or count it as a compound.

**Severity:**
- Ghost workbooks in shared projects (not Sandbox/Testing): HIGH
- Ghost workbooks in Sandbox/Testing projects: LOW (expected)
- Zero-view views in otherwise active workbooks: MEDIUM
- Low-traffic content: LOW (informational)
- Legacy-popular dormant: reported in Domain 1 (see above)

**False positive prevention:**
- Severity reduction: SKILL.md escalation step 2

### Domain 3: Certification & Trust

**What:** Datasources that are heavily used but lack certification or quality signals.

**Scope:** `list-datasources` returns published datasources only. Embedded datasources (inside a workbook) cannot be certified and are out of scope here; report their count from the sampled `upstreamDatasources` as an informational note (matching rule: SKILL.md Phase 4).

**Requires:** list-datasources to succeed. If it fails (401/403), grade this domain N/A (not checked) and note in output: "Datasource certification checks skipped — insufficient API permissions."

**Downstream count:** No tool returns it directly. Use the Phase 4 sample (SKILL.md) and report "observed downstream WBs (sampled, lower bound)". If no sample was possible, say "downstream count not available, estimate only" and cap severity at HIGH.

**Checks:**
- **Uncertified high-use datasources** — Not certified (`isCertified:eq:false`) but observed in at least the preset's threshold of workbooks (Light ≥8, Standard ≥5, Strict ≥3; the sample cap is 10).
- **Missing descriptions on datasources** — No description field populated. (Owned by this domain; Domain 7 covers workbook descriptions only.)
- **Untagged content** — (Strict only) Workbooks or datasources with empty tags object.

**Severity:**
- Uncertified + observed downstream at or above the preset threshold: HIGH (CRITICAL only when combined per the escalation rules and the count is observed)
- Missing datasource description: MEDIUM
- Untagged: LOW

### Domain 4: Naming & Professionalism

**What:** Content with names that signal it's unfinished, duplicated, or unmaintained.

**Naming violation patterns (case-insensitive regex):**

| Pattern | Regex | Interpretation | Severity | From preset |
|---------|-------|---------------|----------|-------------|
| Default sheet names | `^Sheet\s*\d+$` | Tab never renamed | MEDIUM | Light |
| Copy prefix | `^Copy\s+of\s+` | Unresolved duplicate | MEDIUM | Standard |
| Test content | `\btest\b` (standalone word) | Test content in production | HIGH | Light |
| Default workbook | `^(New Workbook\|Book\d+\|Untitled)$` | Never personalized | MEDIUM | Light |
| Duplicate suffix | `\(\d+\)\s*$` | Upload collision | MEDIUM | Strict |
| Temp names | `\b(tmp\|temp\|draft)\b` | Temporary left behind | MEDIUM | Strict |
| Deferred cleanup | `\b(DELETE\|ARCHIVE\|OLD\|DEPRECATED)\b` | Tagged for removal, not removed | HIGH | Light |

Run only the patterns whose "From preset" tier is at or below the chosen preset (Light runs the Light rows; Standard adds Standard rows; Strict runs all).

**Apply to:** Workbook names, view names (from viewUrlName or name field), datasource names.

**False positive handling:**
- "Test" in a project called "Testing" or "QA" → reduce to LOW
- "Draft" in a personal/sandbox project → reduce to LOW
- "Dashboard 1" is NOT a violation (valid Tableau default for dashboard tabs)

**Systemic aggregation:** When >50 items match the same pattern, report as one systemic finding: "[Pattern]: [count] items ([list top 5 names]...)" rather than listing individually.

### Domain 5: Structure & Organization

**What:** Architectural issues with how content is organized.

**Checks:**
- **Content in Default project** — Anything in a project named "default" (case-insensitive) hasn't been organized.
- **Sandbox sprawl** — Projects with "Sandbox" in the name containing >100 workbooks (flag threshold = severity threshold).
- **Owner concentration** — One person owns >30% of scanned content. Bus factor risk.
- **Project proliferation** — If project count > workbook count ÷ 3, over-organization or abandoned shells.

**Severity:**
- Content in Default: MEDIUM
- Sandbox sprawl >100 items: MEDIUM (systemic)
- Owner concentration >50%: HIGH
- Owner concentration 30-50%: MEDIUM (Strict only)
- Project proliferation: LOW (informational)

### Domain 6: Performance Signals

**What:** Content with structural characteristics that suggest performance problems.

**Checks (high usage as defined in SKILL.md; get-workbook confirms within the shared Phase 4 budget):**
- **Over-sheeted workbooks** — Use `list-workbooks` filter `sheetCount:gt:[threshold]`; confirm the top candidates with get-workbook (values unverified).
- **Large workbooks** — Use `list-workbooks` filter `size:gt:[N]` (unit rule: SKILL.md Phase 1), confirm top candidates with get-workbook.
- **Live connections on high-traffic workbooks** — `list-workbooks`/`list-datasources` filter `hasExtracts:eq:false` + high usage. Workbook-to-datasource linkage only comes from sampled get-workbook `upstreamDatasources`; without it, report as "linkage not checked".

**Severity:**
- Over-sheeted + high usage: HIGH
- Large workbook + high usage: HIGH
- Over-sheeted + low usage: MEDIUM
- Live connection + high usage: MEDIUM (advisory)

### Domain 7: Metadata Completeness

**What:** Content missing the metadata that makes a Tableau site navigable and self-service.

**Checks:**
- **Workbooks without descriptions** — `description` field is empty string. (Owned by this domain; datasource descriptions are checked in Domain 3.)
- **Tag adoption rate** — Percentage of workbooks with non-empty tags. If <10%, flag as systemic.

**Severity:**
- Site-wide tagging <10%: MEDIUM (systemic finding, report as one item with count)
- Site-wide descriptions <20%: MEDIUM (systemic)
- Individual items: LOW (unless combined with other issues)
