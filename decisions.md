# Skill Decision Log

> Append-only 4-tuple log (诊断 / 候选修订 / 评估证据 / 结果). Inspired by SkillHone (Tencent 2026).
> One block per SKILL.md edit. Never delete old entries — they are evidence, not noise.

## 2026-12-29 · 创建 ENVI 5.7 Router+Methodology 内容包

- **诊断 (diagnosis)**: 六个实习实验的操作事实散落于成果清单与踩坑实录；需要一个只按已验证证据路由、执行、复算并能交接报告工作流的 ENVI 技能，且不得把 GUI 自动化或单次界面读数当作可靠验证。
- **候选修订 (candidates considered)**: A. 仅写一份长操作手册，集中但不可路由、不可机械复算；B. 单一 JSON 注册表 + 精简 SKILL.md + 分实验操作卡，事实单一真相源且支持 CLI；C. 为每个专题建立独立技能，隔离强但重复探测、验证与交接规则。
- **评估证据 (evaluation evidence)**: 选择前通读计划、S01–S14、geo-practicum-report 与 skill-creator；用 Python 实算 14 份来源 SHA-256，并逐一检查 registry 中关键输入输出路径。采用 B；脚本、测试和最终运行 verdict 由其他工作单元负责，本条目不声称它们已经通过。
- **结果 (result)**: 创建 v0.1.0 内容包：11 个 recipe、14 个来源、分实验参考卡、跨实验机制手册、证据协议和报告交接说明。ENVI GUI 始终由 Hitchcock 亲手操作；数据缺口保留为 PARTIAL/BLOCKED，不补造结果。
- **source**: DISPATCH-CONTRACT U-20261229-24；`C:\Users\rog\.agents\plans\ENVI-SKILL-20261229.md`；S01–S14。

## 2026-12-29 · 集成修复与参考清单补齐（orchestrator）

- **诊断 (diagnosis)**: 内容包与代码包合并后首轮 pytest 出现 18 失败：subprocess 文本解码用 GBK 导致 Chinese stdout 解码异常；frontmatter 解析器把折叠 `description: >` 解析成 `>`；registry 表达式使用 `float32()/float64()/.astype(float32)` 被白名单拒绝；真实 .hdr 为 GBK 且 EXT-less 数据名形如 `研究区1999.11.23`（大写 `.HDR`）导致解析失败；单波段对照数组形状 `(h,w,1)` 与复算 `(h,w)` 不一致；路由未忽略空白导致自然带空格任务 `NO_MATCH`。
- **候选修订 (candidates considered)**: A. 改 registry 表达式避开 `float32()/.astype`（改动内容包并弱化原公式忠实度）；B. 扩展受限 AST 白名单，允许 `float32/float64` 调用与 `astype(float32|float64)` 方法，同时补单元测试确认 `int(b1)`、属性访问仍被拒；C. 忽略测试失败。选 B，并在 `envi_io` 增加 GBK/UTF-8 头解码与 `.HDR`/无后缀数据名候选路径，`envi_verify` 统一 squeeze 单波段，`envi_registry.route` 归一化空白。
- **评估证据 (evaluation evidence)**: 修复后 `pytest -q` 84 passed；`ruff check scripts tests` 全过；`ruff format --check` 14 files already formatted；`envi_cli.py verify` E06-6/E06-1/E05/E06-3 PASS、E06-5 PARTIAL；纯 LOC 全 <250（见 `references/verification-log.md`）。
- **结果 (result)**: 在 `SKILL.md` 的 Reference Files 追加 `references/external-sources.md` 与 `references/verification-log.md`；写入外部检索记录（librarian U-20261229-22 结果，明确标 [fetched]/[search-snippet-only]/未核实）。
- **source**: orchestrator session；`C:\Users\rog\.agents\plans\ENVI-SKILL-20261229.md`；librarian U-20261229-22。

## 2026-12-29 · 评审后修复：scope 字段、E06-5 补数协议、existence 复核与说明

