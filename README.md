# Infinity Automobiles — Engineering Repository

Stationary laboratory prototype: 48 V-class system, four independent 500 W hub motors (2 kW nominal aggregate), separate motor-driven dynamo bench, and measured thermoelectric/piezoelectric/electrical/mechanical loss-recovery studies.

## Infinity Automobile Engineer (IAE)

IAE is a local, deterministic engineering orchestration program. It inventories requirements, identifies missing evidence, generates an engineering work plan, runs software verification, and records durable checkpoints.

### Run on Debian / Termux

```sh
python3 tools/iae/engineer.py status
python3 tools/iae/engineer.py scan
python3 tools/iae/engineer.py plan
python3 tools/iae/engineer.py verify
python3 tools/iae/engineer.py run
python3 -m unittest discover -s tests -v
```

The `run` command performs one bounded engineering cycle; it does not spin indefinitely. Re-run it after new evidence or changes. The state database is under `.iae/` and is intentionally excluded from Git. Human-readable work plans/checkpoints are stored in `docs/`.

### Safety and trust model

- Document presence is never treated as proof of compliance.
- Every requirement has an evidence path and an evidence gate.
- Missing datasheets, physical inspection, calibration, HIL, laboratory testing, independent review and regulatory approval remain explicit blockers.
- The program cannot energize batteries/motors, control contactors, bypass interlocks, or approve its own release.
- Firmware and hardware changes remain subject to design review and safe test procedures.
- No closed motor–dynamo–battery loop is represented as a net energy source.
- The current prototype is not approved for road use.

IAE is not a safety-rated controller, certified engineering authority, substitute for a competent engineer, or guarantee of faultless hardware.

## Repository layout

- `docs/` — design basis, safety, component intake, test and release evidence.
- `firmware/` — Arduino Mega supervisor and ESP32 telemetry.
- `tools/iae/` — IAE program and machine-readable requirement register.
- `tests/` — firmware invariants, protocol tests and IAE tests.
- `.github/workflows/iae-ci.yml` — software regression workflow.

See `docs/engineering-work-plan.md` and `docs/engineering-checkpoint-iae.md` for the generated backlog and latest run evidence.

## Continuous integration

The workflow initializes a SHA-256 Git repository and fetches `refs/heads/main` before running the deterministic software regression suite. The scheduled workflow verifies software and regenerates the evidence backlog; it does not perform physical tests or approve hardware release.
