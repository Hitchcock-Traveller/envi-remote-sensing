# 样例：E06-1 二滩植被提取、FVC 与四段分类

命令：`python scripts/envi_cli.py verify --id E06-1 --json` → `verdict: PASS`、`verification_scope: full`、`data_checked: true`、`recompute_count: 4`。

| 复算项 | 对照输出 | 结果 |
|---|---|---|
| NDVI `(float32(b4)-float32(b3))/(float32(b4)+float32(b3))` | `3-NDVI计算/NDVI.dat` | max_abs_diff 0；finite 566722；NaN 314710 |
| FVC `(b2 != 0)*(b1-b2)/(b3-b2)` | `6-植被覆盖度估算与异常值处理/fvc.dat` | max_abs_diff 0；finite 551057；NaN 330375 |
| clip 到 [0,1] | `fvc去除异常值.dat` | max_abs_diff 0；==0 计数 10671；==1 计数 11379 |
| 四段分类（0.3 / 0.5 / 0.75，NaN→0） | `7-结果分类制图与统计/fvc分类.dat` | max_abs_diff 0；类 0..4 计数 330375 / 49135 / 86696 / 221490 / 193736 |

总计数守恒：`330375 + 49135 + 86696 + 221490 + 193736 = 881432 = 956×922`；类 0 等于 FVC 的 NaN 数 330375；类 1–4 之和 551057 等于 FVC 有限值数。

完整输出：`verify_report.json`；来源：`references/evidence/verify_E06-1.json`。
