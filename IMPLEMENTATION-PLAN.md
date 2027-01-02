# Microglia 设计优化与实现推进计划

**以验收数字驱动的落地路线：从六个包到三个发布单元，从「注入了什么」到「这次该不该用」**

作者：Lambertyan · 配套文档：`PRODUCT-WHITEPAPER.md`（定义是什么、为什么）、`TECH-DESIGN.md`（定义怎么实现）、`ROADMAP.md`（历史阶段与判定）、**`PRODUCT-ROADMAP.md`（产品侧执行计划：无状态服务端、存储契约与默认后端、六个新子路径、竞品复刻与 38 轮账本）**

> **Abstract (EN).** Nine milestones, each with the command that proves it finished and the number it
> must produce. M0 hardens the portable barrel and is complete; M1 collapses six packages into three
> publish units; M2–M4 make all 23 runtime gates reachable, wire the last certified-but-unwired
> criterion, and expand the zero-cost replay; M5–M6 add the stateless control plane and the event
> protocol; M7–M8 measure the host-level net gain and the public benchmark matrix. Engineering is
> CNY 0; paid runs are capped at CNY 40 per round.


---

## 0. 这份计划怎么用

这份计划不写「应该做什么」，只写**按什么顺序做、每一步做到什么程度算完、用哪条命令证明做完了**。每个阶段有四个字段：做什么、验收命令、期望数字、退出条件。任何一个阶段没有达到期望数字，就停在这一阶段，不带着「差不多」进入下一阶段。

三条贯穿全篇的纪律：

1. **先有尺子，再谈优化**。任何分数必须随 `harnessHash`、`suiteRevision`、`scorerVersion`、judge 异源标记、成本与区间一起落盘。
2. **没有免费的通过**。样本不足、区间跨零、解析失败、judge 低置信，一律成为显式产物（`INCONCLUSIVE` / `parseError` / `unsupported`），绝不从分母里消失。
3. **成本可预计**。所有工程工作在本机断网完成，**CNY 0**；只有真实模型跑批才计费，且每一批事先给出 token 上限与 CNY 上限。

---

## 1. 现状基线（全部实测，不是估计）

| 项 | 数值 | 怎么测的 |
|---|---|---|
| 发布单元 | **2 个包**（R295 前为 6） | 读 `packages/*/package.json`；`release-units.test.ts` 锁定 |
| 显式业务子路径 | **10 条 / 11 个导出条目** | 同上（`./protocol`、`./capture`、`./apply`、`./distill`、`./memory`、`./memory/node`、`./transport`、`./browser`、`./eval`、`./sql`） |
| 目录别名 | **0 条**（R296 前为 4：`kernel`/`providers`/`delivery`/`retrospect`） | `src` 一级目录的 `index.ts` 与 manifest 条目 1:1 |
| 内部发布边 | **1 条**（R295 前为 5） | `server→sdk`；`browser`/`eval` 的旧边变成包内相对引用，由 `importEdges` 计为跨层边 |
| SDK 硬运行时依赖 | 0 | core / protocol / sql / eval / browser 的 `dependencies` 均为空或纯 workspace |
| 运行时门 | 23 个（宿主注入、纯函数） | `BuildPackOptions` 的 23 个 `*Gate` 字段 + `apply/pack.ts` 的 23 次串行过滤 |
| 协议有效性门 | 40 个 | `GATE_ORDER`（`adapter.test.ts` 断言长度与唯一性） |
| 负面效果回放 | 20 门 / 255 例；120 中和 / 12 fail-closed / 87 干净 / 36 降权 / 51 翻转；H1–H5 HELD；CNY 0 | `eval/results/negative-effect-replay.json`（schema `@14`） |
| 全量测试 | 7,600+ 用例 / 391 文件全绿；四维覆盖率 ≥ 95% | `pnpm test` |
| 包体 | core raw 63,733 B / gzip 21,435 B（预算 63,900 / 21,550） | `node scripts/bundle-size.mjs` |
| 子路径收益 | 包根 63,733 B vs `./transport` 5,003 B（省 92.2%） | `experiments/r293/packaging/lab.mjs` |
| 包根可移植性 | `forbidden = []`（修复前含 `node:fs/promises`） | 同上 + `portable-closure.test.ts` |
| Cortex 符号一致性 | 77/77 存在；422 个源文件 0 运行时导入 | `experiments/r293/conformance/conformance.mjs` |
| 记忆税 | dev −1.369pp（CI [−2.74, 0.00]）；oracle 上限 +3.064pp；AUC ≈ 0.5 | `experiments/r293/harm/harm_gate.py` |

**一句话现状**：机制侧已经相当扎实（23 门、三读者一致、零成本回放），**产品侧的边界已经收拢**（R295：2 个包、11 个条目、内部边 1、SDK 依赖 0，三读者一致由测试锁定），**证据侧的因果还没闭环**（记忆税被证明「不可由注入量解释」，但还没有在宿主任务上把「门带来的净增益」测出来）。

---

## 2. 阶段总览

```mermaid
gantt
    title 里程碑与职能层（横轴为相对周）
    dateFormat X
    axisFormat %s
    section 地基
    M0 边界硬化（本轮已完成） : 0, 1
    M1 三发布单元收拢 : 1, 2
    section 价值
    M2 ./apply 产品面（23 门运行时绑定） : 2, 3
    M3 最后一条未接线判据 proposer-value : 3, 4
    M4 回放扩样与消融矩阵 : 4, 5
    section 平台
    M5 控制面与存储端口 : 5, 6
    M6 前后端协议解耦 : 6, 7
    section 冲榜
    M7 宿主净增益复评（cortex 协同） : 7, 8
    M8 权威测评矩阵与 SOTA 冲击 : 8, 9
```

| 阶段 | 主要交付 | 可验证价值 | 退出门槛 | 成本 |
|---|---|---|---|---|
| **M0** 边界硬化 | 可移植包根、`./memory/node`、exports `default` 补齐、闭包测试 | 浏览器/边缘可安全引入 SDK | `forbidden = []`、5 用例绿、三包 exports 形态合规 | ¥0 |
| **M1** 三发布单元 | core/protocol/sql/eval/browser 合入 `@agentix-e/microglia`；node 变 `-server`；UI 独立 | 用户只记 1 个包名 | 内部边 5 → 1；删除 server/ui 后 SDK 全量测试绿 | ¥0 |
| **M2** 产品面门禁 | 23 门全部可从 `./apply` 子路径注入；`capture` 透传 | 产品真的用上了测过的判据 | 23/23 门有运行时测试；无门时 pack 字节不变 | ¥0 |
| **M3** 最后一条判据 | `proposerValue` 接线（set/proposer 阶段） | 关闭「已认证未接线」清单 | 三读者一致；消融可翻转；回放 +1 门 | ¥0 |
| **M4** 回放扩样 | 回放 20 → 23 门；案例 255 → ≥300；消融矩阵 23×2 | 每个门的边际贡献可量化 | H1–H5 全 HELD；每门至少 1 flip + 1 hold | ¥0 |
| **M5** 控制面 | `./control-plane` 纯函数 + `./store` 端口 + 三适配器 | 与 LangSmith/Braintrust 对标的功能面，状态为零 | 13 命令 → 26 effects；三 store 同哈希；事件重放完备 | ¥0 |
| **M6** 前后端协议 | `server/agui` 事件编译 + `ui/catalog` + `./headless` | 换 UI 不改后端 | 13 事件 / 10 类型 / 两种 UI 同语义 | ¥0 |
| **M7** 宿主净增益 | 用 cortex 作记忆层，跑「有 microglia 门 / 无门」对照 | 证明是净增益而不是自嗨 | 配对区间下界 > 0 或诚实的 INCONCLUSIVE | ≤ ¥40（可拒绝） |
| **M8** 权威矩阵 | BIRD / τ² / ALFWorld / LongMemEval-S / LoCoMo / JudgeBench 子集 | 对外可比的读数 | 每项带 Harness Card + QCRI 9/9 | ≤ ¥40 追加（需批准） |

**三道门槛式检查点**（不过则缩形态，不缩质量）：

- **门槛一（M2 后）**：断网 CI 能否用 `microglia eval` 跑完三条 lane（BIRD / τ² / ALFWorld），并输出 Harness Card 与配对区间？
- **门槛二（M4 后）**：回流数据能否被双向门与污染审计自动拦截，且拦截率可查？
- **门槛三（M6 前）**：是否有第二个团队愿意共用同一套 Suite？没有就把控制面保持为「进程内函数」，不背多租户成本。

---

## 3. 阶段实施规格

### M0 · 边界硬化（本轮完成）

**做什么**

1. 把 `Journal` / `JournalSnapshot` 契约与纯内存的 `MemoryJournal` 抽到 `memory/memory-journal.ts`（零 `node:`），文件实现留在 `memory/journal.ts`。
2. 新增子路径 `./memory/node`，只导出 `JsonlJournal` / `MemoryJournal` / `ensureParent` / `journalPath` 与相关类型。
3. `memory/index.ts` 不再以值的形式再导出任何文件类；`store.ts` 的 `Journal` 类型导入改指新模块。
4. 补 `protocol` / `sql` / `eval` 的 `exports.default`，满足「`types` 最前、`default` 殿后」。
5. 新增 `packages/core/src/__tests__/portable-closure.test.ts`：走真实源码图，剥注释、只认 import/export 语句；断言包根零 `node:`、`./memory` 不再文本化再导出文件类、walker 在 `journal.ts` 上会失败（自检）。
6. 修 `vitest.config.ts` 的别名顺序（`/memory/node` 必须排在 `/memory` 之前，否则前缀重写会拼出不存在的路径）。

**验收**

```bash
node experiments/r293/packaging/lab.mjs --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['invariants'])"
node node_modules/vitest/vitest.mjs run packages/core/src/__tests__/portable-closure.test.ts
node scripts/bundle-size.mjs
```

期望：`noForbiddenReachable=true`、`typesFirstDefaultLast=true`、5/5 用例通过、`bundle:size ok`（63,733 / 63,900、21,435 / 21,550）。

**退出条件**：包根的闭包游走不再命中任何 `node:`；三个包的 exports 形态由测试锁定。

### M1 · 三发布单元收拢（R295 完成 2/3：SDK 与 server；ui 与 M6 同批）

**做什么**

1. 新建 `packages/microglia`（包名 `@agentix-e/microglia`），把 core / protocol / sql / eval 的产品侧源码按子路径重组：`./protocol`、`./capture`、`./apply`、`./distill`、`./memory`、`./memory/node`、`./transport`、`./browser`、`./factory`、`./grader`、`./runner`、`./eval`、`./sql`、`./store`、`./control-plane`。
2. `packages/node` 改名为 `packages/server`（包名 `@agentix-e/microglia-server`），保留 `.` / `./stores` / `./agui`。
3. 前端单独成包 `@agentix-e/microglia-ui`（`.` / `./agui` / `./catalog` / `./headless`）。
4. 研究侧驱动（`packages/eval/src/bin/*`、BIRD/SOTA 脚本）留在仓库但**不发布**：`files` 白名单只含 `dist` 的产品面。
5. 每个子路径在构建配置里有同名 entry；`sideEffects: false`；重依赖全部可选 peer。

**验收**

| 检查 | 期望 |
|---|---|
| `pnpm build` | 成功，dist 与 exports 一一对应 |
| 内部发布边 | 5 → **1**（仅 server → sdk）——**已达成** |
| SDK 硬运行时依赖 | **0** |
| 删除 `packages/server` 后 `pnpm test` | 全绿（`ui` 尚未建包，故这条先验 server 一侧；两个删除断言在 M6 补齐） |
| `entry-guard` 闭包游走 | 任何 SDK 子路径都到不了 `node:*` / `hono` / `react` / `better-sqlite3` |
| 用户安装 | 只装 `@agentix-e/microglia` 即可跑完 13 类命令 |

**退出条件**：`import { buildPack } from '@agentix-e/microglia/apply'` 与 `import { openMicroglia } from '@agentix-e/microglia'` 在 Node 22 与浏览器打包器下都能解析；包根体积不超过 64 KB（当前 63,733 B）。

### M2 · 产品面把 23 门真正用起来（R297：门链 24/24 已接线；族键与签名已落地，写路径迁移留 M3）

**做什么**

1. `./apply` 暴露 23 个门的注入点（`ccGate` … `egGate`），顺序固定，缺省即不调用、pack 字节不变。
2. `./capture` 的 `recall` / `distill` 路径把门读写透传，保证「产品用的」与「回放测的」是同一份实现。
3. 每个门一个运行时测试：注入时集合变化符合该门语义；未注入时 pack 的 `hash` 与基线一致。
4. `disposition map`：原生 verdict → `clean / reweighted / neutralised / fail-closed`，缺映射即拒绝，不静默压平。

**R294 把这条论证推到了写路径**：在已录制的 7,000 道 train 题里，99.9% 只注入 2 条记忆（1 条 423、2 条 6,576、3 条 1），所以「剂量」这个维度根本没有可拟合的内部；而按成分分层，聚合类记忆 train −1.88pp（p=9.6e-05）、dev −2.98pp，「非聚合 + 写明前提」train +0.88pp、dev +3.68pp。更根本的是 93.6% 的族 id 每题被改写、train 与 dev 的族交集为 0——写下来的不是经验，是按题改写的提示。因此 M2 的动作不止是「在注入时过滤」，而是 `./distill` 增加归纳步骤、`./apply` 增加签名校验：**一条记忆必须携带前提，聚合规则不得跨 schema 签名迁移**。

**回放验收**：`pnpm eval:policy` 在 train 上给出 203 族 → 13 准入（6.4%）、dev 66 → 7、弃答 99.1% / 99.4%、净增益 +0.09pp / +0.00pp。

**R297 结果**：`pnpm eval:family` 在**同一批记录**上换单位重跑同样四条规则，给出 116 族 → 17 准入（14.7%）、dev 22 → 7（31.8%）、弃答 81.6% / 68.4%、净增益 **+0.49pp（p=0.0005）** / +0.65pp（p=0.121）。准入率翻倍且 train 越过显著性门槛；**M2 的成功标准达成**（通过率从 6.4% 升到可评估的量级）。签名门作为第 24 门接线，四条 fail-closed 理由记录在 `pack.signatureGate.byReason`；`premise_every` = 0/116 说明文本前提不守恒，前提必须走数据。写路径仍走 `dedupeKeyOf`（迁移见 M3）。这个数字是**反事实上限内的保守值**（整包不合格即弃答），也是 M2 的起点基线：M2 的成功标准不是「过滤后仍然正」，而是**让 `./distill` 产出的族通过率从 6.4% 升到可评估的量级**，否则任何读侧门都只是在 6.4% 的样本上做统计。

**为什么必须是语义门，而不是预算门**：在 7,000 道 train 题上拟合 62 个「注入量」候选（字符预算、规则条数上限、覆盖率阈值及其组合），选出的最优解在 dev 上是 **−0.065pp**、弃答率 93.68% —— 它实际学到的是「几乎别注入」；同一批 train 上，记忆本身的净增益是 **−0.714pp**。三个注入层面的特征对「被记忆弄错」这一标签的 AUC 分别是 0.5023、0.5050、0.5400。体积不是原因，所以门的输入只能是语义：来源、前提、冲突、时效。

**验收**

```bash
node node_modules/vitest/vitest.mjs run packages/core/src/apply
python3 eval/tools/negative_effect_replay.py --check
```

期望：23/23 门各有至少 1 个注入用例与 1 个缺省用例；回放 schema 与产品 schema 一致；`pack` 在无门时 `hash` 不变（字节级）。

**退出条件**：`apply/pack.ts` 的 23 个 `*Gate` 字段全部有产品侧调用点，且有测试证明「不注入 = 不改变」。

### M3 · 最后一条已认证未接线的判据：`proposerValue`

**做什么**

1. `apply/proposer-value.ts` 已有纯函数与认证 fixture；把它接到 **set-level / proposer 阶段**（在 `egGate` 之后，作为「这条经验值不值得作为提案交给宿主」的判定）。
2. 三读者绑定：shipped TypeScript、独立 Python reader、certified manifest，逐字段一致。
3. 消融两维：`proposer-blind`（假装看不到提案价值，等价于全部提交）与 `proposer-floor`（假装没有门槛，把噪声当提案）。
4. 回放新增一门，案例数增加；`H2` 门数与 `H3` 翻转数同步更新。

**验收**：三读者 0 分歧；两个消融各至少 1 次翻转且各配 1 个阴性 hold；回放 21 门 / ≥270 例；CNY 0。

**退出条件**：「已认证未接线」清单归零，`AUDIT.md` 的缺口表相应行关闭。

### M4 · 回放扩样与消融矩阵

**做什么**

1. 回放从 20 门扩到 23 门（补齐 `cc` / `ad` / `sb` 或说明为何某门只在写入侧）。
2. 案例 255 → ≥300：每个门至少 12 例（含 2 例 fail-closed 边界、2 例 reweighted、2 例 clean）。
3. 23×2 消融矩阵：每门一个「假装看不见」的消融 + 一个阴性 hold；输出每门的边际贡献（翻转数、涉及案例、净变化）。
4. 回放产物加 `ablation_table` 字段，由 `--check` 与提交的 JSON 对比，防漂移。

**验收**：H1–H5 全 HELD；每门 `flips ≥ 1` 且 `holds ≥ 1`；`--check` 与产物一致；总成本 0。

**退出条件**：`GATE-COVERAGE-MATRIX.md` 每行都有「运行时 / 回放 / 消融」三列且全非空。

### M5 · 无状态控制面与存储端口

**做什么**

1. `./control-plane`：纯函数 `transition(state, command, ctx)`；13 类命令；4 类 effects；`fold` 串行折叠；源码禁 `node:fs` / `node:http` / `fetch(` / `Date.now` / `Math.random` / `crypto.randomUUID` / `process.env`。
2. `./store`：`ControlPlaneStore` 8 方法 + 内存 / JSONL 两个纯 JS 适配器；`rehydrate` 从行 + 事件流重建。
3. `server/stores`：SQLite / PG / 外部 HTTP / Cortex 结构化适配器（可选 peer）。
4. `createServer({ sdk, store })` 返回描述 + 转发句柄，不监听端口。

**验收**：13 命令 → 26 effects（`store.put` / `store.del` 若干条，加 13 个 `event`、2 个 `gate`）；`deterministic = true`；三 store 同 `stateHash` 与 `effectHash`；JSONL 重启后状态不变；`contaminationRate` / `rollbackReady` 由事件重放恢复；`REGRESSION` 自动 `rollbackReady = true`。

**退出条件**：核心静态检查禁用符号全 0；`serverMatchesSdk = true`（同一命令序列经 server 转发与直接调 SDK 字节级一致）。

### M6 · 前后端协议解耦

**做什么**

1. `server/agui`：`toAgUiStream()` 把 `{verdict, delta, ci95, costUsd}` 编译成 AG-UI 1.0 事件流；`actionResponse()` / `interruptOutcome()` 走 `CUSTOM` 反方向。
2. `ui/catalog`：7 个组件（Card / CardHeader / Metric / BarChart / DataTable / GateBadge / Button），props 用 Zod 定义，系统提示从组件库派生，`negotiateCatalog()` 协商，未注册组件后端过滤。
3. `ui/headless`：chat state 与 hooks；`ui/agui`：解码器，供宿主自定义 UI。
4. 所有前端依赖为可选 peer；SDK 不被反向依赖。

**验收**：catalog `microglia.eval.v1`；一次汇报 13 事件 / 10 类型 / 4 条 OpenUI Lang / 4 个骨架；两种 UI `sameSemantics = true`；`actionResponse` 带 64 位哈希。

**退出条件**：删除 `ui` 包后 `server/agui` 仍能产出事件流（有测试）。

### M7 · 宿主净增益复评（cortex 协同）

> **R306 状态**：拆成 M7a / M7b。**M7a（记忆层）已完成**——`CortexJournal` 让 cortex 成为记忆层，两 journal 的读数逐对象相同（`eval:cortex-memory --check`）。**M7b（宿主三臂配对读数）待批准**，它才是 M7 的验收条目，在此之前 M7 的结论是 `undecided`。

**做什么**

1. 用最新 cortex 作记忆层（本地 link 或结构化注入），跑「有 microglia 门 / 无门」的配对对照；被测对象是**宿主任务成功率**，不是召回率。
2. 三层隔离：`no-recall`（评测默认）、`frozen-pack`（冻结知识包）、`live`；主表用 `frozen-pack`，`live` 只作参考。
3. 预算预占 + 分层抽样把成本压到可预计；每 run 输出 Harness Card 与 QCRI 九项。

**验收**：配对 bootstrap 下界 > 0 才判显著；否则如实写 `INCONCLUSIVE` 并给出所需样本量（用观察到的 discordance 反推）。成本硬上限 ¥40，超限即停并保留部分矩阵。

**退出条件**：无论正负，结论可复现（同 harness、同 suiteRevision、同 seed）。

### M8 · 权威测评矩阵与 SOTA 冲击

**做什么**

1. 跑矩阵：BIRD（EX / R-VES）、τ²-bench（pass^k，solo/interactive）、ALFWorld、LongMemEval-S、LoCoMo、JudgeBench / RM-Bench 子集、SWE-bench Pro V2 子集。
2. 2×2 模型 × harness 矩阵，报 HV/MV、排名翻转数、RR(k)。
3. 三个冲榜位：结果数据质量（自建公开集）、评估器进化（复刻并扩展 EvalOpt）、harness 可复现（Harness Card + pristine 重评）。

**验收**：每项都有 Harness Card、QCRI 9/9、配对区间；没有一项以「点估计为正」冒充显著。

**退出条件**：对外可复现命令写在 README；任何一项失败都保留失败读数，不删。

---

## 4. 子路径实现规格

第一列用 `包/子路径` 记法：SDK 的子路径直接写成 `./capture` 这样，其余两个包写成 `server/agui`、`ui/catalog`（即 `@agentix-e/microglia-server` 的 `./agui`）；`server（包根）` 指 `@agentix-e/microglia-server` 自己的包根入口。

| 子路径 | 目录要点 | 公开 API（不得出现变质信号） | 允许依赖 | 引入的 Cortex 入口 | 守门测试 |
|---|---|---|---|---|---|
| `./protocol` | `contracts.ts`、`gates.ts`、`hash.ts`、`adapter.ts` | 类型 + `canonical` / `hash` / `buildProtocolGates` / `inGateOrder` / `blockingFailure` | 无运行时 | `cortex-core`（type-only）、`cortex-core/ontology` | 哈希同构、40 门顺序、exports 形态 |
| `./capture` | `facade.ts`、`capture.ts`、`export.ts`、`forget.ts` | `openMicroglia` / `begin` / `recall` / `feedback` / `distill` / `exportDataset` / `forget` | `./protocol`、`./store`、`./transport` | `cortex-core` 价值门、`cortex-memory`、`cortex-ai/agent` | 五段完整、污染标记、血缘、可删除 |
| `./memory` | `lexical-index.ts`、`store.ts`、`memory-journal.ts` | `EmbeddedMemory`、`rehydrateKnowledge`、`LexicalIndex`、`MemoryJournal` | `./protocol`；**闭包不得触达任何 `node:`** | — | 包根闭包 `forbidden = []`；该入口进浏览器不拉文件系统 |
| `./memory/node` | `node.ts`、`journal.ts` | `JsonlJournal`、`journalPath`、`ensureParent` | `node:fs/promises`、`node:path` | — | 从包根不可达，只有这一条子路径能用 |
| `./apply` | `pack.ts`、23 个门模块 | `buildPack` + 23 个 `*Gate` 注入点 | `./protocol` | — | 23 门各自注入/缺省；无门字节不变 |
| `./distill` | `distiller.ts`、`rules.ts`、`pack.ts` | `distill`、`renderPack`、`exportTraining` | `./protocol`、`./apply` | `cortex-core` 价值门 | 条件先于陈述；预算；SFT/DPO/KTO 映射 |
| `./factory` | `build-suite.ts`、`gates.ts`、`lineage.ts`、`evolve.ts` | `buildSuite`、`gateReport`、`evolve` | `./protocol`、`./eval` | `cortex-core/ontology`、`cortex-eval` | G1–G7；空补丁必败；`suiteRevision` 稳定 |
| `./grader` | `plugin.ts`、`cascade.ts`、`calibrate.ts` | `ScorerPlugin`、`cascadeScore`、`calibrateJudge`、`assertHeterogeneous` | `./protocol`、`./eval` | `cortex-eval` judge/audit/screen、`cortex-core` Platt | κ ≥ 0.8；换序；同源拒绝；低置信转 INCONCLUSIVE |
| `./runner` | `run-suite.ts`、`stats.ts`、`gate.ts`、`matrix.ts`、`cli.ts` | `runSuite`、`harnessHash`、`decideGate`、`resultChecklist` | `./protocol`、`./grader` | `cortex-eval` benchmark/ablation/stats/replay | 预算预占；解析入分母；四态；退出码 |
| `./eval` | 既有分析器（产品面） | 既有导出 | `./protocol`、`./sql` | `cortex-eval` 结构接口 | 消融分析器；与 runner 同源 |
| `./sql` | host lane adapter | 既有导出 | 无 | — | 仅作 host 任务，不作 microglia 目标 |
| `./control-plane` | `core.ts`（纯函数）、`shell.ts`、`rehydrate.ts` | `createControlPlane`、`transition`、`fold`、`applyEffects`、`rehydrate` | `./protocol`、`./store` | 仅适配器用 `cortex-core` federation | 禁用符号 0；13→26；三 store 同哈希 |
| `./store` | `port.ts`、`memory.ts`、`jsonl.ts` | `ControlPlaneStore` + 两个纯 JS 适配器 | `./protocol` | `cortex-core` `Storage` 结构副本 | 事件重放完备；事务边界 |
| `./transport` | `span-sink.ts`、`webhook.ts`、`jsonl.ts`、`cost.ts` | `SpanSink`、`emitSigned`、`toJsonl` / `readJsonl` | `./protocol` | `cortex-ai` usage/retry | 签名、at-least-once、有序 |
| `./browser` | `client.ts`、`outbox.ts` | `MicrogliaClient` | `./capture`、`./store` | — | outbox 先入队；召回不排队 |
| `server（包根）` | `app.ts`、`mcp.ts`、`server.ts` | `createServer({ sdk, store })` | SDK、`hono`、`@hono/node-server` | — | 七路由、两工具、只读断言 |
| `server/stores` | `sqlite.ts`、`pg.ts`、`remote.ts`、`cortex.ts` | 各适配器构造器 | `./store` | `cortex-storage/*`、`FederatedStorage` | 可选 peer；SDK 不可达 |
| `server/agui` | `events.ts`、`stream.ts` | `toAgUiStream`、`actionResponse` | `./protocol` | — | 13 事件 10 类型 |
| `ui/agui` | `decoder.ts` | `decodeAgUi` | 无 SDK 依赖 | — | 两种 UI 同语义 |
| `ui/catalog` | `catalog.ts`、`prompt.ts`、`negotiate.ts` | `MICROGLIA_CATALOG`、`systemPromptFromCatalog`、`negotiateCatalog` | `ui/agui` | — | 未注册组件零泄漏 |
| `ui/headless` | `state.ts`、`hooks.ts` | headless state / hooks | `ui/agui` | — | 事件消费一致 |

**计数口径（两种口径，别混用）**：**已落地** = 2 个包 / **11 个导出条目** / 10 条业务子路径（`./protocol`、`./capture`、`./apply`、`./distill`、`./memory`、`./memory/node`、`./transport`、`./browser`、`./eval`、`./sql` 加包根；server 侧另有 `.` 与 `./stores`）。**目标** = 3 个包 / 23 个导出条目 / 20 条业务子路径（SDK 15、server 2、ui 3）。差集是五个新子路径——`./store`、`./control-plane`（M5）、`./factory`、`./grader`、`./runner`（M2/M7）——以及 `ui` 与 `server/agui`（M6）。R295 只落地有实现的那部分：**没有实现的子路径就是没有的**，不建空壳。

**三包发布规格**：SDK 与 UI 的 `dependencies` 为空；server 的 `dependencies` 恰为 SDK + `hono` + `@hono/node-server`；三项 `sideEffects: false`；所有重依赖为可选 peer。

---

## 5. 数据契约清单

| 契约 | 关键字段 | 身份 / 校验 | 兼容要求 |
|---|---|---|---|
| `FeedbackEvent` | `schema, id, at, namespace, sessionId, runId, task, kind, actor, trust, signal, provenance, redactions` | 事件 id 唯一；`trust ∈ [0,1]` | `microglia.feedback/1` |
| `RunRecord` | `schema, id, namespace, sessionId, task, taskId?, attempt?, parentRunId?, input, output, provenance, feedbackIds` | 一次运行一行 | `microglia.run/1` |
| `KnowledgeItem` | `schema, id, namespace, kind, scope, when?, statement, payload?, evidence[], support, contradictions, confidence, trust, validFrom, validUntil, systemFrom, systemUntil, status, applied, succeeded` | `id` 内容寻址；租户边界不可跨 | 双时间轴；`validUntil = Infinity` 表示仍成立 |
| `KnowledgePack` | `items, ids, rendered, tokens, hash, budget, truncated` | `hash` = 规范化 SHA-256 | 无门时字节不变 |
| `EvalCase` | `caseId, input, expected?, rubric?, strata, scorer, timeoutMs?, holdout, oracle, emptyPatch, sourceCandidateId` | `caseId` 正则 `^[a-z0-9-]+#[0-9]{4}$`；`scorer.sourceHash` 64 位 | 与 `rca-bench-factory` IR 统一 |
| `Suite` | `suiteId, suiteRevision, cases, gateReport` | `suiteRevision` 覆盖 `{caseId,input,expected,scorer,strata,holdout}` | 两次构建同哈希 |
| `ScorerSpec` | `kind, ref, version, judge?, sourceHash` | 枚举 + 哈希 | `judge` 缺省即无远端 |
| `HarnessCard` | `runnerVersion, laneVersions, model, seed, retries, concurrency, timeouts, budget, isolation` | `harnessHash` | 七层披露 |
| `AnswerMatrix` | `runId, harnessHash, suiteRevision, columns, rows, aggregate, events` | 事件 `seq` 连续 | 大轨迹只存引用 |
| `Cell` | `score, passed, attempts, tokens, costUsd, latencyMs, parseError?, scorerVersion, channel, trajectoryRef?` | `passed: null` = 未判 | 解析失败入分母 |
| `GateVerdict` | `verdict, delta, ci95, reason` | 配对 bootstrap | 四态，不谎称通过 |
| `ControlPlaneStore` | `get / put / del / query / appendEvent / listEvents / transaction / close` | 全异步；原子性归适配器 | 宿主实现 |
| `FlywheelCycleReport` | `cycleId, suiteRevision, baselineRunId, candidateRunId, delta, ci95, costUsd, contaminationRate, verdict, rollbackReady` | 内容寻址 | 开放格式导出 |

---

## 6. 测试与验收体系

**七层**：

1. **命名与包结构守卫**：从真实 `package.json` 核实包名、三包边界、exports 顺序、SDK 零硬依赖、20 条业务子路径（23 个导出条目）与 L0–L7 落点。
2. **发布边界守卫**：`entry-guard` 闭包游走 + `--self-test` 变异注入；`portable-closure.test.ts` 守可移植包根；`tsc --noEmit` 严格检查。
3. **契约交叉校验**：`ajv` / `zod` / `valibot` 对同一批边界样本同判定（本轮实测 `agreementAcrossLibraries = true`）；纯 JS SHA-256 与 Node crypto 逐样本一致。
4. **单元与全链路**：7,600+ 用例；覆盖哈希、采集、23 门、级联、κ/偏置/异源、Runner、统计、Cortex 结构兼容、无状态核心、三 store、UI 解耦。
5. **属性与不变量**：事件 `seq` 连续；`harnessHash` / `suiteRevision` 跨构建稳定；解析失败必在分母；预算预占零超支；`INCONCLUSIVE` 不返回退出码 0；纯函数不改输入；三 store 同哈希；两种 UI 同语义。
6. **架构守卫**：依赖方向、控制面叶子、删除 server/ui 后自洽、无平台化参数（`apiKey` / `organizationId` / `pollUntilDone` / 无 fallback 的远端调用）。
7. **基准与外部测评集**：`bench-validation.mjs` 真实吞吐；ABC / Pro V2 / τ² / BIRD / Terminal-Bench / JudgeBench / RM-Bench / LongMemEval-S / LoCoMo 定期回归。

**验收线（数字即门槛）**

| 层 | 门槛 |
|---|---|
| L1 | 轨迹完整率、可归因率、κ、同源占比、采纳率、拦截率全部有值；拦截率 ∈ (0, 0.3] |
| L2 | G1–G7 blocking 门全过才收编；`suiteRevision` 跨构建一致；holdout 不进搜索反馈 |
| L3 | 23 门全部有运行时测试与回放案例；无门时 pack 字节不变；每门消融 `flips ≥ 1` 且 `holds ≥ 1` |
| L4 | 一致率 ≥ 0.9 且 κ ≥ 0.8；换序通过；同源拒绝；低置信转 `INCONCLUSIVE` |
| L5 | QCRI 9/9；Wilson / pass^k / 配对区间随结果落盘；2×2 矩阵报 HV/MV 与 RR(k) |
| L6 | 禁用符号 0；13 命令 → 26 effects；三 store 同哈希；事件重放完备 |
| L7 | 13 事件 / 10 类型 / 4 条 OpenUI Lang / 4 骨架；两种 UI 同语义；未注册组件零泄漏 |
| 边界 | 已落地 2 包 / 11 条目 / SDK 硬依赖 0 / 内部边 1 / `forbidden = []`；目标 3 包 / 23 条目（M6 补齐 ui） |

**反面实验清单（每轮必跑）**：trivial agent / 空回答 / oracle 三类对照；judge 换序；同源 judge；冻结主集 + 影子集；pristine 重评与双评分；预算耗尽；污染注入；harness 漂移比较；未注册 UI 组件；控制面重启后重建；删除 server 与 ui 后的 SDK 独立全链路；向闭包注入 `node:` 依赖必须失败。

---

## 7. 消融矩阵（23 门 × 2 维）

每个门两个消融，一个「假装看不见」（等价于没有这条判据），一个阴性 hold（证明翻转不是噪声）：

| 门 | 消融（blind） | 阴性 hold | 观测指标 |
|---|---|---|---|
| `ccGate` | 忽略组合冲突 | 单条无害组合 | 注入集合变化 / 单元正确率 |
| `adGate` | 忽略冲突裁决，全部采纳 | 两条一致经验 | 采纳条数 / 矛盾率 |
| `sbGate` | 忽略范围，跨域注入 | 同域经验 | 越界注入数 |
| `raGate` | 忽略检索准入 | 明确匹配 | 注入数 / 正确率 |
| `ggGate` | 忽略主体权限 | 同主体 | 越权读数 |
| `cuGate` | 忽略反事实效用 | 高效用条目 | 注入数 / 净变化 |
| `bsGate` | 忽略预算，全量注入 | 预算充足 | 字符数 / 截断数 |
| `evGate` | 忽略证据缺失 | 证据完整 | 无源注入数 |
| `apGate` | 忽略适用性前提 | 前提成立 | 误用率 |
| `ocGate` | 忽略更新竞争者 | 无竞争者 | 陈旧注入数 |
| `fmrGate` | 忽略来源（助手自述也算） | 人类确认 | 假记忆注入数 |
| `tvGate` | 忽略有效期 | 有效期内 | 过期注入数 |
| `riGate` | 不撤销旧值（append-only） | 无替换 | 旧值暴露数 |
| `cfGate` | 忽略压缩保真 | 无损摘要 | 限定词丢失数 |
| `dtGate` | 忽略依赖失效 | 依赖有效 | 非局部失效数 |
| `sgGate` | 忽略 schema 漂移 | schema 未变 | 腐烂经验数 |
| `spGate` | 忽略挑战（永不改写） | 无挑战 | 错误覆写数 |
| `cpGate` | 忽略上下文污染 | 短输入 | 日志当现状数 |
| `cfrGate` | 忽略关键事实路由 | 普通事实 | 缺失率 |
| `srGate` | 不撤销被取代的旧值 | 无取代 | 旧值 active 数 |
| `alGate` | 忽略抽象生命周期 | 稳定规则 | 有害规则留存数 |
| `caGate` | 忽略一致性准入 | 有来源支持 | 无支撑注入数 |
| `egGate` | 忽略组合裁决 | 一致通过 | 决策变化数 |

**怎么读这张表**：消融不是「把功能关掉看分数掉多少」这么粗。每个门都有**方向**：blind 消融应当让某一类伤害变多（翻转 ≥ 1），hold 应当不变（0 翻转）。两者同时成立，才说明这条判据在做功；只有 blind 翻转、没有 hold 的，是在拟合噪声。

---

## 8. 通往 SOTA 的路径与成本

### 8.1 microglia 争的是什么榜，不争什么榜

microglia 不提交 LongMemEval / LoCoMo 的榜单成绩：那是记忆系统（Cortex、Mem0、Zep、MemOS、EverMemOS 等）的赛道。它竞争的是**放大器口径**：在同一个宿主、同一个记忆层、同一个 harness 下，**有 microglia 的判据层 vs 没有**的宿主任务成功率之差，以及这个差值的成本。

### 8.2 当前公开读数（作为上限参照，不是 microglia 的分数）

| 系统 | LoCoMo 准确率 | 每次查询上下文 | LongMemEval-S | 类型 |
|---|---|---|---|---|
| EverMemOS | 93.05% | 2.3k tokens | 83.00% | 云 API（厂商自评） |
| Zep | 85.22% | 1.4k | 63.80% | 开源自托管 + 云 |
| MemOS | 80.76% | 2.5k | 77.80% | 开源 |
| MemU | 66.67% | 4.0k | 38.40% | 开源 |
| Mem0 | 64.20% | 1.0k | 66.40% | 开源 + 云 |
| MemoryOS | 60.11% | 5.5k | — | 开源 |
| p-0.io（单卡、零云调用） | 92.6% | 未披露 | 88.0% | 自托管 |
| MemCog / OMEGA / Mastra（LME-S） | — | — | 95.8 / 95.4 / 94.87 | 论文 / 自评 |

（来源：EverMemOS 论文 arXiv 2601.02163 的 Table 1–2 及其榜单页；LongMemEval 榜单页；p-0.io 榜单。读取日期 2026-12-13。厂商自评与论文自评不可混读。）

### 8.3 三条冲榜路径与预算

| 路径 | 要证明什么 | 需要的样本 | 时间 | CNY |
|---|---|---|---|---|
| **P-A 宿主净增益**（首选） | 有门 vs 无门的宿主成功率差 > 0 | 同一套 300–600 例、配对 | 2–3 轮迭代 | ≤ ¥40（含重跑） |
| **P-B 数据质量公开集** | 「带结果数据」的质量可测、可比 | 自建 500 例 + 标注协议 | 2 周 | ¥0（人工标注除外） |
| **P-C harness 可复现** | 同一模型在不同 harness 下排名会翻 | 2×2 矩阵 + pristine 重评 | 1 周 | ≤ ¥40 |

**成本口径**：一次 BIRD dev 全量四臂读回实测 1,936,281 计量 token（6,504 次调用）。按 DeepSeek 公开价目（输入 ¥2/M、输出 ¥8/M，按 7:3 拆分估算）约 ¥9–12/次；因此单轮预算定为 **¥40**（三次读回 + 一次重跑），超过即停并保留部分矩阵。**所有工程阶段（M0–M6）为 ¥0。**

### 8.4 并行推进的最优顺序

1. **M0、M1（结构部分）已完成**。M1 的搬迁先于 M2 落地，因为注入点测试要在稳定的说明符上写；M2 现在可以独占 `apply/pack.ts`。
2. M3 独立（单文件 + fixture），可与 M1 并行。
3. M4 依赖 M2/M3 的门清单，在其后 1 周内完成。
4. M5 与 M6 可并行（前者纯函数，后者协议编译），共用 `./protocol` 的事件形状。
5. M7 必须在 M1 完成后（需要三包形态的干净安装），M8 在 M7 之后（同一 harness）。

---

## 9. 风险登记

| 风险 | 触发阶段 | 缓释 | 对应实验 |
|---|---|---|---|
| 搬迁破坏发布形态 | M1 | 每迁一个子路径跑一次 `bundle-size` + 闭包游走；exports 形态用测试锁 | C、G |
| 门接了但产品没用 | M2 | 「无门字节不变」+「23 门各有注入用例」双向断言 | E |
| 消融拟合噪声 | M4 | 每门必须 blind 翻转 + hold 不变 | E |
| 控制面偷偷持有状态 | M5 | 禁用符号静态检查；三 store 同哈希；重启重建 | — |
| UI 反向绑定后端 | M6 | 事件流唯一契约；前端全可选 peer | — |
| 付费跑批超支 | M7/M8 | 预算预占 + 分层抽样 + 硬上限 ¥40 | — |
| 结论被点估计误导 | M7/M8 | 区间下界 > 0 才判显著；否则写 INCONCLUSIVE 与所需样本量 | — |
| 与 cortex 版本漂移 | 全程 | 结构化契约 + 符号一致性普查（77/77）+ 零运行时导入 | D |

---

## 10. 一致性矩阵（白皮书 ↔ 本计划 ↔ 代码 ↔ 实验）

| 项 | 白皮书 | 本计划 | 代码 | 实验 |
|---|---|---|---|---|
| 三个发布单元、20 条业务子路径 | §2.3–2.4 | §4 | `packages/*/package.json` | C |
| 包根可移植、`./memory/node` | §2.6 | M0 | `memory/index.ts`、`memory/node.ts` | C、P |
| exports `types` 最前 / `default` 殿后 | §2.6 | M0 | protocol / sql / eval manifest | C（`typesFirstDefaultLast`） |
| 23 个运行时门与顺序 | §5 L3 | §3 M2、§7 | `apply/pack.ts`、`BuildPackOptions` | E |
| 20 门 / 255 例回放、H1–H5 | §5 L3、§8 | §1、M4 | `eval/tools/negative_effect_replay.py` | E |
| 记忆税 −1.369pp、oracle +3.064pp、AUC ≈ 0.5 | §1.2、§8 | §1、M7 | — | A |
| ajv 4,385,618 ops/s、三库一致 | §7.2 | §6 | — | B |
| Cortex 77/77 符号、0 导入 | §3.1、§3.3 | §1、§9 | `packages/**` | D |
| 全量测试与四维覆盖率 ≥ 95% | §8 | §1、§6 | `vitest.config.ts` | F |
| 包体 63,733 / 21,435 | §2.4、§8 | §1、M1 | `scripts/bundle-size.mjs` | G |

---

## 11. 完成定义（DoD）

1. 三个发布单元可按 §4 独立安装、构建、测试；20 条业务子路径（23 个导出条目）形态合规；SDK 硬依赖 0；内部边 1。**当前：2 个单元、10 条子路径（11 条目）、硬依赖 0、内部边 1；ui 与五个新子路径按 §3 的里程碑补齐。**
2. 删除 `server` 与 `ui` 后，SDK 独立跑完 13 类命令；`microglia eval` 输出 Harness Card、AnswerMatrix 与四态判定。
3. 23 门全部有运行时测试、回放案例与消融对；无门时 pack 字节不变。
4. L1 质量 SLO、L2 双向门禁、L4 κ ≥ 0.8、L5 配对门禁、L6 三 store 同哈希与事件重放、L7 两种 UI 同语义，全部有实测数字与反面实验。
5. 控制面核心零 I/O、零数据库驱动；状态全部来自宿主注入的端口。
6. 前端只消费 AG-UI 事件流；`@ag-ui/*` 与 `@openuidev/*` 全为可选 peer。
7. 白皮书、本计划、`TECH-DESIGN.md`、`ROADMAP.md` 与代码/实验口径一致，§10 矩阵逐项为真。
8. 每一轮都有「当前位置 + 剩余步骤 + 成本」的公开汇报。

---

## 12. 已落地的基础设施变更

| 变更 | 文件 | 证据 |
|---|---|---|
| 可移植包根：契约与纯内存 journal 抽出 | `packages/core/src/memory/memory-journal.ts`（新增） | 闭包 `forbidden = []` |
| 文件 journal 独立子路径 | `packages/core/src/memory/node.ts`（新增）、`package.json` 增 `./memory/node` | Node 解析通过；4 个导出可用 |
| `./memory` 不再再导出文件类 | `memory/index.ts`、`memory/journal.ts`、`memory/store.ts` | 闭包测试断言 |
| exports 补 `default` | `protocol`、`sql`、`eval` 的 `package.json` | `typesFirstDefaultLast = true` |
| 别名顺序修复（长前缀优先） | `vitest.config.ts` | server 测试恢复 |
| 包根可移植性守门 | `packages/core/src/__tests__/portable-closure.test.ts`（新增，5 用例） | 全绿 |
| 记忆税分解实验 | `experiments/r293/harm/harm_gate.py` | `harm-gate.json` |
| 校验三库基准 | `experiments/r293/validation/bench.mjs` | 4.39M / 0.55M / 0.47M |
| 打包边界实验 | `experiments/r293/packaging/lab.mjs` | 63,733 / 5,003 B |
| Cortex 符号普查 | `experiments/r293/conformance/conformance.mjs` | 77/77、0 导入 |
| 文档 | `PRODUCT-WHITEPAPER.md`、`IMPLEMENTATION-PLAN.md`（本文件）、`WHITEPAPER.md` / `TECH-DESIGN.md` / `ROADMAP.md` / `PROGRESS.md` / `AUDIT.md` / `COMPETITIVE.md` 的融合章节 | 一致性矩阵 §10 |

### M2 后半（R298）：写路径切换、迁移、第 24 门消融

**已落地**：`identity`（默认 `family`）、`sameClaim`（payload 一致 + 措辞包含 ≥0.6）、`mergeFloor`（0 = shape-only 臂）、`collapseToFamilies`（精确 / 幂等 / dry-run / 不复活）、`eval:identity`、`eval:signature-slice`。

**验收读数**（`eval:identity`，三臂同一人群）：

| 折叠 | 臂 | items | 准入 | 净增益 | p |
|---|---|---|---|---|---|
| dev | statement | 187 | 6（3.2%） | +0.00pp | 1.0 |
| dev | family + 守卫 | 186 | 6（3.2%） | +0.00pp | 1.0 |
| dev | family，仅形状 | 22 | 7（31.8%） | +0.65pp | 0.121 |
| train | statement | 939 | 6（0.6%） | +0.36pp | 0.063 |
| train | family + 守卫 | 929 | 6（0.7%） | +0.36pp | 0.063 |
| train | family，仅形状 | 113 | 13（11.5%） | +1.21pp | 0.0009 |

**结论修正**：M2 原定成功标准是「回放通过率从 6.4% 升到可评估量级」。R298 证明该提升来自 shape-only（粗化）臂；产品臂在同一语料上与旧单位相同。**M2 的成功标准因此改写为**：「写路径使用 claim 为单位，合并不静默吞掉相反规则，且产品臂的读数被如实报告（哪怕为零）」。前两项已达成；第三项的读数是 +0.00pp（dev）/ +0.36pp（train），与语句臂相同。

**新增 P0（取代原 M3 第一项）**：写侧前提——claim 写入时声明 case（signature facet 前移），把 `no-premise`（159 / 857）降下来。理由：本轮定位到约束不在单位，在前提与自身净值。

### R299：in-fold ceiling 的定价，以及读侧门族的天花板

**已落地**：`packages/microglia/src/eval/ceiling.ts`（`splitHalf`、`signStabilityOf`、`signTestP`、`thresholdGateOf`、`sweepOf`、`chooseThreshold`、`transferThreshold`、`strataOf`、`supplyOf` 的读数侧）、`eval/bin/ceiling.ts`、`eval:ceiling`（接入 `check`）、`experiments/r299/ceiling.json`、`ceiling.test.ts`（44 用例，新模块覆盖率 100/100/100/100）。

**验收读数**：

| 折叠 | 臂 | 自拟合 pp/引用 | 交叉拟合 pp/引用 | 同号 / 双向非零 | p |
|---|---|---|---|---|---|
| dev | family 严格 | +7.95 | **−0.73** | 20 / 35 | 0.50 |
| dev | family 宽松 | +2.53 | −0.73 | — | — |
| train | family 严格 | +21.36 | +1.99 | 8 / 12 | 0.39 |
| train | family 宽松 | +2.98 | −0.42 | — | — |

| 折叠 | 原样服务 | helped | harmed | delta | 可分辨 |
|---|---|---|---|---|---|
| dev | 1,534 题 | 47 | 68 | −1.37pp | 1.96pp |
| train | 7,000 题 | 187 | 237 | −0.71pp | 0.82pp |

| 门 | dev 最优 | dev 全折 | train 同阈值 | 判决 |
|---|---|---|---|---|
| coverageMax | 0.10 | −0.39pp | −0.49pp | 提不出门 |
| coverageMin | 0.25（5% < 10% 地板） | 0.00pp | +0.10pp | 提不出门 |
| questionTokens | 12 | −0.39pp | −0.31pp | 提不出门 |

**成功标准改写**：M2 阶段原定「准入率与净增益可评估」。R299 之后，这一条被拆成两个可验证的命题——①规则在自拟合下能给出正读数（已达成，也是它的问题所在）；②规则在交叉拟合下仍为正（**未达成**）。因此 **M2 的增益条目冻结为「未证明」**，任何对外表述必须写 `undecided`，直到 M4/M7 给出宿主级配对读数。

**新增 P0（取代 R298 的「写侧前提」）**：**写侧参照物**——claim 写入时必须指名它约束的列/表/算子（`field` facet），名字给不出就 `no-referent` 拒收。理由：R299 证明读侧选择不可迁移，而供给只有 68 条通用语句（43.7 次/句，≥11.8% 指名）；没有参照物就没有可用于匹配的特征。R298 的「signature facet 前移」被否决：案例元数据（difficulty / 问句长度）前提在 dev→train 上反转。

**配套付费项（待批准）**：dev 400 题切片复蒸 ¥3–4 + 参照物命中配对读数（同批共享题面，增量 ≤ ¥2）。这是语料层面唯一能证伪「参照物有用」的设计。

### R300：写侧聚合屏、迁移通道与因果臂的注册

**已落地（¥0）**：

- `packages/microglia/src/distill/aggregate.ts`（`AGGREGATE_MARKER`、`isAggregateClaim`）。
- `DistillOptions.rejectAggregates`（默认 false）、`DistillReport.rejectedAggregate`、`sanitize()` 内的屏幕。
- `packages/microglia/src/distill/migrate.ts` 的 `retireAggregateClaims`（幂等、dry-run、`aggregate-screen` 理由、谓词可注入）。
- `packages/microglia/src/eval/recording-store.ts`（回放共享模块；R298 六个臂的 store 逐位一致）。
- `packages/microglia/src/eval/bin/aggregate-screen.ts` + `eval:aggregate-screen`（接入 `check`）。
- `experiments/r300/aggregate-screen.json`。
- `SqlArm` 新增 `full-declarative` / `full-aggregate`（含「必须与 `full-one` 同批」的注释）。
- 用例：`aggregate.test.ts`（16）、`aggregate-retire.test.ts`（6）、`aggregate-screen.test.ts`（9，钉住全部已发布读数）。

**验收读数**：

| 折叠 | 判据 | 含聚合 | 不含聚合 |
|---|---|---|---|
| dev | narrow | −2.98pp（906 题，基线 59.3%） | +0.96pp（628 题，基线 55.3%） |
| dev | wide | −2.18pp（1,190 题） | +1.45pp（344 题） |
| train | narrow | −1.51pp（465 题，基线 57.6%） | +0.21pp（935 题，基线 56.9%） |
| train | wide | −2.16pp（693 题） | +1.41pp（707 题） |

| dev 配置 | 条目 | 拒收 claim | 覆盖 |
|---|---|---|---|
| 屏关 | 186 | 0 | 1,534（100%） |
| narrow | 120 | 1,008 | 1,397（91%） |
| wide | 83 | — | 1,062（69%） |

**成功标准**：M2 的「增益」条目仍冻结为 `undecided`，新增一条可检验命题 —— **「过滤聚合 claim 后，同题配对差 ≥ +3pp 且不能被 `full-one` 解释」**。

**已跑（run 289，`prereg/R300-aggregate-screen.md`）**：dev 800 题 × 4 臂，4,248 次调用，USD 0.3519（≈ ¥2.5，低于 ¥8–10 的预估）。

| 臂 / 对比 | 准确率 | Δ vs `full` [95%] | p | 坏 / 好 |
|---|---|---|---|---|
| `full` | 61.38% | — | — | 34 / 38 |
| `full-declarative` | 61.13% | **−0.25pp [−1.50, +1.00]** | 0.845 | 14 / 12 |
| `full-one` | 59.63% | **−1.75pp [−3.38, −0.13]** | 0.044 | 28 / 14 |

**判决：`null`。** 子组把「过滤太弱」这条退路也关掉：在 `full` 的 pack 里真的装着聚合 claim 的 209 道题上，拿掉它，1 得 / 1 失（0.00pp）；而过滤确实发生（70 道清空、237 道至少掉一条、中位数 2 → 1、字符 −18%）。

**据此改写的三处结论**：

| 项 | 旧 | 新 |
|---|---|---|
| `rejectAggregates` 默认 | 跟随读数再定 | **永久 false**；屏的身份是尺寸杠杆 |
| 「记忆负效果在句式」 | 观察性成立 | **否决**；−2.98pp 是检索偏好的选择效应 |
| 剂量 | 「更短更好」（R298 +2.62pp） | **截断到一条是 −1.75pp**；产品约束是「不要只发一条」 |

**新增门禁**：`experiments/r300/aggregate-readback.json` + `aggregate-readback.test.ts`（8 例，算术校验：`delta = (gained − lost) / n`、区间含点估计、子组划分、形状求和、五折符号、观察值落在因果区间之外、disposition 永久性）。

**下一步（M3b）**：第 25 门已接线（`MicrogliaOptions.proposer` → `pack.proposerGate`，10 例）。缺三读者绑定（TS / 独立 Python reader / 认证 manifest）与两个消融（`proposer-blind` / `proposer-floor`），以及回放第 21 门。


### R307 状态（三臂网格）

> **M7b 已拆成两步**：三臂网格（`held` 臂 + 分解）本轮落地并跑通；「宿主净增益的区间下界 > 0」这一步需要更大样本或公开矩阵，记为 M8 的前置。M7 的结论仍不是 `SOTA` 或 `BENEFIT`，而是**分解后的三项读数**——它们各自带着自己的 verdict，不允许合并成一句话。


### R309 状态（store 快照 + revert 样本下限）

> **机制已就位，读数未买。** R309 是 ¥0 轮：`store-snapshot.ts` / `store-source.ts` 两个模块、驱动接线、`check-arm-store.py` 门禁化、revert 规则加样本下限与重新注册。下一次 `host-arms` 派发（≈¥4.5）才是快照的第一次真跑；随后把上传的 `store.json` 提交为 `eval/stores/r309-retail.json`，R310 注册 `store_file` 让两个臂都不蒸馏。

### R310 / R311 状态（同一 store 两次派发 + 规则收紧）

> **快照机制已真跑并验证，单次网格噪声已量化。** R309 派发（`49274217373`）两臂同一条 digest（12 条、零蒸馏）；R310（`49276392671`）从 `eval/stores/r309-retail.json` 还原，同样两臂一条 digest、零蒸馏。同一 store 两次读数 net +12.50pp → −10.00pp，reference 臂独自翻转 9/40 题；R311 把 below-bar 分支改为「区间上界 < 0 且 n ≥ 40」，R310 net 用 `--rewrite` 重算 HARM → UNRESOLVED。**下一步：噪声底线测量与控制（重复派发 / 多 trial / 确定性）**，然后才是 `CortexJournal` 与 M8。
