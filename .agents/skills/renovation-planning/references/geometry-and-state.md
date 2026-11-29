# Registration, project state and useful arithmetic

## Keep one durable model

Store the originals unchanged. A small project directory can contain `sources/`, `assets/gallery/`, `project.json`, a generator, `report.html` and SVG/PDF exports. It need not use this exact structure; the requirement is that the next iteration can reproduce the output without relying on session memory or `/tmp` scripts.

Record:

- Source file/URL and fingerprint, assigned role (`metric_master`, `services`, `photo_evidence`, `marketing_topology`, `inspiration`), discipline, building/floor, revision, current-vs-historic status and evidence confidence.
- Native image size, original printed scale, DPI metadata, crop box and every subsequent resize/rotation/reflection. Separate the source frame from presentation size. Keep gallery media metadata (`id`, `file`, `source`, `caption`, `feature_ids`, `notes`) in the project record so photos/inspiration link back to wall or utility IDs.
- Chosen scale, calibration feature(s), physical units, method and uncertainty. Keep alternative/contradictory measurements visible.
- Identified unit perimeter and explicit exclusions (neighboring units, stairwells, lifts, shared shafts), shared existing geometry, wall graph (`walls` + `openings`) and stable feature IDs. Variants reference that geometry rather than maintaining separately drawn shells.
- User constraints and their origins, anchors, accepted compromises, retained alternatives and outstanding measurements. Do not put private project details in the shared skill.

Use explicit fields such as `kind: user-preference`, `value: 0.85`, `units: m`, `surface: finished-front`, `state: closed`, `source: user-message` instead of an unexplained numeric constant. An applicable requirement needs its actual source, scope and date.

## Calibrate without manufacturing certainty

Known span: `pixels_per_metre = measured_pixels / physical_metres`.

Candidate scale from an unchanged drawing reproduced at its stated DPI:

`pixels_per_metre = DPI / 25.4 × 1000 / scale_denominator`.

Multiply by the image resize factor to express it in the displayed frame. Cropping changes the origin but not scale. Rotation/reflection changes axes and anchor locations. For a drawing reduced onto microfilm, copied or reprinted, metadata alone may not preserve the original paper scale. A graphic scale or physical dimension usually survives uniform resizing better than the printed ratio—**but only on that same sheet**. Never transfer a scale bar from one sheet onto another without verifying at least two independent physical features (e.g. 60 cm cabinets, door leaves, dimension strings) on the target sheet. Likewise, do not trust a total-area check alone: an understated scale and an omitted room/clipped wall can cancel into a plausible total.

Area conversion: `area_m2 = polygon_area_pixels / pixels_per_metre²`.

If explicitly using a reference total for uniform area normalization:

- Keep raw area `A_raw` and target `A_target`.
- Coordinate dimensions effectively multiply by `sqrt(A_target / A_raw)`.
- Equivalently, effective pixels/metre becomes `old_pixels_per_metre × sqrt(A_raw / A_target)`.
- Do not stretch the building shell or different rooms independently. State that the target is assumed; agreement of the normalized total cannot validate itself.

Compare area definitions: internal measured area versus gross footprint, walls, cupboards, balconies, shared stairs, low ceiling/headroom and exclusions. Investigate a material discrepancy before drawing exact fit conclusions. Never force a marketing area by omitting a room or counting circulation twice.

For an L-shaped room, its maximum X and Y spans are not two sides of an equal-area rectangle. State the polygon area separately. Island footprint, working zone and living circulation can overlap in function; area allocations should still form a non-overlapping ledger when reporting a total.

## Geometry must agree with the picture

Make a registered existing-geometry overlay first, then inspect it over the original at useful zoom. Confirm opening counts/types and IDs against current photos. Historical plans can show an opening now converted into a balcony door; document that difference rather than adding another opening.