- **诊断 (diagnosis)**: oracle（GLM-5.4）与 momus（Kimi K3.1 Pro）复审均给 CONDITIONAL（85/100）：① `--no-data` 跳过数据检查后仍输出无限定 `PASS`，与 SKILL.md/README 的“不是数据 PASS”契约冲突；② E01/E02/E03/E04/E06-2/E06-4 的 `files_must_exist` 在证据包里只跑过 `--no-data`（会跳过 exists），无真实数据模式 CLI 记录；③ E06-5 的 `files_must_be_absent` MOD021KM glob 在补齐数据后会翻成 FAIL；④ BLOCKED 由 agent 判定、exit code 语义、E06-6 1732 vs 1576、E06-3 观测均值转写等 MINOR。
- **候选修订 (candidates considered)**: A. 只改文档措辞不改进 JSON（无法机械防假绿灯）；B. 报告新增 `mode`/`verification_scope`/`data_checked`/`data_verdict`/`recompute_count` 字段，测试断言该语义，E06-5 写清补数前先退役 absent 并加 recompute，同时补跑 6 个存在性 recipe 的真实数据 verify；C. 直接删除 `--no-data` 子模式。选 B。
- **评估证据 (evaluation evidence)**: 修改后 `pytest -q` 全绿、ruff 过；E01/E02/E03/E04/E06-2/E06-4 真实数据 verify 记录见 `references/evidence/verify_E*.json` 与 `summary.json`；E06-3 observed mean 更正为 `0.2632513870322003`；`boundary_check.json` 加基线元数据；复检后证据见 `references/verification-log.md` §4。
- **结果 (result)**: 更新 `envi_verify.py`（scope 字段、_matches 字面路径、absent 失败不写 unresolved）、`envi_cli.py`（非 JSON 输出 scope、docstring/退出码、MemoryError→2）、`envi_io.py`（无后缀带点文件优先 `.HDR`）、三个测试文件（新增 data-mode/exit-code 断言）、registry（8 个 recompute 加 `mismatch_count: 0`、E06-5 补数协议、E06-6 1732 说明）、`SKILL.md` Step 4/5 说明、`verification-log.md`。
- **source**: `references/evidence/oracle-review.md`、`references/evidence/momus-review.md`、`references/verification-log.md`。

## 2026-12-29 · 复评 PASS 后的非阻断收紧（oracle O2–O8）

- **诊断 (diagnosis)**: 复评 oracle（ORACLE_VERDICT: PASS）与 momus（MOMUS_VERDICT: PASS，91/100）均无阻断项，但列出快速跟进：O2 “数据 PASS”措辞未要求 `recompute_count > 0`；O3 `_envi_paths` 追加分支无单测；O4 `evidence-verification.md`/README 未写新字段；O5 “156 原生 0.8”是推算未标注；O6 “优先 .HDR”措辞不准；O8 补数时要同步 status 与测试。
- **候选修订 (candidates considered)**: A. 只把 O2–O8 记在复评报告不动文件；B. 做 O2–O6/O8 的快速文字与测试收紧并重跑测试。选 B，不改变行为语义。
- **评估证据 (evaluation evidence)**: 改动仅文档/测试/registry 说明；重跑 `pytest -q` 与 ruff 全过；证据刷新在 `references/evidence/`。
- **结果 (result)**: SKILL.md Step 4 补 `recompute_count > 0` 与补数同步 status 说明；`evidence-verification.md` §10 与 README 补新字段；`tests/test_envi_io.py` 增带点无后缀 `.HDR` 用例；registry E06-5/E06-6 注记收紧（156 标推算、补数同步 status/test）；`experiment-06-topics.md` 同步。
- **source**: `references/evidence/oracle-rereview.md`、`references/evidence/momus-rereview.md`。

## 2026-12-29 · 定位澄清（Hitchcock）：侧边辅助，不代人完成全流程

- **诊断 (diagnosis)**: Hitchcock 明确：本 skill 定位是辅助相关专业研究人员/同学自己完成 ENVI 全流程的侧边助手，而不是替他们完成全流程，主体是研究者/学生本人；不做 computer-use 端到端实测。
- **候选修订 (candidates considered)**: A. 只口头确认不改文档；B. 在 SKILL.md 与 README.md 加入显式“定位（Positioning）”段落，并把“不代做/不无人值守”写入边界。选 B。
- **评估证据 (evaluation evidence)**: 仅文档改动；`pytest -q` 仍 86 passed（test_skill_docs 校验 SKILL.md ≤250 行与引用文件存在）。
- **结果 (result)**: `SKILL.md` 顶部新增「定位（Positioning）」；`README.md` 开头新增「定位」；不改变任何行为、recipe 或验证逻辑。
- **source**: Hitchcock 2026-12-29 指示。
