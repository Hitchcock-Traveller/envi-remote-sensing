# Momus Final Re-review — U-20261229-26

- Reviewer: Kimi K3.1 Pro, adversarial final adjudicator; not a producer of the skill.
- Date: 2026-12-29.
- Mode: read-only except this report. No tests were rerun and no numerical results were re-derived; reported results come from the evidence pack as instructed.
- Prior verdict: CONDITIONAL, 85/100 (`momus-review.md`).
- Final verdict: **PASS — 91/100**.

## Executive finding

The producers resolved the blocking false-green semantics and the substantive evidence gaps found in the first review. Source-only verification is now explicitly distinguishable from data verification; all six previously omitted data-mode existence checks have real JSON artifacts; E06-5 remains PARTIAL with a safe remediation protocol; and the handoff is accurately scoped to intake only. The E06-3 observation and boundary metadata are corrected. No remaining defect or overclaim justifies withholding final PASS.

## Q1 — Are D1–D4 resolved?

### D1 — No-data false-green semantics: RESOLVED

**Implementation.** `verify_recipe` now reports `mode`, `verification_scope`, `data_checked`, `data_verdict`, and `recompute_count`; no-data runs produce `source_only`, `data_checked: false`, and `data_verdict: NOT_RUN` (`scripts/envi_verify.py:164-175,203-212`). The absent-check reason is appended only when the absent assertion actually passes, so a newly present file produces FAIL without stale unresolved prose (`scripts/envi_verify.py:177-187`; regression assertion at `tests/test_verify_engine.py:109-133`).

**CLI and tests.** Non-JSON output exposes scope and data_checked (`scripts/envi_cli.py:101-119`). The all-recipe no-data integration test now asserts all scope markers (`tests/test_cli_integration.py:69-82`), while the data-mode test asserts full scope, a real data PASS, recompute count, FAIL exit 1, and unknown-ID exit 2 (`tests/test_cli_integration.py:84-98`). The recorded suite result is 85 passed with rc=0 (`references/evidence/pytest.txt:1-7`; `references/evidence/summary.json:2-5`). Ruff check and format evidence also record rc=0 (`ruff-check.txt:1-5`; `ruff-format-check.txt:1-5`).

**Contract and handoff.** A data PASS now requires both `data_checked: true` and `data_verdict: PASS`; BLOCKED is explicitly an agent-level verdict, not a CLI token (`SKILL.md:93-99`). Handoff requires `data_checked: true` and forbids source-only JSON as data evidence (`SKILL.md:107-109`; `references/handoff-to-report-skill.md:19-23,36-40`). Thus the old bare-PASS interpretation is no longer the documented or tested contract.

### D2 — Closure, scope wording, and review evidence: RESOLVED substantively

The six missing artifacts now exist: `verify_E01.json`, `verify_E02.json`, `verify_E03.json`, `verify_E04.json`, `verify_E06-2.json`, and `verify_E06-4.json`. Each records `mode: data`, `verification_scope: full`, `data_checked: true`, PASS, and `recompute_count: 0` (lines 2-8 in each file), with successful source/existence checks thereafter. This includes E04's extension-less SAM class/rule outputs. `summary.json` consistently records all eleven data-mode outcomes: ten PASS and E06-5 PARTIAL (`references/evidence/summary.json:6-105`). The log expressly says these six runs check source hashes and file existence only, not large-raster numerical recomputation (`references/verification-log.md:69-80`).

The handoff is now correctly labelled an intake smoke stopping at `INTAKE_CONTRACT (1/10)`, not downstream report delivery (`references/verification-log.md:54-56,82`). The raw run confirms init/resume/verify rc=0 and the 1/10 receipt (`references/evidence/e2e_handoff_run.txt:1-13`); workflow state still has all stages pending and `delivery_verdict: null` (`references/evidence/e2e_handoff/.geo-report/workflow.json:64-158`). There is no longer a report-delivery overclaim.

The first-round cross-family oracle review is present and complete with `ORACLE_VERDICT: CONDITIONAL` and actionable findings (`references/evidence/oracle-review.md:77-86`). Those findings are addressed in code, registry, tests, and documents. `verification-log.md:88-101` accurately preserves the first-round verdicts and fixes.

Two closure bookkeeping items remain but are not product defects: `verification-log.md:103-106` still says re-review results are to be backfilled, and `oracle-rereview.md` is an unfinished placeholder whose conditional marker is not treated as a fresh verdict. Final oracle/momus outcomes should be copied into the log after adjudication; the momus side is supplied by this report.

### D3 — E06-3 observed mean: RESOLVED

The verification log now distinguishes the current observation `0.2632513870322003` from the registry expectation `0.2632513642311096` and retains the tolerance (`references/verification-log.md:67`). This matches the observed NDWI metric in the raw artifact (`references/evidence/verify_E06-3.json:40-54`, mean at line 52). The earlier expectation-as-observation transcription error is gone.