Render every requested alternative using that same underlay and fixed geometry. If the drawing underlay is masked for readability, mask only fittings, labels or proposed changed geometry; do not white out unreviewed fixed walls or openings. Keep the raw source view available.

For a clean vector plan, generate the wall layer directly from the single canonical `walls` graph rather than maintaining duplicate wall paths, and verify it with an opacity/overlay comparison against **every** registered source (`metric_master`, `services`, `lidar_scan`, `marketing_topology`) so misregistration is immediately visible.

### Multi-point registration & wall-graph topology

- **Similarity fit across both axes:** Use `python3 scripts/plan_math.py register --pairs pairs.json` with `>= 5` paired wall centrelines (or wall junctions, never mixing outer face on one sheet with centreline on another) spanning both X and Y axes. Pass `--allow-rotation` for rotated sheets and `--allow-reflection` if a wing/sheet may be mirrored. Inspect per-pair residuals; generate resized/rotated underlays from raw sources via script using those fitted parameters. Residuals above ~10 cm on a marketing plan indicate schematic drafting differences to document, not arbitrary non-uniform axis stretching.
- **Measured centrelines, closed graph & flush fixtures:** Locate wall centrelines from scan dark-pixel runs rather than rough visual guesses. Record `"walls": [{"id", "role", "points", "thickness_px", "free_ends": []}]`, `"openings": [{"wall", "from", "to", "kind"}]`, and optionally `"wall_anchors": [{"fixture", "wall", "points"}]` for built-in counters, tall units, and wardrobes in `project.json`. Mark intentional free-ended wall nibs or peninsula stubs with `"free_ends": ["start"]` or `["end"]` so they pass strict checks while accidental gaps still fail. Derive built-in fixture backs from the abutting walls' inner faces (`wall_center +/- thickness/2`) so walls never drift away from counters. Run `python3 scripts/plan_math.py topology --strict project.json` (with optional `--anchor-tolerance-px`) to fail fast on dangling wall ends, duplicate overlapping walls, or gaps between anchored fixtures and their backing walls.
- **Visual verification fallback:** Check during setup which SVG/HTML rasterizer works (`rsvg-convert`/`cairosvg` -> `firefox --headless --no-remote --profile <tmpdir> --screenshot` -> PIL composite preserving `<g>` strokes/fills). Do not treat XML validity alone as visual verification, and inspect the **full Clean Baseline** (room fills, fixture borders, and close-up kitchen/bathroom crops) rather than walls alone.

Compare clearance between the actual relevant faces. A cabinet front aligned above a floor step may be unreachable despite fitting within a rectangle. In an offset layout, an X gap can be a side passage but not an opposed working aisle. Keep that semantic distinction in labels and tables.

## Verification tooling (`scripts/plan_math.py`)

Run the dependency-free helper from the skill directory (`topology --strict` is required whenever a traced vector wall graph exists; `register` is required when aligning `>= 2` plan sources; `audit` checks zones, fixed-geometry drift, clearances, and boundary crossings):

```bash
python3 scripts/plan_math.py calibrate --pixel-span 1000 --length-m 5
python3 scripts/plan_math.py calibrate --dpi 300 --denominator 20 --image-factor 0.5
python3 scripts/plan_math.py register --pairs pairs.json --allow-rotation --allow-reflection --max-residual-px 10
python3 scripts/plan_math.py topology --strict --anchor-tolerance-px 3 project.json
python3 scripts/plan_math.py audit project.json
```

The second command returns a **candidate** scale; it does not establish that the scan preserves the print size. `audit --strict` exits 1 for drift, unresolved/insufficient gaps or boundary crossings, including intentional crossings; ordinary `audit` reports them without failing. If `fixed_geometry` is omitted from `project.json` but `walls` is present, `audit` can automatically check `walls` against each variant's `geometry` map so the model stays unified. Invalid inputs exit 2. A strict failure is a review flag, not a request for user permission or a reason to discard a knowingly accepted alternative.

Example `project.json` (arbitrary teaching geometry, not a real apartment):

