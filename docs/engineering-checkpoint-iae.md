# IAE Engineering Checkpoint

Updated: 2026-12-23
Branch: main
Verified head: 43a49bdf25e6e8871f28abd2bc5787e450ec0967650ce955d9bcef9cf617c64b
Latest milestone: IA-03.7 strict IA02 v2 CRC parser and CI hardening
Requirements: 45
Evidence paths present: 22 (document/source presence only; not compliance proof)
Missing evidence: 23
Remote regression: 34/34 Python tests passed; executable C++ protocol harness passed through the Python test; exact-event SHA-256 checkout passed; committed-tree whitespace scan passed; engineering plan generation passed.
GitHub Actions: https://github.com/NewtonnyMboya/Infinity_automobiles/actions/runs/51390072355 — completed successfully on the exact main head above.
Release state: BLOCKED_PENDING_PHYSICAL_EVIDENCE_AND_INDEPENDENT_APPROVAL

IA02 v1 remains the production protocol. IA02 v2 parser is host-testable only and is not enabled in either firmware endpoint. No ESP32 board build/upload, UART HIL, calibration, battery/motor energization, independent safety approval or road-use release is claimed.

CI fixes: initialize a SHA-256 Git repository, fetch the exact event ref and assert GITHUB_SHA equality; explicitly label detached checkouts in generated checkpoints; check committed and working-tree whitespace. CRC lowercase-hex rejection now has deterministic test input.
