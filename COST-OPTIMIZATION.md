# COST-OPTIMIZATION — 最低成本 × 最快速度夺取 SOTA 的策略研究（R333，2026-12-16）

> 范围：本文只研究"如何用最低的 LLM/Embedding 调用成本、最快的迭代速度，把 microglia 推进到『通过提取总结记忆与经验来提高任务成功率』数据飞轮领域的 SOTA"。所有单价来自官方定价页，所有调用量来自仓库已提交的实测账单，所有降本方法来自 2026 年前沿论文/工程实践。**0 模型调用 / ¥0**（本轮为策略研究，未触发任何付费 API）。

## 0. 结论先行

1. **"最低成本"与"最快速度"不矛盾，二者指向同一件事：不做无信息量的调用。** 加速来自少调用（早停）、并调用（并行 lane）、前置零调用（纯函数/夹具）。
2. **仓库的降本底盘已经很干净**：11 个降本模块全部已接线（有 importer），无死代码；`sota.yml` 已有 forecast/ceiling 双闸 + 两级 cache + limit 采样。真正的安全防线不是"少写一个模块"，而是**加一道统计上有效的早停闸门**——这是当前唯一的机制空白。
3. **最大的单一杠杆是序贯早停（sequential testing）**：IBM adaptive-eval 在 Open VLM Leaderboard 上以 2.5 点 CI 宽度实现 **80% 计算削减**且保持统计显著；Celeus（NeurIPS 2026）用 e-process 省 **54–62%**，仅用 2.8–4.6% 样本达到 ±0.025。代价是必须用 anytime-valid CI 防止"反复偷看"把假阳性率抬高到 16.1%（Celeus 实测 naive peeking 的失准率）。
4. **单价侧最优组合**：DeepSeek V4-Flash（空闲时段）跑评估/蒸馏 + 固定前缀吃满缓存（命中价约为未命中的 1/10）+ 批处理通道（再半价）+ 便宜决策模型预筛 judge（72% 检查不必惊动LLM judge）。`deepseek-v4-pro` 保持冻结。
5. **降本后新总账**：现状基线期望 ¥40–60 / 硬顶 ¥100；若早停 + 缓存固化 + judge 级联全部接线，**保守期望 ¥15–25 / 硬顶 ¥45**（实际节省取决于 token 池重叠，不能用杠杆简单连乘）。第一笔真实支出仍只需 **¥3–5（硬顶 ¥10）**。
6. **门槛驱动付费（pay only past a gate）**：每一阶段付费前必须通过上一阶段的统计门槛，不达标即停，不追花。

## 1. 单价证据（官方定价，2026-12 读取）

| 资源 | 单价 | 说明 |
|---|---|---|
| DeepSeek V4-Flash 输入(缓存命中) | ¥0.05–0.1 / M | 峰谷；前缀从第 0 token 起相同才命中 |
| DeepSeek V4-Flash 输入(未命中) | ¥1.5–3 / M | 空闲/高峰 |
| DeepSeek V4-Flash 输出 | ¥4.5–9 / M | 空闲/高峰 |
| DeepSeek V4-Pro 输入(未命中)/输出 | ¥4.5–9 / ¥13.5–27 / M | 冻结，不用于新调用 |
| Zhipu Embedding-3 | ¥0.5 / M（Batch ¥0.25 / M） | 上限 8K 上下文 |
| Batch API | 标准价 5 折 | 批/cache 折扣可叠加 |

来源：`api-docs.deepseek.com/quick_start/pricing`、`docs.bigmodel.cn/cn/guide/start/pricing`、`api-docs.deepseek.com/zh-cn/news/news0802`（硬盘缓存最高省 90%）。

## 2. 实测调用量锚点（仓库已提交账单）

| 证据包 | 调用 | 成本 | 折算单价 |
|---|---|---|---|
| `poc-alfworld-submission-r325.json` arm0 | 4,605 | ¥1.50 | ≈¥0.00033/call (flash) |
| 同上 arm2 | 9,558 | ¥12.86 | ≈¥0.00135/call (pro) |
| 同上 census 全量 | 35,716 | ¥37.55 | 含 pro arm |
| `poc-l4-both-readback.json` | 5,293 | ¥5.54 | ≈¥0.00105/call (混合) |

单价与官方定价对齐 → 第 5 节预估是从真实账单反推，不是拍脑袋。

## 3. 降本杠杆全景（按可信杠杆率排序）

| # | 杠杆 | 削减幅度 | 证据 | 仓库现状 |
|---|---|---|---|---|
| 1 | 序贯测试 / 早停 | **80%**（2.5pt CI 宽度）；Celeus 54–62% | arXiv 2607.08522；NeurIPS 2026 arXiv 2606.20820 | **空白**——仅测试提及，无生产执行器 |
| 2 | 前缀缓存固化 | 最高 **90%** 输入；缓存命中价 ≈ 未命中 1/10 | DeepSeek 官方硬盘缓存 | `cache-census/placement` 有模块；prompt 前缀未固化 |
| 3 | e-process / anytime-valid CI | 样本省 54–62%，2.8–4.6% 样本达 ±0.025；免微调 7B 代理再降 10–23% | Celeus NeurIPS 2026 | 空白 |
| 4 | judge 分层级联 | 72% 检查走便宜决策模型 → 省 **70%**，verdict 仅变 0.4%；composite 一次评 5–6 rubric → 输入 token 降 61–71%，wall-clock 降 36–46%；TOON → 输出 token 降 30% | kblip 实战；Microsoft Foundry blog；opencontroller.lyzr.com | `judge.ts` 有 prover/refuter verdict cascade，无成本级联预筛 |
| 5 | 批处理 + 错峰 | Batch 5 折；空闲时段 5 折 | 官方定价 + 峰谷规则 | Batch 通道未接线；`sota.yml` 无 off-peak 调度 |
| 6 | 主动学习不确定性采样 | 标注/调用量降 30–70% | acl/Stanford 2025；lovaeye active prompting | 未接线（可作为 recall 采样策略） |
| 7 | 固定样本全量跑 | 基准线（1.0×） | — | 当前默认行为 |

**注意（诚实边界）**：杠杆 1–5 的数学上限连乘会得出 ~1% 的荒谬值，因为**它们作用在不同 token 池、存在重叠**。真实叠加必须按"哪些 token 被哪些杠杆作用"建模；第 5 节给出保守区间而非连乘点估计。

## 4. 仓库降本底盘盘点（无死代码）

全部 11 个模块都有 importer，确认已接线：

`budget-plan`(2)、`cache-census`(4)、`cache-placement`(3)、`call-budget`(2)、`cost`(7)、`distill-cache`(2)、`grid-budget`(1)、`judge`(5)、`out-of-sample`(2)、`sample-gates`(2)、`stopped-run`(4)。

`sota.yml` 已有：`forecast` + `ceiling_calls` 双闸（"only this number ends a run"）、`limit` 采样、`split=minidev`（350 题）、`actions/cache@v4` 的 distill 与 assertion 两级缓存、明确的 cache-key/模型一致性防漂移。`poc-live.yml` 写死 `POC_MAX_CALLS=400`。

**结论**：不需要"补模块"来省钱，需要的是**给现有评估链路加一道统计有效的早停闸门**，并把前缀/批/错峰变成默认配置。

## 5. 降本后新总账（保守区间）

| 阶段 | 现状期望 / 硬顶 | 全杠杆接线后期望 / 硬顶 | 说明 |
|---|---|---|---|
| P0+P1 零调用（已完成 9 轮） | ¥0 / ¥0 | ¥0 / ¥0 | 不变 |
| P1 真实小样本 | ¥3–5 / ¥10 | ¥1–3 / ¥6 | 早停 + 缓存 + flash 空闲 |
| P2 大样本（过门槛才做） | ≤¥15 | ≤¥8 | 序贯停止，不必跑满 |
| judge 方差分解 | ¥0–5 | ¥0–2 | 分层级联 |
| 新机制消融（≤5 项） | ≤¥20 | ≤¥10 | 早停共享 harness |
| 6 lane adapter | ≤¥60 | ≤¥20 | 缓存复用 + 早停 |
| 公开提交 | ¥0 | ¥0 | 不变 |
| **合计** | **¥40–60 / ¥100** | **¥15–25 / ¥45** | 保守，非连乘 |

## 6. 最快速度的关键路径（可并行项标注）

```
G0 零调用证据链（已完成 R324–R332）
     │
     ├─[零调用, 可并行] 序贯早停 harness（mSPRT / e-process / Wilson-CI 早停三选一）
     ├─[零调用, 可并行] 前缀固化 + batch/off-peak 调度改造
     └─[零调用, 可并行] judge 成本级联（便宜决策模型预筛）
     │
G1 = 三条全部落地 → 才触发 P1 小样本（¥1–3，硬顶 ¥6）
     │
     ├─[并行] A-MAC+REM+交互三机制各一个 cell
     └─[并行] judge 方差分解
     │
G2 = P1 净增益 > MDE → 才触发 P2 大样本（≤¥8）
     │
G3 = P2 确认 → 6 条 lane adapter 并行（≤¥20，3–5 轮）
     │
G4 = 全部过门槛 → 公开榜提交（¥0）
```

**关键洞察**：三件零调用准备工作（早停、缓存固化、judge 级联）可以完全并行，且都不花 API 钱。它们的价值在于**把之后每一分钱的效率提高 3–5 倍**。因此"最快速度"的真实路径是：先把这三件做完（并行、零成本），再进入付费阶段，而不是立刻烧钱跑大样本。

## 7. 序贯早停的实现方案（三选一，需设计确认）

| 方案 | 统计有效性 | 实现复杂度 | 适合 |
|---|---|---|---|
| A. Wilson/Clopper-Pearson CI 早停 + 固定检查点 | 中（需预注册检查点，非 anytime-valid） | 低 | 最快落地，先跑起来 |
| B. mSPRT（mixture SPRT） | 高（anytime-valid p-value） | 中 | 假设检验型早停 |
| C. e-process / anytime-valid CI（Celeus） | 最高（严格覆盖，防 double-dipping） | 高 | 冲 SOTA 的严谨口径 |

推荐：先用 A 做零调用可复刻的夹具级早停模拟（把 R325/R331 的实测轨迹喂进去，看能省多少调用），再按数据决定是否上 C。无论哪种，**检查点、停止阈值、CI 宽度必须在跑之前预注册**，跑后不得调整——这是防止"偷看抬假阳性"的硬约束。

## 8. 诚实边界

- 本文是策略研究，**不是新的可证伪评测模块**，没有对应的覆盖率门禁（无代码改动）。
- 降本比例 80%/54–62%/70% 来自外部论文/工程报告，**未在本仓库实测**；落到 microglia 前必须用已提交轨迹回放验证。
- 不同 benchmark、不同 judge 口径的成功率不可直接相比（延续 R325–R332 的"同 harness 配对"原则）。
- "最低成本"不等于"零成本"：序贯早停降低的是评估调用，训练/蒸馏调用仍需单独计价。
- 所有付费阶段在触发前必须登记 P50 / 硬顶 / 停规则；`deepseek-v4-pro` 新付费调用继续冻结。

## 9. 图片

`figures/r333-cost-velocity-strategy.png`（三面板：成本杠杆乘法瀑布 + 序贯 vs 固定样本调用量 + 最低成本最快路径的累计成本带；0 模型调用 / CNY 0）。


## R334 更新 — 序贯早停从"待实现"转为"已实现"

COST-OPTIMIZATION.md 第 3 节杠杆 #1（序贯测试）与 #3（e-process）在 R334 已以三策略统一模块落地并零调用验证：wilson / msprt / eprocess 共用 `stopDecision` 接口、运行时 `strategy` 开关、确定性 `selectStopper`（无 LLM 控制面）。effect 轨迹 mSPRT 省 55%（夹具实测），验证了"早停是最大单一杠杆"的方向；80% 为外部论文数字，仍属参考、未在本仓复现。三件零调用准备已完成两件（早停 harness + 选择器），余下前缀固化/batch 与 judge 级联仍待做。总账不变（期望 ¥15–25 / 硬顶 ¥45，全杠杆接线后）。


## R335 更新 — G1 三件零调用准备全部完成

COST-OPTIMIZATION 第 3 节杠杆 #2（前缀缓存固化）、#4（judge 成本级联）、#5（batch/错峰）在 R335 以两个纯函数模块落地并零调用验证。judge：prefilter 0.75 + composite + toon，calls −95.83% / input −96.25% / output −90%，误判 8.33% 诚实计入。schedule：仅固定前缀走缓存命中价，batch+offpeak 两个 0.5 **不相乘**（factor 0.5，保守 −74.55%），`naiveStack` 开关构造 91.36% 反例说明为何不能把 headline 折扣连乘到 ~1%。至此三件准备（早停 harness + judge 级联 + 缓存固化）全部完成，G1 满足。总账不变（期望 ¥15–25 / 硬顶 ¥45）；最短下一步 P1 小样本 ¥1–3 / 硬顶 ¥6，付费前登记 P50/上限/停规则，`deepseek-v4-pro` 冻结。


R336 延伸：PreCoMem 预测式更新门（NeurIPS 2026）以零调用纯函数复刻，进一步巩固"记忆使用方式"维度的负效果缓解——检索可靠性门控避免在弥散检索上过度 CORRECT（省去不必要的记忆重写与后续 LLM 重判），PROFILE waiting room 避免过早承诺噪声假设而反复回滚。本轮 ¥0，不改总账（期望 ¥15–25 / 硬顶 ¥45）；最短下一步仍为 P1 小样本 ¥1–3 / 硬顶 ¥6。


R337 延伸：PI-LLM 主动干扰门（ICML 2025）以零调用纯函数复刻，把"同 key 版本竞争深度"这一负效果维度纳入可证伪门——insertion-bias 囤积判定（只插不更新/删除）与 compaction 恢复判据，直接支撑"少调用、少记忆重写"的降本方向（避免基于受污染旧值反复重判 LLM）。本轮 ¥0，不改总账（期望 ¥15–25 / 硬顶 ¥45）；最短下一步仍为 P1 小样本 ¥1–3 / 硬顶 ¥6。
