---
name: envi-remote-sensing
description: >
  Route and verify ENVI 5.7 remote-sensing practical tasks using eleven evidence-grounded recipes. Trigger on "ENVI", "ENVI 5.7", "遥感实习操作", "叶绿素反演", "RSEI", "像元二分", "植被覆盖度", "目标探测", "决策树分类", "NDVI去除异常值", "植被提取与分析", "地表温度反演", "水体提取", "阴影检测", "气溶胶反演", "Band Math怎么写", "FLAASH参数", "GEO PDF没有注记". Also trigger sideways when outputs need numpy rechecking, an ENVI error needs a proven workaround, or verified evidence must be handed to a GIS practicum report. Not for scripted GUI control or unsupported claims.
version: 0.1.0
---

# ENVI Remote Sensing

## 定位（Positioning）

本 skill 是**侧边辅助**：帮助遥感/地理相关专业的研究人员与同学**自己完成** ENVI 5.7 实验全流程——把任务路由到操作卡、提示参数与陷阱、用 numpy 核验输出并留下可追溯证据。它**不代替使用者完成全流程，也不是无人值守的 ENVI 自动执行器**：是否采用某一步、阈值/ROI/分类样本/成图判断与最终结论始终由使用者本人拍板。主体是人，不是 skill。

## Commander's Intent

把任务落到正确的已验证操作卡，让 Hitchcock 能在中文 ENVI 5.7 中亲手复现，并用 numpy 证明输出，而不是把界面“跑完”当科学结论。注册表没有覆盖的任务就明确超范围；缺失的数据、原因和精度不补造。

**法（违反即任务失败）：**

| 硬规则 | 来源/事故依据 |
|---|---|
| ENVI GUI 只由 Hitchcock 操作；禁止脚本、pyautogui或键鼠注入 | S14 自动输入误入主窗口事故 |
| 只使用 S01–S14 与当前文件支持的参数、数字、菜单和错误文本 | 计划红线；S13 事实纠错 |
| 不用截图、按钮确定或参考文件代替 numpy 结果验证 | S02–S14 的复算与假绿灯教训 |
| E06-5 不得声称有云掩膜/AOD结果；PARTIAL不能升级 | S10/S11 缺 MOD021KM 本体 |
| 不混用实验阈值、分类规则、网格和参考计数 | S02/S03/S06/S12 的实测差异 |
| 不改报告、模板、geo-practicum-report或数据文件 | 当前任务边界；S14 文件锁事故 |

**情报（可裁量建议）：** 若来源支持更短且同样可验证的路径，可以采用，但在交付“未决事项”留一句偏离理由；来源不足的“优化”不得变成新规则。

## Step 1: Detect runtime and evidence availability

在本技能根目录执行探测。`!`命令`` 是要实际运行的探针，不是装饰；Windows 下用 `cmd /c` 承载 `|| echo` 回退。

```text
!`cmd /c "python --version || echo PYTHON_MISSING"`
!`cmd /c 'python -c "import numpy; print(numpy.__version__)" || echo NUMPY_MISSING'`
!`cmd /c 'if exist "references\envi-recipes.v1.json" (echo REGISTRY_FOUND) else echo REGISTRY_MISSING'`
!`cmd /c 'if exist "D:\Program Files\Harris\ENVI57" (echo ENVI57_FOUND) else echo ENVI57_NOT_FOUND'`
!`cmd /c 'python scripts/envi_cli.py --help >nul 2>&1 && echo CLI_READY || echo CLI_NOT_READY'`
```

再从 registry 读取 `data_root` 并检查其存在性；officecli 不是本技能前置条件。

**决策树：**

1. Python 缺失 → 只能展示参考卡；数值验证为 BLOCKED。
2. CLI_READY → 使用 `validate/route/plan/verify`；CLI_NOT_READY → 直接读 JSON 和 reference，标“人工路由，未运行CLI”。
3. numpy 可用且数据存在 → 可执行复算；numpy 缺失 → 只核文件/来源，复算为 BLOCKED。
4. ENVI57_FOUND → 给 Hitchcock 单步 GUI 卡；未找到 → 不声称能运行 ENVI，只规划或验证既有产物。
5. data_root 缺失 → verify 只用 `--no-data` 核来源；不得给数据 PASS。

**Exit gate：** Python/numpy/CLI/ENVI/data_root 五态均有实际结果，已选定可用路径。

## Step 2: Validate registry and route the task

CLI 可用时：

```powershell
python scripts/envi_cli.py validate
python scripts/envi_cli.py route --task "<Hitchcock原话及数据约束>" --top 3
python scripts/envi_cli.py plan --id "<E-ID>"
```

- `validate` 必须先通过；来源哈希或结构错误先修 registry，不绕过。
- 路由得分只用于缩小候选；结合实验编号、传感器、输入文件和所需产物选定一个 id。
- `NO_MATCH` 时不硬塞近义 recipe；阅读 registry aliases，仍无匹配则报告超范围。
- CLI 不可用时直接打开 `references/envi-recipes.v1.json`，按 aliases/status/reference 人工选择，保留不确定性。

**Exit gate：** 只有一个执行 recipe id；其 status、输入、reference 和验证能力已读。

## Step 3: Execute the verified operation card

1. 打开 recipe 的 `reference`，再读 `references/envi57-mechanics-and-pitfalls.md` 的相关条目。
2. 对照 inputs 核文件身份、尺寸、波段与网格；多波段变量明确 1-based band。
3. 按 steps 顺序一次只给 Hitchcock 一个 GUI 目标：点哪里、预期看到什么、何时停止。
4. 遇到已记录错误，使用 pitfalls 中同源的 fix；新错误逐字记录，不编原因。
5. 建立证据底账：claim、输入输出、source、✅/🔶/⚠️、observed、unresolved。
6. 输出后立刻检查文件存在、hdr、dtype/interleave和变量映射；没有落盘就不进入统计结论。

**Exit gate：** 每步有产物或真实失败证据；所有最终声明可定位到文件/来源，GUI 全程未自动化。

## Step 4: Recompute and interpret the verdict

数据可用时：

```powershell
python scripts/envi_cli.py verify --id "<E-ID>" --json --out "<work_dir>\envi_verify_report.json"
```

只需核来源哈希时：

```powershell
python scripts/envi_cli.py verify --id "<E-ID>" --no-data --json
```

- 逐项读 checks；记录 max_abs_diff、value_counts、有限数、NaN/Inf和容差，不只读 verdict。
- PASS=所有适用检查通过；PARTIAL=只证明 VERIFIED_PARTIAL 边界；FAIL=有检查不一致。
- `BLOCKED` 是 agent 任务层裁定（运行库/输入/许可不足），CLI 只输出 PASS/PARTIAL/FAIL，不输出 BLOCKED。
- verify JSON 带 `verification_scope`（full/source_only）、`data_checked`、`data_verdict`、`recompute_count`；只有 `data_checked: true` 且 `data_verdict: PASS` 才算数据 PASS；数值复算结论须 `recompute_count > 0`。
- `--no-data` 输出 `verification_scope: source_only`、`data_verdict: NOT_RUN`，不是数据 PASS；CLI 不可用时只能给人工检查结果，不能伪造 CLI 输出。
- 失败时回到具体输入、波段或表达式修一次；同因无信息增益不重复运行。
- E06-5 补齐 MOD021KM 后：先在 registry 退役 `files_must_be_absent` 的 MOD021KM glob 并新增 recompute spec，同一编辑里把 status 改为 VERIFIED_COMPLETE 并更新对应测试，再重新 verify（否则 absent 命中会把 PARTIAL 翻成 FAIL）。

详见 `references/evidence-verification.md`。

**Exit gate：** verify JSON 已落盘且被解释，或 BLOCKED 的具体缺口和证据已写明。

## Step 5: Hand off only when a report is required

Hitchcock 明确要求实验/实习报告时，把 verify JSON、操作卡、产物和 unresolved 交给 geo-practicum-report；先按 `references/handoff-to-report-skill.md` 执行 init/resume。

- 交接的 verify JSON 必须 `data_checked: true`；`verification_scope: source_only` 的报告不得作为数据证据。
- ENVI 技能保留操作与数值验证责任。
- 报告技能独占模板、正文、DOCX、渲染页和 delivery verdict。
- ENVI PASS 不自动等于报告 PASS；报告 CONDITIONAL/BLOCKED 不回写为 ENVI 失败。
- 没有报告请求就跳过本步，不主动创建报告。

**Exit gate：** 不需要报告→明确跳过；需要报告→目标 workflow 的 init/resume 已 exit 0 并读取回执。

## Step 6: Report with the six-section template

1. **结论**：recipe id、PASS/PARTIAL/FAIL/BLOCKED、一句话结论； verdict 不高于证据。
2. **产物**：输出、专题图、verify JSON、证据底账的真实路径；无产物就写无。
3. **步骤与参数**：实际执行的步骤、公式、波段映射和关键参数；区分实测值与建议。
4. **验证**：真实命令、退出码、diff/counts/NaN与来源哈希结果；未运行的检查不得写成通过。
5. **未决事项**：🔶推断、⚠️未知、数据缺口、人工确认逐项列出；说明为何不能升级 verdict。
6. **下一步唯一动作**：只给一个最小可执行动作，例如补齐指定 MOD021KM 文件或运行一次指定 verify。

## Defaults

| 参数 | 默认值 |
|---|---|
| 工作目录 | 本技能根目录 |
| Registry | `references/envi-recipes.v1.json` |
| data_root | 从 registry 动态读取 |
| 路由 `--top` | 3；最终只选一个 recipe |
| 输出语言 | 跟随 Hitchcock，默认中文 |
| ENVI 操作者 | Hitchcock 本人；agent 只给卡和读证据 |
| 参考卡 | recipe.reference 指向的文件 |
| verify 输出 | `<work_dir>\envi_verify_report.json` |
| 数据不可达 | `--no-data` 仅核来源，不作数据 PASS |
| 报告交接 | 仅显式需要报告时；有状态 resume，无状态按草稿情况 DRAFT/REVIEW |
| 新任务/新错误 | 无证据则不扩 recipe；标未知并给唯一补证动作 |
| 重试 | 改变输入/方法后再试；同因最多一次有增益复核 |

## Reference Files

- `references/envi-recipes.v1.json` — 11 recipes、14 来源及复算契约的单一真相源。
- `references/experiment-01-chlorophyll.md` — E01 HJ-1B/FLAASH/叶绿素。
- `references/experiment-02-rsei.md` — E02 四因子/PCA/RSEI。
- `references/experiment-03-fvc.md` — E03 像元二分/FVC。
- `references/experiment-04-target-detection.md` — E04 CEM/ACE/MTMF/BandMax/SAM。
- `references/experiment-05-decision-tree.md` — E05 决策树与逐像元复算。
- `references/experiment-06-topics.md` — E06-1 至 E06-6 六专题。
- `references/envi57-mechanics-and-pitfalls.md` — 环境、界面语义、故障与导出。
- `references/evidence-verification.md` — 证据底账、承诺矩阵、numpy 与 verdict。
- `references/handoff-to-report-skill.md` — geo-practicum-report 交接命令与边界。
- `references/external-sources.md` — 外部检索（ENVI 自动化接口 / .hdr 格式 / 现有仓库；标注核实等级）。
- `references/verification-log.md` — 单元/集成/E2E 实测记录、证据路径与独立评审记录。
