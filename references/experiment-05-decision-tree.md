# E05 · 专家规则决策树分类操作卡

> 证据：S05。
> 方法性质：专家规则分类，不是监督训练；没有训练样本和精度评价。
> 验证基线：`决策树.txt` 原始表达式 + numpy 逐像元复算。

## 1. 输入与输出

| 项 | 路径/事实 |
|---|---|
| 输入栅格 | `Experiment 5/0-原始数据/第五章/分类区域.dat` |
| 输入结构 | 547×473×7，float32，BSQ，无 NaN/Inf |
| 决策树 | `Experiment 5/0-原始数据/第五章/决策树.txt` |
| 决策树编码 | GBK；11 节点=5 决策+6 类 |
| 分类输出 | `Experiment 5/4-执行决策树_分类计算/决策树分类结果.dat` |
| 统计输出 | `Experiment 5/5-分类结果查看与统计/分类统计.txt` |
| 专题图 | `Experiment 5/6-结果制图与导出/决策树分类图.pdf` |

原始数据全部无 0 值，因此 Background 规则在本数据中恒为 False（S05）。

## 2. 原始规则真值表

令：

```text
ndvi = (b4-b3)/(b4+b3)
```

| 顺序 | 节点/条件 | Yes | No |
|---|---|---|---|
| 1 | `b1 eq 0 and b2 eq 0 and b3 eq 0` | Background(1) | isWater |
| 2 | `ndvi le 0` | Water(3) | isPlant |
| 3 | `(ndvi ge 0.5 or b3 lt 45) and b1 lt 90` | isForest | isCity |
| 4 | `ndvi ge 0.55` | forest(5) | otherPlants(4) |
| 5 | `b3 gt 62` | nakedLand(6) | city(2) |

b5 虽在文件信息中定义，但未被任何表达式引用，配对列表不显示它是正常行为（S05）。

## 3. 打开与编辑决策树

1. `文件 → 打开...` 选择 分类区域.dat。
2. 工具箱进入 `/图像分类/决策树/编辑决策树`。
3. 选择 `决策树.txt`。
4. 检查树形顺序：isBackground → isWater → isPlant → isForest/isCity。
5. 叶节点为 Background、Water、city、otherPlants、forest、nakedLand。

`ENVI Decision Tree` 是英文 classic 窗口：File/Options/Help；不要编造中文按钮（S05）。

## 4. Variable / File Pairings

在 `Options` 中显示 `Variable / File Pairings`。

| 变量 | 应绑定 |
|---|---|
| b1 | `Resize (DN_1:DN_surRef_indice):分类区域.dat` |
| b2 | DN_2 |
| b3 | DN_3 |
| b4 | DN_4 |

- 原 txt 中 file name 是老师机器路径。
- 当前已打开同名数据时 ENVI 自动按同名波段绑定。
- 窗口只有 `Hide`；Hide 即隐藏并生效。
- 配对不正确时停止执行，不用输出计数反推配对（S05）。

## 5. 执行决策树

1. `ENVI Decision Tree → Options → Execute`。
2. `Spatial Subset = Full Scene`。
3. 输出结果至=文件。
4. 输出文件名=`4-执行决策树_分类计算\决策树分类结果.dat`。
5. 确定后在 classic 独立显示组 `#1 Band 1:决策树分类结果.dat` 查看。

输出为 547×473×1 uint8，ENVI Classification，classes=7（S05）。

## 6. numpy 逐像元复算

按下列嵌套顺序生成类别码；NDVI 运算使用 float64：

```python
where((b1 == 0) & (b2 == 0) & (b3 == 0), 1,
  where(ndvi <= 0, 3,
    where(((ndvi >= 0.5) | (b3 < 45)) & (b1 < 90),
      where(ndvi >= 0.55, 5, 4),
      where(b3 > 62, 6, 2))))
```

registry 中保存了可直接交给验证引擎的完整单行表达式和多波段 band 映射。

### 期望计数

| class | 名称 | 像元数 |
|---:|---|---:|
| 0 | 空名 | 0 |
| 1 | Background | 0 |
| 2 | city | 45,017 |
| 3 | Water | 15,037 |
| 4 | otherPlants | 174,176 |
| 5 | forest | 13,452 |
| 6 | nakedLand | 11,049 |

总像元 258,731；复算与 ENVI 输出 mismatch 0（S05）。

### 节点存活检查

| 节点 | Yes | No |
|---|---:|---:|
| isBackground | 0 | 258,731 |
| isWater | 15,037 | 243,694 |
| isPlant | 187,628 | 56,066 |
| isForest | 13,452 | 174,176 |
| isCity | 11,049 | 45,017 |

节点计数能定位规则分支错误，但最终仍以逐像元 diff 为准。

## 7. 分类图像统计

入口：`/图像分类/分类后处理/分类图像统计`。

| 字段 | 设置 |
|---|---|
| Classification Input File | 决策树分类结果.dat |
| Statistics Input File | 分类区域.dat |
| Class Selection | 全选 7 类 |
| Compute Statistics | Basic Stats + Output to Screen + Text Report |

- 面积=像元数×900m²。
- std 是样本标准差，ddof=1。
- 文本含特殊编码时用 gb18030 或 errors='replace'。
- 面积千分位逗号在解析前去除（S05）。

## 8. 制图与 GEO PDF 回退

1. 在主窗口重新 `文件 → 打开` 分类结果。
2. 只勾分类结果，取消原 分类区域.dat。
3. `注记 → 图例` 自动生成 7 行。
4. 加比例尺 0–12000 Meters、指北针 N。
5. 保存注记 ANZ。

若 `导出视图为 → GEO PDF...` 报“不支持矢量图层”：

- 改 `文件 → GEO PDF...`（视图截屏至 GEO PDF）。
- 手填 `.tif` 会得到 `xxx.tif.pdf`，ENVI 自动补 `.pdf`。
- 路径不含 `~`。
- 导出视图 TIFF 不带注记，当前范围还可能带白边（S05）。

## 9. 退出与验收边界

- 关闭决策树窗口可能弹 `Save Decision Tree`；取消不一定关闭，可最小化或保存副本。
- 图例是静态注记快照，不随类复选框变化。
- class0 空名图例可显示 `feature` 白框；这不是新增类别。
- 缺原始树、变量配对错误或 mismatch≠0 → FAIL。
- 本专题无参考分类结果，不虚构“与教师结果一致”。
