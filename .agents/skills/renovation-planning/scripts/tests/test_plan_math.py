import importlib.util
from pathlib import Path
import unittest


SPEC = importlib.util.spec_from_file_location("plan_math", Path(__file__).parents[1] / "plan_math.py")
pm = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pm)


class PlanMathTests(unittest.TestCase):
    def model(self):
        return {
            "source": {"pixels_per_metre": 100, "scale_status": "dimension-derived", "reference_area_m2": 59},
            "zones": [{"id": "room", "polygon": [[0, 0], [500, 0], [500, 400], [0, 400]]}],
            "fixed_geometry": {"W2": [[400, 0], [400, 200]]},
            "variants": [{"id": "v", "geometry": {"W2": [[400, 0], [400, 200]]},
                          "rectangles": {"run": {"x": 100, "y": 100, "width": 300, "height": 60},
                                         "island": {"x": 215, "y": 245, "width": 185, "height": 80}},
                          "clearances": [{"id": "aisle", "a": "run", "b": "island", "axis": "y",
                                          "minimum_m": .85, "uncertainty_m": .02, "constraint_source": "user"}],
                          "boundaries": [{"id": "W3", "rect": "island", "axis": "y", "edge": "max",
                                          "limit": 300, "relation": "<=", "constraint_source": "user"}]}]
        }

    def test_known_length_and_scan_scale_agree(self):
        known = pm.calibration(pixel_span=1000, length_m=5)
        scan = pm.calibration(dpi=254, denominator=50)
        self.assertEqual(known["pixels_per_metre"], 200)
        self.assertEqual(scan["pixels_per_metre"], 200)

    def test_l_shape_area_is_not_bounding_rectangle(self):
        polygon = [[0, 0], [400, 0], [400, 200], [200, 200], [200, 400], [0, 400]]
        self.assertEqual(pm.polygon_area(polygon), 120000)
        self.assertEqual(pm.polygon_area(list(reversed(polygon))), 120000)

    def test_reference_area_does_not_force_normalization(self):
        report = pm.audit(self.model())
        self.assertEqual(report["zone_sum_m2"], 20)
        self.assertEqual(report["reference_area_m2"], 59)
        self.assertEqual(report["area_difference_m2"], -39)
        self.assertEqual(report["pixels_per_metre"], 100)

    def test_nominal_minimum_does_not_pass_with_uncertainty(self):
        check = pm.audit(self.model())["variants"][0]["clearances"][0]
        self.assertAlmostEqual(check["gap_m"], .85)
        self.assertTrue(check["nominal_pass"])
        self.assertFalse(check["lower_bound_pass"])

    def test_offset_objects_do_not_create_a_working_aisle(self):
        model = self.model()
        model["variants"][0]["rectangles"]["island"]["x"] = 450
        check = pm.audit(model)["variants"][0]["clearances"][0]
        self.assertEqual(check["status"], "not_opposed")
        self.assertIsNone(check["nominal_pass"])

    def test_drift_and_boundary_crossing_remain_visible(self):
        model = self.model()
        model["variants"][0]["geometry"]["W2"] = [[405, 0], [405, 200]]
        report = pm.audit(model)["variants"][0]
        self.assertEqual(report["fixed_geometry"][0]["status"], "changed")
        self.assertAlmostEqual(report["boundaries"][0]["crossing_m"], .25)

    def test_negative_gap_indicates_overlapping_envelopes(self):
        model = self.model()
        model["variants"][0]["rectangles"]["island"]["y"] = 140
        check = pm.audit(model)["variants"][0]["clearances"][0]
        self.assertAlmostEqual(check["gap_m"], -.2)
        self.assertFalse(check["nominal_pass"])

    def test_invalid_dimensions_and_mixed_calibrations_rejected(self):
        with self.assertRaises(ValueError):
            pm.calibration(pixel_span=100, length_m=1, dpi=300)
        for bad in [0, -1, float("nan"), float("inf"), True]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                pm.bounds({"x": 0, "y": 0, "width": bad, "height": 60})

    def test_register_similarity_and_xy_centrelines(self):
        # Exact 2x scale + translation (10, -5)
        fit_xy = pm.register_pairs({
            "x_pairs": [{"id": "W1", "src": 100, "dst": 210}, {"id": "W9", "src": 200, "dst": 410}],
            "y_pairs": [{"id": "W2", "src": 50, "dst": 95}, {"id": "W6", "src": 150, "dst": 295}],
        }, max_residual_px=0.1)
        self.assertAlmostEqual(fit_xy["scale"], 2.0)
        self.assertAlmostEqual(fit_xy["tx"], 10.0)
        self.assertAlmostEqual(fit_xy["ty"], -5.0)
        self.assertEqual(fit_xy["issues"], [])

        # 90-degree rotated 2D point pairs (scale 0.5, rot 90, tx=100, ty=0)
        fit_rot = pm.register_pairs({
            "pairs": [
                {"id": "a", "src": [0, 0], "dst": [100, 0]},
                {"id": "b", "src": [200, 0], "dst": [100, 100]},
                {"id": "c", "src": [200, 100], "dst": [50, 100]},
            ]
        }, allow_rotation=True, max_residual_px=0.01)
        self.assertAlmostEqual(fit_rot["scale"], 0.5)
        self.assertAlmostEqual(fit_rot["rotation_deg"], 90.0)
        self.assertEqual(fit_rot["issues"], [])

    def test_topology_catches_dangling_and_duplicate_walls(self):
        closed = {
            "walls": [
                {"id": "N", "points": [[0, 0], [100, 0]], "thickness_px": 20},
                {"id": "E", "points": [[100, 0], [100, 100]], "thickness_px": 20},
                {"id": "S", "points": [[100, 100], [0, 100]], "thickness_px": 20},
                {"id": "W", "points": [[0, 100], [0, 60]], "thickness_px": 20},
                {"id": "W2", "points": [[0, 20], [0, 0]], "thickness_px": 20},
            ],
            "openings": [{"wall": "W", "from": [0, 20], "to": [0, 60]}],
        }
        self.assertEqual(pm.check_topology(closed)["issues"], [])

        bad = {
            "walls": [
                {"id": "N", "points": [[0, 0], [100, 0]], "thickness_px": 20},
                {"id": "S", "points": [[0, 0], [100, 0]], "thickness_px": 20},
                {"id": "Stub", "points": [[50, 0], [50, 40]], "thickness_px": 10},
            ],
            "openings": [],
        }
        report = pm.check_topology(bad)
        self.assertTrue(any("dangling wall end: Stub" in i for i in report["issues"]))
        self.assertTrue(any("overlapping wall trace: N vs S" in i for i in report["issues"]))

    def test_topology_wall_anchors_detect_fixture_gaps(self):
        base_walls = [
            {"id": "W6", "points": [[0, 100], [200, 100]], "thickness_px": 20},
            {"id": "W1", "points": [[200, 0], [200, 100]], "thickness_px": 20},
            {"id": "N", "points": [[0, 0], [200, 0]], "thickness_px": 20},
            {"id": "W", "points": [[0, 0], [0, 100]], "thickness_px": 20},
        ]
        # W6 inner face is y = 90 (100 - 20/2)
        ok_model = {
            "walls": base_walls,
            "wall_anchors": [{"fixture": "south_counter", "wall": "W6", "points": [[20, 90], [190, 90]]}],
        }
        self.assertEqual(pm.check_topology(ok_model)["issues"], [])

        gap_model = {
            "walls": base_walls,
            "wall_anchors": [{"fixture": "south_counter", "wall": "W6", "points": [[20, 75], [190, 75]]}],
        }
        report = pm.check_topology(gap_model)
        self.assertEqual(len(report["anchor_gaps"]), 2)
        self.assertTrue(any("unseated fixture anchor: south_counter -> W6" in i for i in report["issues"]))

    def test_register_requires_both_axes_and_warns_under_five_pairs(self):
        with self.assertRaises(ValueError):
            pm.register_pairs({"x_pairs": [{"src": 0, "dst": 0}, {"src": 100, "dst": 200}]})
        fit = pm.register_pairs({
            "x_pairs": [{"src": 0, "dst": 0}, {"src": 100, "dst": 200}],
            "y_pairs": [{"src": 0, "dst": 0}, {"src": 50, "dst": 100}],
        })
        self.assertEqual(fit["issues"], [])
        self.assertEqual(len(fit["warnings"]), 1)

    def test_register_reflection_fit_and_pil_inverse(self):
        # Horizontal mirror (sx -> -2*sx + 400, sy -> 2*sy + 10)
        pairs = [
            {"id": "p1", "src": [0, 0], "dst": [400, 10]},
            {"id": "p2", "src": [100, 0], "dst": [200, 10]},
            {"id": "p3", "src": [100, 50], "dst": [200, 110]},
            {"id": "p4", "src": [0, 50], "dst": [400, 110]},
            {"id": "p5", "src": [50, 25], "dst": [300, 60]},
        ]
        fit = pm.register_pairs({"pairs": pairs}, allow_reflection=True, max_residual_px=0.01)
        self.assertTrue(fit["reflected"])
        self.assertAlmostEqual(fit["scale"], 2.0)
        self.assertEqual(fit["issues"], [])
        self.assertEqual(fit["warnings"], [])
        m = fit["pil_inv_matrix"]
        for p in pairs:
            dx, dy = p["dst"]
            sx = m[0] * dx + m[1] * dy + m[2]
            sy = m[3] * dx + m[4] * dy + m[5]
            self.assertAlmostEqual(sx, p["src"][0], places=5)
            self.assertAlmostEqual(sy, p["src"][1], places=5)

    def test_topology_allows_explicit_free_ends_nib(self):
        model = {
            "walls": [
                {"id": "N", "points": [[0, 0], [100, 0]], "thickness_px": 20},
                {"id": "E", "points": [[100, 0], [100, 100]], "thickness_px": 20},
                {"id": "S", "points": [[100, 100], [0, 100]], "thickness_px": 20},
                {"id": "W", "points": [[0, 100], [0, 0]], "thickness_px": 20},
                {"id": "Nib", "points": [[50, 0], [50, 35]], "thickness_px": 10, "free_ends": ["end"]},
            ],
            "openings": [],
        }
        self.assertEqual(pm.check_topology(model)["issues"], [])

    def test_audit_bridges_walls_when_fixed_geometry_omitted(self):
        model = {
            "source": {"pixels_per_metre": 100, "scale_status": "dimension-derived"},
            "walls": [{"id": "W1", "points": [[0, 0], [200, 0]], "thickness_px": 16}],
            "variants": [{"id": "v1", "geometry": {"W1": [[0, 0], [205, 0]]}}],
        }
        report = pm.audit(model)
        self.assertEqual(report["variants"][0]["fixed_geometry"][0]["status"], "changed")
        self.assertTrue(any("fixed geometry W1 changed" in i for i in report["issues"]))


if __name__ == "__main__":
    unittest.main()
