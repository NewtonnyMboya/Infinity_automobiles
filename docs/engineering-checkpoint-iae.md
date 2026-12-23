# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Latest verified head before IA-03.13: 8c22b29635aa7e1547ab7f16be4d455d298ea621d55e75c23122a7c465d23424
Latest milestone: IA-03.13 repairs Python import/package layout for the dynamo-bench state-machine reference model.
Requirements: 45
Evidence paths present: 22 (presence only; not compliance proof)
Missing evidence: 23

## IA-03.12 CI diagnosis
- Exact-head Actions run 51394157083 on 8c22b29635aa7e1547ab7f16be4d455d298ea621d55e75c23122a7c465d23424 failed in the test job because tests imported firmware.dynamo_bench while the implementation directory was named dynamo-bench.
- The ESP32 build job passed on the same head.
- This was a Python package discovery defect; no embedded firmware was uploaded or executed.

## IA-03.13 implementation
- Move the host-only reference model into firmware/dynamo_bench/ and add explicit package markers.
- Preserve the model's event-driven, pure-Python behavior; no GPIO, timers, drivers, or hardware access.
- Add regression tests for importability, nominal transitions, contactor-close wait, mutual exclusion, permit loss, fault latching and manual reset.
- CI outcome must be checked against the resulting exact commit before this milestone is marked verified.

## Safety / release gates
- E-stop, guard and independent overspeed protections must be hardwired and independent of the MCU/model.
- No board upload, physical HIL, calibration, battery/motor energization, live charging or rotating test.
- No component-specific fuse/cable/contactor/precharge ratings without exact datasheets and fault-current calculations.
- Approval-gated Battery B/vehicle-supervisor refactor remains untouched.
- IA02 v1 remains active; v2 CRC parser remains host-test-only.

Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL
