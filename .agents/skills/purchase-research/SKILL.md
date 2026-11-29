---
name: purchase-research
description: Conduct values-aware, multi-objective purchase and consumption research across physical goods, digital services, local services/trades, and restaurants/cultural events. Use whenever the user asks to research, compare, or recommend products, subscriptions, software, contractors, dining, or local activities.
---

# Purchase & Consumption Research

Use this skill whenever researching, comparing, or recommending physical products, digital services/software, physical/local services, or dining and cultural activities—including quick, single-occasion restaurant, date-night, or event recommendations. Do not bypass this skill or treat local dining/activity queries as casual lookups.

## 1. Load Personal Consumption Profile

1. Resolve this skill directory through any symlink to its repository location and read `../../../.local/system-context/consumption-preferences.md` (following the [`system-context`](../system-context/SKILL.md) convention).
2. If `consumption-preferences.md` does not exist yet on the current machine, consult [references/rubric-template.md](references/rubric-template.md) and ask the user to confirm their preferences before recording them.
3. Treat `.local/system-context/consumption-preferences.md` as the authoritative source of user weights, geographic/energy hierarchies, dietary defaults, and trade-off rules.

## 2. Classify the Consumption Domain

Identify which of the four domains applies (or combine them for hybrid purchases like hardware + cloud service):

| Domain | Key Evaluation Signals |
| :--- | :--- |
| **A. Physical Goods** | Origin & HQ hierarchy, metric/ISO & EU compatibility, charging/power interface (e.g., native USB-C for rechargeable/low-voltage devices vs. mains-powered wall appliances), material hierarchy (metals/natural fibers > silicone > plastics), chemical disclosures (PFAS/BPA), ODM/white-label tracing, community/official repair docs & 3D-printable parts, second-hand prosumer availability, no post-purchase subscription lock-in. |
| **B. Digital Services & Software** | Hosting & HQ jurisdiction, historical grid decarbonization (early coal/hydrocarbon phase-out; nuclear & hydro baseload preference), agent-friendly data migration (API/CLI/export), Linux & standard web support, transparent recurring pricing vs. one-time/open-source local tools. |
| **C. Physical & Local Services** | Independent/cooperative local providers over gig-platform middlemen or PE roll-ups, genuine employee satisfaction/retention signals over formal certificates alone, repair transparency and standard parts usage. |
| **D. Dining, Cultural Events & Local Activities** | Independent chef/artist/community venues over corporate chains, substance & craft over social-media hype, personal dietary fit (e.g., flexitarian/pescetarian), direct venue/primary box-office booking (strictly avoiding ticket scalping platforms). |

## 3. Execute Multi-Tiered Source Research

When delegating broad web searches, use a `research` subagent if available; otherwise perform targeted web searches directly. Enforce the source hierarchy from the user's profile:

1. **Discovery Leads Only (Tier 4 / Aggregators):** You may scan SEO affiliate roundups ("Best X"), Google Maps, or TripAdvisor **solely to discover candidate names, model numbers, menus, or primary links**. Never cite their rankings or star averages as proof of quality.
2. **Primary Verification (Tier 1 & Tier 2):**
   - **Goods & Software:** Cross-check candidates against independent testing labs (*Råd & Rön*, *Stiftung Warentest*, *Testfakta*, *RTINGS*, *Project Farm*, *GamersNexus*, *iFixit*), enthusiast/trade forums, and multi-year Reddit ownership threads.
   - **Dining & Culture:** Cross-check against local Reddit communities, local newspaper critics (*DN*, *SvD*, *GP*), *White Guide*, *Michelin Guide*, and direct venue calendars.
3. **Failure-Mode & White-Label Audit (Tier 3):**
   - Systematically inspect 1-to-3 star reviews, warranty complaints, and repair forums for structural failures occurring after 6–24 months.
   - For physical goods, check whether a brand is rebadging an ODM/white-label catalog item; if so, disclose the underlying OEM and fair-market price.
4. **Strip Marketing Jargon & Trademarked Buzzwords:**
   - Remove proprietary brand-marketing labels that add no technical meaning (e.g., *"HyperForce"*, *"Retina Display"*, *"UltraShield"*, *"TurboBoost"*) and replace them with plain, measurable, or functionally descriptive specs (e.g., `25,000 Pa suction`, `2560×1600 IPS 120 Hz`, `anodized aluminum housing`, `peak wattage/clock`).
   - **Keep genuine engineering distinctions:** Retain standard technical terms that represent real physical differences in quality, durability, or behavior (e.g., *brushless vs. brushed motor*, *LiFePO4 vs. NMC battery*, *IPS vs. OLED panel*, *dual spinning mops vs. vibrating flat mop*).
