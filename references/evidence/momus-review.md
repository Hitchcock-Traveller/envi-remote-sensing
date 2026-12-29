# Momus adversarial review — envi-remote-sensing

- Review unit: U-20261229-26
- Reviewer: Kimi K3.1 Pro，独立对抗终审；未参与该 skill 的生产
- Mode: 只读审查；仅写本报告；没有重跑或重新推导原始实验数据
- Evidence baseline: `references/verification-log.md`、`references/evidence/summary.json`，并与 CLI、测试、registry 和原始证据 JSON 交叉核对
- Verdict: **CONDITIONAL — 85/100**

## 审查范围与证据

已读并交叉检查：

- `SKILL.md`、`README.md`、`decisions.md`、质量评分 rubric。
- `references/envi-recipes.v1.json` 的 sources、E01–E06-6 关键 recipe、验证契约与局限。
- 五个 `scripts/envi_*.py`；`tests/` 的单元、CLI 集成、真实数据 E2E、报告交接测试。
- `evidence-verification.md`、`external-sources.md`、`handoff-to-report-skill.md`、`experiment-06-topics.md` 等参考文件抽查。
- `pytest.txt`、两个 ruff 日志、五个 `verify_E*.json`、`boundary_check.json`、`e2e_handoff_run.txt`、E2E `workflow.json`、`summary.json` 和当前 `oracle-review.md`。

结论分级：下文“代码行为”均由源码与测试直接证明，标 ✅；对维护者最终声明是否充分的判断属于审查意见，不冒充重新实验。

## Q1 — 最强具体缺陷或风险

### D1 — MAJOR：`--no-data` 会产生无限定的 `PASS`，与文档契约正面冲突，并可能被下游当成数据通过

✅ 证据链：

- 文档明确禁止这种解释：`SKILL.md:47` 写“不得给数据 PASS”，`SKILL.md:96`、`README.md:66`、`references/handoff-to-report-skill.md:38` 均声明 `--no-data` 不是数据 PASS。
- 实现却在跳过全部文件/复算检查后，只依据来源 checks 和 recipe 状态计算 verdict：`scripts/envi_verify.py:162-195`。因此来源哈希通过且 recipe 为 `VERIFIED_COMPLETE` 时，返回值就是无限定的 `verdict="PASS"`。
- CLI 对除 FAIL 外的结果都返回 0：`scripts/envi_cli.py:104-115`；没有 `scope=source_only`、`data_verdict=NOT_RUN` 或防止交接的机械字段。
- 测试没有抓住该风险，反而把它固化：`tests/test_cli_integration.py:71-76` 对全部 11 个 id 接受 `PASS/PARTIAL`，没有区分“来源通过”和“数据通过”。

风险不是措辞洁癖：handoff 文档目前只靠操作者额外写一句说明，机器可读 JSON 本身却给出最容易被误用的 PASS。这违背该 skill 最重要的“无数据不假绿灯”原则。它是当前不予 PASS 的首要原因。

### D2 — MAJOR（完成声明层面）：证据闭环在审查快照中尚未闭合，且 handoff E2E 只覆盖入口，不覆盖报告交付

- `references/verification-log.md:77-82` 的独立评审仍写“待填”；当前 `oracle-review.md` 仍是 `ORACLE_VERDICT: PENDING`，Q1–Q3 均为 not checked。故“包含外部独立评审的完整闭环”在此快照不成立。
- 所谓 handoff E2E 的真实状态只有 `current_stage="INTAKE_CONTRACT"`：`references/evidence/e2e_handoff/.geo-report/workflow.json:64`。所有阶段仍 pending，`delivery_verdict=null`（同文件 `:65-158`）。`e2e_handoff_run.txt` 也只证明 init/resume/workflow verify exit 0，且回执明确停在 1/10。
- 这足以支持“路由→真实 E06-6 verify→报告 workflow 初始化/恢复”的集成冒烟，不足以支持“下游报告工作流已端到端交付”。若“skill complete, closed loop”仅指 ENVI 包及交接入口，可以在修正文案后成立；若指 11 个 recipe 全量当前复算或报告交付，则明显过度。

### D3 — MINOR：E06-3 的验证日志把非当次原始输出的均值写成“关键实测”

- `references/verification-log.md:65` 写 NDWI `mean 0.2632513642311096`。
- 原始 `references/evidence/verify_E06-3.json:47` 的当次实际值是 `0.2632513870322003`。
- 前者是 registry 中的期望均值，后者才是本次 verify JSON 的 observed 值。二者差约 `2.28e-8`，在 `1e-7` 容差内，不改变 PASS；但验证记录声称记录实测原文，就不能把 expectation 当 observation。属于证据忠实性问题，不是数值结论翻转。

### D4 — MINOR：边界哈希证据不是自包含、可独立复核的比较记录

- `references/evidence/boundary_check.json:4-60` 只有当前 `sha256`、`exists=true`、`matches=true`，没有 baseline 哈希字段、生成命令、基线来源或时间。
- 因而该文件能证明“生成时有人记录了 matches=true”，但仅凭此文件无法重放“与哪份 2026-12-29 基线一致”。这不是报告被修改的证据，而是证据包的可审计性缺口。

### 对被攻击但经核对不成立的项目

- **BLOCKED 永不由 CLI 发出**：属实，但 `references/evidence-verification.md:145` 已明确区分 CLI recipe 级 PARTIAL 与 agent 任务级 BLOCKED，所以它不是单独的逻辑矛盾。不过 D1 表明机器输出仍缺少清晰的 scope 语义。
- **E06-5 假完成**：未发现。原始 JSON 正确给出 PARTIAL、MOD021KM absent、AOD absent 和 unresolved；参考卡也禁止升级为成功。
- **外部资料冒充事实**：未发现。`external-sources.md` 清楚区分 `[fetched]`、`[search-snippet-only]` 与未核实项，dsh-envi 未被当成事实来源。
- **测试只测形状/常数包装**：总体不成立。测试含恶意表达式负例、来源损坏、文件缺失/出现、NaN、容差、真实 subprocess、真实栅格逐像元 diff 和类别计数。但 D1 是测试将错误语义合法化的例外。
- **GUI/报告越界**：未发现。文档一致规定 GUI 由 Hitchcock 操作，ENVI 技能不修改报告或模板。

## Q2 — 验证证据链是否充分、诚实

### 已充分且相互一致的部分

1. **单元/静态层**：`summary.json` 的 `pytest_rc=0`、`84 passed` 与 `pytest.txt` 一致；ruff check 和 format 的 rc=0 也与原始文本一致。没有发现 summary 把失败写成成功。
2. **真实数据层**：E06-6、E06-1、E05、E06-3 的原始 JSON 都有实质 metrics，不只是空 checks；E06-5 保留 PARTIAL 和缺数 unresolved。`summary.json` 的 verdict/check 数与这些 JSON 一致。
3. **边界诚实**：`verification-log.md:73` 明确披露 E01/E02/E03/E04/E06-2/E06-4 未在本轮做大栅格数值复算；§3 也明确未重跑真实 ENVI GUI。这个披露应保留。
4. **交接入口**：E06-6 的真实 verify JSON 被登记进 geo workflow，init/resume/verify 都有 rc=0 证据。

### 不足或被夸大的部分

- 无限定的“skill complete, closed loop”目前不充分：D1 破坏核心防假绿灯契约，D2 的外部复核尚未完成。
- 该证据链只支持 **4 个 recipe 当前真实数值 PASS + E06-5 已知边界 PARTIAL**，不支持 11/11 当前数值复算通过。其余六项依赖来源记录和存在性检查，必须始终带这个限定。
- handoff 证据支持“初始化与状态接线”，不支持完整报告制作/渲染/交付闭环。
- boundary hash 比较与 summary 缺少自包含生成元数据，降低了第三方复核能力；D3 又证明人工转录已经发生一处轻微漂移。

因此，证据总体不是伪造，多数核心声明有真实材料支撑；问题是 **source-only PASS 的机器语义、闭环范围措辞及少量证据包装**，而不是整个测试体系失效。

