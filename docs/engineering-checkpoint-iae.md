# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Published repository baseline: c137c510ca3488ff0a4b010cee7defc658078ed84ab9f3af98c664ce84efbb86
IA-03.7 source change: strict IA02 v2 CRC parser and host regression cases prepared
Requirements: 45
Evidence paths present: 22
Missing evidence: 23
Software regression: 33/33 Python tests passed on the connected Debian/PRoot workstation; native C++ protocol harness compiled and passed with -std=c++11 -Wall -Wextra -Werror.
Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL

The 22 present paths are documentation/source presence only, not verified compliance. IA02 v1 remains the production sender/receiver protocol; IA02 v2 parser is host-testable only and is not enabled in either endpoint. No ESP32 compile/upload, UART HIL, calibration, battery/motor energization, independent safety approval or road-use release is claimed.

GitHub Actions checkout failed because the runner attempted to fetch the event SHA directly rather than explicitly fetching the main branch ref. The workflow now pins checkout to refs/heads/main to make branch resolution deterministic; rerun must confirm the correction.
