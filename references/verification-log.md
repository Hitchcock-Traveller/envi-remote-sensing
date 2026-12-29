# ENVI Remote Sensing Skill 验证记录

> 日期：2026-12-29。技能：`C:\Users\rog\.config\opencode\skills\envi-remote-sensing\`（v0.1.0）。
> 本文件只记本机实际跑过的命令与输出；原始 stdout/JSON 在 `references/evidence/`。
> 未跑的项明确写「未跑」，不以设计意图冒充结果。

## 1. 构建单元与产出

| 单元 | 执行者（会话） | 产出 | 机器验收 |
|---|---|---|---|
| U-20261229-22 | librarian（`ses_d3e0fbf9fffeYk6XNGhgithlep`） | 外部资料清单 → `references/external-sources.md` | `check_plan_only.py` = ok |
| U-20261229-24 | deep 内容包（`ses_d3e0f8621ffeT0GI6vAxbqxwGq`） | `SKILL.md`、`README.md`、`decisions.md`、`references/envi-recipes.v1.json`、9 个参考 md | `check_plan_only.py` = ok；`FINAL_SHA256_MATCH 14/14` |
| U-20261229-23 | deep 代码/测试包（`ses_d3e0f6332ffeImGdPrqCrAjegN`） | `pyproject.toml`、`scripts/envi_*.py`、`tests/` | 中途触发 200 次工具上限被取消；文件已落盘，由主窗口接手修复后全过（见 §2） |
| 主窗口 | orchestrator | 集成修复、`references/external-sources.md`、`references/verification-log.md`、证据汇总 | 见下 |

代码包被取消时的已知缺陷（主窗口修复项）：
1. 测试 `subprocess.run(text=True)` 未指定 encoding，中文 stdout 在 Windows GBK 下 `UnicodeDecodeError`（3 个测试文件）。
2. `tests/test_skill_docs.py` 的 frontmatter 解析无法处理折叠 `description: >`。
3. 受限表达式白名单拒绝 registry 使用的 `float32()/float64()/astype(float32)`（已白名单化，仍拒绝属性访问/下标/导入等；新增单元测试）。
4. `envi_io` 的 `.hdr` 只按 UTF-8 读 → 真实 ENVI 头含 GBK 字节失败；无后缀带点数据名 `研究区1999.11.23` 的头文件解析成 `.11.hdr` 而非 `.11.23.HDR`。
5. `run_recompute` 对单波段对照文件 `(h,w,1)` 与复算 `(h,w)` 形状不一致 → 统一 squeeze。
6. `route` 未归一化空白（"NDVI 去除异常值" 匹配不到 "NDVI去除异常值"）。
7. `envi_verify.py` 纯 LOC 269 → 拆出 `scripts/envi_expr.py` 后全部模块 <250；ruff PLR2004/TRY004 修复。

修复后代码结构纯 LOC（非空非注释行）：
`envi_cli.py 142`、`envi_expr.py 126`、`envi_io.py 190`、`envi_registry.py 238`、`envi_verify.py 175`（全部 <250）。

## 2. 三层测试（本机实测）

运行目录：`C:\Users\rog\.config\opencode\skills\envi-remote-sensing`。
命令与输出（原文见 `references/evidence/pytest.txt`、`ruff-check.txt`、`ruff-format-check.txt`）：

```text
python -m pytest -q                              -> 86 passed（见 evidence/pytest.txt 最新一次）
C:\Users\rog\.local\bin\ruff.exe check scripts tests -> All checks passed!
C:\Users\rog\.local\bin\ruff.exe format --check scripts tests -> 14 files already formatted
python scripts/envi_cli.py validate               -> REGISTRY_OK recipes=11 sources=14
```

### 2.1 单元测试（tests，fixtures 合成数据，不依赖 D 盘）

| 文件 | 覆盖 |
|---|---|
| `test_registry.py` | registry schema、id 唯一、alias、来源哈希不匹配、lookup 错误 |
| `test_router.py` | 排序、同分按 recipe 顺序、NO_MATCH、大小写、关键词路由 |
| `test_envi_io.py` | BSQ/BIL/BIP × data type 1/2/3/4/5/12 合成 roundtrip、头解析、band、TIFF、sha256 |
| `test_verify_engine.py` | 表达式白名单（放行 `where/clip/abs/isfinite/floor/float32/float64/.astype(float32|float64)`；拒绝 `__import__`、属性访问、下标、`open`、未知名、lambda、`int()`、非白名单 astype）、nan_equal、value_counts、tolerance、files_must_be_absent、verdict 迁移 |
| `test_skill_docs.py` | frontmatter（name/version/≥10 触发词）、SKILL.md ≤250 行、引用文件存在、11 个 recipe reference 存在、真实 source 哈希 |

### 2.2 集成测试（真实 registry + 子进程 CLI + geo-practicum-report 交接）

`tests/test_cli_integration.py`：`validate`；`list` 11 行；11 个代表任务 `route --top 1` 逐一命中预期 id；`show --json`；`plan` 含验证闸门与 `workflow_cli.py init`；11 个 id `verify --no-data --json` 均 PASS/PARTIAL 且 checks 全 PASS。

`tests/test_e2e_handoff.py`：`route "NDVI 去除异常值 >1 0.8"` → E06-6 → `verify --out envi_verify_report.json`（真实数据 PASS，含 `data_checked: true`、`verification_scope: full`、`recompute_count: 1`）→ 调 `geo-practicum-report/scripts/workflow_cli.py init --mode DRAFT --template <真实模板.docx> --evidence <verify JSON>` → `resume` → `verify` 均 exit 0；`workflow.json` 的 evidence 含该报告路径。独立重复运行结果见 `evidence/e2e_handoff_run.txt` 与 `evidence/e2e_handoff/.geo-report/workflow.json`。**这是交接入口冒烟（停在 INTAKE_CONTRACT 1/10），不代表下游报告已交付。**

verify JSON 在 2026-12-29 评审修复后带以下字段：`mode`（data/no_data）、`verification_scope`（full/source_only）、`data_checked`（bool）、`data_verdict`（PASS/PARTIAL/FAIL 或 NOT_RUN）、`recompute_count`（本次实际执行的复算条目数）。`--no-data` 输出 `verification_scope: source_only`、`data_checked: false`、`data_verdict: NOT_RUN`，不得当数据 PASS。

### 2.3 端到端测试（真实实验数据 numpy 复算，经 CLI 子进程）

`tests/test_e2e_real_data.py`（`@pytest.mark.e2e`）；逐条独立输出见 `evidence/verify_E06-*.json`、`verify_E05.json`、`evidence/summary.json`：

| recipe | 复算内容 | verdict | 关键实测 |
|---|---|---|---|
| E06-6 | `where(b1 < -1, 0, where(b1 > 1, 0.8, b1))` vs `NDVI去除异常值_gt1为0.8.dat` | PASS | max_abs_diff 0；`==0.8` = 1732；min −0.35684648；max 1.0；mean 0.41142198；NaN 0 |
| E06-1 | NDVI / FVC / clip / 4 段分类 复算 | PASS | NDVI maxdiff 0（min −0.35684648 / max 16.0）；FVC maxdiff 0（min −1.385416 / max 1.292308 / mean 0.631235）；clip value_counts 0=10671、1=11379，min 0 / max 1 / mean 0.634994；分类 counts 0=330375、1=49135、2=86696、3=221490、4=193736，mismatch 0 |
| E05 | 五条专家规则单表达式 vs `决策树分类结果.dat` | PASS | mismatch 0；counts 2=45017、3=15037、4=174176、5=13452、6=11049；min 2 / max 6 |
| E06-3 | NDWI vs `NDWI.dat`；TM5 掩膜 vs `TM5水体掩膜.dat` | PASS | NDWI max_abs_diff 0（min −0.269461065530777 / max 0.7142857313156128 / **observed mean 0.2632513870322003**；registry 期望 mean 0.2632513642311096，容差 1e-7）；掩膜 counts 1=894449、0=1899687 |
| E06-5 | 缺数边界 + 源文件存在/缺失 | **PARTIAL** | 9 checks 全 PASS；`MOD021KM*.hdf` 不存在（absent PASS）；MOD03 存在（exists PASS）；无 AOD 结果；unresolved 记数据缺口 |

存在性类 recipe 的 data 模式 verify（评审 MAJOR-2 后补跑，见 `evidence/verify_E01.json` 等与 `summary.json`）：
- E01 PASS 4 checks（2 source + 2 exists）、E02 PASS 5、E03 PASS 5、E04 PASS 8、E06-2 PASS 6、E06-4 PASS 7；全部 `data_checked: true`、`verification_scope: full`、`recompute_count: 0`（只核来源哈希与 files_must_exist，无数值复算）。
- 11/11 recipe 的 data 模式结果：E01/E02/E03/E04/E05/E06-1/E06-2/E06-3/E06-4/E06-6 = PASS，E06-5 = PARTIAL。

`references/evidence/boundary_check.json`：11 份最终报告 + `模板.docx` 共 12 个 SHA256 与 2026-12-29 基线完全一致（未改动报告/模板）；文件内含 generated_at / command / baseline_source / baseline_count / all_match 可复核字段。

## 3. 刻意未跑 / 边界

- **未在真实 ENVI 5.7 GUI 重跑任何实验**：本技能规定 GUI 只由 Hitchcock 亲手操作，禁止脚本键鼠；skill 的「操作卡 + 复算 + 证据」已按 S01–S14 实测记录固化。
- **对 E01/E02/E03/E04/E06-2/E06-4 做了 data 模式 verify，但只执行来源哈希 + `files_must_exist` 检查（`recompute_count=0`），未做大栅格数值复算**（数据 500 MB 到 GB 级；`verification.recompute = []`）。
- **未验证外部 `dsh-envi` 仓库内容**（search-snippet-only）。
- **未取得 `envi_toolbox_config.json`、`landsat8lst_task.task` 官方文档**（见 `external-sources.md` 未核实项）。
- **交接 E2E 只到入口**：geo-practicum-report workflow 停在 `INTAKE_CONTRACT (1/10)`，未声称下游报告交付闭环。

## 4. 独立评审

### 首轮评审（2026-12-29）

- **oracle（GLM-5.4，逻辑/数字跨族）**：`ORACLE_VERDICT: CONDITIONAL`（`references/evidence/oracle-review.md`）。MAJOR-1 `--no-data` 输出无限定 PASS；MAJOR-2 六个存在性 recipe 的 `files_must_exist` 未在 data 模式执行；MAJOR-3 E06-5 补数后 `files_must_be_absent` glob 命中会把 PARTIAL 翻成 FAIL。MINOR：BLOCKED 定义、exit code 语义、`mismatch_count` 未断言、路径/glob 隐患、E06-6 1732 vs 1576。
- **momus（Kimi K3.1 Pro，对抗终审 + 10 维评分）**：`MOMUS_VERDICT: CONDITIONAL`，**85/100**（`references/evidence/momus-review.md`）。与 oracle 重合的 MAJOR：`--no-data` 假绿灯语义；另有证据忠实性（E06-3 observed mean 转写、boundary_check 缺基线元数据）、交接范围措辞、评审待回填。

### 评审后修复（2026-12-29 主窗口）

1. `envi_verify.py` 报告新增 `mode` / `verification_scope` / `data_checked` / `data_verdict` / `recompute_count`；`--no-data` → `source_only` + `NOT_RUN`；absent 失败不再写 unresolved；`_matches` 字面路径不再按 glob；
2. `envi_cli.py` 非 JSON 输出带 scope；docstring 对齐退出码；`MemoryError` → 2；
3. `envi_io.py` 无后缀带点文件优先 `<name>.HDR`；
4. 测试新增 data-mode/exit-code/scope 断言与带点无后缀 `.HDR` 用例（`pytest -q` 86 passed）；
5. registry：8 个复算 expect 加 `mismatch_count: 0`；E06-5 caveats/notes 与 SKILL Step 4、`experiment-06-topics.md` 写明补数后先退役 absent 并新增复算 spec；E06-6 补 1732 = 1576+156 说明；
6. SKILL Step 4/5 说明 BLOCKED 为 agent 层裁定、仅 `data_checked: true` 才算数据 PASS、交接 JSON 必须 data_checked；`handoff-to-report-skill.md` 同步；
7. 补跑 E01/E02/E03/E04/E06-2/E06-4 data 模式 verify（全 PASS，见 §2.3）；
8. `verification-log.md` E06-3 改为 observed mean 0.2632513870322003；`boundary_check.json` 加基线元数据；
9. `decisions.md` 追加评审修复 4-tuple。

### 复评（2026-12-29，新会话）

- **oracle 复评**：`ORACLE_VERDICT: PASS`（`references/evidence/oracle-rereview.md`）。确认首轮 3 个 MAJOR 与 6 个 MINOR 均已在代码+测试+registry+证据中落实；无新矛盾或假绿灯；剩余 required fixes = none。建议的快速跟进 O2–O8 已在下方收紧。
- **momus 复评**：`MOMUS_VERDICT: PASS`，**91/100**（`references/evidence/momus-rereview.md`）。确认 D1–D4 已解（D4 到声明级别，残留可选改进），无阻断缺陷；非阻断跟进：回填复评、可选基线哈希内嵌。

### 复评后非阻断收紧（O2–O8）

- O2：`SKILL.md` Step 4 / `README.md` / `evidence-verification.md` 补“数值复算结论须 `recompute_count > 0`”；
- O3：`tests/test_envi_io.py` 新增带点无后缀名 `scene.1999.11` 优先 `.HDR` 用例（86 passed）；
- O4：`references/evidence-verification.md` §10 与 `README.md` 写入 `mode`/`verification_scope`/`data_checked`/`data_verdict`/`recompute_count` 字段语义；
- O5：registry 与 `experiment-06-topics.md` 将 E06-6 “156 原生 0.8”标为 1732−1576 推算；
- O6：措辞改为“追加 `.hdr`/`.HDR` 优先”（Windows 大小写不敏感，等价）；
- O8：E06-5 补数协议补“同一编辑改 status 为 VERIFIED_COMPLETE 并更新 `test_e06_5_partial_and_modis_data_gap`”；
- O7（边界脚本在 Temp）未改动，保留为可复现性说明；`oracle-rereview.md` 与复评已回填。

## 5. 复现

```powershell
cd C:\Users\rog\.config\opencode\skills\envi-remote-sensing
python -m pytest -q
C:\Users\rog\.local\bin\ruff.exe check scripts tests
C:\Users\rog\.local\bin\ruff.exe format --check scripts tests
python scripts/envi_cli.py validate
python scripts/envi_cli.py verify --id E06-6 --json
python scripts/envi_cli.py verify --id E06-5 --json   # 期望 PARTIAL
```
