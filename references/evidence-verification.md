# 证据底账与 numpy 复算协议

> 方法来源：S13 的证据底账、人工/机械边界；S01–S12 的实际核验；S14 的反幻觉事故复盘。
> 目标：任何“完成”“一致”“正确”都能回到文件、表达式和真实输出。

## 1. 证据优先级

| 优先级 | 证据 | 能证明什么 |
|---:|---|---|
| 1 | 当前输入/输出文件 + 可重跑 numpy 复算 | 数值、尺寸、类别、逐像元差异 |
| 2 | hdr/原始树/原始元数据 | 表达式、变量映射、数据类型、网格 |
| 3 | 成果清单中的实测记录 | 本包可引用的历史事实与数字 |
| 4 | 已读截图/界面文本 | 当时界面状态和操作路径 |
| 5 | 模型判断或记忆 | 只能给候选问题，不能证明事实 |

用户当前明确裁决决定最终任务范围与措辞；但不能把无数据的结果裁决成“已算出”（S13）。

## 2. Provenance 标签

| 标签 | 含义 | 写法示例 |
|---|---|---|
| ✅ 已验证 | 当前或来源文档有真实文件/命令/输出证据 | “✅ 输出与复算 max_abs_diff=0” |
| 🔶 推断 | 证据支持解释，但未直接证明 | “🔶 波段顺序由相关性和真彩色判读” |
| ⚠️ 未知 | 无足够证据 | “⚠️ Quality 的0/2含义未知” |
| USER_WORDING | 用户最终措辞 | 只能核对，不擅自改写 |

“已验证”必须能指出证据位置。只看到截图中的数字，不写“numpy 已验证”。

## 3. 证据底账字段

每个 recipe 执行时建立一张表，至少包含：

| 字段 | 内容 |
|---|---|
| claim_id | 稳定编号，如 E06-6-C03 |
| recipe/step | 对应 E 编号和步骤 n |
| claim | 可判真伪的一句话 |
| input/output | 绝对路径或 registry 相对路径 |
| source | S01–S14、当前 hdr、当前命令输出 |
| provenance | ✅/🔶/⚠️/USER_WORDING |
| method | exists/hash/read_hdr/recompute/visual/manual |
| observed | 实际数字、错误原文或文件大小 |
| verdict | PASS/PARTIAL/FAIL/BLOCKED |
| unresolved | 缺口与唯一下一动作 |

“界面看着合理”不是 observed 数值。

## 4. 承诺矩阵（Commit Matrix）

复用 geo-practicum-report 的思想，但这里只跟踪 ENVI 任务承诺：

| 任务承诺 | 对应产物 | 验证 | 状态 |
|---|---|---|---|
| 完成指定处理 | 主输出文件 | 存在性 + hdr | 待核 |
| 使用指定公式/参数 | hdr、操作卡、表达式 | 映射检查 + 复算 | 待核 |
| 得到结果统计 | 统计表/文本 | numpy 重算 | 待核 |
| 完成专题图 | PDF/TIFF/PNG | 真实文件 + 页面/图像检查 | 待核 |
| 解释异常 | 错误原文/差异表 | 原因分级 | 待核 |

矩阵防止只交一张图却漏掉方法、验证或分析。它不是报告正文的承诺矩阵；报告侧由 geo-practicum-report 另行管理（S13）。

## 5. 文件存在性与哈希

### 存在性

- `files_must_exist` 支持真实路径或 glob。
- 至少一个匹配才可记该检查通过。
- 输出目录里有截图不等于数据文件存在。
- 对“不存在”的断言使用明确 glob 和全范围检查，不看单个目录片段。

### 来源哈希

- S01–S14 的 SHA-256 由当前文件实算。
- 哈希变化表示来源已变；先停止并复核 registry，不静默更新哈希。
- 参考文件损坏时不得借 hdr 尺寸继续当对照，例如 S02 记录参考 part1 只有一行。

## 6. ENVI 数据读取协议

