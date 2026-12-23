# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Previous verified head: 92cd904c9dbf2666f3b68def91560a8e6ec10ec6ee55c33ff5b7d4acbf81c9b7
Latest milestone: IA-03.8 pinned ESP32 build profile added; first remote compile pending
Requirements: 45
Evidence paths present: 22 (document/source presence only; not compliance proof)
Missing evidence: 23

## IA-03.8 implementation
- Added an ESP32 CI job using Arduino CLI 1.1.1, Espressif Arduino-ESP32 core 3.0.7 and generic target `esp32:esp32:esp32`.
- The job checks out the exact SHA-256 Git event commit and compiles the telemetry sketch with all compiler warnings enabled.
- Added four regression checks for pinned tool versions, compile target, exact event SHA checkout and retention of IA02 v1 runtime protocol.
- Added `docs/IA-03.8-reproducible-esp32-build.md`.
- This is version-pinned CI, not a hermetic toolchain lock: the Espressif package index and transitive downloads remain external inputs.

## Safety and evidence boundary
- First exact-head remote ESP32 compile result is pending; do not claim compile success until the Actions job completes successfully.
- Generic target compatibility does not identify the physical board or release GPIO16/17. Obtain module markings and carrier schematic.
- IA02 v1 remains the active runtime protocol; v2 parser remains host-test-only.
- No board upload, physical UART/HIL, calibration, energization, independent safety approval or road release.
- No component-specific fuse, cable, contactor or precharge ratings are approved without exact datasheets and fault-current calculations.
- Approval-gated Battery B/vehicle-supervisor refactor remains untouched.

Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL
