# 向 geo-practicum-report 交接验证证据

> 目标技能：`C:\Users\rog\.config\opencode\skills\geo-practicum-report\`。
> 方法来源：该技能 SKILL.md、S13；命令参数已用本机 `--help` 读取。
> 只有 Hitchcock 需要实验/实习报告时才交接；单纯 ENVI 处理在本技能内结束。

## 1. 责任边界

| envi-remote-sensing 负责 | geo-practicum-report 负责 |
|---|---|
| 任务路由、ENVI 操作卡、输入输出身份 | 当次模板测量与报告状态机 |
| numpy 复算、来源哈希、失败/未知项 | 证据正文、目标承诺、详略与自然语气 |
| 专题数据/PDF/TIFF/截图的产物事实 | DOCX 生成、渲染页检查、目录页码与交付裁定 |
| `envi_verify_report.json` | 报告 `workflow.json` 与 delivery manifest |

不复制彼此状态机，不在 ENVI 技能里写报告正文，不让报告技能代替数值复算。

## 2. 交接前置闸门

1. 已确定 recipe id，例如 E06-6。
2. `verify` 已写出真实 JSON，而不是聊天摘要；且 `data_checked: true`（`verification_scope: full`）。
3. JSON 中的 verdict、checks、unresolved 已逐项阅读；`verification_scope: source_only` 的 `--no-data` 报告不得作为数据证据交给 `init --evidence`。
4. FAIL/BLOCKED 不被包装成可交付成果；PARTIAL 原样保留。
5. 证据路径使用绝对路径或可持久定位的路径。
6. 报告所需截图、输出、统计和失败记录真实存在。

缺任何一项，先回到 ENVI 侧补齐，不初始化一个“看起来完整”的报告流程。

## 3. 生成 ENVI 验证报告

在本技能根目录运行：

```powershell
python scripts/envi_cli.py verify --id E06-6 --json --out "<work_dir>\envi_verify_report.json"
```

- 将 `<work_dir>` 替换为当前任务工作目录。
- 数据不可用但需要只核来源时，使用 `--no-data`：报告会输出 `verification_scope: source_only`、`data_checked: false`、`data_verdict: NOT_RUN`；它只能作来源核对记录，不是数据 PASS，不能作为数据证据交给 `init --evidence`。
- 非零退出时先读报告；不要用旧 JSON 覆盖失败事实。
- E06-5 的 PARTIAL 原样交接，不能改写为 PASS。

建议同时保存 `plan` 文本：

```powershell
python scripts/envi_cli.py plan --id E06-6 --out "<work_dir>\envi_plan.md"
```

它是操作卡快照，不替代 verify JSON。

## 4. 定位报告工具与当次模板

报告 CLI：

```text
C:\Users\rog\.config\opencode\skills\geo-practicum-report\scripts\workflow_cli.py
C:\Users\rog\.config\opencode\skills\geo-practicum-report\scripts\report_cli.py
```

本机现有课程模板：

```text
D:\遥感基础技能集训实习_2026~2027第一学期\基础实习\模板.docx
```

模板是否适用于当前报告由 Hitchcock/当次任务决定；不要因为它存在就继承实验一的页数、图数或字数（S13）。

先探测帮助：

```powershell
python "<geo_skill>\scripts\workflow_cli.py" --help
python "<geo_skill>\scripts\report_cli.py" --help
```

`<geo_skill>` 替换为上述技能根目录。

## 5. 状态入口：init 或 resume

状态文件为 `<report_dir>\.geo-report\workflow.json`。

### 已有状态

只运行 resume，不重复 init：

```powershell
python "<geo_skill>\scripts\workflow_cli.py" resume --report-dir "<report_dir>"
```

读取返回的 current stage、drift、下一动作和 gates。resume 的磁盘回执优先于对话记忆。

### 无状态、尚无已接受草稿：DRAFT

```powershell
python "<geo_skill>\scripts\workflow_cli.py" init --report-dir "<report_dir>" --report "<report_dir>\report.docx" --mode DRAFT --template "D:\遥感基础技能集训实习_2026~2027第一学期\基础实习\模板.docx" --evidence "<work_dir>\envi_verify_report.json"
```

### 无状态、已有待审报告：REVIEW

```powershell
python "<geo_skill>\scripts\workflow_cli.py" init --report-dir "<report_dir>" --report "<existing_report.docx>" --mode REVIEW --template "D:\遥感基础技能集训实习_2026~2027第一学期\基础实习\模板.docx" --evidence "<work_dir>\envi_verify_report.json"
```

- DRAFT/REVIEW 不能凭文件名猜，按是否已有报告实体选择。
- MERGE 只有 Hitchcock 明确要求才使用，本交接不展开。
- init 非零时停止报告工作，修复它报告的输入问题。

## 6. 逐阶段 record / advance

从 resume 回执和 `references/workflow.v1.json` 读取当前阶段的 required artifact keys；不要复制一份固定阶段表。

登记当前阶段真实产物与证据：

```powershell
python "<geo_skill>\scripts\workflow_cli.py" record --report-dir "<report_dir>" --artifact "<key>=<artifact_path>" --evidence "<work_dir>\envi_verify_report.json"
python "<geo_skill>\scripts\workflow_cli.py" advance --report-dir "<report_dir>"
```

规则：

- 一个阶段的真实工作完成后才 record/advance。
- artifact key 必须来自当前阶段契约。
- advance 非零不是进度；阅读 gate 错误。
- 每次正文编辑前恢复状态；跨会话同样先 resume。
- 不能用 `n/a` 绕过报告必需阶段；其条件由目标技能机械校验。

## 7. 报告侧验证

```powershell
python "<geo_skill>\scripts\workflow_cli.py" verify --report-dir "<report_dir>"
python "<geo_skill>\scripts\report_cli.py" "<report.docx>"
```

- workflow verify 检查状态、证据与完整性。
- standalone report_cli 审核实际 Markdown/DOCX。
- 有 config/profile 时按目标技能当前阶段契约传入，不在本技能编默认阈值。
- 报告 DOCX 还需按 geo-practicum-report 要求渲染并实际检查具体页面。
- 静态目录页码需要 Word 人工证据；ENVI 的 PDF 页数不能替代（S13）。

## 8. 证据映射建议

| ENVI 证据 | 报告侧用途 |
|---|---|
| verify JSON | 数字与 verdict 的来源证据 |
| plan/操作卡 | 方法步骤与参数核对 |
| 输出 dat/hdr | 结果真实性与网格核验 |
| 分类/统计文本 | 统计表和结果分析 |
| GEO PDF/TIFF/PNG | 图件来源；仍需报告内渲染检查 |
| unresolved/错误原文 | 局限、待办或 BLOCKED 原因 |

映射是建议，不自动把每个操作细节塞进正文。报告详略由教师模板、实验目的和 Hitchcock 决定（S13）。

## 9. 最终边界与回退

- ENVI verdict 与报告 delivery verdict 是两套裁定，谁都不自动提升谁。
- ENVI PASS 不保证报告 PASS；报告 CONDITIONAL 也不改变 numpy 已验证事实。
- 模板/hash/用户冻结文本漂移时，按 geo-practicum-report 的 reopen 规则处理，不在 ENVI 侧改状态。
- 报告工作结束后，后续若重新计算 ENVI 输出，应生成新 verify 证据并在报告侧重新核对受影响声明。
- 唯一下一动作永远来自当前真实 blocker：补数据、重跑 verify、resume 或完成指定人工验收之一。
