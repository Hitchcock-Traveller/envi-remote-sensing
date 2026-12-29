# Oracle Review — envi-remote-sensing skill (cross-family logic/number review)

- unit: U-20261229-25
- reviewer: GLM-5.4 (cross-family, read-only; no file rewritten except this report)
- date: 2026-12-29
- evidence source (sole, not re-derived): `references/verification-log.md`, `references/evidence/summary.json` (+ `evidence/verify_E06-5.json`, `evidence/verify_E06-6.json`, `evidence/pytest.txt` read for structure only)
- budget used: 14/14 read/search calls; 3 questions answered
- verdict scale: BLOCKER / MAJOR / MINOR

## Scope actually covered

Read in full: `SKILL.md`, `README.md`, `decisions.md`, `references/envi-recipes.v1.json` (E01–E06-6; E06-5 block read at lines 241–258), `references/experiment-06-topics.md`, `references/evidence-verification.md`, `references/handoff-to-report-skill.md`, `scripts/envi_verify.py`, `scripts/envi_cli.py`, `scripts/envi_registry.py`, `scripts/envi_io.py`, `scripts/envi_expr.py`, `tests/test_e2e_real_data.py`, `tests/test_e2e_handoff.py`, `tests/test_skill_docs.py`, `tests/test_cli_integration.py`; grep of `tests/test_verify_engine.py` for negative-path tests; `evidence/` directory listing.

**Not checked (budget / sandbox):** `references/envi57-mechanics-and-pitfalls.md`, `references/experiment-01…05-*.md`, `references/external-sources.md`, full bodies of `tests/test_registry.py` / `test_router.py` / `test_envi_io.py` / `test_verify_engine.py`. S01–S14 fact sheets live on `D:\` which is outside this reviewer's allowed directories (`Access denied`), so source grounding was checked against the skill's own E06 operation card + registry + the real-data recompute JSON, not against S06/S12 directly.

---

## Q1 Verdict semantics / exit codes / evidence checks — internally consistent?

**Consistent (confirmed):**

- Verdict computation in `scripts/envi_verify.py::verify_recipe`: `FAIL` if any check ≠ PASS → else `PARTIAL` iff `recipe.status == "VERIFIED_PARTIAL"` → else `PASS`. This matches `SKILL.md` Step 4 ("PASS=所有适用检查通过；PARTIAL=只证明 VERIFIED_PARTIAL 边界；FAIL=有检查不一致") and `evidence-verification.md` §10.
- E06-5 (registry line 241 `status: VERIFIED_PARTIAL`; line 257 notes "所有存在/缺失检查通过只能给PARTIAL") → `evidence/verify_E06-5.json` `verdict: PARTIAL`, 9 checks = 3 source hashes + 4 `exists:` + 2 `absent:`, `unresolved` carries both `reason` strings. Identical in `summary.json` (`rc 0`, `checks 9`, `fails []`) and `verification-log.md` §2.3.
- Check-count arithmetic reconciles for every data-mode recipe: E06-6 6 = 2 src + 3 exists + 1 recompute; E06-1 11 = 2 + 5 + 4; E05 6 = 1 + 4 + 1; E06-3 7 = 1 + 4 + 2; E06-5 9 = 3 + 4 + 2 + 0.
- Exit code: `scripts/envi_cli.py::_cmd_verify` returns `1 if verdict == "FAIL" else 0` → PASS and PARTIAL both exit 0, matching `summary.json` (`rc 0` for all five incl. E06-5) and `test_e2e_real_data.py::_verify` (`assert returncode == 0`).
- `BLOCKED` is an agent-level verdict, not a CLI verdict: `evidence-verification.md` §10 states "CLI 对 E06-5 可输出 PARTIAL；…agent 在任务层改为 BLOCKED". Code never emits BLOCKED — consistent with that definition (see MINOR-1 for the doc gap in SKILL.md).
- `--no-data` is not unconditionally green: `tests/test_verify_engine.py::test_source_corruption_fails_even_without_data` (line 130–136) asserts FAIL on hash drift with data skipped.

**Contradiction found → MAJOR-1.** `SKILL.md` Step 1 ("不得给数据 PASS") / Step 4 ("`--no-data` 不是数据 PASS") / `README.md` ("`--no-data` 只核来源，不是数据结果 PASS") vs. actual CLI output: with `skip_data=True`, `verify_recipe` runs only `source:*` checks and still emits `"verdict": "PASS"` for every `VERIFIED_COMPLETE` recipe; the report dict `{id, verdict, checks, unresolved}` has **no field** recording that data checks were skipped. `tests/test_cli_integration.py::test_verify_no_data_all_recipes` asserts `report["verdict"] in {"PASS","PARTIAL"}` under `--no-data`, i.e. the test codifies the behaviour the docs forbid. `handoff-to-report-skill.md` §3 only asks for a prose note ("在交接说明里明确它不是数据 PASS"), but `--no-data --out envi_verify_report.json` produces a file whose machine-readable verdict is `PASS` and which `geo-practicum-report` ingests via `--evidence`.

**Related → MAJOR-2.** Verdict `PASS` is not graded by verification depth: a `PASS` built from source hashes + `exists:` only (E01–E04, E06-2, E06-4, all with `recompute: []`) is token-identical to E06-6's pixel-exact `PASS`. The prose (`README` "其余 verify 的实际 verdict 以当次 JSON 为准"; log §3) is honest, but the JSON is not self-describing.

## Q2 Numeric expectations / assertions vs. evidence and fact sheets — overstated?

**Not overstated where it was actually run; internally consistent (confirmed):**

- Pixel totals conserve: E06-6 `finite_count 881432 = 956×922`, `nan_count 0`, `mismatch_count 0`, `0.8→1732`; E06-1 class sum `330375+49135+86696+221490+193736 = 881432 = 956×922`, class 0 = FVC NaN count 330375, classes 1–4 sum 551057 = FVC finite; E06-3 `894449+1899687 = 2794136 = 1864×1499`, `894449+46082 = 940531` (matches registry pitfall "不加会错得940531"); E05 sum `258731 = 547×473`; NDWI/TM5 Jaccard `871440/903939 = 96.40%`; E06-4 `150743×4 m² = 0.603 km²`, `150743/1042441 = 14.46%`.
- `value_counts` is exact-value matching (`envi_verify.py::_count_value`; `evidence-verification.md` §7), so E06-1 clip `0→10671, 1→11379` are targeted counts, not a histogram — no sum-to-total requirement.
- Registry `expect` min/max/mean equal the card (`experiment-06-topics.md`) and the measured float32→float64 values within `tolerance` (E06-6: expect `−0.35684648` vs `−0.35684648156166077`; `0.41142198` vs `0.41142196994458274`).
- Expressions in the registry match the ENVI forms in the cards: E06-6 three-segment rule; E06-1 FVC `(b2!=0)*(b1-b2)/(b3-b2)`, clip, 4-class boundaries 0.3/0.5/0.75 with NaN→0; E05 five decisions / six classes with b1–b4 only; E06-3 `(b5<31)&(b5>0)`.
- Source SHA-256 in `verify_E06-5.json` / `verify_E06-6.json` equal the registry `source_documents` entries for S06/S10/S11/S12/S14.
- `pytest.txt` = `84 passed`, RC 0 = `summary.json`; all 14 evidence artifacts named in the log exist in `references/evidence/`.
- E06-5 is correctly not upgraded anywhere: registry status, README index, card ("全部存在/缺失检查通过也只能PARTIAL"), `SKILL.md` hard rule, handoff §3 ("PARTIAL 原样交接"), test.

**Overstated / unsupported → MAJOR-2 (evidence gap).** `verification-log.md` §3 bullet 2 says the six big-raster recipes "本轮只用 `files_must_exist` + 14 份 source 文档 SHA256 与来源登记", but the only recorded run for them is `--no-data` (§2.2), which **skips** `files_must_exist` (`verify_recipe` guards exists/absent/recompute with `if not skip_data`). There is no `verify_E01/E02/E03/E04/E06-2/E06-4.json` and `summary.json` omits them. So the `files_must_exist` paths for 6/11 recipes — including the extension-less E04 entries `…/sandiego_sam_sam_class` and `…/sandiego_sam_sam_rule` — have never been executed by the CLI; a data-mode verify could FAIL on first real use.

**Not overstated (confirmed honest):** no GUI re-run, no big-raster recompute, no external `dsh-envi` verification — all stated as 未跑/未验证.

## Q3 Blocking bugs / false-green / unsupported claims

### MAJOR

- **MAJOR-1 — `--no-data` report is a bare `PASS`.** `scripts/envi_verify.py::verify_recipe(skip_data=True)` + `scripts/envi_cli.py::_cmd_verify`; `tests/test_cli_integration.py::test_verify_no_data_all_recipes`. Contradicts `SKILL.md` Step 1/4, `README.md`, `handoff-to-report-skill.md` §3. False-green risk on the handoff path (JSON consumed as `--evidence`).
- **MAJOR-2 — six recipes' existence checks unverified and PASS not depth-graded.** `references/envi-recipes.v1.json` E01/E02/E03/E04/E06-2/E06-4 `verification.recompute = []` + `files_must_exist`; `references/verification-log.md` §3 bullet 2 wording; `references/evidence/` has no per-recipe JSON for them.
- **MAJOR-3 — E06-5 remediation flips PARTIAL→FAIL.** `envi-recipes.v1.json` line 257: `files_must_be_absent[0].glob = "…/data/MOD021KM*.hdf"` matches the remediation target named in line 258 (`MOD021KM.A2016036.0405.005.2016036134251.hdf`). Once the user performs `SKILL.md` Step 6's "补齐指定 MOD021KM 文件", `absent:` → FAIL → verdict FAIL (exit 1), while `unresolved` still carries the stale reason (appended unconditionally in `verify_recipe`). `tests/test_e2e_real_data.py::test_e06_5_partial_and_modis_data_gap` hard-asserts the absent check PASS, so remediation also breaks the test. `SKILL.md` Step 4 "失败时回到具体输入…修一次" makes "delete the file" a plausible wrong fix. Not triggered today; a verdict-semantics defect on the skill's own stated next action.

### MINOR

- **MINOR-1** — `SKILL.md` Step 4 lists BLOCKED as a CLI-adjacent outcome and E06-5 step 4 says "verdict=PARTIAL或BLOCKED", but the CLI never emits BLOCKED; missing inputs in data mode produce FAIL. `evidence-verification.md` §10 has the correct agent-level definition — one sentence in SKILL.md Step 4 would close it.
- **MINOR-2** — Exit codes: `envi_cli.py::main` docstring "1 verification failure", yet `route` NO_MATCH → 1 and `validate` REGISTRY_ERROR → 1 (caught locally in `_cmd_validate`) while the same `RegistryError` from other subcommands → 2. PARTIAL and PASS share exit 0, so `verify && …` cannot separate them. No test covers exit 1 or 2 (grep: no `returncode == 1/2`, no `main([...])`).
- **MINOR-3** — `main()` catches only `(RegistryError, OSError, ValueError)`; anything else (e.g. `MemoryError` on a future GB raster spec) exits 1 = "verification failure" without a report → misreported as FAIL rather than usage/runtime error.
- **MINOR-4** — E06-6 notes claim "逐像元maxdiff必须0", but `_expectation_errors` applies `abs_tol=tolerance` (1e-6) to `max_abs_diff`; `mismatch_count` is in no `expect` (only `non_finite_mismatch` is enforced unconditionally). Measured values are 0, so no current false-green; add `"mismatch_count": 0` to expects or `tolerance: 0` for the pixel diff.
- **MINOR-5** — Latent path handling: `_matches` treats `files_must_exist` entries as globs (a literal `[`/`?`/`*` in a path would mis-match; none today); `envi_io.py::_envi_paths` for dotted extension-less names yields a wrong first candidate `研究区1999.11.hdr` that would win if such a file ever existed.
- **MINOR-6** — E06-6: `>1 = 1,576` but `==0.8 = 1,732` (156 pixels naturally at float32 0.8). Correct (pixel-exact vs reference) but unexplained in card/registry; a future editor may "fix" the expectation to 1,576.

### Positive robustness notes (no action)

- `non_finite_mismatch` enforced unconditionally → NaN-vs-finite cannot hide behind `max_abs_diff = 0`.
- `envi_expr.py` whitelist rejects attribute access (except `astype(float32|float64)` with identity-checked dtype), subscripts, `__import__`, `lambda`, non-whitelisted names; chained comparisons evaluate correctly.
- `test_skill_docs.py::test_registry_ids_references_and_real_source_hashes` hashes all 14 sources; `test_verify_engine.py` has FAIL paths for recompute, value_counts, file absence and source corruption.
- Recipe statuses `VERIFIED_COMPLETE` for the six non-recomputed recipes are *recipe* statuses from S0x, and prose never claims this package re-verified them numerically.

---

## Verdict

ORACLE_VERDICT: CONDITIONAL

No BLOCKER: every recorded data-mode verdict (E06-6/E06-1/E05/E06-3 PASS, E06-5 PARTIAL) is numerically grounded and consistent across registry → code → tests → JSON → log; the expression engine and metric logic are sound. CONDITIONAL because the `--no-data` PASS token (MAJOR-1), the unrecorded existence checks for 6/11 recipes (MAJOR-2), and the E06-5 remediation hazard (MAJOR-3) each can produce a misleading verdict on a path the skill itself instructs users to take.

## Required fixes

- **MAJOR-1:** In `scripts/envi_verify.py::verify_recipe` add `"mode": "data"|"no_data"`, `"data_checked": <bool>`, `"recompute_count": <int>` to the report (or emit a distinct verdict token such as `SOURCES_ONLY` when `skip_data`); update `tests/test_cli_integration.py::test_verify_no_data_all_recipes` to assert the marker; add one line to `SKILL.md` Step 4 saying PASS is only valid with `data_checked: true`.
- **MAJOR-2:** Run `python scripts/envi_cli.py verify --id <E> --json` (data mode) for E01, E02, E03, E04, E06-2, E06-4; store `evidence/verify_<E>.json`, add entries to `summary.json` and the §2.3 table; reword `verification-log.md` §3 bullet 2 to separate "registry specifies `files_must_exist`" from "executed and passed". If any path fails to match (watch the extension-less E04 SAM paths), fix the registry path, not the check.
- **MAJOR-3:** In `envi-recipes.v1.json` E06-5 caveats (line 258) and/or `SKILL.md` Step 6, state that the `files_must_be_absent` glob must be retired and a recompute spec added *before* re-verify once `MOD021KM*.hdf` arrives; optionally report data-gap checks as a non-PASS status (e.g. `MISSING`) instead of `PASS`, and only append `reason` to `unresolved` when the absent check actually passes.
- **MINOR-1/2 (recommended, same edit):** one sentence in `SKILL.md` Step 4 that BLOCKED is agent-assigned; align `route`/`validate` exit codes with the `main()` docstring (or amend the docstring) and add two subprocess tests (FAIL → 1, unknown id → 2).
