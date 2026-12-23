# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Latest engineering milestone: IA-03.7 strict IA02 v2 CRC parser
Requirements: 45
Evidence paths present: 22
Missing evidence: 23
Software regression: 33/33 Python tests passed on connected Debian/PRoot workstation; native C++ protocol harness passed with C++11, -Wall, -Wextra, -Werror.
Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL

IA02 v1 remains the production protocol. IA02 v2 parser is host-testable only and is not enabled in either firmware endpoint. No ESP32 build/upload, UART HIL, calibration, battery/motor energization, independent safety approval or road-use release is claimed.

CI root cause: GitHub Actions' default checkout initialized SHA-1 while this repository uses SHA-256 Git objects. Workflow now initializes a SHA-256 repository explicitly before fetching main. Remote CI verification remains pending.
