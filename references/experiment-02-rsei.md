# E02 · Sentinel-2/Landsat 8 RSEI 操作卡

> 证据：S02；跨实验界面问题参考 S14。
> 所有阈值和参数属于本数据。参考数据只用于对照，不覆盖当前成果。

## 1. 数据与网格

| 输入 | 打开方式/用途 |
|---|---|
| T49SER、T49SFR 的 `MTD_MSIL1C.xml` | `文件→打开为→光学传感器→European Space Agency→Sentinel-2` |
| `LC81240382017118LGN00_MTL.txt` | `文件→打开为→光学传感器→Landsat→带有元数据的 GeoTIFF` |
| `研究区.shp` | 层叠裁剪、另存为掩膜和统计掩膜来源 |

- 每景 Sentinel-2 有 10m 4 波段、20m 6 波段、60m 3 波段。
- 本流程只层叠 10m 与 20m 两组。
- 最终波段顺序：B2,B3,B4,B8,B5,B6,B7,B8A,B11,B12。
- 对应波长：496.6/560/664.5/835.1/703.9/740.2/782.5/864.8/1613.7/2202.4 nm（S02）。

## 2. 层叠、镶嵌与裁剪

### 波段组合

1. 每景分别对 10m 组和 20m 组执行 `波段组合`。
2. `空间裁剪 → 使用矢量裁剪 → 研究区.shp`。
3. 重采样 `Cubic Convolution`。
4. 合成 10 波段 part1/part2。

part1 为 2500×5239×10 uint16 BSQ；part2 为 4270×5239×10 uint16 BSQ（S02）。

### 无缝镶嵌

| 参数 | 值 |
|---|---|
| 输入 | part1 + part2 |
| 颜色校正 | 不勾 |
| 羽化 | 无 |
| Data Ignore | 0 |
| 输出重采样 | Nearest Neighbor |
| 接边线 | 无 |

mosaic 为 5792×5239×10 uint16 BIP；接缝在第 1522 列（S02）。

### 另存为裁剪与掩膜

ENVI 5.7 工具箱无“利用 ROI 裁剪图像”。使用：

`文件 → 另存为...(ENVI,NITF,TIFF,DTED) → 空间裁剪… → 使用矢量裁剪 → 选择掩膜…`

- 矢量均为 `研究区.shp`。
- 不反转掩膜。
- 输出格式 ENVI，忽略值 0。
- 结果保持 5792×5239，不是外接矩形缩裁（S02）。

## 3. QUAC 与反射率

| 项 | 设置 |
|---|---|
| 工具 | `QUAC 快速大气校正` |
| 输入 | `S2A_10m_yanjiuqu.dat` + 研究区掩膜 |
| 传感器 | `Generic / Unknown Sensor` |
| 输出 | `S2A_10m_yanjiuqu_QUAC.dat` |
| 反射率换算 | Band Math `b1/10000.0` |

- QUAC 输出 uint16，`reflectance scale factor=10000`。
- 反射率输出为 5792×5239×10 float32 BSQ。
- S02 抽样与 QUAC/10000 完全相等，maxdiff 0。

## 4. 四个生态因子

### NDVI

- ENVI NDVI 工具自动选 Red=3(B4)、NIR=8(B8A)。
- 等同 `(B8A-B4)/(B8A+B4)`。
- 研究区外为 -1e34；有效统计 min -1、max 1、mean 0.654376（S02）。

### 湿度

```text
b2*0.1363+b3*0.2802+b4*0.3072+b5*0.5288+b6*0.1379
-b7*0.0001-b8*0.0807-b11*0.4064-b12*0.5602-b13*0.1389
```

**B13 必须映射 Band 8 (B8A)**；错绑 B11 曾造成 0.146 差异（S02）。

### SI、IBI、NDSI

```text
SI = ((b11+b4)-(b8+b2))/((b11+b4)+(b8+b2))
IBI = ((2*b11/(b11+b8))-(b8/(b8+b4)+b3/(b3+b11)))
      /((2*b11/(b11+b8))+(b8/(b8+b4)+b3/(b3+b11)))
NDSI = (b1+b2)/2
```

