import ast
import inspect
import unittest

from firmware.dynamo_bench.controller_model import Commands, Inputs, Outputs, State, step


def healthy(**overrides):
    values = dict(
        estop_a_ok=True, estop_b_ok=True, guard_closed=True,
        bms_charge_permit=True, bms_discharge_permit=True, drive_fault=False,
        charger_fault=False, sensors_fresh_and_plausible=True, watchdog_ok=True,
        contactor_matches=True, contactor_feedback_fault=False, contactor_open=True,
        shaft_stopped=True, independent_overspeed_trip_ok=True, dc_link_ok=True,
        battery_b_ok=True, torque_sensor_ok=True, self_test_passed=True,
        precharge_complete=True, inspection_ack=True,
    )
    values.update(overrides)
    return Inputs(**values)


class DynamoBenchControllerModelTests(unittest.TestCase):
    def test_common_interlock_loss_latches_from_every_state(self):
        for state in State:
            with self.subTest(state=state):
                nxt, out, fault = step(state, healthy(guard_closed=False), Commands())
                self.assertEqual(nxt, State.FAULT_LATCHED)
                self.assertEqual(out, Outputs())
                self.assertIsNotNone(fault)

    def test_nominal_sequence_and_contactor_close_wait(self):
        inputs = healthy()
        state, _, _ = step(State.SAFE_OFF, inputs, Commands(start=True))
        self.assertEqual(state, State.SELF_TEST)
        state, outputs, _ = step(state, inputs, Commands())
        self.assertEqual(state, State.PRECHARGE)
        self.assertTrue(outputs.precharge_request)
        state, outputs, _ = step(state, inputs, Commands())
        self.assertEqual(state, State.CONTACTOR_VERIFY)
        self.assertTrue(outputs.main_contactor_request)
        waiting = healthy(contactor_matches=False)
        state, outputs, fault = step(state, waiting, Commands())
        self.assertEqual(state, State.CONTACTOR_VERIFY)
        self.assertTrue(outputs.main_contactor_request)
        self.assertIsNone(fault)
        state, _, _ = step(state, inputs, Commands())
        self.assertEqual(state, State.READY)
        state, outputs, _ = step(state, inputs, Commands(run_test=True))
        self.assertEqual(state, State.RUN_TEST)
        self.assertTrue(outputs.drive_enable)
        self.assertFalse(outputs.charger_enable)
        state, _, _ = step(state, inputs, Commands(stop=True))
        self.assertEqual(state, State.STOP_VERIFY)
        state, outputs, _ = step(state, inputs, Commands())
        self.assertEqual(state, State.SAFE_OFF)
        self.assertEqual(outputs, Outputs())

    def test_simultaneous_run_and_charge_requests_are_mutually_exclusive(self):
        state, outputs, _ = step(State.READY, healthy(), Commands(run_test=True, charge=True))
        self.assertEqual(state, State.RUN_TEST)
        self.assertTrue(outputs.drive_enable)
        self.assertFalse(outputs.charger_enable)

    def test_run_permit_loss_latches_outputs_off(self):
        state, outputs, fault = step(
            State.RUN_TEST, healthy(bms_discharge_permit=False), Commands()
        )
        self.assertEqual(state, State.FAULT_LATCHED)
        self.assertEqual(outputs, Outputs())
        self.assertEqual(fault, "RUN_PERMIT_LOST")

    def test_charge_permit_loss_latches_outputs_off(self):
        state, outputs, fault = step(
            State.CHARGE, healthy(bms_charge_permit=False), Commands()
        )
        self.assertEqual(state, State.FAULT_LATCHED)
        self.assertEqual(outputs, Outputs())
        self.assertEqual(fault, "CHARGE_PERMIT_LOST")

    def test_fault_requires_safe_conditions_inspection_and_manual_reset(self):
        state, _, _ = step(State.RUN_TEST, healthy(guard_closed=False), Commands())
        state, _, _ = step(state, healthy(), Commands())
        self.assertEqual(state, State.FAULT_LATCHED)
        state, _, _ = step(
            state, healthy(inspection_ack=False), Commands(manual_reset=True)
        )
        self.assertEqual(state, State.FAULT_LATCHED)
        state, outputs, _ = step(state, healthy(), Commands(manual_reset=True))
        self.assertEqual(state, State.SAFE_OFF)
        self.assertEqual(outputs, Outputs())

    def test_contactor_feedback_fault_latches_outputs_off(self):
        state, outputs, fault = step(
            State.READY, healthy(contactor_feedback_fault=True), Commands()
        )
        self.assertEqual(state, State.FAULT_LATCHED)
        self.assertEqual(outputs, Outputs())
        self.assertEqual(fault, "CONTACTOR_FEEDBACK_FAULT")

    def test_model_has_no_hardware_or_timing_calls(self):
        tree = ast.parse(inspect.getsource(step))
        called = {
            node.func.id if isinstance(node.func, ast.Name)
            else node.func.attr if isinstance(node.func, ast.Attribute)
            else ""
            for node in ast.walk(tree) if isinstance(node, ast.Call)
        }
        self.assertTrue(called.isdisjoint({"sleep", "millis", "digitalWrite",
                                           "pinMode", "analogRead", "GPIO"}))


if __name__ == "__main__":
    unittest.main()
