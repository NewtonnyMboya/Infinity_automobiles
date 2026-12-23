# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Previous verified build head: 64f7c42e5f2b0677534a4f2c4064f505478f4d066c13905baf53f2b4a603cf19
Latest milestone: IA-03.9 deterministic ESP32 build manifest implemented; CI pending
Requirements: 45
Evidence paths present: 22 (document/source presence only; not compliance proof)
Missing evidence: 23

## IA-03.8 verified
- GitHub Actions run [51391016185](https://github.com/NewtonnyMboya/Infinity_automobiles/actions/runs/51391016185) passed both test and ESP32 build jobs on exact head `64f7c42e5f2b0677534a4f2c4064f505478f4d066c13905baf53f2b4a603cf19`.
- 38/38 Python tests passed; Arduino CLI 1.1.1 + Espressif core 3.0.7 generic ESP32 compile passed.
- The documentation-only follow-up run [51391342549](https://github.com/NewtonnyMboya/Infinity_automobiles/actions/runs/51391342549) is not yet confirmed complete.

## IA-03.9 implementation
- Added deterministic build manifest generator at `tools/build/esp32_build_manifest.py`.
- Manifest records CLI/core/FQBN, source SHA-256 and size, and every compiled output path/hash/size.
- Added tests for complete output coverage, deterministic manifest bytes and empty-output rejection.
- ESP32 CI compile now writes to a dedicated output directory, then generates and prints the manifest.
- Manifest is currently log-retained only, not a downloadable Actions artifact. Complete toolchain dependency closure is not checksum-locked.

## Safety / release gates
- Generic ESP32 target does not identify the physical board or approve GPIO16/17. Obtain actual module markings and carrier schematic.
- IA02 v1 remains active; v2 CRC parser remains host-test-only.
- No board upload, physical UART/HIL, calibration, battery/motor energization, independent safety approval or road release.
- No component-specific fuse/cable/contactor/precharge ratings without exact datasheets and fault-current calculations.
- Approval-gated Battery B/vehicle-supervisor refactor remains untouched.

Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL
