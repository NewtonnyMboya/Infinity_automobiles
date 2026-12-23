from pathlib import Path
import unittest

SPEC = (
    Path(__file__).resolve().parents[1]
    / "docs/IA-03.1-independent-dynamo-bench-safety-controller.md"
).read_text(encoding="utf-8")


class DynamoBenchSafetySpecificationTests(unittest.TestCase):
    def test_bench_is_separate_from_vehicle_supervisor(self):
        self.assertIn("physically separate subsystem", SPEC)
        self.assertIn("must not be the sole safety authority", SPEC)

    def test_fail_safe_outputs_are_defined(self):
        self.assertIn("bench drive enable: OFF", SPEC)
        self.assertIn("charger enable: OFF", SPEC)
        self.assertIn("bench main contactor request: OPEN", SPEC)

    def test_hardwired_protections_are_required(self):
        self.assertIn("hardwired emergency-stop chain", SPEC)
        self.assertIn("independent hardware trip", SPEC)

    def test_faults_latch_without_automatic_restart(self):
        self.assertIn("FAULT_LATCHED", SPEC)
        self.assertIn("Do not auto-restart", SPEC)

    def test_battery_b_charge_requires_bms_permission_and_cell_limits(self):
        self.assertIn("BMS explicitly permits charging", SPEC)
        self.assertIn("cell manufacturer's permitted charge current", SPEC)

    def test_energy_boundary_includes_source_and_auxiliaries(self):
        self.assertIn("Battery A terminal voltage/current", SPEC)
        self.assertIn("Battery B terminal voltage/current", SPEC)
        self.assertIn("auxiliary power", SPEC)
        self.assertIn("net energy loss", SPEC)

    def test_no_energization_is_authorized(self):
        self.assertIn("No battery or motor energization is authorized", SPEC)


if __name__ == "__main__":
    unittest.main()