- SI：b2→Band1，b4→Band3，b8→Band4，b11→Band9。
- IBI：b3→Band2，b4→Band3，b8→Band4，b11→Band9。
- NDSI：b1=SI.dat，b2=IBI.dat。
- SI/IBI/NDSI 区外可出现 NaN，保留并在统计时处理（S02）。

## 5. Landsat 8 温度因子

| 步骤 | 参数 |
|---|---|
| Landsat LST | MTL 自动解析；Atmospheric Transmission 0.9 |
| 同上 | Upwelling Radiance 0.82；Downwelling Radiance 1.41 |
| 变量 | B1=Red，B2=NIR，B3=Thermal Infrared 1 |
| 重采样 | 30→10m；Resize Factor 3；Cubic Convolution |
| 裁剪 | 另存为 + 矢量裁剪 + 掩膜；忽略值 0 |

- 这三个大气参数来自老师同景结果，不能移植到 E06-2（S02/S07）。
- 温度 10m 网格与 S2 存在约 3m 偏移；后续层叠用最近邻对齐（S02）。

## 6. 掩膜与 2%/98% 阈值

### mask.dat

`Compute Statistics(NDVI.dat) → Mask Options → Build Mask → Options → Import EVF… → 研究区.shp`

- 基准选 NDVI.dat。
- mask 内 1=19,984,547（S02）。

### 直方图规则

1. 勾 `Histograms`，不是只要 Basic Stats。
2. 档数 256，档宽 `(max-min)/255`。
3. 找累计百分比**第一次 ≥2% / ≥98%** 的 DN。

| 因子 | 2% DN | 98% DN |
|---|---:|---:|
| NDVI | -0.027451 | 0.945098 |
| 湿度 | -0.277186 | 0.014596 |
| NDSI | -0.273807 | 0.268633 |
| 温度 | 16.588611 | 36.722908 |

归一化统一用：

```text
(b1 lt lo)*0
+(b1 ge lo and b1 le hi)*(b1-lo)/(hi-lo)
+(b1 gt hi)*1
```

阈值属于当前数据，不能照抄教师参考（S02）。

## 7. PCA 与 RSEI

### mask-PCA

`Mask Options → Build Mask → Options → Import Data Range…`

- 输入四因子 stack。
- Min 0、Max 1。
- `Mask pixel if ALL bands match range`。
- 用途是排除 mask 内 389 个 NaN；PCA 不能沿用含 NaN 的 mask.dat（S02）。

### PCA 参数

| 参数 | 值 |
|---|---|
| 工具 | `正向 PCA 变换 - 新建统计信息` |
| 输入 | NDVI/湿度/NDSI/温度归一化 stack |
| Mask | mask-PCA.dat |
| Spectral Subset | 4/4 Bands |
| 统计 | Full Scene；Covariance Matrix |
| 输出 | Floating Point；4 PC；Output Mask Value 0 |

特征值贡献率：59.91%/27.12%/9.00%/3.97%。

PC1 载荷：NDVI -0.448、湿度 -0.269、NDSI +0.736、温度 +0.431。

因此本数据的 PC1 越大越干热、低植被，RSEI 用：

```text
(0.968043-b1)/(0.968043+0.831596)
```

b1 只绑 `PCA.dat` 的 PC Band 1；Spectral Subset 必须显示 1/4 Bands（S02）。

## 8. 背景、制图与验证

- 另存为 RSEI，掩膜选 mask-PCA，不是研究区.shp。
- 忽略值 2；背景 ==2 共 10,350,000。
- 有效区 mean 0.537910、median 0.581318（S02）。
- 颜色表 `GREEN/WHITE` 并反转，高值深绿。
- GEO PDF 选 `仅可见图层`；`视图所有图层` 与 TIFF 实测不带上注记。
- 路径不含 `~`。

**失败闸：** `Mask Data Ignore Values [All Bands]` 会替换已选 mask，而非叠加。统计爆掉时先核掩膜和 389 个异常像元，不改公式凑结果（S02）。
