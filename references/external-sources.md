# 外部资料（ENVI 5.7 自动化 / 文件格式 / 现有仓库）

> 检索日期：2026-12-29。检索单元：librarian（U-20261229-22），预算 20 次工具调用，已全部用完。
> 标记：**[fetched]** = 实际抓取页面正文；**[search-snippet-only]** = 仅在真实搜索结果中出现、未打开仓库正文；**未核实** = 没有可靠来源，不得在 skill 中当作事实引用。
> 版本提醒：下列官方页面是 NV5 当前在线文档，不是 ENVI 5.7 的归档版本；中文 5.7 菜单名与版本相关行为仍以本机实测（S01–S14）为准。

## 1. ENVI 自动化接口

1. **ENVITask** — https://www.nv5geospatialsoftware.com/docs/envitask.html — [fetched] 2026-12-29
   - `ENVITask('TaskName')` 或 `ENVITask('TaskURI')` 返回任务对象；`TaskURI` 可直接指向开发中的 `.task` 文件。任务对象暴露执行、参数、hydration 和元数据成员。
2. **Custom Tasks** — https://www.nv5geospatialsoftware.com/docs/programmingguidecustomenvitasks.html — [fetched] 2026-12-29
   - 自定义任务由 IDL 程序 + JSON 格式 `.task` 模板组成；文档给出 `ENVI()` → `ENVITask()` → 赋参数 → `task.Execute` 的写法。只在 ENVI（无 IDL）运行时部署自定义任务程序需要 IDL `.sav` 文件。
3. **Run ENVI Analytics at the Command Line** — https://www.nv5geospatialsoftware.com/docs/runenvianalyticscommandline.html — [fetched] 2026-12-29
   - `envitaskengine` 通过 stdin/stdout/stderr 以 JSON 输入输出运行 ENVITasks；可调用已部署的自定义任务，用于与其他语言/环境集成。
4. **Deploy Custom Task Files** — https://www.nv5geospatialsoftware.com/docs/deploytasks.html — [fetched] 2026-12-29
   - 记录 `custom_code` 安装、`ENVI_CUSTOM_CODE` 环境变量、用户级 custom code、IDL 包和 `.task` 直接路径；并给出发现顺序，同名自定义任务可能覆盖内置任务。
   - 未核实：`envi_toolbox_config.json`、`landsat8lst_task.task`——检索预算内未取得官方页面，不得写成官方约定/示例。

## 2. 扩展 / 用户目录约定

5. **Application User Directory** — https://www.nv5geospatialsoftware.com/docs/applicationuserdirectory.html — [fetched] 2026-12-29
   - ENVI 使用 `.idl/envi` 保存 preferences、custom tasks、custom code、toolbox extensions；Windows 默认在用户目录下，受 IDL 文档的回退顺序约束。
   - 来源 4 给出用户级 custom code 路径 `C:\Users\username\.idl\envi\custom_code_x_x`。
   - 未核实：`extensions5_7` 这一具体目录名（本机 S10 的实测路径见 `envi57-mechanics-and-pitfalls.md`，由 S10 支撑而非本外部页面）。

## 3. ENVI 文件格式与 .hdr 头

6. **ENVI Header Files** — https://www.nv5geospatialsoftware.com/docs/enviheaderfiles.html — [fetched] 2026-12-29
   - 同名 basename 的 `.hdr` 文本头必须以 `ENVI` 开头；必需字段含 samples/columns、lines/rows、bands、byte order、data type、file type、header offset、interleave。
   - `data type` 值：1 = 8-bit unsigned integer；2 = 16-bit signed integer；3 = 32-bit signed integer；4 = 32-bit single-precision float；5 = 64-bit double-precision float；12 = 16-bit unsigned integer。
   - `interleave`：`BSQ` / `BIL` / `BIP`。`data ignore value`：受支持工作流中忽略的或视图中透明的值。`header offset`：嵌入头跳过的字节数，默认 0。`byte order`：0 = 最低有效字节在前，1 = 最高有效字节在前。

## 4. GitHub 上的 ENVI skills / AI 仓库

7. **Repository search results · GitHub** — https://github.com/search?q=%22ENVI+skill%22+OR+%22ENVI+agent%22+OR+%22ENVI+automation%22+OR+%22envi+task+engine%22&type=repositories — [fetched] 2026-12-29
   - OR 组合搜索混入大量 environment automation 项目，总命中数不可当作 ENVI 仓库数；只出现 1 个明显 ENVI 相关仓库。
8. **haiwenxiang061-dev/dsh-envi** — https://github.com/haiwenxiang061-dev/dsh-envi — [search-snippet-only] 2026-12-29
   - 搜索结果描述称：通过 DeepSeek Harness 操作 ENVI，26 个工具覆盖 295 个 ENVI task-engine 任务，带 `envi_skill` 与 `/envi-check`。仓库正文与实现**未打开核实**。

## 5. 官方 FLAASH / Band Math 页面

9. **Atmospheric Corrections with FLAASH** — https://www.nv5geospatialsoftware.com/docs/FLAASH.html — [fetched] 2026-12-29
   - 记录 FLAASH 输入、辐亮度缩放系数、传感器/场景设置、大气模型、反演和输出；FLAASH 覆盖可见光到 NIR/SWIR（≤3 µm）；页面链接到官方脚本化 ENVITask。
10. **Band Math** — https://www.nv5geospatialsoftware.com/docs/bandmath.html — [fetched] 2026-12-29
    - Band Math 使用 IDL 语法的 `b1`、`b2` 等变量；输入必须是相同空间尺寸，Band Math 不做自动配准；页面链接 `PixelwiseBandMathRaster` 脚本任务。

## 使用边界

- 这些是背景核对材料；skill 中的参数、菜单名、复算数字仍只以 S01–S14 为准。
- `dsh-envi` 仅为线索（snippet-only），未验证其内容，不可作为本 skill 的事实来源。
