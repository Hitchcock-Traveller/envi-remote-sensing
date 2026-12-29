# E06-6 · NDVI去除异常值（大于1置0.8）

## 目标
按参考HDR原表达式将NDVI<-1置0、>1置0.8、[-1,1]保持，并与参考逐像元复算。

## 输入
- `NDVI19991123`: `Experiment 6/专题1-植被提取与分析/0-原始数据/植被提取与分析/fvc计算/NDVI19991123`

## 输出
- `NDVI去除异常值_gt1为0.8`: `Experiment 6/专题6-NDVI去除异常值/2-波段运算去除异常值/NDVI去除异常值_gt1为0.8.dat`

## 工具
快速统计、波段运算、numpy

## 步骤
1. **打开正确输入并统计**：文件→打开所有文件选择NDVI19991123；快速统计应见min-0.356846/max16/mean0.412162。（输入NaN=0；输入>1=1576）
2. **执行参考表达式**：波段运算(b1 lt (-1))*0+(b1 ge (-1) and b1 le 1)*b1+(b1 gt 1)*0.8；b1绑单波段NDVI19991123；输出路径用选择按钮。（小于-1=0；大于1=0.8；其余=保持）
3. **numpy对参考**：输出应与专题6原始参考NDVI去除异常值逐像元一致；==0.8为1732，NaN0，min-0.35684648/max1/mean0.41142198。（max_abs_diff=0；0.8计数=1732）

## 坑与修复
- 误用专题1的3-NDVI计算/NDVI.dat导致314710个NaN → 本专题只用fvc计算目录中的NDVI19991123。（来源 S12）
- 把本规则写成>1置0或clip到1 → 按参考HDR原式>1置0.8；两套口径不可混用。（来源 S12）

## 验证闸门
- 状态：VERIFIED_COMPLETE
- 必须存在：`Experiment 6/专题1-植被提取与分析/0-原始数据/植被提取与分析/fvc计算/NDVI19991123`
- 必须存在：`Experiment 6/专题6-NDVI去除异常值/0-原始数据/ndvi去除异常值/NDVI去除异常值`
- 必须存在：`Experiment 6/专题6-NDVI去除异常值/2-波段运算去除异常值/NDVI去除异常值_gt1为0.8.dat`
- 复算：NDVI三段规则复算 / `where(b1 < -1, 0, where(b1 > 1, 0.8, b1))`

## 交接命令
```bash
python scripts/envi_cli.py verify --id E06-6 --json --out envi_verify_report.json
python <geo-practicum-report>/scripts/workflow_cli.py init --report-dir <报告目录> --report <报告.docx> --mode DRAFT --template <模板.docx> --evidence envi_verify_report.json
```

