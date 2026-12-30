import copy
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CHECKER = runpy.run_path(str(ROOT / "ops/check_fixture_index.py"))


class FixtureIndex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = CHECKER["load"](ROOT)

    def setUp(self):
        self.inputs = copy.deepcopy(type(self).inputs)

    def check(self):
        return CHECKER["validate"](*self.inputs)

    def test_original_index(self):
        self.assertEqual(self.check(), (42, 84, 74, 8))

    def test_duplicate_work_is_rejected(self):
        self.inputs[0].append(dict(self.inputs[0][0]))
        with self.assertRaisesRegex(ValueError, "duplicated id"):
            self.check()

    def test_missing_case_is_rejected(self):
        self.inputs[1].pop()
        with self.assertRaisesRegex(ValueError, "case IDs differ"):
            self.check()

    def test_dependency_cycle_is_rejected(self):
        self.inputs[0][0]["depends_on"] = "B02"
        with self.assertRaisesRegex(ValueError, "dependency cycle"):
            self.check()

    def test_unknown_dependency_is_rejected(self):
        self.inputs[0][0]["depends_on"] = "B99"
        with self.assertRaisesRegex(ValueError, "unknown dependency"):
            self.check()

    def test_later_phase_dependency_is_rejected(self):
        self.inputs[0][0]["depends_on"] = "B10"
        with self.assertRaisesRegex(ValueError, "later phase"):
            self.check()

    def test_plan_drift_is_rejected(self):
        self.inputs[4]["B01"] = "Changed"
        with self.assertRaisesRegex(ValueError, "plan case differs"):
            self.check()

    def test_state_mismatch_is_rejected(self):
        self.inputs[3]["tasks"]["B01"]["cases"] = ["B02-1", "B02-2"]
        with self.assertRaisesRegex(ValueError, "state cases differ"):
            self.check()


if __name__ == "__main__":
    unittest.main()
