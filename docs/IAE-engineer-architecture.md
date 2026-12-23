# Infinity Automobile Engineer (IAE) — Architecture and Operating Contract

## Purpose

IAE is the project's evidence-driven engineering orchestrator. It converts the prototype design basis into a machine-readable requirements register, audits evidence availability, generates a domain-grouped work plan, runs software verification, and records durable checkpoints.

## Components

- `tools/iae/requirements.json`: controlled requirement IDs, domain, objective, evidence path and acceptance gate.
- `tools/iae/engineer.py`: deterministic command-line orchestration, audit, planning, verification and checkpoint logic.
- `.iae/state.json`: local execution history and state; excluded from Git because it is machine-local runtime data.
- `docs/engineering-work-plan.md`: generated missing-evidence backlog.
- `docs/engineering-checkpoint-iae.md`: last run summary.
- `tests/test_iae_engineer.py`: tests for requirement integrity and safety boundaries.
- `.github/workflows/iae-ci.yml`: scheduled and change-triggered software regression workflow.

## Operating cycle

1. Load the fixed project baseline and requirements register.
2. Check whether each declared evidence path exists.
3. Mark existing files as `evidence_present_unverified`, never as compliant by default.
4. Generate a prioritized domain backlog for missing evidence.
5. Execute bounded software checks (Python tests and Git whitespace validation).
6. Persist run metadata, branch/commit identity and release blockers.
7. Exit. A scheduled CI invocation may repeat the cycle; there is no unbounded local loop.

## Autonomous authority

IAE may autonomously perform repository inspection, requirement inventory, documentation generation, static checks, host-side software tests and checkpointing. It may propose design work and identify the exact evidence needed for unresolved requirements.

IAE is deliberately unable to energize a battery or motor, operate contactors, alter physical safety interlocks, bypass BMS protections, declare hardware safe, certify compliance, or self-approve a release. The Python program is not a safety controller and must not be connected to a vehicle control output.

## Engineering completion definition

The project is not complete merely because software tests pass or every evidence path exists. Completion requires, at minimum:

- Exact selected components and controlled datasheets.
- Approved calculations for electrical, thermal, mechanical and protection design.
- Independent hazard and design reviews.
- Calibrated measurement instruments and uncertainty budget.
- Hardware-in-loop and guarded laboratory tests with signed procedures and raw results.
- Closed nonconformances and verified corrective actions.
- Applicable regulatory review and a signed release dossier.

Road-vehicle operation is a separate future program and is not authorized by this laboratory prototype workflow.

## Reproducibility

Run `python3 tools/iae/engineer.py run` and `python3 -m unittest discover -s tests -v`. Keep the requirement register under review when architecture changes. Never silently change the approved baseline or downgrade a failed integrity check.
