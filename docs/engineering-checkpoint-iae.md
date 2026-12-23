# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Verified previous head: 2521c9bf0bf79d2ed0536a492981fa71728af7c2b72aa425962dd5a5f791cac0
Latest milestone: IA-03.12 software-only dynamo-bench controller state-machine reference model committed; CI pending
Requirements: 45
Evidence paths present: 22 (presence only; not compliance proof)
Missing evidence: 23

## IA-03.11 verified
- Exact main head 2521c9bf0bf79d2ed0536a492981fa71728af7c2b72aa425962dd5a5f791cac0 passed Actions run 51392865497.
- Both test and esp32-build jobs completed successfully.

## IA-03.12 implementation
- Added firmware/dynamo-bench/controller_model.py, a pure Python event-driven reference model with no GPIO/timer/driver access.
- Added tests/test_dynamo_bench_controller_model.py for nominal sequence, global interlock faults, mode permits, mutual exclusion, contactor feedback and manual reset.
- Added docs/IA-03.12-dynamo-bench-state-machine-model.md.
- Model uses abstract booleans only; no pin mapping, electrical levels, analog thresholds, timeout values or component ratings are assigned.
- Contact-close wait and explicit feedback-fault indication are distinct; no unvalidated timeout is invented.
- Test suite is committed for CI execution; no test result is claimed before Actions completes.

## Safety / release gates
- E-stop, guard and independent overspeed protections must be hardwired and independent of the MCU/model.
- No board upload, physical HIL, calibration, battery/motor energization, live charging or rotating test.
- No component-specific fuse/cable/contactor/precharge ratings without exact datasheets and fault-current calculations.
- Approval-gated Battery B/vehicle-supervisor refactor remains untouched.
- IA02 v1 remains active; v2 CRC parser remains host-test-only.

Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL
