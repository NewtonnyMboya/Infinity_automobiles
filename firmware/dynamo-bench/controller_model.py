"""Pure host-executable dynamo-bench state model; not hardware firmware."""
from dataclasses import dataclass
from enum import Enum

class State(str, Enum):
    SAFE_OFF="SAFE_OFF"; SELF_TEST="SELF_TEST"; PRECHARGE="PRECHARGE"
    CONTACTOR_VERIFY="CONTACTOR_VERIFY"; READY="READY"; RUN_TEST="RUN_TEST"
    CHARGE="CHARGE"; STOP_VERIFY="STOP_VERIFY"; FAULT_LATCHED="FAULT_LATCHED"

@dataclass(frozen=True)
class Inputs:
    estop_a_ok: bool=False
    estop_b_ok: bool=False
    guard_closed: bool=False
    bms_charge_permit: bool=False
    bms_discharge_permit: bool=False
    drive_fault: bool=True
    charger_fault: bool=True
    sensors_fresh_and_plausible: bool=False
    watchdog_ok: bool=False
    contactor_matches: bool=False
    contactor_feedback_fault: bool=False
    contactor_open: bool=False
    shaft_stopped: bool=False
    independent_overspeed_trip_ok: bool=False
    dc_link_ok: bool=False
    battery_b_ok: bool=False
    torque_sensor_ok: bool=False
    self_test_passed: bool=False
    precharge_complete: bool=False
    inspection_ack: bool=False

@dataclass(frozen=True)
class Commands:
    start: bool=False
    run_test: bool=False
    charge: bool=False
    stop: bool=False
    manual_reset: bool=False

@dataclass(frozen=True)
class Outputs:
    drive_enable: bool=False
    charger_enable: bool=False
    main_contactor_request: bool=False
    precharge_request: bool=False
    dump_load_request: bool=False

def _common_ok(i):
    return all((i.estop_a_ok, i.estop_b_ok, i.guard_closed, i.watchdog_ok,
                i.independent_overspeed_trip_ok))

def _run_ok(i):
    return (_common_ok(i) and i.bms_discharge_permit and
            i.sensors_fresh_and_plausible and i.dc_link_ok and
            i.battery_b_ok and i.torque_sensor_ok and not i.drive_fault)

def _charge_ok(i):
    return (_common_ok(i) and i.bms_charge_permit and
            i.sensors_fresh_and_plausible and i.dc_link_ok and
            i.battery_b_ok and not i.charger_fault)

def step(state, inputs, commands):
    """Advance one event-driven step; no timers, GPIO, I/O or hardware access."""
    if state is State.FAULT_LATCHED:
        reset_safe = (_common_ok(inputs) and inputs.contactor_open and
                      inputs.shaft_stopped and inputs.inspection_ack)
        if commands.manual_reset and reset_safe:
            return State.SAFE_OFF, Outputs(), None
        return State.FAULT_LATCHED, Outputs(), "FAULT_LATCHED"

    if not _common_ok(inputs):
        return State.FAULT_LATCHED, Outputs(), "COMMON_SAFETY_INTERLOCK"
    if inputs.contactor_feedback_fault:
        return State.FAULT_LATCHED, Outputs(), "CONTACTOR_FEEDBACK_FAULT"
    if state in (State.PRECHARGE, State.CONTACTOR_VERIFY, State.READY,
                 State.RUN_TEST, State.CHARGE, State.STOP_VERIFY):
        if not inputs.sensors_fresh_and_plausible or not inputs.dc_link_ok:
            return State.FAULT_LATCHED, Outputs(), "SENSOR_OR_DC_LINK_INVALID"
    if state is State.RUN_TEST and not _run_ok(inputs):
        return State.FAULT_LATCHED, Outputs(), "RUN_PERMIT_LOST"
    if state is State.CHARGE and not _charge_ok(inputs):
        return State.FAULT_LATCHED, Outputs(), "CHARGE_PERMIT_LOST"
    if state in (State.READY, State.RUN_TEST, State.CHARGE) and not inputs.contactor_matches:
        return State.FAULT_LATCHED, Outputs(), "CONTACTOR_FEEDBACK_MISMATCH"

    if state is State.SAFE_OFF and commands.start:
        return State.SELF_TEST, Outputs(), None
    if state is State.SELF_TEST and inputs.self_test_passed:
        return State.PRECHARGE, Outputs(precharge_request=True), None
    if state is State.PRECHARGE and inputs.precharge_complete:
        return State.CONTACTOR_VERIFY, Outputs(main_contactor_request=True), None
    if state is State.CONTACTOR_VERIFY and inputs.contactor_matches:
        return State.READY, Outputs(main_contactor_request=True), None
    if state is State.READY:
        if commands.run_test:
            if _run_ok(inputs):
                return State.RUN_TEST, Outputs(drive_enable=True, main_contactor_request=True), None
            return State.FAULT_LATCHED, Outputs(), "RUN_PERMIT_DENIED"
        if commands.charge:
            if _charge_ok(inputs):
                return State.CHARGE, Outputs(charger_enable=True, main_contactor_request=True), None
            return State.FAULT_LATCHED, Outputs(), "CHARGE_PERMIT_DENIED"
        if commands.stop:
            return State.STOP_VERIFY, Outputs(), None
    if state in (State.RUN_TEST, State.CHARGE):
        if commands.stop:
            return State.STOP_VERIFY, Outputs(), None
        if state is State.RUN_TEST:
            return state, Outputs(drive_enable=True, main_contactor_request=True), None
        return state, Outputs(charger_enable=True, main_contactor_request=True), None
    if state is State.STOP_VERIFY and inputs.shaft_stopped and inputs.contactor_open:
        return State.SAFE_OFF, Outputs(), None

    if state is State.PRECHARGE:
        return state, Outputs(precharge_request=True), None
    if state in (State.CONTACTOR_VERIFY, State.READY):
        return state, Outputs(main_contactor_request=True), None
    return state, Outputs(), None
