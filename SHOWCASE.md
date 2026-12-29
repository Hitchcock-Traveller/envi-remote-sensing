# 成果展示（Showcase）— envi-remote-sensing

本文件展示用本 skill 实际跑出来的产物，以及它们是怎么来的。所有数字来自真实 CLI 运行输出（`examples/` 与 `references/evidence/`），不是手写摘要。

## 0. 先说清楚“成果”的边界

| 类别 | 是否由本 skill 产生 | 位置 |
|---|---|---|
| 6 个实验的 ENVI 操作与 11 份课程报告 | **不是**。它们在 skill 之前由 Hitchcock 亲手在 ENVI 5.7 完成，并用 `geo-practicum-report` 写成 DOCX | 课程目录 `D:\遥感基础技能集训实习_2026~2027第一学期\基础实习\`（不在本仓库） |
| 本 skill 沉淀的操作卡与证据注册表 | 是（把 S01–S14 的实测事实结构化） | `references/envi-recipes.v1.json`、`references/experiment-*.md` |
| 11 份 `verify` 报告 | 是（`envi_cli.py verify`，data 模式） | `references/evidence/verify_E*.json`、`examples/` |
| E06-6 的 route/plan 样例 | 是（`envi_cli.py route` / `plan`） | `examples/e06-6-ndvi-outlier/` |
| E06-6 → geo-practicum-report 交接冒烟 | 是（`workflow_cli.py init/resume/verify`） | `references/evidence/e2e_handoff_run.txt` |
| 测试与评审 | 是（pytest 86 passed、ruff 全过、oracle/momus 复评 PASS） | `references/evidence/`、`references/verification-log.md` |

> 一句话：**skill 本身不“造”实验报告；它产出的是操作卡、可重跑的验证证据和交接入口。** 课程 11 份最终报告的原始结果，被本 skill 当作来源事实（S01–S14）并用 numpy 复算独立核对。

## 1. 11 份 verify 实跑总览

命令：`python scripts/envi_cli.py verify --id <ID> --json`（data 模式，`data_root` 指向本机课程实验目录）。
原始 JSON 见 `references/evidence/verify_<ID>.json`，汇总见 `references/evidence/summary.json`。

| ID | verdict | verification_scope | checks | recompute_count | 关键实测 |
|---|---|---:|---:|---:|---|
| E01 HJ-1B 太湖叶绿素 | PASS | full | 4 | 0 | 来源哈希 + 文件存在性 |
| E02 Sentinel-2/Landsat 8 RSEI | PASS | full | 5 | 0 | 来源哈希 + 文件存在性 |
| E03 Landsat 8 像元二分 FVC | PASS | full | 5 | 0 | 来源哈希 + 文件存在性 |
| E04 高光谱目标探测 | PASS | full | 8 | 0 | 来源哈希 + 文件存在性 |
| E05 决策树分类 | PASS | full | 6 | 1 | 逐像元 max_abs_diff 0；类别 2–6 计数 45017 / 15037 / 174176 / 13452 / 11049 |
| E06-1 二滩植被提取、FVC、分类 | PASS | full | 11 | 4 | NDVI/FVC/clip/分类 4 项逐像元 max_abs_diff 0 |
| E06-2 Landsat 8 LST | PASS | full | 6 | 0 | 来源哈希 + 文件存在性；绝对温度有估算局限 |
| E06-3 NDWI 水体提取 | PASS | full | 7 | 2 | NDWI 与 TM5 掩膜 max_abs_diff 0；掩膜 1=894449、0=1899687 |
| E06-4 QuickBird 阴影 | PASS | full | 7 | 0 | 来源哈希 + 文件存在性；经验阈值、投影限制 |
| E06-5 MODIS 气溶胶 | **PARTIAL** | full | 9 | 0 | 缺 MOD021KM 本体；不得声称 AOD 结果 |
| E06-6 NDVI 去异常值 | PASS | full | 6 | 1 | 逐像元 max_abs_diff 0；==0.8 计数 1732；NaN 0 |

说明：`recompute_count: 0` 的 6 条只做了来源哈希与 `files_must_exist` 检查（数据为 500 MB–GB 级大栅格，未做当前数值复算）；`data_checked: true` + `data_verdict: PASS` 才算数据 PASS；数值复算结论须 `recompute_count > 0`（详见 `references/verification-log.md` §3）。

## 2. 三个可点的样例

### 2.1 E06-6：route → plan → verify（完整链路）

目录 `examples/e06-6-ndvi-outlier/`：
- `route.txt`：`route --task "NDVI 去除异常值 >1 0.8"` → 唯一命中 `E06-6`（score=9）
- `plan.md`：`plan --id E06-6` 生成的 ENVI 操作卡（输入/输出/步骤/陷阱/验证闸门/交接命令）
- `verify_report.json`：`verify --id E06-6 --json` 实跑输出（exit 0）

摘要：
- `verdict: PASS`、`mode: data`、`verification_scope: full`、`data_checked: true`、`recompute_count: 1`
- 复算：`where(b1 < -1, 0, where(b1 > 1, 0.8, b1))` 与 ENVI 输出 `NDVI去除异常值_gt1为0.8.dat` 逐像元比较
- `max_abs_diff: 0.0`、`mismatch_count: 0`、`nan_count: 0`、`finite_count: 881432`（956×922）
- `min: -0.35684648`、`max: 1.0`、`mean: 0.41142197`、`value_counts: [{0.8: 1732}]`

### 2.2 E06-1：4 项独立复算（NDVI / FVC / clip / 四段分类）

目录 `examples/e06-1-fvc/`（`verify_report.json` 实跑输出）：
- NDVI 复算：max_abs_diff 0；finite 566722；NaN 314710
- FVC 像元二分复算：max_abs_diff 0；finite 551057；NaN 330375
- FVC clip 复算：max_abs_diff 0；==0 计数 10671；==1 计数 11379
- 四段分类复算：max_abs_diff 0；类 0..4 计数 330375 / 49135 / 86696 / 221490 / 193736（总计 881432）

### 2.3 E06-5：数据缺口诚实性（PARTIAL）

目录 `examples/e06-5-data-gap/`（`verify_report.json` 实跑输出）：
- `verdict: PARTIAL`、`data_verdict: PARTIAL`、`recompute_count: 0`
- 9 个 checks：3 个来源哈希 + 4 个存在性 + 2 个“必须缺失”（`MOD021KM*.hdf`、`气溶胶反演结果.dat`）全 PASS
- `unresolved`: “zip缺MOD021KM 22波段本体，只有.enp金字塔”；“源记录明确无结果文件；不得声称完成AOD反演”
- 补数协议：拿到 `MOD021KM*.hdf` 后须先退役 absent glob、加复算 spec、改 status 与测试，再重验（`references/experiment-06-topics.md` E06-5）

## 3. 交接冒烟（E06-6 → geo-practicum-report）

`references/evidence/e2e_handoff_run.txt` 与 `references/evidence/e2e_handoff/.geo-report/workflow.json`：
- `workflow_cli.py init --mode DRAFT --template 模板.docx --evidence verify_E06-6.json` → exit 0
- `resume` 回执：`当前阶段: INTAKE_CONTRACT (1/10) | 模式: DRAFT`、漂移：无
- `verify` → exit 0
- 仅证明**交接入口**打通（停在 1/10），不代表下游报告已交付。

## 4. 复现

```powershell
cd C:\Users\rog\.config\opencode\skills\envi-remote-sensing
python scripts/envi_cli.py validate
python scripts/envi_cli.py route --task "NDVI 去除异常值 >1 0.8" --top 3
python scripts/envi_cli.py plan --id E06-6
python scripts/envi_cli.py verify --id E06-6 --json
python -m pytest -q                        # 86 passed
python -m ruff check scripts tests
```

> 在其他机器复现：`references/envi-recipes.v1.json` 的 `data_root` 与 S01–S14 路径指向作者本机课程目录，需要改成你的数据目录；课程原始数据不在本仓库（版权与体量原因）。

## 5. 质量证据

- 单元/集成/E2E：`references/evidence/pytest.txt`（86 passed）、`ruff-check.txt`、`ruff-format-check.txt`
- 边界校验：`references/evidence/boundary_check.json`（11 份报告 + 模板 12/12 SHA256 与基线一致，未改动）
- 独立评审：`references/evidence/oracle-review.md`（首轮 CONDITIONAL）→ `oracle-rereview.md`（PASS）；`momus-review.md`（首轮 CONDITIONAL 85/100）→ `momus-rereview.md`（PASS 91/100）
- 完整过程：`references/verification-log.md`
