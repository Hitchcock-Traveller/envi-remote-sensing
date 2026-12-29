# Examples（实跑样例）

这些目录里的文件都由 `scripts/envi_cli.py` 在本机真实数据上实际运行生成（2026-12-29）。

| 目录 | 对应 recipe | 命令 | 结果 |
|---|---|---|---|
| `e06-6-ndvi-outlier/` | E06-6 | `route` → `plan` → `verify` | `verify_report.json` = PASS（逐像元 max_abs_diff 0） |
| `e06-1-fvc/` | E06-1 | `verify --id E06-1 --json` | `verify_report.json` = PASS（4 项复算） |
| `e06-5-data-gap/` | E06-5 | `verify --id E06-5 --json` | `verify_report.json` = PARTIAL（缺 MOD021KM） |

每个目录含 `verify_command.txt`（执行的命令与退出码），`verify_report.json` 是**纯 JSON**（可直接作为 `workflow_cli.py init --evidence` 的输入）。完整的 11 份输出在 `../references/evidence/verify_*.json`；文字说明见根目录 `../SHOWCASE.md`。

> 复现前提：本机原始课程数据目录存在且与 `references/envi-recipes.v1.json` 的 `data_root` 一致；其他机器需改 `data_root` 并自备课程数据。
