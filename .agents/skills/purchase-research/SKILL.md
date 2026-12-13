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

When performing broad read-only synthesis or offline codebase/profile lookups, a read-only `research` subagent may be used if available; for live multi-site or multi-product listing/price checks that require network access, follow **Section 3b** below (otherwise run batched targeted searches directly). Enforce the source hierarchy from the user's profile:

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

### 3b. Multi-Site & Multi-Product Refreshes (Direct Parallelism vs. Subagent Fan-Out)

When evaluation criteria, exclusions, and report structure are already established (e.g., rerunning a live marketplace listing check or refreshing retailer prices), choose execution mode by **context weight**, not just site count:

1. **Default for 2–4 Site Listing / Price Refreshes (Single Agent, Parallel Batched Scripts):**
   - Run **parallel batched commands directly in the primary agent** (e.g., concurrent Python scripts using `ThreadPoolExecutor` per site). Do **not** spawn subagents for routine 2–4 site scraping refreshes—manifest extraction, subagent cold-starts, and wakeups cost more tokens and wall-clock time than running parallel scripts directly.
   - Verify sold/closed markers against the **listing body and comment threads** (never page navigation/filter chrome), and copy all URLs, IDs, prices, and specs **verbatim** from command output. For Swedish second-hand marketplaces (Blocket, Tradera, SweClockers Marknad), consult [references/se-secondhand-marketplaces.md](references/se-secondhand-marketplaces.md) for URL patterns, JSON-LD fields, rate-limit pacing, and site-specific gotchas.
2. **When to Use Subagent Fan-Out (5+ Independent Products or Heavy Qualitative Reading):**
   - Delegate to parallel subagents **only** when each shard requires reading substantial unstructured prose (multi-year forum/Reddit threads, lab test reviews, manuals, or 5+ independent product deep-dives) that would genuinely bloat the primary context window.
   - **Minimal Manifest Once:** Read the existing report once in the primary agent and pass each scout only its scoped targets, exclusions, and return schema; subagents must **not** re-read the full HTML report or edit files.
   - **Conditional Subagent & Model Guardrails:** If your harness supports custom network/command-capable subagents (e.g., `define_subagent` with command/write tools enabled + `invoke_subagent`), use a **lean custom scout** rather than cloning the full parent agent (`self`), and never use a network-isolated `research` subagent for live web fetches. Avoid `flash_lite` for open-ended HTML scraping (high risk of parser hallucinations and retry loops).
   - **Hard Fail-Fast on Rate Limits:** Instruct every scout to **stop immediately on `HTTP 429` / `403` / CAPTCHA** and return partial verbatim results—never spin in a retry loop.
3. **Primary Agent Synthesis:** Deduplicate cross-site overlaps (e.g., same item cross-posted on two marketplaces), spot-check anomalies, and update the canonical HTML report in place.

## 4. Resolve Competing Goals Explicitly

Do not silently filter out a functionally superior option because it violates a soft preference, and do not hide compromises behind a single opaque recommendation:

- **Quality First, Explicit Warnings:** If the highest-performing or most durable option uses a flagged chemical (e.g., PFAS/PTFE), is white-labeled, or originates outside preferred regions, **include it** and attach a clear warning badge (`badge-warning` or `badge-danger`).
- **Domain-Fit Archetypes:** Present 2–4 distinct archetypes that surface the real trade-offs for the query (e.g., *Best Overall / Craft Pick*, *Principled / Local Pick*, and—when buying durable/prosumer goods or comparing recurring vs. direct value—a *Second-Hand / TCO Pick*). Include a trade-off tension table wherever user goals conflict across shortlisted candidates.

## 5. Deliverable & Completion Workflow

- **Clarifying Questions First:** If critical requirements or preferences are ambiguous (e.g., missing `consumption-preferences.md` or unstated budget/sizing constraints that materially change the shortlist), ask concise clarifying questions (stating a recommended default first) before concluding research.
- **HTML Report in Firefox Upon Completion:** Once research is complete with no remaining questions, compile and open the report via [`html-presentation`](../html-presentation/SKILL.md) (`scripts/render_report.py --open`) following its layout, verified-image, and in-place refresh conventions. Include:
  1. **Archetype Summary Cards** and a **Candidate Comparison & Trade-Off Matrix** (Tier 1/2 evidence, failure modes, OEM/white-label disclosures, warning badges).
  2. **Actionable Direct Links** for every shortlisted option (in both the HTML report and chat summary): official producer/seller/venue site (no affiliate farms or scalpers), Google Maps links for physical venues, and pre-filtered regional second-hand marketplace links (e.g., in Sweden: Blocket, Tradera, Facebook Marketplace, plus category specialists like Reverb/Back Market/Sellpy) for durable/prosumer goods.
  3. **Interactive Decision Form** (`<form>`) so the user can pick candidates, adjust trade-offs, or jot down notes in Firefox.
- **Conversational Output:** Keep the terminal/chat response concise—provide a compact Markdown summary table of the archetype picks with direct buy/second-hand links and a clickable `file:///` link to the HTML report.
- **Provenance & Maintenance:** Consult [references/upstream.md](references/upstream.md) when upgrading this skill's research methodology.