1. 找到同名 `.hdr`；无扩展名数据可能配 `.HDR`。
2. 读取 samples、lines、bands、data type、interleave、byte order。
3. 按 data type 建立 numpy dtype。
4. 按 BSQ/BIL/BIP 选择 shape/order。
5. 先核文件字节数是否等于尺寸×类型字节数。
6. 多波段输入用 `{"path":...,"band":N}`，N 为 1-based。
7. 单波段输入可直接用字符串路径。

GeoTIFF 可经 rasterio 读取，但不得把 TIFF 与同名 ENVI dat 的存储规则混用。

## 7. 表达式复算

registry 的 `recompute` 保存：

| 字段 | 用途 |
|---|---|
| inputs | b1…bN 的真实文件和波段 |
| expr | 受限 numpy 风格表达式 |
| cast_float32 | 是否模拟 ENVI float32 输出 |
| compare_to | ENVI 实际输出 |
| nan_equal | 两边同位置 NaN 是否视为相等 |
| expect | maxdiff、value_counts、min/max/mean |
| tolerance | 统计值/浮点差容差 |

原则：

- 先按源公式复算，再比较；不能从输出反推一个“刚好通过”的公式。
- max_abs_diff=0 与统计容差分开记录。
- float32/float64 边界差必须披露，例如 E06-4 的 5 像元。
- 0/0、NaN、Inf 单列，不用有限值均值掩盖。
- value_counts 的 value 是精确值匹配；范围计数写入 notes 或另设可执行检查。

## 8. 必须记录的实际指标

| 类型 | 最小记录 |
|---|---|
| 栅格输出 | 尺寸、dtype、interleave、文件字节数 |
| 与参考比较 | mismatch、max_abs_diff、NaN 数 |
| 连续变量 | 有限数、min/max/mean；必要时 median/std |
| 掩膜/分类 | 各类值计数、总数守恒 |
| 公式 | 原表达式、变量到波段映射 |
| 失败 | 逐字错误、停在哪一步、是否生成文件 |

任何数字若只在 UI 截图出现，标“截图记录”；需要承重结论时回到数据重算。

## 9. 数据缺口诚实规则

E06-5 是标准反例：

- MOD03 存在，只证明角度数据可读。
- 两个扩展出现，只证明可以加载。
- `.enp` 存在，不证明 MOD021KM 本体存在。
- 失败向导没有输出，不得写“反演精度较低”或“AOD分布合理”。
- 缺失时保存需要补的具体文件和下一步，不造替代结果。

数据缺口不是 FAIL 的遮羞布：若任务承诺必须交付该结果，最终为 BLOCKED。

## 10. 四级裁定

| Verdict | 使用条件 |
|---|---|
| PASS | 当前 recipe 所有适用检查通过，且无未解决的最终声明 |
| PARTIAL | VERIFIED_PARTIAL 的已知边界检查通过；只能证明已核实部分 |
| FAIL | 任一存在性、缺失性或复算检查失败；给出具体失败项 |
| BLOCKED | 运行库、输入、许可或关键数据缺失，无法完成所要求验证/交付 |

CLI 对 E06-5 可输出 PARTIAL；当 Hitchcock 的目标是必须交 AOD 时，agent 在任务层改为 BLOCKED，不能把 PARTIAL 翻译成“基本完成”。

verify JSON 自描述字段（2026-12-29 评审加）：`mode`（data/no_data）、`verification_scope`（full/source_only）、`data_checked`（bool）、`data_verdict`（PASS/PARTIAL/FAIL 或 NOT_RUN）、`recompute_count`。仅当 `data_checked: true` 且 `data_verdict: PASS` 才算数据 PASS；`--no-data` 是 `source_only` + `NOT_RUN`，不得当数据证据；数值复算结论还须 `recompute_count > 0`（E01–E04、E06-2、E06-4 只有来源哈希 + 文件存在性 PASS，`recompute_count: 0`）。

## 11. 反例与人工闭环

- 故意改一个类别阈值或输入波段，验证器应报 FAIL；否则测试不能证明会报警。
- 渲染后的 PDF/图片需要实际查看，但视觉检查不能替代数值复算。
- 外部模型只提供候选问题；一致意见不等于事实（S13）。
- 发现错误后撤回旧数字并保留更正原因，不用新话术掩盖。
- 通过一次不等于永远通过；输入、来源哈希或公式变化后重跑对应检查。