```json
{
  "source": {
    "pixels_per_metre": 100,
    "scale_status": "dimension-derived",
    "reference_area_m2": 20
  },
  "zones": [
    {"id": "room", "polygon": [[0, 0], [500, 0], [500, 400], [0, 400]]}
  ],
  "fixed_geometry": {"W2": [[400, 0], [400, 200]]},
  "variants": [{
    "id": "island-option",
    "geometry": {"W2": [[400, 0], [400, 200]]},
    "rectangles": {
      "run": {"x": 100, "y": 100, "width": 300, "height": 60},
      "island": {"x": 215, "y": 245, "width": 185, "height": 80}
    },
    "clearances": [{
      "id": "working-aisle",
      "a": "run", "b": "island", "axis": "y",
      "minimum_m": 0.85, "uncertainty_m": 0.02,
      "constraint_source": "user-preference",
      "state": "closed"
    }],
    "boundaries": [{
      "id": "old-W3", "rect": "island",
      "axis": "y", "edge": "max", "limit": 300,
      "relation": "<=", "constraint_source": "user-preference"
    }]
  }]
}
```

This should report 20 m², unchanged W2, an 85 cm nominal aisle (83 cm lower bound under the supplied uncertainty), and a 25 cm W3 crossing. The helper does not automatically resize the model to the reference area or choose which preference to change.

### Audit limits

The zone sum assumes valid non-overlapping polygons without holes; independently check coverage/overlap with a geometry library or CAD tool when it matters. The helper explicitly does not compute polygon unions, validate self-intersections or prove room containment.

Its gap calculation is only for axis-aligned rectangles with overlapping perpendicular projections. It returns `not_opposed` for a diagonal/offset pair. It does not calculate a person's route, handles, door sweeps, curved walls or rotated furnishings. Supply separate open-state envelopes and checks where useful, or use a capable geometric tool.

Compare pinned geometry in the **source frame**, not coordinates rounded for display. Exact equality is deliberate: if an input's precision or source geometry changes, update the shared geometry with a recorded reason rather than tolerating silent drift.

## Translate the request before solving the layout

Keep positional anchors, orientation and opening behaviour as separate data. Record which edge/surface aligns to which reference and the front direction in the declared axes. A feature can keep its maximum-Y edge on a boundary while its door faces +X. “Start at the old wall” does not establish which face is anchored. Resolve that distinction early if it changes fit; do not turn an uncertain reading into an impossible-layout verdict and then shift the user's feature to repair it. A compact source overlay with a reference line, anchor mark and facing arrow is more useful than a long verbal interpretation.

For a rotation, distinguish the appliance body, reserved bay, finished fronts and opening envelope. Swap width/depth along the axes where appropriate; do not resize unrelated rooms when the existing bay can accommodate the rotated body. Label any leftover space as reserved allowance, not automatically usable storage or a manufacturer-approved filler. Recalculate access perpendicular to the new front and remove the old-direction access annotation. A removed wall remains a planning reference, not an opposing physical obstruction.

For an L/U run, write the ordered chain before sizing it: appliance → intermediate bay → corner/turn → next leg. State whether “two more sections” includes the turn and distinguish width along a run from depth across it. Count shared corners once; budget panels, fillers and actual appliance envelopes separately. Clarify only counts that materially change the result.

A shared circulation area can supply appliance access without becoming additional kitchen floor area. Keep the area ledger unchanged unless the room boundary itself moves; show open-door effects on that shared route. For stepped rooms, report the main usable rectangle and narrow storage pocket separately alongside total area.

## Efficient iteration

1. Translate a request into a small constraint change: e.g. storage width 40→60 cm, keeping the finished right edge fixed.
2. Derive the new geometry and affected passages from the model. Recompute every retained option to which the request applies.
3. Show the consequence, not just the new size: left passage, boundary crossing, lost office area or changed appliance format.
4. Update drawing, table and export from the same data. Preserve the old alternative only if useful or requested; label it as superseded.
5. Check that final summaries reference the actual visible variant and that all controls still work after adding/removing views. Verify unrelated states stayed unchanged using model comparisons or geometry/export fingerprints where useful; scope validation to affected geometry and interactions.

