# E06 · 六个专题操作卡

> 证据：E06-1=S06，E06-2=S07，E06-3=S08，E06-4=S09，E06-5=S10/S11，E06-6=S12。
> 各专题的阈值、分类器与输入不可互换。GUI 由 Hitchcock 操作，numpy 负责独立核验。

## E06-1 · 植被提取与分析

### 输入与显示

- 输入 `研究区1999.11.23`：956×922×6 int16 BIL，TM1/2/3/4/5/7（S06）。
- `修改 RGB 波段` 依次单击 Band5/Band4/Band3，得到 TM543。
- 打开 `二滩shape.shp` 和 `感兴趣区划分1999.xml`。

### 操作链

| 步骤 | 工具与参数 | 核验点 |
|---|---|---|
| 研究区掩膜 | 构建栅格掩膜→Import EVF→二滩shape.shp | 1=566,720 |
| NDVI | `(float(b4)-float(b3))/(float(b4)+float(b3))` | 有限566,722；>1=1,576 |
| 分类 | 最大似然；4 ROI；无Select Mask Band | 必须再与研究区掩膜相交 |
| 类掩膜 | `(b1 eq k) and (b2 eq 1)`，k=1/2/3/4 | 水体/林地/草地/其他 |
| NDVI处理 | `<-1或>1置0，其余保留` | 不同于专题6 |
| FVC | `(b2 ne 0.0)*(b1-b2)/(b3-b2)` | NaN=330,375 |
| 截断 | `0.0>b1<1.0` | ==0=10,671；==1=11,379 |
| 分类 | 4段密度分割并导出类别图像 | uint16，类0–4 |

5.7 主工具箱无神经网络，本成果使用最大似然；教师神经网络掩膜只作对照（S06）。

### 当前数据阈值

| 类 | soil | veg |
|---|---:|---:|
| 林地 | 0.373246 | 0.874649 |
| 草地 | 0.429878 | 0.818075 |
| 其他 | 0.108249 | 0.717443 |
| 水体 | 0 | 0 |

阈值来自当前类掩膜的直方图累计首次≥2%/≥98%DN。

### 分类边界与计数

| class | 区间 | 像元数 |
|---:|---|---:|
| 0 | NaN→Background | 330,375 |
| 1 | [0,0.3) | 49,135 |
| 2 | [0.3,0.5) | 86,696 |
| 3 | [0.5,0.75) | 221,490 |
| 4 | [0.75,1] | 193,736 |

0.3→2、0.5→3、0.75→4；registry 的嵌套 `where` 是该规则的 numpy 表达。

### 陷阱

- 全图最大似然会把区外也分类，必须 `& 研究区掩膜`。
- 水体 soil=0 使 FVC 为 NaN，进入 Background；不等于实测 FVC=0。
- `分类图像统计` 曾报空间尺寸不兼容；改 `波段统计(fvc分类)+研究区掩膜`。
- hdr 缓存导致类名不刷新，使用新文件名副本；图例是放置时快照。

## E06-2 · 地表温度反演

### 定标与 FLAASH

- MTL：LC81230322013276LGN00，2013-10-03 02:55:24.3 GMT。
- 辐射定标：MultiSpectral、Radiance、缩放0.10、Float。
- FLAASH 输出反射率缩放10000，同时输出水汽栅格。

| 页签 | 参数 |
|---|---|
| Sensor | Multispectral；输入1；输出10000 |
| Geometric | 705km；地面0.507km；太阳角156.793278/46.720944 |
| Model | Mid-Latitude Summer；15.0；DISORT；CO2 390 |
| Water | 1130；水柱乘数0.01–1；预设0 |
| Aerosol | Urban；Automatic Selection；高度1.5km |
| Misc | Wavelength-dependent；能见度40；平滑Disabled；自动校准否 |

### LST 参数与诚实边界

NASA Atmospheric Correction Parameter Calculator 当时连接超时。S07记录替代估算：

- FLAASH 水汽 w=3.6359 atm-cm。
- τ=0.612。
- L↑=3.12。
- L↓=3.12。

在 `Landsat LST` 输入 MTL 及以上三值，输出 `LST.dat`（float64单波段）。

⚠️ 参数由经验式外推与单层近似得到；绝对温度不可当精确值，空间分布格局可参考。

### 统计与分级

- 全量有效40,586,637；NaN 20,812,034。
- min -6.449140；max 41.644560；mean 19.183750；std 3.794515。
- 直方图子采样范围不是全量极值；大文件用 numpy memmap。

| 类别 | 区间 | 颜色 |
|---|---|---|
| 1 | [-7,10) | 蓝 |
| 2 | [10,15) | 绿 |
| 3 | [15,20) | 黄 |
| 4 | [20,25) | 橙 |
| 5 | [25,42] | 红 |

图例文字改中文和℃；它是注记快照，不改Layer Manager类名。GEO PDF路径不含`~`。

## E06-3 · 水体提取

### 数据与公式

输入 `20010304_12345`：1864×1499×5 uint8 BSQ，28.5m（S08）。

