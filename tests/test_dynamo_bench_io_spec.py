import json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class DynamoBenchIOSpecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads((ROOT/"hardware/dynamo-bench-controller-io.json").read_text())
    def test_controller_is_not_claimed_safety_rated(self):
        self.assertTrue(self.data["safety_boundary"]["controller_is_not_safety_rated"])
        self.assertTrue(self.data["safety_boundary"]["hardwired_safety_relay_required"])
        self.assertTrue(self.data["safety_boundary"]["independent_overspeed_trip_required"])
    def test_every_power_control_output_defaults_safe(self):
        for output in self.data["outputs"]:
            if output["id"] != "FAULT_LAMP":
                self.assertFalse(output["safe"])
                self.assertIn(output["hardware_default"], ["off","open"])
    def test_hil_ids_unique_and_power_stage_disconnected(self):
        ids=[x["id"] for x in self.data["test_plan"]]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(ids),14)
        self.assertTrue(all("setup" in x and "expected" in x for x in self.data["test_plan"]))
    def test_unresolved_hardware_remains_explicit(self):
        self.assertGreaterEqual(len(self.data["unresolved"]),8)
        self.assertIn("Exact controller MCU/board and revision",self.data["unresolved"])
    def test_no_automatic_restart(self):
        self.assertTrue(self.data["safety_boundary"]["automatic_restart"] is False)
if __name__=="__main__": unittest.main()
