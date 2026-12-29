# 样例：E06-5 MODIS 气溶胶数据缺口（PARTIAL）

命令：`python scripts/envi_cli.py verify --id E06-5 --json` → 退出码 0、`verdict: PARTIAL`、`verification_scope: full`、`data_checked: true`、`recompute_count: 0`。

## 为什么是 PARTIAL 而不是 PASS

- **缺失**：`MOD021KM.A2016036.0405.005.2016036134251.hdf`（22 波段本体）不在输入目录；现存 `...hdf_001.enp` 只是金字塔缓存，不是数据本体。
- 9 个 checks 全 PASS：3 个来源哈希（S10/S11/S14）+ 4 个存在性（MOD03、Quality.dat、.enp、lut.txt）+ 2 个“必须缺失”（`MOD021KM*.hdf`、`气溶胶反演结果.dat`）。
- `unresolved` 原样记录两条原因：“zip缺MOD021KM 22波段本体，只有.enp金字塔”；“源记录明确无结果文件；不得声称完成AOD反演”。
- 规则：全部存在/缺失检查通过也只能 `PARTIAL`；若任务明确要求交付 AOD，则 agent 任务层改判 `BLOCKED`。

## 补数后要做什么

若拿到 `MOD021KM*.hdf`：先在 `references/envi-recipes.v1.json` 的 E06-5 退役 `files_must_be_absent` 的 MOD021KM glob、新增对应复算 spec、同一编辑里把 `status` 改为 `VERIFIED_COMPLETE` 并更新 `tests/test_e2e_real_data.py::test_e06_5_partial_and_modis_data_gap`，再重新 verify；否则该 glob 命中会把 PARTIAL 翻成 FAIL。

输出：`verify_report.json`；来源：`references/evidence/verify_E06-5.json`。
