# ENVI 5.7 本机机制与踩坑总表

> 来源：S14 为环境与事故主证据；S01–S12 为各实验复证。
> 标记：✅ 来源已有实测；🔶 来源明确为推断；⚠️ 未知/未核实。
> 本文件不扩展为通用 ENVI 官方文档，只汇总本机、本批数据已记录的事实。

## 1. 启动、许可与中文名称

| 项 | 本机事实 |
|---|---|
| 安装根目录 | `D:\Program Files\Harris\ENVI57\` ✅ |
| 版本 | ENVI 5.7 / IDL 8.9 ✅ |
| 桌面入口 | `C:\Users\rog\OneDrive\Desktop\ENVI 5.7.lnk` ✅ |
| 用户扩展目录 | `C:\Users\rog\.idl\envi\extensions5_7\` ✅ |
| 中文语言包 | `extensions\langcat\envi57_chn\*.cat`，GBK ✅ |
| 任务模板 | `resource\templates\tasks\*.task`，GBK JSON，含中文 display_name ✅ |
| 离线帮助 | `IDL89\help\online_help\Subsystems\envi\Content\`，英文 ✅ |

- 试用许可每月重新申请；`lic_server.dat` 端口每次激活可能变化（S14）。
- 不把历史端口当作当前配置；许可问题走既有 SOP，不在技能里猜。
- 用户级 `.sav` 放 extensions5_7 后由 Hitchcock 重启 ENVI；不改安装目录（S10/S11/S14）。
- 从隐藏后台或重定向 shell 启动可能让窗口最小化；GUI 由 Hitchcock 正常启动（S14）。

### 中文名查找顺序

1. 当前界面/实际工具箱。
2. 语言包 `.cat`。
3. 任务模板 `.task`。
4. 离线英文帮助。

查不到就标 ⚠️，不凭英文记忆硬译。Target Detection Wizard、Decision Tree 等 classic 面板仍可保持英文（S04/S05/S14）。

## 2. 稳定性与操作红线

### 工具箱搜索框崩溃

✅ 已记录根因：IDL 8.9 `idl.dll` 2.5.10.0 在特定 GBK/UTF-8 转换分支中的空指针写，异常 `0xc0000005`（S14）。

✅ 2026-12-16 已对 idl.dll 做两个单字节补丁并验证中文“统计”输入可用；备份和哈希见 S14。

规则：

- 不自动重打补丁，不重装，不移语言包/扩展来“试修”。
- 若重装覆盖补丁，备用规避是按文件夹逐层点，或只用 ASCII 英文关键词。
- 崩溃排查先记录 Responding、CPU 增量和事件日志1000/1001的模块/偏移（S14）。

### FLAASH 预览

✅ 不勾预览。报错原文：

```text
Invalid input, objects of type ENVIABORTABLE do not support Dehydrate()
```

之后可能挂死。S14 记录本机后来将 FLAASH.style 的 show_preview 改为 false；本技能不自动修改该文件（S01/S14）。

### 光谱曲线空白

- `显示 → 剖面曲线 → 光谱曲线` 可能空白，根因 ⚠️ 未确定。
- 替代：`波段统计 + 空间裁剪`，使用统计窗自带曲线。
- 高光谱单像元波谱可用 1 像元 ROI + ROI 统计（S01/S04/S14）。

### 人工操作边界

🔴 ENVI 一律由 Hitchcock 亲手操作；不得用脚本、pyautogui、键鼠注入驱动 ENVI。

来源是 S14 的真实事故复盘：文件对话框未及时出现时，自动字符曾打进主窗口。agent 可以给单步卡、读文件和复算，不能代点。

## 3. 按传感器打开数据

| 数据 | 菜单 |
|---|---|
| HJ-1A1B | `文件 → 打开为 → 中国卫星 → 环境系列 → HJ-1A1B` |
| Sentinel-2 L1C | `文件 → 打开为 → 光学传感器 → European Space Agency → Sentinel-2 → MTD_MSIL1C.xml` |
| Landsat GeoTIFF | `文件 → 打开为 → 光学传感器 → Landsat → 带有元数据的 GeoTIFF → *_MTL.txt` |
| MOD03/HDF4 | `文件 → 打开为 → 科学格式 → HDF4` |
| 普通 ENVI/TIFF | `文件 → 打开`，无扩展名时选所有文件 |

MOD03 直接打开可能提示“不支持的 MODIS 产品”；按提示改 HDF4（S10/S11）。

HDF4 科学数据集浏览器：

- 用两栏中间竖排第 1 个网格+蓝箭头按钮添加 SDS。
- 右下绿色+是新建空 Raster，不是添加 SDS。
- 名称含 `/` 的 `Land/SeaMask` 曾导致无效数据集名称；本流程不选它（S10/S11）。

## 4. 辐射定标的 5.7 差异

✅ Landsat 定标对话框较旧课件简化：

- 没有“输出存储顺序”。
- 没有“应用 FLAASH 设置”。
- 默认 BSQ。
- 空间子集在 `数据选择 → 空间裁剪…`。
- 本批 Landsat 流程用 Radiance、缩放系数 0.10、Float（S03/S07）。

HJ-1B 定标结果为 BSQ，而 FLAASH 需要 BIL/BIP；用 `转换存储顺序`（S01）。

“无缝镶嵌”可输出 BIP；不要把存储顺序与文件扩展名混为一谈（S01/S03）。

## 5. FLAASH 七页签语义

| 页签 | 本批记录的内容 |
|---|---|
| Main | 输入、拍摄时间、输出反射率/水汽/云、显示结果 |
| Sensor | 传感器类型、输入/输出缩放、定标文件、瞬时视场 |
| Geometric | 中心点、高度、地面海拔、太阳与视线几何 |
| Model | 大气模型、Modtran 分辨率、多重散射、CO2 |
| Water | 吸收波段、水柱乘数、水汽预设 |
| Aerosol | 气溶胶模型、反演算法、高度 |
| Misc | 邻域校正、能见度、光谱平滑、自动校准 |

5.7 差异：

- Landsat-8 OLI 子类型选择未出现；波长/FWHM 从 hdr 读取（S03）。
- 旧版 2-Band (K-T) 无同名项；E03 用 Automatic Selection（S03）。
- 多重散射枚举需按当前界面，E03=Scaled ISAACS，E06-2=DISORT，不互相覆盖（S03/S07）。
- 负反射率可出现；必须分波段统计并与参考/输入核，不直接判全失败（S01/S03/S14）。

## 6. Band Math 语义

### 比较与布尔

| 写法 | 本批实测含义 |
|---|---|
| `>` / `<` | IDL 取大/取小，不是普通大小比较 |
| `lt` / `gt` | 小于/大于 |
| `ge` / `le` | 大于等于/小于等于 |
| `eq` / `ne` | 等于/不等于 |
| `and` / `or` | 布尔组合 |

例：

```text
(-1 > b1) < 1       -> clip[-1,1]
0.0 > b1 < 1.0      -> clip[0,1]
```

比较阈值必须写 `lt/gt/ge/le`，不要用数学符号猜（S03/S06/S08/S12）。

### Spectral Subset 单波段绑定

多波段输入若显示 `File: xxx`，变量会绑整个文件。

1. 打开输入的 `Spectral Subset`。
2. Clear。
3. 单击目标 Band。
4. 确认数量为 1，例如 1/4 Bands。
5. 输出后查 hdr 的变量映射（S02/S04/S08/S09）。

### NaN/Inf

- Band Math 的 0/0 可写 NaN；ENVI NDVI 工具在同数据上可能写 0（S06/S12）。
- 布尔比较和 clip 对 NaN 的表现要实测；numpy 复算用 nan_equal 并单列 NaN 数。
- FVC 分母为 0 还可能产生 ±Inf；报告有限值与非有限值口径（S03/S06）。

## 7. 掩膜、忽略值与直方图

### 三个入口不要混用

| 目的 | 入口 |
|---|---|
| 矢量建掩膜 | `构建栅格掩膜 → Options → Import EVF…` |
| 数据范围建掩膜 | `构建栅格掩膜 → Options → Import Data Range…` |
| 另存并屏蔽 | `文件 → 另存为 → 选择掩膜…` |

- `Mask Data Ignore Values [All Bands]` 曾替换已选 mask，不是叠加（S02）。
- 另存为+矢量裁剪可以保持整幅网格，不一定缩到 bbox（S01–S03）。
- 太湖掩膜不勾反转；其他矢量也必须用探针点确认方向，而非背答案（S01/S14）。
- 忽略值参与运算前必须排除，例如 -9999/-9999=1（S01）。

### 2%/98% 首次跨越规则

1. 勾 Histograms。
2. 当前 mask 内确定 min/max。
3. 256 档，档宽 `(max-min)/255`。
4. 读取累计百分比第一次 ≥2% 与 ≥98% 的 DN。
5. 用 float64 复算边界（S02/S03/S06）。

“其他”类等 max 不一定是 1，档宽不能固定套 2/255（S03）。

## 8. 密度分割、分类与图例

- 清空默认 16 段后，按任务添加段数。
- 0/1 掩膜加 2 段时常默认 [0–0]/[1–1]（S08/S09）。
- 导出类别图像可为 uint16（data type 12），不是 float 分类概率（S06–S09）。
- Background 常为 data ignore=0；图面不显色不代表图例会自动同步。
- 导出后的类值可能与原掩膜值不同，例如水体分类值2对应原掩膜1（S08）。
- 图例/注记是放置时快照；改 hdr 类名不会更新旧图例（S06/S07）。

## 9. RGB、hdr 缓存与文件锁

### 修改 RGB

`修改 RGB 波段` 对话框无明确 R/G/B 列时，**依次单击**：

1. 第 1 击=红。
2. 第 2 击=绿。
3. 第 3 击=蓝。

S06/S08/S09 均复证。

### hdr 缓存

直接改 hdr 后，同名重开/数据管理器重载可能仍读旧类名。S06 的实证做法是关闭文件并用新文件名 dat/hdr 副本；旧图例另改。

### 文件锁

- ENVI 占用时可出现 WinError 32。
- 先关闭文件/ENVI，再移动。
- dat/hdr/enp/roi/sta 成组处理。
- 只搬不删，搬前后做哈希或逐字节核对（S04/S14）。

## 10. GEO PDF 与图像导出

| 场景 | 已记录行为 |
|---|---|
| 路径含 `~` | 被拒绝；先用无 `~` 的 staging 路径 |
| GEO PDF=仅可见图层 | 可带当前注记（E02） |
| GEO PDF=视图所有图层 | E02 实测未带注记 |
| 导出视图 TIFF | 不带注记，可能有视图白边 |
| 分类层导“导出视图为→GEO PDF” | E05 报不支持矢量图层；改文件→GEO PDF |
| Arbitrary(Map Based) | E06-4 报 SPATIALREF_OVERRIDE 有效空间参考错误 |

Arbitrary 投影不要伪造 CRS；最终图可如实使用整屏截图（S09）。

## 11. numpy 独立核验

- 解析 hdr 的 samples/lines/bands/data type/interleave。
- BSQ/BIL/BIP 分别按自身存储顺序读取，不能共用 reshape。
- 用 memmap 处理大文件；抽样结果不冒称全量。
- 保存实际 diff、NaN/Inf、值计数、min/max/mean 和容差。
- UI 截图、按钮“确定”、工具自报成功都不是数值正确的充分证据（S02–S14）。