- RGB依次单击nn30/nn20/nn10，即3/2/1。
- 波段物理顺序为源文档强证据判读，换数据需重新确认。
- 右缘46,082个全0像元是nodata，但hdr无ignore。

```text
NDWI=(float(b2)-float(b4))/(float(b2)+float(b4))
TM5掩膜=(b1 lt 31) and (b1 gt 0)
NDWI对照=(b1 gt 0.40)
```

| 方法 | 水体像元 | 说明 |
|---|---:|---|
| TM5<31且>0 | 894,449 | 最终 |
| NDWI>0.40 | 880,930 | 对照 |

- 不写`>0`会多选46,082个nodata。
- DN未定标，NDWI>0不是本数据适用阈值。
- 两法交集871,440，Jaccard96.40%。
- numpy NDWI maxabsdiff记录2.96e-8；registry容差1e-7。

### 制图

0/1掩膜密度分割清空后加2段，默认[0–0]/[1–1]；绿=非水体、蓝=水体。导出uint16分类后，类值2才是水体。

## E06-4 · 阴影检测

### 主流程

输入 `QB.tif`：1021×1021×4 uint16，2m，Arbitrary(Map Based)（S09）。

1. RGB依次单击3/2/1。
2. 亮度=`(float(b1)+float(b2)+float(b3))/3.0`。
3. 主掩膜=`(b1 lt 250)`。
4. 对照=`(b1 lt 220)`。
5. 去植被对照=`(b1 lt 250) and (b2 lt 1.2*b1)`，b2只绑Band4。

| 结果 | 1像元数 |
|---|---:|
| 250主掩膜 | 150,743 |
| 220对照 | 57,016 |
| 250去植被 | 67,631 |

直方图单峰无谷，250是直方图+目视经验；暗屋顶、道路、植被会混入，结论仅是初步阴影检测。

### 浮点与导出

- float32复算与ENVI一致；float64在1.2边界会差5像元。
- 输出路径用“选择”按钮；点确定后必须检查文件存在。
- GEO PDF逐字错误：`SPATIALREF_OVERRIDE 必须是一个有效的空间参考对象。`
- Arbitrary投影下停止GEO PDF，最终图用整屏截图。
- 视图TIFF可导出但无注记且有白边。

## E06-5 · 气溶胶反演缺数阻断

### 已完成与未完成

| 已完成 | 未完成 |
|---|---|
| MOD03以HDF4打开4角度SDS | 新云掩膜结果 |
| 两个.sav在用户级目录加载 | MOD021KM 22波段输入 |
| 失败报错与缺数证据留存 | AOD、统计与专题图 |

MOD03入口：`文件→打开为→科学格式→HDF4`。

科学数据集浏览器选择SolarZenith/SolarAzimuth/SensorAzimuth/SensorZenith；不选名称含`/`的Land/SeaMask。

### 根因与报错

真正缺失：`MOD021KM.A2016036.0405.005.2016036134251.hdf`。

现存`...hdf_001.enp`只是22波段金字塔缓存，不是数据本体（S10/S11）。

云掩膜逐字错误：

```text
ERROR: Attempt to subscript DATA with <LONG ( 21)> is out of range.
```

反演还会在Band Math `0.01 lt b1 and b1 lt 0.15` 后报PtrHeapVar越界、math_doit POS越界，Cancel后`ERROR: Variable is undefined: MPTR.`。

**裁定：** 全部存在/缺失检查通过也只能PARTIAL；如果任务要求交付AOD，则BLOCKED。不得声称反演成功。

**补数协议（2026-12-29 评审加）：** 拿到 `MOD021KM*.hdf` 后，先在 registry 退役 `files_must_be_absent` 的 MOD021KM glob 并新增对应 recompute spec，同一编辑里把 status 从 VERIFIED_PARTIAL 改为 VERIFIED_COMPLETE 并更新 `test_e06_5_partial_and_modis_data_gap`，再重新 verify；否则该 glob 命中会把 PARTIAL 翻成 FAIL。

## E06-6 · NDVI去除异常值（>1→0.8）

### 唯一正确输入

`Experiment 6/专题1-植被提取与分析/0-原始数据/植被提取与分析/fvc计算/NDVI19991123`

它无NaN，min -0.35684648、max16、>1为1,576。不要用专题1`3-NDVI计算/NDVI.dat`，后者有314,710个NaN（S12）。

### 参考表达式

```text
(b1 lt (-1))*0+(b1 ge (-1) and b1 le 1)*b1+(b1 gt 1)*0.8
```

| 输入区间 | 输出 |
|---|---|
| b1<-1 | 0 |
| -1≤b1≤1 | 原值 |
| b1>1 | 0.8 |

numpy等价式为`where(b1 < -1, 0, where(b1 > 1, 0.8, b1))`，再转float32。

### 验证

- 与输出/参考逐像元maxabsdiff0。
- ==0.8 为 1,732（= 1,576 个 >1 像元被置 0.8 + 156 个原生 float32 恰为 0.8 的像元；156 = 1732−1576 推算）。
- NaN=0。
- min -0.35684648；max1.0；mean0.41142198。
- 本规则与专题1“>1→0”相差1,576像元，禁止混用。