5. **Normalize Units, Dimensions & Comparison Formats:**
   - Present every compared attribute in a single consistent unit, axis order, and format across all candidates (e.g., `W × D × H` in `mm`, weight in `kg`, volume in `L`, currency in `SEK`).
   - Never compare incompatible measurement types in the same cell (e.g., physical product footprint vs. required room clearance). If a candidate's exact matching spec is unavailable, state *"Not published"* and put any related figure (such as clearance) in its own separate note or row.

## 4. Resolve Competing Goals Explicitly

Do not silently filter out a functionally superior product because it violates a soft preference, and do not hide compromises behind a single opaque recommendation:

- **Quality First, Explicit Warnings:** If the highest-performing or most durable option uses a flagged chemical (e.g., PFAS/PTFE), is white-labeled, or originates outside preferred regions, **include it** and attach a clear warning badge (`badge-warning` or `badge-danger`).
- **Archetype Recommendations:** Present 3–4 distinct archetypes tailored to the query:
  1. **Best Overall / Performance Pick** — Highest functional or craft quality, noting any origin/material trade-offs.
  2. **Principled / Local Pick** — Best alignment with geographic, clean-energy grid, independent ownership, and material preferences.
  3. **Second-Hand / Long-Term Value (TCO) Pick** — Best used prosumer/commercial model (for goods) or best direct-value alternative.
- **Trade-Off Tension Matrix:** Always include a structured table showing where the user's goals conflicted on the shortlisted candidates.

## 5. Deliverable & Completion Workflow

- **Clarifying Questions First:** If critical requirements or preferences are ambiguous (for example, missing `consumption-preferences.md` or unstated budget/sizing constraints that materially change the shortlist), ask the user concise clarifying questions (stating a recommended default first) before concluding research.
- **Mandatory HTML Report & Form in Firefox Upon Completion:** Whenever research is complete and you have **no remaining questions to ask**, you **must** compile the full output using the [`html-presentation`](../html-presentation/SKILL.md) skill (`scripts/render_report.py --open`) and open it directly in Firefox:
  ```bash
  cat << 'EOF' | python3 <html-presentation-skill-dir>/scripts/render_report.py \
    --title "Purchase Research: <Topic>" \
    --scope "<Consumption Domain>" \
    --status "Research Complete" \
    --open
  <!-- Cards, Archetype Picks, Candidate Comparison Table, Trade-Off Tension Matrix, and Interactive Decision Form -->
  EOF
  ```
- **Automatic Report Refresh on Follow-Up Changes:** Treat the generated HTML report as a living deliverable. Whenever a follow-up question changes or refines comparison requirements, introduces a new benchmark/style comparison (e.g., comparing against reference venues or products), shifts budget/constraints, or adds/removes candidates, you **must** automatically update the existing HTML report in place and reopen it in Firefox (`--open`) in the same turn without waiting for the user to ask.
- **HTML Structure Requirements:**
  1. **Executive Metric / Archetype Cards (`.cards-grid`):** Highlight the Best Overall Pick, Principled/Local Pick, and Second-Hand/TCO Pick.
  2. **Candidate Comparison & Trade-Off Tension Matrix (`<table>`):** Include verified Tier 1/2 evidence, failure-mode findings, OEM/white-label disclosures, and explicit warning badges (`.badge-warning`, `.badge-danger`).
  3. **Direct Navigation, Seller & Second-Hand Links (Mandatory):** For **every** shortlisted product, service, venue, or activity (in both the HTML report and the conversational summary), always provide clickable direct links:
     - **Official Producer / Seller / Venue Website:** Link directly to the manufacturer/brand, primary regional retailers, official restaurant/venue site, or direct box office (avoid affiliate link farms, aggregators, and scalper platforms).
     - **Second-Hand Marketplaces (Durable / Prosumer Goods):** For any good worth buying used (especially the Second-Hand/TCO Pick), always include direct, pre-filtered second-hand search links tailored to the user's location and item category—for example, in Sweden: **Blocket** (local/regional + shipping), **Tradera** (auctions/Buy-Now), and **Facebook Marketplace** (local pickup), plus category-specific marketplaces when relevant (e.g., *Reverb* for audio/music gear, *Back Market* / *Refurbed* / *Swappie* for electronics, *Sellpy* for apparel/home).
     - **Google Maps Navigation:** For all physical locations (restaurants, venues, service centers, brick-and-mortar stores, cultural sights), provide a direct Google Maps search/place link formatted as `https://www.google.com/maps/search/?api=1&query=<URL-encoded-name-and-address>`.
  4. **Interactive Decision / Selection Form (`<form>`):** Include an HTML form section (using `.form-grid`, `.form-group`, `.choice-label`, and `<textarea>`) where the user can select preferred candidates, toggle trade-off priorities, or jot down follow-up notes directly in Firefox.
- **Conversational Output:** Keep the terminal/chat response concise—provide a compact Markdown summary table of the archetype picks **including direct buy/second-hand links** and a clickable `file:///` link to the generated HTML file.
- **Provenance & Maintenance:** Consult [references/upstream.md](references/upstream.md) when upgrading this skill's research methodology.
