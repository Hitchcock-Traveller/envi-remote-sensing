# Oracle Re-Review — envi-remote-sensing (U-20261229-25)

- unit: U-20261229-25
- reviewer: GLM-5.4 (cross-family logic/number, read-only; only this report file was written)
- date: 2026-12-29
- prior verdict under re-review: `ORACLE_VERDICT: CONDITIONAL` (`references/evidence/oracle-review.md`)
- evidence source (sole, not re-derived): `references/verification-log.md`, `references/evidence/summary.json`, `references/evidence/pytest.txt`, `references/evidence/verify_*.json`, `references/evidence/boundary_check.json`, scripts/tests/registry
- budget used: 9/14 read/search calls; 3 questions answered

## Scope actually covered

Read in full: `scripts/envi_verify.py`, `scripts/envi_cli.py`, `scripts/envi_io.py`, `references/verification-log.md`, `references/evidence/summary.json`, `references/evidence/pytest.txt`, `references/evidence/boundary_check.json`, `references/evidence/verify_E01.json`, `verify_E04.json`, `verify_E06-5.json`, `references/evidence/oracle-review.md`. Grep with line numbers: `tests/` (new fields, exit codes, `_envi_paths`), `references/envi-recipes.v1.json` (`mismatch_count`, E06-5/E06-6 notes/caveats), `*.md` at skill root (new contract terms). Listing: `references/evidence/*.json` (11 `verify_*.json` + summary + boundary_check + e2e workflow.json).

**Not checked (budget / scope):** full bodies of `tests/test_cli_integration.py` / `test_verify_engine.py` (grep lines only); `verify_E02/E03/E05/E06-1/E06-2/E06-3/E06-4/E06-6.json` bodies (taken from `summary.json`); `README.md` / `references/evidence-verification.md` bodies (grep only); whether `geo-practicum-report` mechanically rejects `data_checked: false` at `init --evidence` (outside this skill tree); no re-run of pytest/CLI (results taken from `pytest.txt` / `summary.json` per contract).

---

## Q1 — Prior REQUIRED fixes resolved?

### MAJOR-1 `--no-data` PASS contract — RESOLVED

- `scripts/envi_verify.py::verify_recipe` return dict now carries `"mode": "no_data" if skip_data else "data"`, `"verification_scope": "source_only" if skip_data else "full"`, `"data_checked": not skip_data`, `"data_verdict": "NOT_RUN" if skip_data else verdict`, `"recompute_count": recompute_total`.
- `scripts/envi_cli.py::_cmd_verify` non-JSON output prints `scope=<verification_scope> data_checked=<bool>`.
- Tests assert the marker: `tests/test_cli_integration.py` L78–81 (`source_only`, `data_checked is False`, `data_verdict == "NOT_RUN"`, `recompute_count == 0`), L90–93 (data mode: `full` / `True` / `PASS` / `1`); `tests/test_verify_engine.py` L122–123 and L131–133; `tests/test_e2e_real_data.py` L33–34.
- Docs: `SKILL.md` L96 ("只有 `data_checked: true` 且 `data_verdict: PASS` 才算数据 PASS"), L97 (`--no-data` → `source_only` / `NOT_RUN`, 不是数据 PASS), L109 (交接 JSON 必须 `data_checked: true`); `references/handoff-to-report-skill.md` L21–22, L38 (source_only 报告不得交给 `init --evidence`); `references/verification-log.md` L56.

### MAJOR-2 six existence-only recipes — RESOLVED

- `references/evidence/` now holds `verify_E01/E02/E03/E04/E05/E06-1/E06-2/E06-3/E06-4/E06-5/E06-6.json` (11/11). `summary.json` adds E01/E02/E03/E04/E06-2/E06-4: `rc 0`, `verdict PASS`, `scope full`, `data_checked true`, `recompute_count 0`, `checks` 4/5/5/8/6/7, `fails []`.
- Spot-read `verify_E01.json`: 4 checks = `source:S01`, `source:S14` + 2 `exists:` (matches=1). `verify_E04.json`: 8 checks = `source:S04`, `source:S14` + 6 `exists:`, including the extension-less `…/sandiego_sam_sam_class` and `…/sandiego_sam_sam_rule` with `matches=1` (the case the prior review flagged). Both files carry the new fields (`mode: data`, `verification_scope: full`).
- `references/verification-log.md` L70–71 records the runs with the same check counts as `summary.json`; §3 bullet (L79) is reworded to "data 模式 verify 执行了来源哈希 + `files_must_exist`（`recompute_count=0`），未做大栅格数值复算" — the "specified" vs "executed" conflation is gone.

### MAJOR-3 E06-5 remediation flips PARTIAL→FAIL — RESOLVED (protocol documented; optional `MISSING` status not adopted)

- `references/envi-recipes.v1.json` L1818 (caveat) and L1813 (notes): 补齐 `MOD021KM*.hdf` 后先退役 `files_must_be_absent` 的 MOD021KM glob 并新增 recompute spec，再 verify；否则 glob 命中会把 PARTIAL 翻成 FAIL. `SKILL.md` L99 and `references/experiment-06-topics.md` L193 carry the same protocol.
- Code half: `verify_recipe` now appends `item["reason"]` to `unresolved` only when `absent_ok` is true, so a post-remediation FAIL no longer carries the stale reason. `verify_E06-5.json` current state: 9 checks (3 source + 4 exists + 2 absent) all PASS, `absent:…MOD021KM*.hdf matches=0`, 2 unresolved reasons, `verdict`/`data_verdict` PARTIAL.

### MINOR items — all addressed

| Item | Evidence | Status |
|---|---|---|
| MINOR-1 BLOCKED definition | `SKILL.md` L95: BLOCKED 是 agent 任务层裁定，CLI 只输出 PASS/PARTIAL/FAIL | ✅ |
| MINOR-2 exit codes | `envi_cli.py::main` docstring: 0 = PASS or PARTIAL; 1 = verify FAIL / route NO_MATCH / `validate` registry error; 2 = input/usage or runtime error — matches `_cmd_route` (→1), `_cmd_validate` (→1), `main` except (→2). Tests: `test_cli_integration.py` L95 `broken.returncode == 1`, L98 `unknown.returncode == 2` | ✅ |
| MINOR-3 MemoryError | `main()` except tuple is `(RegistryError, OSError, ValueError, MemoryError)` → exit 2 with `ERROR:` line, not a bare exit 1 | ✅ |
| MINOR-4 mismatch_count | Registry `"mismatch_count": 0` at L922 (E05), L1116/1136/1164/1203 (E06-1), L1510/1540 (E06-3), L1924 (E06-6) = 8 entries = Σ recompute_count in `summary.json` (1+4+2+1); `_expectation_errors` compares `*count` keys by exact equality | ✅ |
| MINOR-5 path handling | `_matches`: pattern without `*?[` → `data_root / pattern` + `.exists()`, no glob. `_envi_paths`: `replace + append` only when suffix ∈ `_ENVI_DATA_SUFFIXES`, otherwise `append + replace` → `研究区1999.11.23` resolves `…11.23.hdr/.HDR` before `…11.hdr` | ✅ (see O3 for missing test) |
| MINOR-6 E06-6 1732 vs 1576 | Registry L1935 and `experiment-06-topics.md` L220: `1732 = 1576 (>1 置 0.8) + 156 原生 float32 0.8`; 1576 + 156 = 1732 | ✅ (see O5) |

### Supporting evidence consistency

- `pytest.txt`: `85 passed in 15.29s`, RC 0; `summary.json` `pytest_rc 0`, `pytest_tail "85 passed in 15.29s"`; dot rows 72 + 13 = 85. Prior count was 84 (+1 = exit-code/scope test).
- `summary.json`: 11/11 `rc 0`; 10 PASS + E06-5 PARTIAL — matches `verification-log.md` L71–72 and the handoff block (init/resume/verify rc 0, INTAKE_CONTRACT 1/10).
- `boundary_check.json`: `generated_at`, `command`, `baseline_source`, `baseline_count: 12`, `all_match: true`; 12 items (11 reports + `模板.docx`), template sha `61bc5774…` equals the prefix quoted in `baseline_source`.
- `verification-log.md` L64 (E06-3 mean): observed `0.2632513870322003` vs expected `0.2632513642311096`, |Δ| ≈ 2.3e-8 < tolerance 1e-7 — the momus "observed mean 转写" item is closed.

---

## Q2 — New contradictions / false-green risks / regressions?

**None blocking.** No path the skill instructs users to take now produces an unqualified green that the docs forbid. Observations, all non-blocking:

- **O1 — top-level `verdict` is still `PASS` under `--no-data`.** This is the "fields" alternative the prior required fix explicitly allowed; the qualification lives in `verification_scope: source_only` / `data_verdict: NOT_RUN`, and `SKILL.md` L96–97 + handoff L22/L38 make the contract explicit. Residual: a consumer that reads only `verdict` is still misled, and whether `geo-practicum-report init --evidence` mechanically rejects `data_checked: false` was not checked here (outside this tree). Changing the token (e.g. `SOURCES_OK`) would be a breaking change for `test_verify_no_data_all_recipes` and consumers — not warranted now.
- **O2 — "数据 PASS" is a necessary-condition wording.** `SKILL.md` L96 is satisfied by existence-only recipes (E01–E04, E06-2, E06-4: `data_checked: true`, `data_verdict: PASS`, `recompute_count: 0`). The log (L71, L79) is honest about "无数值复算"; one clause "数值结论须 `recompute_count > 0`" would make the gate sufficient for numerical claims.
- **O3 — `_envi_paths` append-first branch untested.** `tests/test_envi_io.py` only uses `small.dat` (L36, replace-first branch); no test constructs a dotted non-ENVI suffix (`研究区1999.11.23`-like) name. Not a regression (`.dat` behaviour unchanged, real-data e2e reads pass), but the claimed fix has no regression test.
- **O4 — doc sync gap.** `references/evidence-verification.md` (verdict table L43, L142–145; §5 L66) and `README.md` contain none of `verification_scope` / `data_verdict` / `data_checked` / `recompute_count` (grep). Not contradictory; one table row would close it.
- **O5 — "156 原生 0.8" is derived, not measured.** 1732 − 1576 = 156 is a residual inference (prior review's own wording: "156 pixels naturally at float32 0.8"), not a count on the reference NDVI. Registry L1935 / topics L220 present it as fact; label as 推算 or measure `b1 == 0.8` once.
- **O6 — wording nit.** `decisions.md` L27 / log L94 say "优先 `.HDR`"; code tries `<name>.hdr` then `<name>.HDR` (equivalent on Windows, case-insensitive FS).
- **O7 — reproducibility nit.** `boundary_check.json` `command` points to `C:\Users\rog\AppData\Local\Temp\opencode\envi_boundary_check.py`, which is not stored in the skill.
- **O8 — future-state note.** After E06-5 remediation (absent glob retired, recompute added), `verdict` stays PARTIAL with `unresolved: []` until `status` is updated from `VERIFIED_PARTIAL`; do both in the same registry edit (and update `test_e06_5_partial_and_modis_data_gap`, which hard-asserts the current absent PASS).

Checked and clean: `recompute_count` counts attempted specs (consistent with log L56 "实际执行"); `data_verdict` for FAIL in data mode is `FAIL`; `_matches` change cannot create a new match (literal and glob agree for all current registry entries; `MOD021KM*.hdf` still globs, `气溶胶反演结果.dat` is literal); `MemoryError` inside a recompute is not in the per-spec catch list, so it aborts to exit 2 rather than a FAIL report — intended.

---

## Q3 — Final verdict

All three MAJOR items and all six MINOR items from the prior review are resolved with code + test + registry + evidence, and the three evidence surfaces (`summary.json`, `verification-log.md`, individual JSONs) agree with each other. No new contradiction, false-green path, or regression was found. Remaining required fixes: **none**.

Recommended follow-ups (non-blocking, Quick each): O3 add a `_envi_paths` test for a dotted non-ENVI suffix; O4 add the new fields to `evidence-verification.md` §10 and README; O2 add "数值结论须 `recompute_count > 0`" to `SKILL.md` L96; O5 label 156 as 推算.

ORACLE_VERDICT: PASS
