# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Previous head: 31e1855dea6b1df807e595f9964e36929cc56c29acb9b63e2df687b2fb21253d
Latest milestone: IA-03.14 — fault-injection traceability for the host-only dynamo-bench controller model.
Requirements: 45
Evidence paths present: 22 (presence only; not compliance proof)
Missing evidence: 23

## IA-03.13 verification
- Exact-head Actions run 51396457427: ESP32 build passed; Python test job failed.
- Failure was in test_model_has_no_hardware_or_timing_calls: the test searched source text and incorrectly matched the word GPIO in a docstring. It was a test assertion defect, not a hardware API invocation.
- IA-03.13 therefore remains not fully CI-verified until a corrected exact-head run passes.

## IA-03.14 changes
- Replace substring-based source scan with AST call-name inspection to avoid matching harmless prose.
- Add a fault-injection traceability matrix covering interlock loss, E-stop channels, overspeed permit, run/charge permit loss, contactor feedback, contactor-close waiting, mutually exclusive modes, inspection-gated reset and absence of hardware/timing calls.
- Each row names its corresponding automated test.
- Verify exact-head Actions before marking this milestone complete.

## Safety / release gates
- E-stop, guard and independent overspeed protections must be hardwired and independent of the MCU/model.
- No board upload, physical HIL, calibration, battery/motor energization, live charging or rotating test.
- No component-specific fuse/cable/contactor/precharge ratings without exact datasheets and fault-current calculations.
- Approval-gated Battery B/vehicle-supervisor refactor remains untouched.
- IA02 v1 remains active; v2 CRC parser remains host-test-only.

Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL
