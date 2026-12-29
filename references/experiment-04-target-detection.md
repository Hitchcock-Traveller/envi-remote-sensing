# E04 · 高光谱目标探测操作卡

> 证据：S04；跨实验稳定性和文件锁规则见 S14。
> 范围：NVIS 目标检测向导、三法联合、San Diego BandMax/SAM。
> 界面：两个向导保留英文 classic 面板，不把英文按钮硬译成已核实中文名。

## 1. 数据事实

| 数据 | 尺寸与格式 | 关键说明 |
|---|---|---|
| `nvis_sub1_hsi.img` | 241×896×384 int16 BIL | 无 map info；384 波长，128→129 有回跳 |
| `target1_sub1_roi.xml` | 26 像元 ROI | 目标均值波谱来源 |
| `sandiego_reflectance.img` | 400×400×224 int16 BSQ | UTM 11N，3.5m，NAD27 |

NVIS 含负值、±32767/-32768 饱和和末段噪声；这些是 numpy 实测的数据特征，不应当作操作失败（S04）。

## 2. 数据浏览与目标波谱

1. 打开 `nvis_sub1_hsi.img`。
2. 右键图层 → `修改 RGB 波段`。
3. R=Band54 (651.0319)，G=Band34 (549.6922)，B=Band14 (448.3523)。
4. `文件 → 打开` 加载 `target1_sub1_roi.xml`。
5. 右键 `target 1 → 统计`。
6. 使用 26 像元 ROI 均值作为目标波谱。

ROI 均值与课程表逐位一致；但读图可能错行，数值以 numpy 按 ROI 坐标复算为准（S04）。

## 3. Target Detection Wizard · Step 1–5

| 向导步骤 | 设置 |
|---|---|
| Step 1 Input/Output | Input=nvis_sub1_hsi.img；Output Root 指向环节2目录 |
| Step 2 Atmospheric Correction | `None / Already Corrected` |
| Step 3 Select Target Spectra | `Import → From ROI/EVF from Input File` → target 1 → Select All |
| Step 4 Select Non-Target Spectra | `No` |
| Step 5 Apply MNF Transform | `Yes`；全部波段、全图噪声统计 |

Step 3 表格应为一行 Target 1、ROI mean、384 波段、波长范围 Match（S04）。

MNF 输出为 241×896×384 float32 BIL；保存 `.sta` 与 `_stats.sta`。

**闸门：** 目标行来自正确 ROI，MNF 文件与统计文件都存在。

## 4. Step 6–7 · 规则图与目标像元

| 方法 | 实测选择 | 像元数 |
|---|---|---:|
| CEM | Rule Threshold 0.200 | 73 |
| ACE | Rule Threshold 0.100 | 72 |
| MTMF | MF Score 高、Infeasibility 低的右下多边形 | 45 |

- Step 6 默认 MTMF，再勾 CEM、ACE。
- OSP/TCIMF/MTTCIMF 在单目标无背景下不可用，不强行启用。
- MTMF 散点 X=MF Score，Y=Infeasibility。
- numpy 对 MTMF 可用 `MF>0.25 且 Infeasibility<35` 复得 45（S04）。

CEM 规则图 >0.2 为 73；ACE >0.1 为 72。阈值属于本流程。

## 5. Step 8–10 · 过滤、导出与统计

| 参数 | 值 |
|---|---|
| Clumping | 勾；Operator Size 3×3 |
| Sieving | 勾；Group Min Threshold 2 |
| Number of Neighbors | 8 |
| Step 9 | 导出 ROI（默认） |
| Step 10 | 查看统计与报告 |

| 方法 | Target Count | Total Area | numpy 连通域 |
|---|---:|---:|---|
| CEM | 4 | 65.0 | [42,19,2,2] |
| ACE | 3 | 68.0 | [44,21,3] |
| MTMF | 3 | 50.0 | [31,17,2] |

连通域按 8 邻域复算。MTMF 与视频一致；PDF 的另一组数字不混入当前结果（S04）。

## 6. 三法联合判定

Band Math：

```text
(b1 + b2 + b3) ge 2
```

- b1=`nvis_sub1_hsi_cem_target`。
- b2=`nvis_sub1_hsi_ace_target`。
- b3=`nvis_sub1_hsi_mtmf_target`。
- 三者均绑 Band 1。
- 输出 `nvis_consensus_ge2.dat`。
- 值 1 应为 63 像元；numpy `array_equal=True`（S04）。

这表示至少两种方法判中，不等于目标识别精度证明。

## 7. BandMax/SAM 准备目标与背景

光谱曲线窗口空白时，使用 1 像元 ROI + 统计替代。

| ROI | 像元 | 用途 |
|---|---|---|
| `target_88_10.xml` | (88,10) | 目标 |
| `bg_243_143.xml` | (243,143) | 背景拒绝 |

- 手点 Point ROI 曾落到 (91,15)/(91,16)，应使用课程格式 ROI xml。
- `移至` 框若需要像元坐标，用 `88p, 10`；`p` 强制 pixel（S04）。
- 删除 ROI 后向导列表仍残留同名项时，由用户重启 ENVI，只打开需要的两个 ROI。

## 8. BandMax/SAM 参数

| 参数 | 值 |
|---|---|
| 工具 | `结合 BandMax 的 SAM 的目标探测器` |
| 输入 | sandiego_reflectance.img |
| Target Spectra | target_88_10，ROI mean |
| Select Backgrounds to Reject? | Yes |
| Background | bg_243_143 |
| Band Significance Threshold | 0.2775 |
| Number of Significant Bands | 32 |
| SAM Maximum Angle | 0.08 |

输出核验：

- `sandiego_sam_sam_class` 类别 1 为 155 像元。
- 目标 (88,10)=1；背景 (243,143)=0。
- `sandiego_sam_sam_rule` ≤0.08 为 155。
- 规则图目标角度 0.0000；背景 0.1363（S04）。

## 9. 文件锁与证据边界

- 向导输出先集中落在 Output Root；归位前关闭文件或 ENVI。
- `WinError 32` 表示占用；不要强行复制后删除。
- dat/hdr/enp/roi 成组处理，只搬不删；搬前后校验（S04/S14）。
- `Load SAM Rule Image` 可能一次弹出 6 个浮动窗，截图前关闭不用窗口。
- Next 按钮“看着灰”不是可靠的可用性证据，以真实响应和输出为准。
- 课程提及但本地不存在的 Word 文档标 ⚠️，不补造其内容。
