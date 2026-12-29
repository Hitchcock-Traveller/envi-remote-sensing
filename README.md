# envi-remote-sensing

ENVI 5.7 遥感实习任务的 Router + Methodology 内容包。它把中文任务路由到 11 个已归档 recipe，提供 Hitchcock 亲手执行的操作卡，并用 numpy/CLI 核验实际栅格产物。

## 定位

本 skill 是**侧边辅助**，面向遥感/地理相关专业的研究人员与同学：帮你把任务路由到正确的 ENVI 5.7 操作卡、提醒参数与陷阱、用 numpy 复算核验你的输出并留下证据。

它**不是**无人值守的自动化执行器，也**不替你完成 ENVI 全流程**：是否采用某一步、阈值/ROI/分类样本/成图判断与最终结论始终由使用者本人拍板——主体是人，不是 skill。

## 边界

- 证据只来自 registry 中 S01–S14。
- ENVI GUI 不使用脚本或键鼠自动化。
- E06-5 是 `VERIFIED_PARTIAL`：缺少 MOD021KM 22 波段本体，不能交付 AOD 结论。
- 本机实测记录（单元/集成/E2E、CLI 输出、边界哈希）见 `references/verification-log.md` 与 `references/evidence/`。
- 报告正文与 DOCX 由 `geo-practicum-report` 负责，本技能只交接验证证据。

## 成果展示

- 总览：**[`SHOWCASE.md`](SHOWCASE.md)** —— 11 份 `verify` 实跑结果表、3 个可点样例、交接冒烟、复现命令与诚实边界。
- 实跑样例目录：**[`examples/`](examples/README.md)**
  - `examples/e06-6-ndvi-outlier/`：`route` → `plan` → `verify`（PASS，逐像元 max_abs_diff 0，==0.8=1732）
  - `examples/e06-1-fvc/`：NDVI/FVC/clip/四段分类 4 项复算（PASS）
  - `examples/e06-5-data-gap/`：缺 MOD021KM 的 PARTIAL 诚实性示例
- 全部 11 份原始 verify 输出：`references/evidence/verify_E*.json`（汇总 `summary.json`）。

> 边界说明：6 个实验与 11 份课程报告在 skill 之前完成（由 Hitchcock 在 ENVI 5.7 操作、geo-practicum-report 成稿），本 skill 不声称“做”了那些报告；它产出的是操作卡、可重跑的验证证据和报告交接入口。

## 文件入口

| 文件 | 用途 |
|---|---|
| `SKILL.md` | 探测、路由、执行、验证、交接和输出流程 |
| `SHOWCASE.md` | 成果展示：11 份 verify 实测表 + 3 个样例 + 交接冒烟 |
| `examples/` | 实跑样例（E06-6 / E06-1 / E06-5 的 route/plan/verify 输出） |
| `references/envi-recipes.v1.json` | 11 recipes、14 来源哈希、输入输出和复算契约 |
| `references/experiment-*.md` | 分实验操作卡 |
| `references/envi57-mechanics-and-pitfalls.md` | 跨实验 ENVI 5.7 机制与故障 |
| `references/evidence-verification.md` | 证据底账、复算与 verdict 协议 |
| `references/handoff-to-report-skill.md` | 报告工作流交接 |
| `references/external-sources.md` | 外部检索记录（核实等级逐条标注） |
| `references/verification-log.md` | 测试/证据/评审实测记录 |
| `decisions.md` | 创建与后续修订决策日志 |

## Recipe 索引

| ID | 任务 | 状态 |
|---|---|---|
| E01 | HJ-1B 太湖叶绿素反演 | VERIFIED_COMPLETE |
| E02 | Sentinel-2/Landsat 8 RSEI | VERIFIED_COMPLETE |
| E03 | Landsat 8 像元二分 FVC | VERIFIED_COMPLETE |
| E04 | 高光谱目标探测与 BandMax/SAM | VERIFIED_COMPLETE |
| E05 | 专家规则决策树分类 | VERIFIED_COMPLETE |
| E06-1 | 二滩植被提取、FVC与分类 | VERIFIED_COMPLETE |
| E06-2 | Landsat 8 地表温度反演 | VERIFIED_COMPLETE；绝对温度有替代估算限制 |
| E06-3 | TM NDWI/Band5 水体提取 | VERIFIED_COMPLETE |
| E06-4 | QuickBird 阴影检测 | VERIFIED_COMPLETE；经验阈值与投影限制 |
| E06-5 | MODIS 气溶胶扩展与缺数阻断 | VERIFIED_PARTIAL |
| E06-6 | NDVI 异常值处理（>1→0.8） | VERIFIED_COMPLETE |

## 使用

在技能根目录运行：

```powershell
python scripts/envi_cli.py validate
python scripts/envi_cli.py list
python scripts/envi_cli.py route --task "像元二分 植被覆盖度" --top 3
python scripts/envi_cli.py show --id E03
python scripts/envi_cli.py plan --id E03
```

路由未命中时，不强行选择相似实验。先阅读 registry aliases 和任务输入；仍不匹配则标记超范围。

## 验证

### 来源与结构

```powershell
python scripts/envi_cli.py validate
python scripts/envi_cli.py verify --id E06-6 --no-data --json
```

`--no-data` 输出 `verification_scope: source_only`、`data_checked: false`、`data_verdict: NOT_RUN`，只核来源，不是数据结果 PASS。只有 `data_checked: true` 且 `data_verdict: PASS` 才算数据 PASS；数值复算结论须 `recompute_count > 0`。

### 真实数据复算

```powershell
python scripts/envi_cli.py verify --id E06-6 --json --out "<work_dir>\envi_verify_report.json"
python scripts/envi_cli.py verify --id E06-1 --json
python scripts/envi_cli.py verify --id E05 --json
python scripts/envi_cli.py verify --id E06-3 --json
python scripts/envi_cli.py verify --id E06-5 --json
```

E06-5 的预期是 PARTIAL，而不是 AOD PASS。其余 verify 的实际 verdict 以当次 JSON 为准。E01/E02/E03/E04/E06-2/E06-4 在 data 模式只核来源哈希 + 文件存在性（`recompute_count: 0`），不做数值复算。

### 测试入口（实测记录见 `references/verification-log.md`）

```powershell
python -m pytest -q
python -m ruff check scripts tests
python -m ruff format --check scripts tests
```

若 ruff 不在 PATH，使用 `C:\Users\rog\.local\bin\ruff.exe`。这些命令是使用说明，不是本内容包的测试声明。

## 报告交接

需要实习报告时，先得到真实 `envi_verify_report.json`，再按 `references/handoff-to-report-skill.md` 调用 geo-practicum-report 的 `workflow_cli.py init/resume`。两套 verdict 独立，不互相升级。


## License

MIT License. See [LICENSE](LICENSE).

> 说明：`references/envi-recipes.v1.json` 的 `data_root` 与来源文档路径、以及 `references/evidence/` 中的哈希/验证记录来自作者本机的课程实验环境（Windows 盘符路径）；在其他机器复现时需要按实际数据目录修改 `data_root` 与来源路径。