### D4 — Boundary metadata: RESOLVED to the claimed fix level

`boundary_check.json` now carries `generated_at`, the generating `command`, `baseline_source`, `baseline_count: 12`, and `all_match: true` (`references/evidence/boundary_check.json:2-6`), followed by the twelve current hashes and match flags. This is materially more auditable and satisfies the producer's stated fix.

Residual limitation, non-blocking: per-item baseline hashes are still held in the named baseline rather than duplicated into this JSON, so the file is not a completely standalone replay bundle. This does not contradict `all_match`, but a future evidence-hardening pass could embed baseline hashes or a baseline manifest digest.

## Additional oracle findings checked

- **E06-5 remediation hazard:** resolved by an explicit protocol in `SKILL.md:99`, `references/experiment-06-topics.md` (E06-5 “补数协议”), and registry lines 1813-1818. The current raw result remains PARTIAL with both genuine unresolved data gaps (`references/evidence/verify_E06-5.json`).
- **Pixel mismatch enforcement:** eight recompute expectations now include `mismatch_count: 0` (`references/envi-recipes.v1.json:922,1116,1136,1164,1203,1510,1540,1924`).
- **1732 versus 1576:** explained as 1576 converted outliers plus 156 native float32 values already equal to 0.8 (`references/envi-recipes.v1.json:1935`; `references/experiment-06-topics.md`, E06-6 verification).
- **Exit-code/runtime semantics:** the CLI docstring now matches route/validate/verify behavior, tests assert FAIL→1 and unknown ID→2, and MemoryError is handled as runtime error 2 (`scripts/envi_cli.py:170-180`; `tests/test_cli_integration.py:95-98`).

## Q2 — Remaining defects or overclaims that should withhold PASS?

**None found.**

The evidence does not claim eleven numerical recomputations: six recipes explicitly have `recompute_count: 0`; E06-5 remains PARTIAL; no real ENVI GUI rerun is claimed; and report handoff is limited to intake. The no-data top-level recipe verdict may still be PASS/PARTIAL, but it is now safely qualified by machine-readable scope and data_verdict fields, with tests and handoff rules requiring those fields to be read. That is the approved remediation design, not a residual false data PASS.

Non-blocking follow-ups only:

1. Backfill final oracle and momus re-review outcomes into `verification-log.md:103-106`; replace or complete the unfinished `oracle-rereview.md` placeholder so it cannot be mistaken for a completed independent verdict.
2. Optionally make `boundary_check.json` fully self-contained by embedding the per-item baseline hashes or a baseline manifest hash.
3. Continue to preserve the explicit distinction between existence/source verification and numerical recomputation in any future summary or README expansion.

## Q3 — Updated 10-dimension scorecard

Scored with `skill-creator/references/quality-rubric.md`.

| # | Dimension | Score | Rationale |
|---|---|---:|---|
| 1 | Trigger quality | 9/10 | Broad Chinese/English triggers, sideways entries, entities, and explicit not-for boundaries remain excellent. |
| 2 | Defaults coverage | 8/10 | Comprehensive operational defaults; still no rationale column and not every conceivable consumer choice needs or has a default. |
| 3 | Step architecture | 10/10 | Six bounded steps have concrete gates; the verification and handoff gates now agree with machine behavior. |
| 4 | Reference strategy | 9/10 | Lean workflow with registry, operation cards, verification protocol, evidence, and handoff clearly separated. |
| 5 | Dynamic content | 8/10 | Five-state runtime detection and manual/CLI/data fallbacks remain strong; no new multi-auth or live-service adaptation was needed. |
| 6 | Output template | 9/10 | Six-section output, verdict discipline, real paths, evidence, unresolved items, and one next action are precise. |
| 7 | Error handling | 9/10 | Source-only scope, missing/corrupt data, absent-check transitions, exit codes, PARTIAL/BLOCKED, and remediation are covered; minor evidence-bookkeeping polish remains. |
| 8 | Code/formula quality | 10/10 | Safe expression engine, real ENVI I/O, scoped verdict schema, exact mismatch assertions, negative tests, subprocess tests, and real-data E2E artifacts are production-quality. |
| 9 | SKILL.md conciseness | 10/10 | Main workflow remains under 200 lines with depth deferred to references. |
| 10 | Domain accuracy | 9/10 | Corrected observation, explicit no-recompute boundaries, E06-5 limits, and float32 count explanation are trustworthy; raw experiments were not independently re-derived in this review. |
| **Total** | | **91/100** | Exceptional / ship as-is under the rubric; remaining items are evidence-hygiene improvements, not release blockers. |

## Final adjudication

D1, D2, D3, and the claimed D4 metadata fix are verified on disk. The associated oracle majors and minors have also been addressed or safely bounded. No false data PASS, unsupported 11/11 numerical-recompute claim, AOD success claim, GUI rerun claim, or downstream report-delivery claim remains. Final PASS is warranted at **91/100**.

MOMUS_VERDICT: PASS
Updated score: 91/100