For an explicitly fresh reevaluation, previous assistant drawings and conclusions are derived outputs, not independent evidence. Recheck their decision-critical assumptions against the supplied sources, retain user clarifications, and keep uncertain interpretations separate from confirmed measurements.

No universal island size or aisle minimum follows from the example. If a user accepts a narrower nominal gap, do not silently claim that all appliances open comfortably or that the layout meets applicable accessibility/building requirements.

## Multi-source fusion, compass alignment & wall hygiene

### Adjust geometric commitment to the reference material

| Reference material provided | Primary geometric base | How to merge / limit claims |
| --- | --- | --- |
| **Realtor / marketing plan only** | Exterior shell & approximate room topology | Limit commitment to the outer shell and relative layout; mark room dimensions/proportions as unverified until measured or scanned. |
| **LiDAR / robot-vacuum scan + realtor plan** | **LiDAR scan** (true proportions, stepped corners, wall nibs, openings, door/window recesses) | Strip furniture/scan noise by inspecting gray-pixel wall bands; merge occluded rooms (e.g. threshold-blocked bathrooms) and fixtures/cosmetics from the realtor plan; apply direct physical measurements as overrides. |
| **Architectural, structural & utilities drawings** | **Architectural / structural / services sheets** | Full wall-ID, structural-evidence, and documented utility-route baseline. |

### Compass alignment & dual tagging (N, S, E, W)

- Rotate all source images to a single agreed compass orientation (`N` up `-Y`, `W` left `-X`, `E` right `+X`, `S` down `+Y`, or user-specified facing) **before** extracting coordinates.
- Tag orientation **both visually** (a compass rose and facing label, e.g. `Balcony faces West`) and **machine-readably** in `project.json` (`orientation`) and SVG `<metadata>`.

### Data model vs. SVG render hygiene (walls, corners & openings)

Keep **canonical topology** (`project.json`) strictly separate from **SVG stroke rendering**:

- **Canonical data model (`project.json`):** Store wall **centrelines** (`points`) and `thickness_px` so `plan_math.py topology` and `wall_anchors` operate on one exact geometric graph. Mark intentional free-standing wall nibs or peninsula stubs with `"free_ends": ["start" | "end"]`.
- **SVG render time (visual hygiene):**
  - **Never overlap interior and exterior walls:** Trim interior partitions, wall nibs, and partial walls to the **interior face** of exterior walls (`stroke-linecap: butt`) during SVG generation rather than shifting canonical wall-graph junctions.
  - **Crisp 90° exterior corners:** Use `butt` caps and extend perpendicular exterior strokes by `thickness / 2` at rendered corners so joints meet flush with zero notches or overhangs.
  - **Outer-face windows & doors:** Place exterior windows and balcony doors on the **outer face** of thick exterior walls when applicable; model window sills/radiators as fixtures inside the wall niche so usable floor area (e.g. Swedish *Boarea*) stays accurate.
  - **Partial glazing & openings:** Distinguish solid wall segments behind counters (e.g. 60 cm runs) from partial glass walls overlapping into counters, and represent fully open passages without door/wall stubs.

### Optional Mode A exports (Smart-Home & Home Assistant)

When a floorplan will also be used in Home Assistant (out-of-the-box `picture-elements` or `ha-floorplan`), compile `project.json` via a single generator into:

- `floorplan.png` + `ha_picture_elements.yaml` (pre-calculated `left` / `top` percentage coordinates for `picture-elements`),
- `floorplan.svg` (semantic zone/device IDs and embedded `<metadata>`), and
- `report.html` (source-registration opacity overlay for visual verification).
