import unittest
from firmware.dynamo_bench.controller_model import Commands, Inputs, Outputs, State, step

def healthy(**overrides):
    values = dict(estop_a_ok=True, estop_b_ok=True, guard_closed=True,
        bms_charge_permit=True, bms_discharge_permit=True, drive_fault=False,
        charger_fault=False, sensors_fresh_and_plausible=True, watchdog_ok=True,
        contactor_matches=True, contactor_feedback_fault=False, contactor_open=True,
        shaft_stopped=True, independent_overspeed_trip_ok=True, dc_link_ok=True,
        battery_b_ok=True, torque_sensor_ok=True, self_test_passed=True,
        precharge_complete=True, inspection_ack=True)
    values.update(overrides)
    return Inputs(**values)

class DynamoBenchControllerModelTests(unittest.TestCase):
    def test_common_interlock_loss_latches_from_every_state(self):
        for state in State:
            with self.subTest(state=state):
                nxt,out,fault=step(state,healthy(guard_closed=False),Commands())
                self.assertEqual(nxt,State.FAULT_LATCHED)
                self.assertEqual(out,Outputs())
                self.assertIsNotNone(fault)

    def test_nominal_sequence_and_contact_close_wait(self):
        i=healthy()
        s,_,_=step(State.SAFE_OFF,i,Commands(start=True)); self.assertEqual(s,State.SELF_TEST)
        s,o,_=step(s,i,Commands()); self.assertEqual(s,State.PRECHARGE); self.assertTrue(o.precharge_request)
        s,o,_=step(s,i,Commands()); self.assertEqual(s,State.CONTACTOR_VERIFY)
        self.assertTrue(o.main_contactor_request)
        waiting=healthy(contactor_matches=False)
        s,o,f=step(s,waiting,Commands())
        self.assertEqual(s,State.CONTACTOR_VERIFY); self.assertTrue(o.main_contactor_request); self.assertIsNone(f)
        s,_,_=step(s,i,Commands()); self.assertEqual(s,State.READY)
        s,o,_=step(s,i,Commands(run_test=True)); self.assertEqual(s,State.RUN_TEST)
        self.assertTrue(o.drive_enable); self.assertFalse(o.charger_enable)
        s,_,_=step(s,i,Commands(stop=True)); self.assertEqual(s,State.STOP_VERIFY)
        s,o,_=step(s,i,Commands()); self.assertEqual(s,State.SAFE_OFF); self.assertEqual(o,Outputs())

    def test_run_and_charge_requests_never_assert_both(self):
        s,o,_=step(State.READY,healthy(),Commands(run_test=True,charge=True))
        self.assertEqual(s,State.RUN_TEST); self.assertTrue(o.drive_enable); self.assertFalse(o.charger_enable)

    def test_run_permit_loss_latches(self):
        s,o,f=step(State.RUN_TEST,healthy(bms_discharge_permit=False),Commands())
        self.assertEqual(s,State.FAULT_LATCHED); self.assertEqual(o,Outputs()); self.assertEqual(f,"RUN_PERMIT_LOST")

    def test_charge_permit_loss_latches(self):
        s,o,f=step(State.CHARGE,healthy(bms_charge_permit=False),Commands())
        self.assertEqual(s,State.FAULT_LATCHED); self.assertEqual(o,Outputs()); self.assertEqual(f,"CHARGE_PERMIT_LOST")

    def test_fault_requires_clearance_inspection_and_manual_reset(self):
        s,_,_=step(State.RUN_TEST,healthy(guard_closed=False),Commands())
        s,_,_=step(s,healthy(),Commands()); self.assertEqual(s,State.FAULT_LATCHED)
        s,_,_=step(s,healthy(inspection_ack=False),Commands(manual_reset=True))
        self.assertEqual(s,State.FAULT_LATCHED)
        s,o,_=step(s,healthy(),Commands(manual_reset=True))
        self.assertEqual(s,State.SAFE_OFF); self.assertEqual(o,Outputs())

    def test_contact_feedback_fault_latches(self):
        s,o,f=step(State.READY,healthy(contactor_feedback_fault=True),Commands())
        self.assertEqual(s,State.FAULT_LATCHED); self.assertEqual(o,Outputs())
        self.assertEqual(f,"CONTACTOR_FEEDBACK_FAULT")

    def test_no_timing_or_gpio_calls(self):
        import inspect
        source=inspect.getsource(step)
        for forbidden in ("GPIO","sleep(","millis("):
            self.assertNotIn(forbidden,source)

if __name__ == "__main__":
    unittest.main()
