---
name: renovation-planning
description: Build registered floorplans and assess apartment/building renovations across mixed sources (architectural/services drawings, LiDAR scans, marketing plans, photos, and measurements). Routes between Floorplan Build, Layout & Feasibility (default), and Full Existing-Conditions Structural/Utility Assessment. Includes scale/area checks and service constraints; not structural certification or construction documents.
---

# Renovation Planning & Floorplan Builder

Build an evidence-based, geometrically durable model that the user can inspect and iterate without the existing building drifting between views. Distinguish **spatial fit**, **technical feasibility**, **approvals**, and **construction readiness**; proving one does not prove the others.

## 1. Workflow Modes (Route at Intake)

Inspect supplied files, links, and user intent before asking questions. Select one mode at Stage 0; when intent is ambiguous, default to **Mode B** and offer to expand to **Mode C** if structural/services sheets are present.

| Mode | When to Use | Default Deliverable Depth |
| :--- | :--- | :--- |
| **Mode A — Floorplan Build** | Clean vector plan, room/area twin, furniture layout, or smart-home / Home Assistant export. | Clean unit-only vector plan, room zones, openings, compass tags, and requested exports (HTML/SVG/PNG/HA). **Structural & utility analysis OFF unless asked.** |
| **Mode B — Layout & Feasibility** *(Default)* | Room/kitchen reconfiguration, pre-purchase review, or general renovation concept from mixed sources. | Clean unit-only vector plan (with registered originals as blend layers), layout variants, clearance/boundary checks, and **targeted** structural/service checks for affected walls/fixtures. |
| **Mode C — Full Existing-Conditions** | Explicit wall/structural assessment, utility mapping, or full drawing-set audit. | Everything in Mode B plus **all-wall** structural load-path table and **all-system** utility map with evidence gaps per [structure-and-utilities.md](references/structure-and-utilities.md). |

## 2. Source Authority & Conflict Resolution Ladder

Mixed sources often disagree. Never silently average scales, stretch one axis, or blend historic walls with current openings without disclosure. Resolve conflicts by **claim type** using this precedence order, log discrepancies in `project.json`, and preserve conflicting sources as toggleable reference layers:

| Claim Type | Authority Precedence (Highest &rarr; Lowest) |
| :--- | :--- |
| **Metric Scale & Dimensions** | 1. Direct physical measurement (laser/tape) &rarr; 2. LiDAR / 3D scan &rarr; 3. Dimensioned architectural/structural drawing &rarr; 4. Same-sheet graphic scale &rarr; 5. Scan DPI + printed ratio *(candidate only)* &rarr; 6. Marketing plan *(unverified)* |
| **Current As-Built Topology** *(walls, doors, windows, fixtures)* | 1. Recent site/listing photos + user confirmation &rarr; 2. LiDAR scan &rarr; 3. Post-renovation as-built drawing &rarr; 4. Original historic drawing &rarr; 5. Marketing plan |
| **Structural Role** *(load-bearing / bracing)* | 1. Applicable structural drawings (framing/sections) &rarr; 2. Qualified inspection &rarr; 3. Architectural drawings *(clues only)* &rarr; 4. LiDAR / marketing *(cannot establish)* |
| **Utilities & Hidden Services** | 1. As-built service drawings &rarr; 2. Design service drawings &rarr; 3. Visible fixtures in current photos *(endpoints only; routes unknown)* &rarr; 4. Marketing plan *(schematic only)* |

## 3. Source-Adaptive Gated Pipeline

Execute stages in order, activating conditional gates based on the inputs actually supplied:

1. **Stage 0 — Intake, Mode & Unit Boundary.** Confirm mode (A/B/C), apartment identity (floor/wing/orientation), and what evidence is missing. Bundle at most 1–3 high-impact questions only for decision-critical gaps; continue supported partial work rather than blocking on an incomplete set (see [renovation-considerations.md](references/renovation-considerations.md)). Record the unit demising perimeter and explicit exclusions (neighboring units, stairwells, lifts, shared shafts) in `project.json`; excluded spaces must never appear inside the clean unit plan.
2. **Stage 1 — Source Manifest, Compass Normalization & Early Photo Check.** Store raw inputs unchanged in `sources/` and classify each role (`metric_master`, `lidar_scan`, `services`, `photo_evidence`, `marketing_topology`, `inspiration`).
   - **Normalize compass orientation first** (N/S/E/W) before extracting coordinates, and tag orientation visually (compass rose) and machine-readably (`project.json` `orientation` + SVG `<metadata>`).
   - Inspect user sketches for alpha/visibility (composite over white); let rough sketches establish intent, not scale.
   - If photos or listing imagery exist, cross-read them against plans *before* tracing (check window/door counts, removed walls, radiators, shafts, ceiling drops) and save referenced media in `assets/gallery/` with a manifest. *(Skip `assets/gallery/` when no photos, crops, or inspiration images exist.)*
3. **Stage 2 — Metric Base & Calibration (Source-Adaptive).** Pick the highest-authority metric base from the Source Authority Ladder:
   - *Direct measurements / LiDAR / dimensioned drawing*: calibrate with `scripts/plan_math.py calibrate` and verify against at least two independent same-sheet features (e.g., 60 cm modules, doors, dimension strings). Never transfer a scale bar across sheets unchecked; total-area agreement alone can hide cancelling errors.
   - *Marketing plan only*: limit geometric commitment to exterior shell and room topology; set `scale_status: "unverified"` until measured or scanned.
4. **Stage 3 — Multi-Source Registration *(Conditional: &ge; 2 plan sources)*.** Fit every secondary plan/scan underlay to the metric base via `scripts/plan_math.py register` using &ge; 5 paired wall centrelines spanning both X and Y axes (use `--allow-rotation` or `--allow-reflection` if sheets are rotated/mirrored). Inspect per-pair residuals and a two-colour registration overlay per source; treat residuals &gt; ~10 cm on marketing plans as schematic drafting differences, not a reason to stretch an axis.
5. **Stage 4 — Canonical Geometry Model & Verification.** Read [geometry-and-state.md](references/geometry-and-state.md) for schema and rendering rules.
   - **Separate data model from render geometry:** Store one canonical **centreline** wall graph (`walls`, `openings`, `wall_anchors`, plus `free_ends` for intentional wall nibs) in `project.json`. Derive built-in fixture backs from abutting wall inner faces (`centre ± thickness/2`). At **SVG render time**, trim interior partitions to exterior inner faces (`butt` caps) and miter/extend exterior 90° corners cleanly.
   - Run `scripts/plan_math.py topology --strict project.json` when a traced vector wall graph exists, and `scripts/plan_math.py audit project.json` for area sums, fixed-geometry drift, clearances, and boundary crossings.
   - Visually inspect the rendered clean baseline (including cropped wet-room/kitchen zooms) and its overlay against every registered underlay; XML/JSON validity alone is not visual verification.
6. **Stage 5 — Mode-Dependent Analysis & Deliverable.**
   - **Canvas rule:** Default the **Current** view to the **clean unit-only vector plan** compiled from the single `walls` graph, with wall-role toggles on that same trace and registered originals/marketing plans as selectable opacity-blend reference layers. Fall back to an enlarged raster original with a registered annotation overlay *only* when doing a quick untraced sheet markup.
   - **Delivery:** Prefer a self-contained HTML deliverable with interactive layer/variant tabs (use the `html-presentation` skill when available; otherwise generate portable HTML/SVG directly). Include the `assets/gallery/` viewer when visual references were collected. Keep model, generator, and exports together in the project directory.

## 4. Core Discipline (All Modes)

- **Explicit constraints & anchors:** Classify every constraint as *user requirement*, *user preference*, *manufacturer requirement*, *verified applicable rule*, or *design recommendation* (with source and date). Record anchor surface and facing direction independently; separate closed-front space from open-door/drawer envelopes and test clearance lower bounds against stated dimensional uncertainty.
- **Retained alternatives & legacy boundaries:** Keep alternatives as separate states referencing the same fixed shell (`walls` / `fixed_geometry`). Show crossings of legacy boundaries in cm and present the smallest useful trade-off when preferences conflict.
- **Evidence hygiene:** Never invent structural safety from wall thickness, age, or joist assumptions; never connect unknown concealed service runs with speculative solid lines; never claim an unrendered view or failed fetch was inspected. Keep concept work reversible and name the specific survey, professional check, or approval needed.

## 5. References & Tooling

- [references/geometry-and-state.md](references/geometry-and-state.md): Unified `project.json` schema, calibration/registration math, centreline-vs-render hygiene, request-to-geometry rules, and optional Home Assistant / SVG / PNG exports.
- [references/renovation-considerations.md](references/renovation-considerations.md): Intake questions, research-stop rule, evidence degradation table, and domain feasibility checks.
- [references/structure-and-utilities.md](references/structure-and-utilities.md): Structural load-path methodology and per-system utility mapping (default in Mode C; targeted in Mode B).
- [scripts/plan_math.py](scripts/plan_math.py): Zero-dependency CLI for `calibrate`, `register`, `topology`, and `audit`.
- [references/upstream.md](references/upstream.md): Provenance and session-derived engineering lessons.
