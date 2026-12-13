---
name: html-presentation
description: Generate standalone, self-contained HTML presentations, analytical reviews, and audit reports for user review, and open them in Firefox. Use whenever preparing user-facing reports, comparison decks, or reviews that are not part of persistent codebase markdown.
---

# HTML Presentation & Engineering Report Generator

Use this skill when preparing ad-hoc engineering reports, architecture RFCs, tool/library comparisons, performance benchmarks, code audits, debugging postmortems, or multi-option reviews for the user. Do not deliver transient reviews or presentations as raw Markdown files.

## 1. When to Use HTML vs. Markdown

- **HTML Deliverable:** Ad-hoc architecture RFCs, library/tool comparisons, benchmarks, code audits, postmortems, purchase shortlists, and transient review decks. Automatically open every newly created report in a desktop Firefox tab — and when updating an already-open report, refresh the existing tab in place rather than opening a duplicate tab — and provide a clickable `file:///` link.
- **Markdown Deliverable:** Persistent repository documentation (`README.md`, `PROJECT.md`), agent skills (`SKILL.md`), and tracked operational runbooks.
- **Terminal Output:** In direct conversational responses, separate options, concerns, and multi-part findings into structured Markdown tables for rapid scanning.

## 2. Browser Launch & Compilation Workflow

User preference: always present every generated or updated HTML report or presentation
in the user's **desktop Firefox application** before delivering the final response:
- **New report (not yet open):** Open it in a new tab in the existing desktop Firefox window.
- **Updated report (already open):** Refresh the currently open tab **in place** rather than opening a duplicate tab.

This applies across future sessions; no additional conversational confirmation is needed
unless the user explicitly asks not to open it. A clickable link, embedded preview,
headless browser, or browser inside a tool/container does not fulfill this requirement.

Use the bundled helper's `--open` option (`scripts/render_report.py --open`), which:
1. Writes a hidden `.{stem}.hotload.js` sidecar next to the compiled HTML and embeds a lightweight visibility-aware auto-reload poller in the page (`--no-hotload` omits it for standalone sharing).
2. Inspects active Firefox tabs via the sibling [Firefox skill](../firefox/SKILL.md) (`firefox_inspect.py open-tabs`): if the exact `file://` URI is already open, it skips launching `firefox --new-tab` and lets the open tab reload itself in place; otherwise it opens a new tab (`--new-tab` forces a new tab).

Respect execution permissions: when GUI launch requires escalation, request the normal
execution approval rather than substituting an embedded browser. Do not restart
Firefox or create a separate profile to open a report.

Whenever a follow-up prompt changes comparison criteria, evaluation axes, constraints,
or shortlisted candidates for an active report, automatically re-compile the HTML
report in place with `--open` in the same turn without waiting to be asked (refreshing
the existing tab in place when already open).
If launching fails or requires unavailable GUI access, explain the failure accurately
and provide the saved report's clickable path; do not claim it opened.

Save completed reports in a persistent, Firefox-accessible location, such as
`~/Documents/llm-harness-skills/.local/reviews/` or an appropriate project reports folder. Do not deliver
reports from `/tmp`: sandboxed Firefox may see a different temporary directory.

Compile via the zero-dependency helper (`scripts/render_report.py`):

```bash
python3 <skill-directory>/scripts/render_report.py \
  --title "Streaming JSON Parser Benchmark & Adoption RFC" \
  --scope "personal_hub/backend Ingestion Pipeline" \
  --format "Design Comparison" \
  --status "Ready for Review" \
  --abstract "Streaming reduces peak RSS by 42% under 50 MB payloads at a +8 ms p99 cost; adopt ijson for batch imports while keeping orjson for <2 MB API responses." \
  --output "$HOME/Documents/llm-harness-skills/.local/reviews/streaming_parser_rfc.html" \
  --open
```

When `--format` or `--abstract` are omitted, `render_report.py` omits those header/abstract blocks and preserves full backwards compatibility with existing callers. When using a rich 4-part `.abstract-grid` directly inside the HTML body (see Section 3), omit `--abstract` so the page does not render two abstract boxes.

## 3. CS / Engineering Main Body Spine

Structure engineering reports (architecture RFCs, library/tool comparisons, performance benchmarks, code audits, debugging postmortems) along this repeatable 5-stage spine instead of ad-hoc sections:

| Stage | Required Purpose | Template Components |
| :--- | :--- | :--- |
| **1. Framing & Constraints** | State the **Decision / Problem**, **Hard Constraints**, **Non-Goals**, and **Headline Conclusion** up front. | `--abstract "..."` or inline `.abstract` + `.abstract-grid` (`.abstract-item`, `.abstract-label`) |
| **2. Baseline & Reproducible Method** | Record exact commands run, git commit/branch, runtime/OS versions, dataset/test filters, and exclusions without cluttering the narrative. | `<details class="methodology">` with `<dl class="method-meta">` + `<pre><code>` |
| **3. Evidence / Candidate Design & Evaluation** | Present raw measurements, baseline status quo, normalized design matrices, diagrams, or code diffs before interpretation. | `.cards-grid`, `.table-wrap > table` (`<caption><strong>Table N:</strong> ...</caption>`), `<figure>` (`<figcaption><strong>Figure N:</strong> ...</figcaption>`), `<pre><code>` |
| **4. Analysis, Trade-offs & Threats to Validity** | Separate *what was observed* from *what it means*, surface failure risks, and document untested paths, mocks, or environment assumptions. | `.callout.callout-analysis`, `.callout.callout-warning`, `.callout.callout-limitation` (mandatory for blind spots / threats to validity) |
| **5. Recommendation & Actionable Next Steps** | Conclude with prioritized engineering actions, trade-off sign-off, or an interactive review checklist/form. | Ordered action list or `<form>` with `.form-grid`, `.form-group`, `.choice-label`, `<textarea>`, `.btn` |

### Choosing the Stage 3 Evidence Mode

Pick the primary evaluation pattern by the cognitive job of the report:

- **Design & Architecture Decision (`--format "Design Comparison"`):** For architecture RFCs, library/tool comparisons, CAD/geometry reviews, or layout/product shortlists. Present:
  1. **Baseline / Status Quo** (current architecture, constraints, and bottlenecks).
  2. **Normalized Candidate / Design Matrix** (consistent criteria, units, constraint pass/fail badges, `id="row-..."` anchors).
  3. **Architecture Diagrams or Code Blocks** (inline `<svg>` inside `<figure>` or `<pre><code>` interface sketches).
  4. **Evaluation Against Hard Constraints & Metrics** (where each candidate passes, degrades, or breaks).
- **Diagnostic, Incident & Benchmark Audit (`--format "Diagnostic Audit"` or `"IMRaD Audit"`):** For debugging postmortems, code/security audits, dimension verification, and performance benchmarks. Present:
  1. **Objective KPI Cards** (`.cards-grid`) summarizing headline counts, deltas, and pass/fail totals.
  2. **Measured Data Tables & Traces** first, keeping raw observations strictly free of speculation or root-cause prose.
  3. **Strict Separation** between raw evidence rows and root-cause / risk interpretation in Stage 4 callouts.
- **Hybrid & Cross-Domain Modules:** For non-pure-software tasks (e.g., `purchase-research`, `renovation-planning`, `wow-forever`), retain the 5-stage spine and embed targeted modules in Stage 3 as needed—such as a 3-scenario TCO/sensitivity table (*Economic/TCO*), a clause-by-clause compliance matrix (*Legal/IRAC*), or a taxonomic coverage table (*Systematic Synthesis*).

## 4. Presentation Discipline & Design Standards

Apply these rules across every generated report:

- **Assertion-Evidence Headings:** Write every `.section-title` as a concrete takeaway or conclusion backed by the section's evidence—not a bare noun topic label.
  - *Good:* `"Parser memory drops 42% with streaming, but p99 latency rises 8 ms"`
  - *Avoid:* `"Benchmarks"` or `"Findings"`
- **Navigation & Evidence Cross-Links:**
  - Include a compact `.toc` jump bar immediately above the main sections for multi-section reports.
  - Use inline `.link-pill` anchors inside `.callout-analysis` and prose so every claim links directly to its supporting evidence (`#row-ijson`, `#table-1`, `#fig-1`, symbol names, commit hashes, or `file:///abs/path/file.py#L42-L68`). Target elements highlight automatically via CSS `:target`.
- **Numbered Standalone Captions:** Give every data table (`<caption>`) and diagram (`<figure>` + `<figcaption>`) a numbered label (`Table 1:`, `Figure 1:`) and a standalone one-sentence takeaway so the report remains intelligible when skimmed.
- **Explicit Threats to Validity:** Never hide mocked inputs, unexecuted code paths, hardware/RAM differences, or dataset exclusions. Always include a dedicated `.callout.callout-limitation` block before recommendations.
- **Standalone & Printable:** Keep all CSS/JS zero-dependency and inlined in `templates/report.html` (never reference external CDNs like Google Fonts or unpkg). Preserve the native system font stack, automatic dark/light switching (`prefers-color-scheme`), and `@media print` pagination rules (`break-inside: avoid`, clean light palette).
- **Responsive Dual-Width Layout (1440p Full-Width & 720p Half-Width):** Reports are regularly viewed both at full 1440p width and tiled side-by-side at ~720p half-width. `templates/report.html` uses fluid root typography (`clamp()`), a content-driven `.container` (`width: fit-content; min-width: min(100%, 1200px); max-width: min(100%, 2080px)`), and a `95ch` prose measure guard so wide tables expand dynamically for single-row readability on 1440p without stretching prose across the entire screen. Always wrap every `<table>` in `.table-wrap` (`overflow-x: auto`), use `.nowrap` for short token/range columns (levels, IDs, dates) and `.num` for numeric/currency cells (`white-space: nowrap; font-variant-numeric: tabular-nums`), and ensure any custom grids/tabs collapse cleanly under `<= 1024px`.
- **Actionable Producer/Seller & Map Links (Physical Goods / Venues):** When a report evaluates physical products, vendors, dining, or local services, include direct links formatted as `.link-pill` anchors to the official producer/seller/venue and, for physical destinations, a direct Google Maps link (`https://www.google.com/maps/search/?api=1&query=<URL-encoded-address>`).
- **Verified Web Images (When Suitable):** For visual comparisons (e.g., physical products, decor, hardware, venues), embed direct `https://` web image references (`loading="lazy"`, responsive `aspect-ratio` + `object-fit: contain` frames, wrapped in clickable source links) while keeping CSS/JS strictly zero-dependency and standalone. Always verify each image URL resolves (`HTTP 200` + `image/*`) before embedding, and fall back to a styled link placeholder if a host blocks automated fetches (never guess URLs or bypass anti-bot protections).
- **Stable, Numberless Filenames for Recurring Guides:** For living dashboards or recurring guides that evolve over time (e.g., character progression guides, ongoing audits), omit mutable version or range numbers from the canonical filename (e.g., `saftis_holistic.html` instead of `saftis_holistic_25_40.html`) so browser bookmarks stay valid across updates.
- **Unified, Sortable Action Tables:** Avoid splitting closely related "current state" and "planned upgrade/target" views into duplicate tables when a single unified, click-sortable table (using atomic numeric sort columns, a dedicated target/replacement column, and default sorting that pins the next actionable item at row #1) communicates both without duplication.
- **Upstream Provenance:** Consult [references/upstream.md](references/upstream.md) for provenance records and component inventory.

## 5. Reference Snippet

For a complete example body using all template classes (`.abstract-grid`, `.toc`, `<details class="methodology">`, `.cards-grid`, `.table-wrap`, inline `<svg>`, `.callout-*`, and interactive `<form>`), consult [references/example-report.html](references/example-report.html).