## 10-dimension quality scorecard

评分依据为 `skill-creator/references/quality-rubric.md`，由本独立审查者给出。

| # | Dimension | Score | Notes |
|---|---|---:|---|
| 1 | Trigger quality | 9/10 | 18 个显式中文/英文触发语，含 Band Math、FLAASH、GEO PDF 等侧门及 Not-for 边界；覆盖面优秀。 |
| 2 | Defaults coverage | 8/10 | 工作目录、registry、data_root、top、语言、操作者、输出、缺数、交接、重试均有默认；缺 rationale 列，机器 scope 默认仍需修补。 |
| 3 | Step architecture | 9/10 | 6 个有界步骤均带 exit gate，路由→执行→复算→交接→报告顺序清楚；D1 使第 4 步实际 gate 与文案不完全一致。 |
| 4 | Reference strategy | 9/10 | 主文件只保留工作流，registry、机制、证据、外部来源和交接分层明确，引用目标存在。 |
| 5 | Dynamic content | 8/10 | Python/numpy/CLI/ENVI/data_root 五态探测，含 CLI 与人工路径及降级；未见不必要的外部服务硬依赖。 |
| 6 | Output template | 9/10 | 六段模板规定 verdict、真实路径、命令/指标、未决事项和唯一动作，足以稳定产出。 |
| 7 | Error handling | 7/10 | 缺数据、NaN/Inf、来源漂移、失败重试、PARTIAL/BLOCKED 规则丰富；但 `--no-data` 的 PASS 是实质性反例。 |
| 8 | Code/formula quality | 8/10 | 真实 numpy/ENVI 读取、受限 AST、负例和逐像元测试较扎实；verdict schema 的 source-only 缺陷阻止更高分。 |
| 9 | SKILL.md conciseness | 10/10 | 约 156 行，低于 rubric 的 200 行高效区间，深度内容已下沉。 |
| 10 | Domain accuracy | 8/10 | 公式、1-based 波段、阈值不可移植、E06-5 与 LST 局限均有证据意识；未独立重推大实验，且发现一处实测转录漂移。 |
| **Total** | | **85/100** | Production 水平，但必须先修复假绿灯语义才能给最终 PASS。 |

## Q3 — 最终对抗裁定与最低修复

**CONDITIONAL。** 不建议 REJECT：架构、真实数据测试、来源边界和大部分证据链都扎实，缺陷集中且可局部修复。也不建议 PASS：当前版本能把“只核来源”机器可读地标成 PASS，同时独立复核与闭环文案尚未收口。

## Top-3 required fixes

1. **修复 `--no-data` 契约并加回归测试。** 输出必须带显式 `verification_scope="source_only"` 和 `data_verdict="NOT_RUN"`（或等价字段）；完整 recipe 不得再出现无限定的数据 `PASS`。让 handoff/调用方能机械拒绝把 source-only 结果当数据成果，并把 `test_cli_integration.py:71-76` 改为断言该语义。CLI  recipe verdict 与 agent 任务级 BLOCKED 的边界也应在主文档同一处写清。
2. **修正证据忠实性。** 将 `verification-log.md:65` 的 E06-3 observed mean 改为原始 JSON 的 `0.2632513870322003`，如需保留 `0.2632513642311096` 必须标为 registry expectation；给 `boundary_check.json` 增加 baseline 哈希/生成命令/时间等可复核字段，并把 handoff 测试准确命名为“初始化/交接冒烟”，或补齐真正下游 E2E 后再声称完整交付。
3. **闭合独立审查和范围声明。** 完成 GLM oracle 的逻辑/数字审查、处理其发现，并把 oracle 与 momus 的最终裁定回填 `verification-log.md`。最终完成声明必须限定为“ENVI skill 包及已声明覆盖范围闭环”，明确 6 个大 recipe 未在本轮数值复算、真实 GUI 未重跑、报告交接仅入口已验证；只有另行补齐这些工作才能扩大声明。

MOMUS_VERDICT: CONDITIONAL
