# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Latest milestone: IA-03.7 strict IA02 v2 CRC parser
Requirements: 45
Evidence paths present: 22
Missing evidence: 23
Local regression: 33/33 Python tests passed; exact published C++ header compiled and native protocol harness passed with C++11, -Wall, -Wextra, -Werror; git diff --check passed.
Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL

IA02 v1 remains the production protocol. IA02 v2 parser is host-testable only and is not enabled in either firmware endpoint. No ESP32 board build/upload, UART HIL, calibration, battery/motor energization, independent safety approval or road-use release is claimed.

CI root cause one: runner initialized SHA-1 while repository uses SHA-256 Git object IDs; workflow now initializes --object-format=sha256 and successfully fetched main.
CI root cause two: remote compilation exposed an over-escaped C++ null terminator in the new parser; corrected in the published source. Fresh remote CI verification is pending.
