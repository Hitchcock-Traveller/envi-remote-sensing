# 样例：E06-6 NDVI 去除异常值（>1 → 0.8）

路线：`route` 命中 → `plan` 生成操作卡 → 人在 ENVI 操作（本样例是已存在的课程输出）→ `verify` 用 numpy 逐像元复算。

## 命令与输出

```powershell
cd C:\Users\rog\.config\opencode\skills\envi-remote-sensing
python scripts/envi_cli.py route --task "NDVI 去除异常值 >1 0.8" --top 3
python scripts/envi_cli.py plan --id E06-6
python scripts/envi_cli.py verify --id E06-6 --json
```

- `route.txt`：`1  E06-6  score=9  NDVI去除异常值（大于1置0.8）`（唯一命中）
- `plan.md`：操作卡（打开 `NDVI19991123` → Band Math 三段规则 → numpy 复算 → 验证闸门 → 交接命令）
- `verify_report.json`：`verdict: PASS`、`mode: data`、`verification_scope: full`、`data_checked: true`、`recompute_count: 1`

## verify 关键指标（来自 verify_report.json）

| 指标 | 值 |
|---|---|
| 复算表达式 | `where(b1 < -1, 0, where(b1 > 1, 0.8, b1))` |
| 对照输出 | `Experiment 6/专题6-NDVI去除异常值/2-波段运算去除异常值/NDVI去除异常值_gt1为0.8.dat` |
| max_abs_diff | 0.0 |
| mismatch_count / non_finite_mismatch | 0 / 0 |
| finite_count / nan_count | 881432（= 956×922） / 0 |
| min / max / mean | -0.35684648 / 1.0 / 0.41142197 |
| value_counts | `0.8 → 1732`（= 1576 个 >1 被置 0.8 + 156 个原生 0.8，156 为推算） |

## 为什么有意义

这一条是“公式口径不可混”的最小反例：专题 1 的规则是 `>1 → 0`，本专题是 `>1 → 0.8`；两者相差 1576 个像元。plan 里直接写明了陷阱，verify 用真实栅格逐像元给出了 0 差异的证明。
