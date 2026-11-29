#!/usr/bin/env python3
"""Small, dependency-free plan calculations. Does not certify geometry or safety."""

import argparse
import json
import math
from pathlib import Path


def number(value, label, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a number")
    if not math.isfinite(value) or (positive and value <= 0):
        raise ValueError(f"{label} must be finite" + (" and positive" if positive else ""))
    return float(value)


def point(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("points must contain two coordinates")
    return [number(value[0], "x"), number(value[1], "y")]


def polygon_area(points):
    if len(points) < 3:
        raise ValueError("a polygon requires at least three points")
    points = [point(p) for p in points]
    # Translate first to avoid unnecessary cancellation at large source offsets.
    origin = points[0]
    points = [[x - origin[0], y - origin[1]] for x, y in points]
    return abs(sum(x * points[(i + 1) % len(points)][1]
                   - points[(i + 1) % len(points)][0] * y
                   for i, (x, y) in enumerate(points))) / 2


def bounds(rect):
    x, y = number(rect["x"], "x"), number(rect["y"], "y")
    w = number(rect["width"], "width", positive=True)
    h = number(rect["height"], "height", positive=True)
    return ((x, x + w), (y, y + h))


def axis_index(axis):
    if axis not in ("x", "y"):
        raise ValueError("axis must be x or y")
    return 0 if axis == "x" else 1


def opposed_gap(a, b, axis, scale):
    """Return signed gap only when the perpendicular projections overlap."""
    index = axis_index(axis)
    a, b = bounds(a), bounds(b)
    other = 1 - index
    overlap = min(a[other][1], b[other][1]) - max(a[other][0], b[other][0])
    if overlap <= 0:
        return None
    return max(b[index][0] - a[index][1], a[index][0] - b[index][1]) / scale


def calibration(*, pixel_span=None, length_m=None, dpi=None,
                denominator=None, image_factor=1.0):
    if pixel_span is not None or length_m is not None:
        if dpi is not None or denominator is not None or image_factor != 1.0:
            raise ValueError("use a known span OR scan metadata, not both")
        scale = number(pixel_span, "pixel span", True) / number(length_m, "length", True)
        return {"pixels_per_metre": scale, "method": "known_span"}
    scale = (number(dpi, "dpi", True) / 25.4 * 1000
             / number(denominator, "scale denominator", True)
             * number(image_factor, "image factor", True))
    return {"pixels_per_metre": scale, "method": "scan_metadata_candidate",
            "limitation": "Requires confirmation of reproduction size and transforms."}


def audit(model):
    source = model["source"]
    scale = number(source["pixels_per_metre"], "pixels_per_metre", True)
    if source["scale_status"] not in {"dimension-derived", "scan-derived",
                                      "area-normalized", "unverified"}:
        raise ValueError("unknown scale_status")
    result = {"scale_status": source["scale_status"], "pixels_per_metre": scale,
              "zone_areas_m2": {}, "variants": [], "issues": [],
              "limitations": ["Zone sum does not verify overlap, coverage, holes or self-intersections.",
                              "Rectangles are axis-aligned; gaps are closed-envelope geometry unless otherwise supplied.",
                              "This is not a structural, installation or compliance assessment."]}
    if source["scale_status"] == "unverified":
        result["issues"].append("Scale is unverified; physical dimensions remain hypothetical.")
    for zone in model.get("zones", []):
        name = zone["id"]
        if name in result["zone_areas_m2"]:
            raise ValueError(f"duplicate zone id: {name}")
        result["zone_areas_m2"][name] = polygon_area(zone["polygon"]) / scale ** 2
    result["zone_sum_m2"] = sum(result["zone_areas_m2"].values())
    if "reference_area_m2" in source and result["zone_areas_m2"]:
        target = number(source["reference_area_m2"], "reference area", True)
        result["reference_area_m2"] = target
        result["area_difference_m2"] = result["zone_sum_m2"] - target
        result["area_difference_percent"] = 100 * (result["zone_sum_m2"] / target - 1)
        # Never normalize the source silently.
    if "fixed_geometry" in model:
        fixed = model["fixed_geometry"]
    else:
        fixed = {str(w["id"]): [point(p) for p in w["points"]] for w in model.get("walls", [])}
    names = set()
    for variant in model.get("variants", []):
        name = variant["id"]
        if name in names:
            raise ValueError(f"duplicate variant id: {name}")
        names.add(name)
        report = {"id": name, "fixed_geometry": [], "clearances": [], "boundaries": []}
        geometry = variant.get("geometry", {})
        for feature, expected in fixed.items():
            status = "missing" if feature not in geometry else "unchanged" if geometry[feature] == expected else "changed"
            report["fixed_geometry"].append({"id": feature, "status": status})
            if status != "unchanged":
                result["issues"].append(f"{name}: fixed geometry {feature} {status}")
        rectangles = variant.get("rectangles", {})
        for value in rectangles.values():
            bounds(value)
        for check in variant.get("clearances", []):
            minimum = number(check["minimum_m"], "minimum_m")
            uncertainty = number(check.get("uncertainty_m", 0), "uncertainty_m")
            if minimum < 0 or uncertainty < 0:
                raise ValueError("minimum and uncertainty must be nonnegative")
            gap = opposed_gap(rectangles[check["a"]], rectangles[check["b"]], check["axis"], scale)
            entry = {"id": check["id"], "constraint_source": check["constraint_source"],
                     "state": check.get("state", "closed"), "minimum_m": minimum,
                     "gap_m": gap, "status": "not_opposed" if gap is None else "computed",
                     "nominal_pass": None if gap is None else gap + 1e-9 >= minimum,
                     "uncertainty_m": uncertainty,
                     "lower_bound_pass": None if gap is None else gap - uncertainty + 1e-9 >= minimum}
            report["clearances"].append(entry)
            if gap is None or not entry["lower_bound_pass"]:
                result["issues"].append(f"{name}: clearance {check['id']} unresolved or below minimum")
        for check in variant.get("boundaries", []):
            axis = axis_index(check["axis"])
            if check["edge"] not in ("min", "max") or check["relation"] not in ("<=", ">="):
                raise ValueError("boundary needs min/max edge and <=/>= relation")
            edge = bounds(rectangles[check["rect"]])[axis][check["edge"] == "max"]
            limit = number(check["limit"], "boundary limit")
            margin = (limit - edge if check["relation"] == "<=" else edge - limit) / scale
            passed = margin >= -1e-9
            report["boundaries"].append({"id": check["id"], "margin_m": margin,
                                         "crossing_m": max(0, -margin), "within": passed,
                                         "constraint_source": check["constraint_source"]})
            if not passed:
                result["issues"].append(f"{name}: boundary {check['id']} crossed")
        result["variants"].append(report)
    return result


def point_to_segment_distance(pt, seg_a, seg_b):
    """Return shortest Euclidean distance from pt to line segment [seg_a, seg_b]."""
    px, py = pt
    ax, ay = seg_a
    bx, by = seg_b
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    if denom == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denom))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def register_pairs(spec, *, allow_rotation=False, allow_reflection=False, max_residual_px=None):
    """Fit an isotropic 2D similarity (or X/Y centreline) transform from src to dst pairs."""
    if max_residual_px is not None:
        max_residual_px = number(max_residual_px, "max_residual_px", positive=True)
    x_pairs = spec.get("x_pairs", []) if isinstance(spec, dict) else []
    y_pairs = spec.get("y_pairs", []) if isinstance(spec, dict) else []
    pts = spec.get("pairs", spec if isinstance(spec, list) else [])

    if (x_pairs or y_pairs) and pts:
        raise ValueError("use point pairs OR x_pairs/y_pairs, not both")

    residuals = []
    reflected = False
    if x_pairs or y_pairs:
        if allow_rotation or allow_reflection:
            raise ValueError("rotation and reflection require 2D point pairs")
        if not x_pairs or not y_pairs:
            raise ValueError("registration requires paired references on both x and y axes")
        rx = [number(p["src"], "x_pair src") for p in x_pairs]
        ax = [number(p["dst"], "x_pair dst") for p in x_pairs]
        ry = [number(p["src"], "y_pair src") for p in y_pairs]
        ay = [number(p["dst"], "y_pair dst") for p in y_pairs]
        mx_r = sum(rx) / len(rx)
        mx_a = sum(ax) / len(ax)
        my_r = sum(ry) / len(ry)
        my_a = sum(ay) / len(ay)
        num = sum((s - mx_r) * (d - mx_a) for s, d in zip(rx, ax)) + sum((s - my_r) * (d - my_a) for s, d in zip(ry, ay))
        den = sum((s - mx_r) ** 2 for s in rx) + sum((s - my_r) ** 2 for s in ry)
        if den <= 0:
            raise ValueError("paired references have zero span")
        scale = num / den
        if scale <= 0:
            raise ValueError("fitted scale must be positive")
        tx = mx_a - scale * mx_r
        ty = my_a - scale * my_r
        rot_deg = 0.0
        for p in x_pairs:
            err = abs(scale * float(p["src"]) + tx - float(p["dst"]))
            residuals.append({"id": p.get("id", "x"), "axis": "x", "residual_px": err})
        for p in y_pairs:
            err = abs(scale * float(p["src"]) + ty - float(p["dst"]))
            residuals.append({"id": p.get("id", "y"), "axis": "y", "residual_px": err})
        pil_inv = [1.0 / scale, 0.0, -tx / scale, 0.0, 1.0 / scale, -ty / scale]
    else:
        if len(pts) < 2:
            raise ValueError("registration requires at least two 2D point pairs")
        srcs = [point(p["src"]) for p in pts]
        dsts = [point(p["dst"]) for p in pts]
        msx = sum(p[0] for p in srcs) / len(srcs)
        msy = sum(p[1] for p in srcs) / len(srcs)
        mdx = sum(p[0] for p in dsts) / len(dsts)
        mdy = sum(p[1] for p in dsts) / len(dsts)
        den = sum((p[0] - msx) ** 2 + (p[1] - msy) ** 2 for p in srcs)
        if den <= 0:
            raise ValueError("source points have zero span")

        def _fit_2d(reflect_x):
            sign = -1.0 if reflect_x else 1.0
            a_num = sum(sign * (s[0] - msx) * (d[0] - mdx) + (s[1] - msy) * (d[1] - mdy) for s, d in zip(srcs, dsts))
            b_num = sum(sign * (s[0] - msx) * (d[1] - mdy) - (s[1] - msy) * (d[0] - mdx) for s, d in zip(srcs, dsts)) if allow_rotation else 0.0
            a_val, b_val = a_num / den, b_num / den
            sc = math.hypot(a_val, b_val)
            if sc <= 0:
                return None
            tx_v = mdx - (sign * a_val * msx - b_val * msy)
            ty_v = mdy - (sign * b_val * msx + a_val * msy)
            res = []
            for idx, (p, s_pt, d_pt) in enumerate(zip(pts, srcs, dsts)):
                px = sign * a_val * s_pt[0] - b_val * s_pt[1] + tx_v
                py = sign * b_val * s_pt[0] + a_val * s_pt[1] + ty_v
                res.append({"id": p.get("id", f"p{idx + 1}"), "residual_px": math.hypot(px - d_pt[0], py - d_pt[1])})
            s2 = sc * sc
            if reflect_x:
                inv = [-a_val / s2, -b_val / s2, (a_val * tx_v + b_val * ty_v) / s2,
                       -b_val / s2, a_val / s2, (b_val * tx_v - a_val * ty_v) / s2]
            else:
                inv = [a_val / s2, b_val / s2, -(a_val * tx_v + b_val * ty_v) / s2,
                       -b_val / s2, a_val / s2, (b_val * tx_v - a_val * ty_v) / s2]
            return {
                "scale": sc, "rotation_deg": math.degrees(math.atan2(b_val, a_val)),
                "reflected": reflect_x, "tx": tx_v, "ty": ty_v, "pil_inv": inv,
                "residuals": res, "max_err": max(r["residual_px"] for r in res),
            }

        best = _fit_2d(False)
        if allow_reflection:
            refl = _fit_2d(True)
            if refl is not None and (best is None or refl["max_err"] < best["max_err"]):
                best = refl
        if best is None:
            raise ValueError("fitted scale must be positive")
        scale, rot_deg, reflected = best["scale"], best["rotation_deg"], best["reflected"]
        tx, ty, pil_inv, residuals = best["tx"], best["ty"], best["pil_inv"], best["residuals"]

    max_err = max(r["residual_px"] for r in residuals)
    mean_err = sum(r["residual_px"] for r in residuals) / len(residuals)
    issues = []
    warnings = []
    if len(residuals) < 5:
        warnings.append(f"only {len(residuals)} paired references; recommend >= 5 across both axes")
    if max_residual_px is not None and max_err > max_residual_px:
        issues.append(f"max residual {max_err:.2f} px exceeds limit {max_residual_px:.2f} px")
    return {
        "scale": scale,
        "rotation_deg": rot_deg,
        "reflected": reflected,
        "tx": tx,
        "ty": ty,
        "pil_inv_matrix": pil_inv,
        "pair_count": len(residuals),
        "max_residual_px": max_err,
        "mean_residual_px": mean_err,
        "residuals": residuals,
        "warnings": warnings,
        "issues": issues,
    }


def _wall_segments(walls):
    """Expand polyline walls into individual segments with endpoint flags."""
    segs = []
    for idx, w in enumerate(walls):
        wid = str(w["id"])
        pts = [point(p) for p in w["points"]]
        if len(pts) < 2:
            raise ValueError(f"wall {wid} requires at least two points")
        thick = number(w.get("thickness_px", 16), f"wall {wid} thickness_px", positive=True)
        free_ends = set(w.get("free_ends", []))
        if not free_ends.issubset({"start", "end"}):
            raise ValueError(f"wall {wid} free_ends must contain only 'start' or 'end'")
        for j in range(len(pts) - 1):
            segs.append({
                "wall_idx": idx, "id": wid, "a": pts[j], "b": pts[j + 1],
                "hw": thick / 2.0,
                "is_start": j == 0,
                "is_end": j == len(pts) - 2,
                "free_start": j == 0 and "start" in free_ends,
                "free_end": j == len(pts) - 2 and "end" in free_ends,
            })
    return segs


def check_topology(model, *, tolerance_px=8.0, anchor_tolerance_px=3.0):
    """Verify wall endpoints connect cleanly, without duplicates, and anchored fixtures sit flush on walls."""
    tol = number(tolerance_px, "tolerance_px", positive=False)
    anchor_tol = number(anchor_tolerance_px, "anchor_tolerance_px", positive=False)
    walls = model.get("walls", [])
    if not walls:
        raise ValueError("model contains no 'walls' list for topology check")
    segs = _wall_segments(walls)

    opening_jambs = []
    for op in model.get("openings", []):
        if "from" in op and "to" in op:
            opening_jambs.append((op.get("id", op.get("wall", "opening")), point(op["from"])))
            opening_jambs.append((op.get("id", op.get("wall", "opening")), point(op["to"])))
        elif "point" in op:
            opening_jambs.append((op.get("id", op.get("wall", "opening")), point(op["point"])))

    dangling = []
    for s in segs:
        endpoints = []
        if s["is_start"] and not s["free_start"]:
            endpoints.append(("start", s["a"]))
        if s["is_end"] and not s["free_end"]:
            endpoints.append(("end", s["b"]))
        for end_name, pt in endpoints:
            connected = any(
                point_to_segment_distance(pt, o["a"], o["b"]) <= o["hw"] + tol
                for o in segs if o["wall_idx"] != s["wall_idx"]
            )
            at_opening = any(math.hypot(pt[0] - j[0], pt[1] - j[1]) <= tol + 4.0 for _, j in opening_jambs)
            if not connected and not at_opening:
                dangling.append({"wall": s["id"], "endpoint": end_name, "point": pt})

    overlaps = []
    for i, sa in enumerate(segs):
        va = (sa["b"][0] - sa["a"][0], sa["b"][1] - sa["a"][1])
        la = math.hypot(*va)
        if la == 0:
            continue
        ma = ((sa["a"][0] + sa["b"][0]) / 2.0, (sa["a"][1] + sa["b"][1]) / 2.0)
        for sb in segs[i + 1:]:
            if sa["wall_idx"] == sb["wall_idx"]:
                continue
            vb = (sb["b"][0] - sb["a"][0], sb["b"][1] - sb["a"][1])
            lb = math.hypot(*vb)
            if lb == 0:
                continue
            cos_th = abs(va[0] * vb[0] + va[1] * vb[1]) / (la * lb)
            if cos_th < 0.98:
                continue
            mb = ((sb["a"][0] + sb["b"][0]) / 2.0, (sb["a"][1] + sb["b"][1]) / 2.0)
            dist = point_to_segment_distance(ma, sb["a"], sb["b"])
            # Parallel walls within combined half-widths and overlapping midpoints are likely duplicate traces.
            if dist <= min(sa["hw"], sb["hw"]) and point_to_segment_distance(mb, sa["a"], sa["b"]) <= min(sa["hw"], sb["hw"]):
                overlaps.append({"wall_a": sa["id"], "wall_b": sb["id"], "center_dist_px": round(dist, 2)})

    anchor_gaps = []
    for anch in model.get("wall_anchors", []):
        fix_id = str(anch["fixture"])
        w_id = str(anch["wall"])
        pts = [point(p) for p in anch["points"]] if "points" in anch else [point(anch["point"])]
        matching_segs = [s for s in segs if s["id"] == w_id or s["id"].startswith(w_id + "_")]
        if not matching_segs:
            anchor_gaps.append({"fixture": fix_id, "wall": w_id, "reason": "wall not found"})
            continue
        for pt in pts:
            min_gap = min(abs(point_to_segment_distance(pt, s["a"], s["b"]) - s["hw"]) for s in matching_segs)
            if min_gap > anchor_tol:
                anchor_gaps.append({"fixture": fix_id, "wall": w_id, "point": pt, "gap_px": round(min_gap, 2)})

    issues = []
    for d in dangling:
        issues.append(f"dangling wall end: {d['wall']} ({d['endpoint']}) at {d['point']}")
    for ov in overlaps:
        issues.append(f"overlapping wall trace: {ov['wall_a']} vs {ov['wall_b']}")
    for ag in anchor_gaps:
        detail = ag.get("reason") or f"gap {ag['gap_px']} px at {ag['point']}"
        issues.append(f"unseated fixture anchor: {ag['fixture']} -> {ag['wall']} ({detail})")
    return {
        "wall_count": len(walls),
        "segment_count": len(segs),
        "opening_jamb_count": len(opening_jambs),
        "anchor_count": len(model.get("wall_anchors", [])),
        "dangling_endpoints": dangling,
        "overlapping_segments": overlaps,
        "anchor_gaps": anchor_gaps,
        "issues": issues,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    cal = subs.add_parser("calibrate")
    cal.add_argument("--pixel-span", type=float)
    cal.add_argument("--length-m", type=float)
    cal.add_argument("--dpi", type=float)
    cal.add_argument("--denominator", type=float)
    cal.add_argument("--image-factor", type=float, default=1)
    check = subs.add_parser("audit")
    check.add_argument("model", type=Path)
    check.add_argument("--strict", action="store_true", help="Exit 1 if any reported issue exists.")
    reg = subs.add_parser("register")
    reg.add_argument("--pairs", type=Path, required=True)
    reg.add_argument("--allow-rotation", action="store_true")
    reg.add_argument("--allow-reflection", action="store_true")
    reg.add_argument("--max-residual-px", type=float)
    topo = subs.add_parser("topology")
    topo.add_argument("model", type=Path)
    topo.add_argument("--tolerance-px", type=float, default=8.0)
    topo.add_argument("--anchor-tolerance-px", type=float, default=3.0)
    topo.add_argument("--strict", action="store_true", help="Exit 1 if any topology issue exists.")
    args = parser.parse_args()
    try:
        if args.command == "calibrate":
            result = calibration(pixel_span=args.pixel_span, length_m=args.length_m,
                                 dpi=args.dpi, denominator=args.denominator,
                                 image_factor=args.image_factor)
        elif args.command == "audit":
            result = audit(json.loads(args.model.read_text()))
        elif args.command == "register":
            result = register_pairs(json.loads(args.pairs.read_text()),
                                    allow_rotation=args.allow_rotation,
                                    allow_reflection=args.allow_reflection,
                                    max_residual_px=args.max_residual_px)
        else:
            result = check_topology(json.loads(args.model.read_text()),
                                    tolerance_px=args.tolerance_px,
                                    anchor_tolerance_px=args.anchor_tolerance_px)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))
    strict_fail = (args.command in ("audit", "topology") and args.strict) or (args.command == "register" and args.max_residual_px is not None)
    return 1 if strict_fail and result["issues"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
