# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Verified build commit: 64f7c42e5f2b0677534a4f2c4064f505478f4d066c13905baf53f2b4a603cf19
Latest milestone: IA-03.8 pinned ESP32 compile and CI verification
Requirements: 45
Evidence paths present: 22 (document/source presence only; not compliance proof)
Missing evidence: 23

## IA-03.8 implementation and verification
- Added an ESP32 CI job using Arduino CLI 1.1.1, Espressif Arduino-ESP32 core 3.0.7 and generic target `esp32:esp32:esp32`.
- The job checks out the exact SHA-256 Git event commit and compiles the telemetry sketch with all compiler warnings enabled.
- Added four regression checks for pinned tool versions, compile target, exact event SHA checkout and retention of IA02 v1 runtime protocol.
- Added `docs/IA-03.8-reproducible-esp32-build.md` with the actual remote evidence.
- GitHub Actions run [51391016185](https://github.com/NewtonnyMboya/Infinity_automobiles/actions/runs/51391016185) completed successfully on exact head `64f7c42e5f2b0677534a4f2c4064f505478f4d066c13905baf53f2b4a603cf19`; both jobs passed.
- Python suite: 38/38 tests passed, including executable native C++ protocol tests.
- ESP32 firmware compile passed. Reported 286,793 bytes flash (21%) and 20,584 bytes globals (6%).
- Toolchain is version-pinned but not hermetic: external package index and transitive tool downloads remain inputs.

## Safety and evidence boundary
- Generic target compatibility does not identify the physical board or release GPIO16/17. Obtain actual module markings and carrier schematic.
- IA02 v1 remains the active runtime protocol; v2 parser remains host-test-only.
- No board upload, physical UART/HIL, calibration, energization, independent safety approval or road release.
- No component-specific fuse, cable, contactor or precharge ratings are approved without exact datasheets and fault-current calculations.
- Approval-gated Battery B/vehicle-supervisor refactor remains untouched.

Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL
