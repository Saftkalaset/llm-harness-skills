---
name: html-presentation
description: Generate standalone, self-contained HTML presentations, analytical reviews, and audit reports for user review, and open them in Firefox. Use whenever preparing user-facing reports, comparison decks, or reviews that are not part of persistent codebase markdown.
---

# HTML Presentation & Review Generator

Use this skill when preparing ad-hoc analytical reports, audits, comparison decks, or presentations for the user. Do not deliver temporary reviews or presentations as raw Markdown files.

## 1. When to Use HTML vs. Markdown

- **HTML Deliverable:** Ad-hoc software reviews, system audits, design presentations, comparison tables, and any transient deliverables intended for user review. Automatically open every completed report in a new Firefox tab and provide a clickable local-file link.
- **Markdown Deliverable:** Persistent repository context (`README.md`, `PROJECT.md`), agent skills (`SKILL.md`), and tracked operational runbooks.
- **Terminal Output:** In direct conversational responses, separate items, options, and findings into structured Markdown tables for rapid scanning.

## 2. Report Compilation Workflow

User preference: always open every generated or updated HTML report or presentation
in the user's **desktop Firefox application**, in a new tab in the existing desktop
window, before delivering the final response. This applies across future sessions;
no additional conversational confirmation is needed unless the user explicitly asks
not to open it. A clickable link, embedded preview, headless browser, or browser
inside a tool/container does not fulfill this requirement.

Use the local desktop launcher (`firefox --new-tab "<absolute file URI>"`) or the
bundled helper's `--open` option, which invokes that launcher. Follow the
[Firefox skill](../firefox/SKILL.md) if desktop routing needs investigation. Respect
execution permissions: when GUI launch requires escalation, request the normal
execution approval rather than substituting an embedded browser. Do not restart
Firefox or create a separate profile to open a report.
Whenever a follow-up prompt changes comparison criteria, evaluation axes, constraints,
or shortlisted candidates for an active report, automatically re-compile the HTML
report in place and reopen it in Firefox in the same turn without waiting to be asked.
Use the helper's `--open` option or run `firefox --new-tab "<file URI>"` for reports
compiled through another path. Respect an explicit user request not to open it.
If launching fails or requires unavailable GUI access, explain the failure and
provide the saved report's clickable path; do not claim it opened.

Save completed reports in a persistent, Firefox-accessible location, such as
`~/Documents/reviews/` or an appropriate project reports folder. Do not deliver
reports from `/tmp`: sandboxed Firefox may see a different temporary directory.
Verify the saved file exists before launching it.

Use the bundled zero-dependency helper to compile structured HTML and launch it in Firefox:

```bash
python3 <skill-directory>/scripts/render_report.py \
  --title "Software Inventory & Maintainability Review" \
  --scope "Workstation Package Audit" \
  --format "IMRaD Audit" \
  --status "Completed" \
  --abstract "Audited 245 workstation packages; 0 pending upgrades, 2 legacy repositories flagged for cleanup." \
  --output "~/Documents/reviews/package_audit.html" \
  --open
```

Or pass content through stdin:

```bash
cat << 'EOF' | python3 <skill-directory>/scripts/render_report.py --title "Audit Summary" --format "IMRaD Audit" --output "$HOME/Documents/reviews/audit.html" --open
<nav class="toc">
  <span class="toc-label">Sections</span>
  <a class="link-pill" href="#findings">1. Observed State</a>
  <a class="link-pill" href="#analysis">2. Analysis &amp; Limits</a>
</nav>
<div class="cards-grid">
  <div class="card"><div class="card-title">Packages Reviewed</div><div class="card-value">245</div></div>
  <div class="card"><div class="card-title">Pending Upgrades</div><div class="card-value">0</div></div>
</div>
<details class="methodology">
  <summary>Inspection Method &amp; Scope (Commands &amp; Exclusions)</summary>
  <pre><code>apt list --installed &amp;&amp; snap list</code></pre>
</details>
<div class="section" id="findings">
  <h2 class="section-title">1. All 245 packages are current; 1 repo requires pinning</h2>
  <table>
    <caption><strong>Table 1:</strong> Package repository status observed during local audit (n = 245).</caption>
    <thead><tr><th>Item</th><th>Status</th><th>Notes</th></tr></thead>
    <tbody>
      <tr><td>Signal Desktop</td><td><span class="badge badge-success">Active</span></td><td>APT repository verified</td></tr>
    </tbody>
  </table>
</div>
<div class="section" id="analysis">
  <h2 class="section-title">2. Maintenance risk is low, bounded by offline Flatpak state</h2>
  <div class="callout callout-analysis">
    <div class="callout-title">Interpretation</div>
    <p>Core APT and Snap channels are consistent; no immediate remediation is required.</p>
  </div>
  <div class="callout callout-limitation">
    <div class="callout-title">Scope Limitations</div>
    <p>User-local binaries outside system package managers were not inspected.</p>
  </div>
</div>
EOF
```

## 3. Choosing a Presentation Format (Main Body Archetypes)

Select the report archetype by the **primary cognitive job** of the deliverable rather than forcing every topic into one generic layout. Use `--format "<Archetype>"` to label the header when helpful.

### Format Selection Matrix

| Archetype | Academic Inspiration | Choose When the Report Must… | Repo &amp; Domain Examples | Core Main Body Spine |
| :--- | :--- | :--- | :--- | :--- |
| **1. Empirical / Diagnostic** | **IMRaD** (Intro, Methods, Results, Discussion) | Investigate an existing system, validate measurements, debug an incident, or report test/benchmark results where **reproducibility and raw data vs. interpretation** matter most. | System/security audits, package reviews, `3d-print-spec-extractor` dimension verification, test/benchmark runs | 1. Framing &amp; Objective → 2. Inspection Method (`details.methodology`) → 3. Observed Evidence (KPIs/tables) → 4. Analysis &amp; Limitations → 5. Remediation Checklist |
| **2. Design &amp; Trade-off Comparison** | **CS / Engineering Paper** | Build, model, plan, or choose among candidate designs, products, architectures, or spatial layouts against **hard constraints and weighted criteria**. | `purchase-research` shortlists, `3d-print-blender` geometry/slicer/fit reviews, `renovation-planning` layout comparisons, architecture RFCs | 1. Requirements &amp; Constraints → 2. Baseline / Current State → 3. Candidate / Design Matrix (`.link-pill`, figures) → 4. Evaluation &amp; Trade-offs → 5. Recommendation &amp; Decision Form |
| **3. Quantitative / Economic &amp; Financial** | **Economics / Finance** | Evaluate budgets, Total Cost of Ownership (TCO), pricing, ROI, or market/resource trade-offs where **assumptions, time horizons, and sensitivity ranges** drive the conclusion. | Hardware TCO vs. cloud spend, subscription/vendor cost modeling, renovation budgeting, market/auction analysis | 1. Executive Thesis &amp; Headline Metrics → 2. Model Assumptions &amp; Sources → 3. Scenario &amp; Sensitivity Matrix (Base / Conservative / Optimistic) → 4. Hidden Costs &amp; Externalities → 5. Allocation &amp; Parameter Controls |
| **4. Normative / Policy / Legal** | **Legal IRAC** (Issue, Rule, Application, Conclusion) | Assess compliance, contracts, licenses, privacy/terms, permits, or governance rules where **authoritative clauses, exceptions, and risk exposure** govern the answer. | Software license/OSS compliance, contract/TOS review, building-code/permit constraints, access-control/security policy audits | 1. Issues &amp; Jurisdiction/Scope → 2. Governing Rules &amp; Clauses → 3. Element-by-Element Compliance Matrix → 4. Ambiguities, Counterarguments &amp; Exposure → 5. Required Redlines / Sign-off |
| **5. Synthesis &amp; Field Guide** | **Systematic Review / Meta-Analysis** | Consolidate multi-source research, state-of-the-art surveys, or structured playbooks where **taxonomy, source coverage, and consensus vs. gaps** matter most. | `wow-forever` progression guides, literature/ecosystem surveys, onboarding playbooks | 1. Scope &amp; Taxonomy → 2. Search &amp; Inclusion Criteria → 3. Thematic Synthesis → 4. Evidence Gaps &amp; Conflicts → 5. Actionable Playbook / Checklist |

### Quick Tie-Breaker &amp; Hybrid Composition

- **Empirical vs. Engineering (IMRaD vs. CS):** Use **IMRaD** when evaluating *what is* (auditing an existing artifact, measuring physical specs, diagnosing failures). Use **CS / Engineering** when evaluating *what to build or pick* (comparing alternatives, presenting a 3D CAD design + slicer validation, choosing a renovation floorplan).
- **Hybrid Reports:** When a task spans domains (e.g., `renovation-planning` touches layout design, building-code permits, and budget; `purchase-research` touches feature comparison and 5-year TCO), pick **one primary spine** and embed targeted modules from the secondary archetype (such as a *Scenario/TCO* table from Economics or a *Compliance Matrix* from Legal/IRAC).

## 4. Academic-Inspired Presentation Discipline &amp; Design Standards

Apply these structural practices across all archetypes:

- **Assertion-Evidence Headings:** Write `.section-title` headings as clear takeaways rather than bare nouns (e.g., *"3 dependencies lack pinned versions"* instead of *"Dependencies"*).
- **Separate Observation from Interpretation:** Keep objective measurements, tables, and logs clean; place root-cause claims, judgment calls, and risk ratings inside `.callout.callout-analysis` or `.callout.callout-warning` blocks.
- **Reproducible Methods &amp; Explicit Blind Spots:** Record commands, search windows, financial assumptions, or legal versions inside a collapsible `<details class="methodology">` block, and state unverified scope or edge cases in `.callout.callout-limitation`.
- **Standalone Captions &amp; Cross-References:** Give tables (`<caption>`) and diagrams (`<figure>` + `<figcaption>`) a numbered label and one-sentence takeaway so they make sense when skimmed; link claims to supporting rows or `file://` evidence via `.link-pill` anchors.
- **Zero External Dependencies:** CSS and fonts must be inlined; do not link external CDNs (like unpkg or Google Fonts) so reports render instantly offline.
- **Typography &amp; Theme:** Use native system font stacks (`-apple-system`, `BlinkMacSystemFont`, `Segoe UI`, `Roboto`, `Inter`) with automatic dark/light mode switching (`prefers-color-scheme`) and `@media print` pagination support.
- **High Data Density &amp; Interactive Forms:** Use `.abstract`, `.toc`, structured zebra-striped tables, status badges (`.badge-success`, `.badge-warning`, `.badge-danger`, `.badge-info`), metric cards (`.card`), code blocks (`pre code`), and interactive form controls (`.form-grid`, `.form-group`, `.choice-label`, `select`, `textarea`, `.btn`) for decision checklists and user review forms.
- **Actionable Producer/Seller &amp; Map Links:** When presenting physical products, stores, dining venues, cultural activities, or local services, always provide direct external links:
  - **Producer / Seller / Official Site:** Link directly to the primary manufacturer/brand, independent vendor, or official venue/box office.
  - **Google Maps Navigation:** For physical destinations, include a direct Google Maps search link (`https://www.google.com/maps/search/?api=1&query=<URL-encoded-address>`) formatted cleanly (e.g. using the `.link-pill` class).
- **Upstream Inspiration &amp; Evolution:** Consult [references/upstream.md](references/upstream.md) for provenance records, evaluated upstream repositories (`claude-report-skill`, `frontend-slides`, `html-presentation`), and re-evaluation triggers.
