from pathlib import Path
import unittest

SOURCE = (
    Path(__file__).resolve().parents[1]
    / "firmware/arduino-mega/ia_supervisor/ia_supervisor.ino"
).read_text(encoding="utf-8")


class FirmwareInvariantTests(unittest.TestCase):
    def test_source_delimiters_balanced(self):
        self.assertEqual(SOURCE.count("{"), SOURCE.count("}"))
        self.assertEqual(SOURCE.count("("), SOURCE.count(")"))

    def test_motor_enable_is_never_asserted(self):
        self.assertIn("digitalWrite(MOTOR_ENABLE[i], LOW)", SOURCE)
        self.assertNotIn("digitalWrite(MOTOR_ENABLE[i], HIGH)", SOURCE)

    def test_no_blocking_delay_in_supervisor(self):
        self.assertNotIn("delay(", SOURCE)

    def test_faults_are_latched(self):
        self.assertIn("faultLatched = true", SOURCE)
        self.assertIn("state = ST_FAULT", SOURCE)

    def test_precharge_has_timeout_and_voltage_threshold(self):
        self.assertIn("PRECHARGE_TIMEOUT_MS", SOURCE)
        self.assertIn("PRECHARGE_RATIO", SOURCE)
        self.assertIn("ST_CONTACTOR_VERIFY", SOURCE)

    def test_contactor_feedback_is_checked(self):
        self.assertIn("PIN_CONTACTOR_FB", SOURCE)
        self.assertIn("F_CONTACTOR_FEEDBACK", SOURCE)
        self.assertIn("ST_OPEN_VERIFY", SOURCE)

    def test_watchdog_is_enabled(self):
        self.assertIn("wdt_enable(WDTO_1S)", SOURCE)

    def test_both_batteries_have_separate_energy_counters(self):
        self.assertIn("batADischargeWh", SOURCE)
        self.assertIn("batAChargeWh", SOURCE)
        self.assertIn("batBDischargeWh", SOURCE)
        self.assertIn("batBChargeWh", SOURCE)

    def test_motor_outputs_are_initialized_low_before_output_mode(self):
        self.assertLess(
            SOURCE.index("digitalWrite(MOTOR_ENABLE[i], LOW)"),
            SOURCE.index("pinMode(MOTOR_ENABLE[i], OUTPUT)")
        )


if __name__ == "__main__":
    unittest.main()