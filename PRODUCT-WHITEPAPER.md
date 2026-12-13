# Microglia 产品白皮书

**面向数据飞轮的经验记忆放大器：从用户部署视角定义产品、子包与契约**

作者：Lambertyan · 仓库：`AgentiX-E/microglia`（代码与外部文档）/ `AgentiX-E/microglia-docs`（内部文档）

> **Abstract (EN).** Microglia is a headless amplifier for experience memory: it turns a host agent's
> outcome-bearing data into scoped, evidenced, expiring knowledge, and decides — per request — which
> memories to inject and when to inject none. This document defines the product from the deployment
> seat: three publish units (one required SDK, two optional), twenty business subpaths across
> twenty-three export entries, the Cortex
> contract map, a data-flywheel architecture aligned with the NVIDIA blueprint, per-layer contracts
> with samples, and an experiment table whose every number is produced by a committed command. It
> makes no leaderboard claim: the measured quantity is the net gain of the gate layer over a host's
> own memory, at zero model calls. It also reports why the memory costs more than it gives: not the
> dose (99.9% of questions receive two items) but the composition (aggregate rules travel across
> schemas and are false there, while non-aggregate rules that state a premise read positive).


---

## 0. 怎么读这份文档，以及每个数字的出处

这份白皮书只回答一个问题：**把「经验变成记忆、在最合适的时刻用最合适的记忆」做成一个可部署的产品，它的边界应该切在哪里，每一层交付什么，凭什么说它成立。**

三条写作纪律，贯穿全文：

1. **每个结论都有一条可重跑的命令**。文中的模块数、行数、包体字节、AUC、置信区间、门数、案例数，全部由本仓库的测试、回放器或 `experiments/r293` 下的四个实验脚本产出。凡是来自外部论文或厂商榜单的数字，都标注来源与读取日期，并且只作为**读数锚点**，从不冒充 microglia 的分数。
2. **没有分数的地方就写没有**。microglia 不提交任何记忆准确率排行榜；它在 LongMemEval / LoCoMo 上没有位置，也不打算有。它竞争的是另一个口径：**在宿主已有记忆之上，一次注入决策带来的净增益**，以及支撑这个决策的**零模型调用、三读者一致、可回放**。
3. **能力的单位是子路径，不是包**。包是发布与依赖边界，子路径是职能边界。这份文档给出的推荐结构是「三个发布单元 + 一组显式子路径」，并用实测数据说明为什么。

**证据索引**（后文引用时只写编号）：

| 编号 | 实验 | 命令 | 产物 |
|---|---|---|---|
| A | 记忆税分解与门迁移 | `python3 experiments/r293/harm/harm_gate.py` | `harm-gate.json`、`figures/r293-harm-decomposition.png` |
| B | 契约校验三库基准 | `node experiments/r293/validation/bench.mjs` | 控制台表格（Node v22.13.1） |
| C | 打包边界与闭包游走 | `node experiments/r293/packaging/lab.mjs --json` | `packaging.json` |
| D | Cortex 符号一致性普查 | `node experiments/r293/conformance/conformance.mjs` | `conformance.json` |
| E | 负面效果回放 | `pnpm eval:replay`（仓库内） | `eval/results/negative-effect-replay.json` |
| F | 全量测试与覆盖率 | `pnpm test` | 终端 + `coverage/coverage-summary.json` |
| G | 包体预算 | `node scripts/bundle-size.mjs` | 终端 |

---

## 1. 定位：这个产品在争什么

### 1.1 用驾校理解（给第一次接触的人）

- 学员开车（宿主里的 Agent 干活），行车记录仪录下输入、工具调用、工具返回、最终输出、以及教练踩的那一脚刹车 —— 这叫**带结果数据**；
- 有人把录像剪成一道道考题、配标准答案与评分规则、装订成有版本的**考卷**；
- 找**阅卷官**判卷，但阅卷官自己要先通过考试（和人类专家一致、换 A/B 顺序不改口、不能兼任出题人）；
- 安排**考场**，让不同版本的学员在同样条件下考同一套卷，出带置信区间的成绩单；
- 成绩单决定**能不能上路**，考砸的题回流成新教材；
- **调度室**管「哪个班用哪套卷、卷子有没有漏出去、各班成绩怎么汇总」，但调度室自己不存档案 —— 档案放在你自己选的柜子里；
- **前台屏幕**只负责把成绩单画出来，可以用驾校配的，也可以自己带一块。

转一圈，车更稳、卷更难、教材更准。这就是**数据飞轮**。业界把它写成「生产日志 → 数据集 → 模型/提示定制 → 评估 → 护栏 → 部署」的持续周期；NVIDIA 的 Data Flywheel Blueprint 把这条链做成了 Flywheel Orchestrator 编排的五个微服务（Curator / Customizer / Evaluator / Guardrails / Retriever），编排器是「统一控制平面」与「飞轮系统的大脑」，第一步就是**记录提取**、第二步是给每条日志打 `workload_id` 之类的**分区标记**、第三步**去重生成任务对齐数据集**、第四步 **LoRA / DPO 微调**、第五步 **LLM-as-a-judge 评估**，最后由人审决定推广（来源：NVIDIA Data Flywheel Blueprint `docs/01-architecture.md`，2026-12-13 读取；NVIDIA 术语页同源）。

microglia 采用同一套口径，但只做其中一段，并且把这一段做到别人不愿意做的深度：

> **microglia 是一个无头（headless）的经验记忆放大器。**它接住宿主 Agent 的带结果数据，把人的纠正变成带条件、带证据、带有效期的知识；它决定**这一次请求该注入哪几条、以什么形态注入、什么时候宁可不注入**；它把「注入了什么、值不值得」做成可回放、可消融、可三读者交叉验证的账；它不持有状态、不锁定数据库、不锁定 UI，也不替宿主训练模型。

一句话：**Cortex 回答「记什么、什么时候该沉默」；microglia 回答「这一次到底用不用、用了值不值、下一轮怎么更好」。**

### 1.2 为什么「注入更多」是错的方向：配对实测

这是本产品最核心的经验依据，可完整复现于证据 A。

数据来自仓库里已经录好的配对实验：BIRD dev 的 1,534 道题、train 的 7,000 道题，每题都记录了「带记忆作答」与「不带记忆作答」两次结果。我们不改写任何一次生成，只在这批**已记录的结果**上回放策略 —— 这与仓库既有的负面效果回放是同一类读数。

| 语料 | n | 记忆帮忙 | 记忆添乱 | 净增益 | 95% CI | McNemar p |
|---|---|---|---|---|---|---|
| train（58 库） | 7,000 | 187 | 237 | **−0.714pp** | [−1.30, −0.14] | 0.017 |
| dev（11 库） | 1,534 | 47 | 68 | **−1.369pp** | [−2.74, 0.00] | 0.062 |

四个控制臂（dev）：

| 策略 | 净增益 | 弃答率 | 说明了什么 |
|---|---|---|---|
| 永远注入 | −1.369pp | 0% | 现状 |
| 永远不注入 | 0 | 100% | 关掉记忆不会更差 |
| 在 train 上拟合「注入量门」（chars / 规则数 / 覆盖率 / 组合，共 62 个候选） | **−0.065pp** | 93.68% | 拟合出来的最优解几乎是「别注入」 |
| 神谕弃答（只在会添乱的题上弃答） | **+3.064pp** [2.22, 3.98] | 4.43% | 上限只有 3pp，且需要预知未来 |

再看**可分性**：把「被记忆弄错」当作标签（train 基准率 3.39%），三个注入层面的特征对它几乎没有区分力 ——

| 特征 | AUC |
|---|---|
| 注入字符数 `packChars` | 0.5023 |
| 注入规则条数 | 0.5050 |
| 检索覆盖率 `coverage` | 0.5400 |

0.5 是抛硬币。也就是说：**伤害不是「注入了太多」，而是「注入的东西在这道题上不成立」，而这件事在注入量上看不出来。**这与仓库代码中已有标注记录的现象完全一致：被记为「有害」的规则与被记为「有益」的规则，与问题的余弦相似度是 0.232 对 0.228（p = 0.86），词覆盖率 0.133 对 0.130 —— 两个信号都分不开。

于是产品的技术路线不是「把预算调小」，而是**一组语义判据**：这条事实有没有来源支持、它的前提是否还成立、它是否被新值撤销、它是不是只适用于另一个场景、它会不会和别的规则打架、它在当前组装里是不是把历史当成现状。仓库现在有 **23 个**这样的运行时门，全部是宿主注入的纯函数，零模型调用。

外部证据与此同向，并且更狠：

- **MemHarness**（arXiv 2607.28272，2026-07）：ALFWorld 上把过去成功轨迹原样喂回，76.4% → 70.1%；按当下环境「重构」后 85.2%，WebShop 75.6%。
- **WikiTrace**（arXiv 2611.14320，2026-11）：命名「记忆诱发退化」，八组测试平均 90.2 对无记忆 79.5；保留证据链比只给结论高 3.2 分，回退率 4.5% 对 6.5%（无记忆重跑的自然波动是 9.7%）。
- **「记忆税」**（UIUC 等，2026-11）：12 个记忆系统 × 3 个骨干 × 3 个基准，多数组合不如朴素 RAG；把「检索记忆」与「检索原始记录」并列再联合重排，能把税降近一半。
- **The Memory Curse**（arXiv 2605.08060）：召回变长会侵蚀合作意图 —— 记忆改变的是行为，不只是答案。
- **Selective Memory Retention**（arXiv 2606.29178）：在 75% 干扰写入下，无界记忆的 Precision@5 从 20.2% 掉到 12.4%，FIFO 从 15.8% 掉到 3.8%。

**结论（产品的第一性判断）**：记忆的价值不在「存了多少」，而在**这一次是否正确使用**。一个只在「用错」时出手的判据层，是这条链上唯一还没被商品化的位置。

**但「注入量」不是一个可拟合的维度。**上表的 62 个候选是在一个几乎只有一种剂量的语料上选的：train 的 7,000 道题里 423 道注入 1 条、6,576 道注入 2 条、1 道注入 3 条（99.9% 集中在 2 条），dev 是 97 / 1,437。一个没有内部梯度的维度，拟合出来的最优解必然是「几乎别注入」，这不是预算门失败了，而是这批语料**给不出剂量**。R293 的结论因此要改口径：不是「量不重要」，是「这里没有量可研究」。

**真正的自变量是记忆的成分。**同一批已录制结果，按文本声明的类型分层（正则集合在 `experiments/r294/memory_composition.py` 里先声明、后连接结果）：

| 分层 | train | dev |
|---|---|---|
| 聚合类（`count/sum/avg/min/max`） | **−1.88pp**（n=2,345，p=9.6e-05） | **−2.98pp**（n=906，p=0.0011） |
| 非聚合类 | −0.13pp（n=4,655） | **+0.96pp**（n=628） |
| 非聚合且写明前提 | +0.88pp（n=796） | **+3.68pp**（n=190） |
| 聚合且写明前提 | −2.03pp（n=344） | −4.50pp（n=111） |

两个折上唯一为正的格子是**「非聚合 + 写明前提」**；聚合类无论是否写前提都为负。这与「聚合规则的正确性取决于键的基数」完全一致：它对自己被写下来的那个 schema 为真，对下一个为假。

**而「记忆」这个词在这批语料里名不副实**：93.6% 的族 id 对应 2–5 个不同文本（同一个 id 在两道题里分别讲「数电影」和「数客户订单」），train 的 203 个族与 dev 的 66 个族**交集为 0**。写下来的东西没有跨题稳定，也没有跨折积累——它是按题改写的近邻提示，不是经验。

所以修复点在**写路径**，不在过滤器：一条记忆必须由多次观测归纳、必须携带前提（键唯一性、基数类别、列类型、作用域）、聚合规则不得跨 schema 签名迁移。这三条已写进 `IMPLEMENTATION-PLAN.md` 的 M2，并由 `figures/r294-memory-composition.png` 给出四格读数与剂量分布。

**回放这四条规则，几乎全拒。**`experiments/r294/policy_replay.py` 在每个折内独立归纳（写侧：≥3 道独立题、有前提、帮多于害；读侧：聚合族只在原 schema 上放行），再按「整包全合格才保留记忆答案，否则回到无记忆」保守计分：train 的 203 个族只有 **13** 个通过（6.4%），dev 的 66 个只有 **7** 个通过，弃答率 99.1% / 99.4%，净增益回到 **+0.09pp / +0.00pp**（对照全注入 −0.71pp / −1.37pp）。拒绝原因以「无前提」和「净贡献非正」为主（train 156 / 147，dev 44 / 51）。

这个读数的意思不是「规则没用」，而是**过滤器救不了这批记忆**：合格率只有 6.4%，剩下的 93.6% 在写入时就已经不该存在。所以 M2 的重点是 `./distill` 的归纳步骤，不是 `./apply` 的阈值。

### 1.3 三条产品公理与一条边界

**公理一：采集即标注。** 人在回路直接给出纠正或评分，比事后从 trace 反推标签干净。`run.edit → expected = after`、`run.rate → expected = run.output` 是产品内置的映射。

**公理二：考卷、阅卷、考场必须分离。** 混用即开卷考试与自污染。知识一旦回注进评测运行（`packedIntoRuns` 非空），这条样本必须被标记为污染并从考卷原料里拦下。

**公理三：功能齐全，状态为零。** 平台能力（数据集、评估器、实验、对比、回滚、审计）是必备层，但核心是纯函数；所有持久化走宿主注入的端口，进程不持有状态。

**一条边界（写进代码里）**：microglia 不竞争 nl2sql / text2charts / data2charts 的领域。那是 `AgentiX-E/nl2charts` 的赛道。仓库里的 `classifyCompetitionDomain` 会把一个任务标记为「host task（可作为敌意测试床）」而不是「our target」；BIRD、Spider 的分数只作为**宿主任务分**出现，从不作为 microglia 的目标成绩。

---

## 2. 用户与部署视角的推荐子包结构

### 2.1 先看用户会把哪个包放进哪个进程

| 档位 | 用户是谁 | 装什么 | 跑在哪 | 是否需要网络 |
|---|---|---|---|---|
| **A 只用 SDK**（绝大多数） | 应用开发者、CI、数据工程 | `@agentix-e/microglia` | 宿主进程、浏览器标签页、边缘函数、CI runner、笔记本 | 否（默认断网可跑完） |
| **B 加服务端**（可选） | 平台工程师 | `+ @agentix-e/microglia-server` | 你的服务器 / 容器 / 宿主进程内的一个函数调用 | 只在你需要 HTTP / MCP 时 |
| **C 加前端**（可选） | 前端工程师 | `+ @agentix-e/microglia-ui`，或只装 `@ag-ui/client` 自己写 | 浏览器 / iframe / WebView | 否（消费事件流） |

三者的区别不是「模块多少」，而是**三个部署位置、三个依赖边界、三种升级节奏**：SDK 跟宿主应用走；服务端跟平台部署走；前端跟前端走。这也是为什么推荐 **3 个发布单元**，而不是「一层一包」。

### 2.2 当前仓库的真实形态（先承认现状）

今天仓库是 6 个包、5 条内部边：

| 包 | 版本 | 显式子路径 | 硬运行时依赖 |
|---|---|---|---|
| `@agentix-e/microglia-core` | 0.1.0 | `.` `/kernel` `/memory` `/memory/node` `/distill` `/apply` `/capture` `/providers` `/delivery` `/retrospect` | 0 |
| `@agentix-e/microglia-protocol` | 0.1.0 | `.` `/adapter` | 0 |
| `@agentix-e/microglia-sql` | 0.1.0 | `.` | 0 |
| `@agentix-e/microglia-eval` | 0.1.0 | `.` | 0（workspace 内 3 条） |
| `@agentix-e/microglia-node` | 0.2.0 | `.` | `hono`、`@hono/node-server` |
| `@agentix-e/microglia-browser` | 0.2.0 | `.` | 0 |

内部边（证据 C 实读 `package.json`）：`browser→core`、`eval→core`、`eval→protocol`、`eval→sql`、`node→core`，共 **5 条**。

这套结构能跑，但它把「部署边界」和「代码组织」混在了一起：`core` 一个包里同时住着协议、内核、采集、蒸馏、应用、内存、投递、复盘；`eval` 既是产品的一部分（评测执行器）又是研究仪器（BIRD/SOTA 驱动）。用户要记住 6 个包名、协调 6 份版本，而其中没有任何一个模块真的需要独立发布节奏。

### 2.3 推荐结构：3 个发布单元、20 条业务子路径（23 个导出条目）

```mermaid
graph TB
  subgraph SDK["A · 客户端 SDK（必装，headless，零硬依赖）"]
    ROOT["@agentix-e/microglia<br/>包根：门面 4 个入口"]
    subgraph L0["L0 契约与身份"]
      P["./protocol"]
    end
    subgraph L1["L1 采集与反馈"]
      CAP["./capture"]; BR["./browser"]; TR["./transport"]
    end
    subgraph L2["L2 数据管护与考卷工厂"]
      FAC["./factory"]; SQL["./sql"]
    end
    subgraph L3["L3 知识定制与注入"]
      DIS["./distill"]; AP["./apply"]; MEM["./memory"]; MEN["./memory/node"]
    end
    subgraph L4["L4 评分与判定"]
      GRD["./grader"]
    end
    subgraph L5["L5 评估执行与门禁"]
      RUN["./runner"]; EV["./eval"]
    end
    subgraph L6["L6 无状态编排"]
      CP["./control-plane"]; ST["./store"]
    end
    ROOT --- P & CAP & FAC & DIS & AP & MEM & GRD & RUN & EV & SQL & CP & ST & TR & BR
  end
  subgraph SRV["B · 服务端壳（可选，无状态）"]
    S["@agentix-e/microglia-server"]
    SS["./stores"]; SA["./agui"]
    S --- SS & SA
  end
  subgraph UI["C · 前端（可选）"]
    U["@agentix-e/microglia-ui"]
    UA["./agui"]; UC["./catalog"]; UH["./headless"]
    U --- UA & UC & UH
  end
  HOST["宿主应用 / CI / 浏览器"] --> ROOT
  ROOT -.-> STORE["宿主实现的存储<br/>内存 · JSONL · SQLite · PG · OPFS · 外部平台"]
  SRV --> SDK
  SA -. "AG-UI 事件流（唯一契约）" .-> UA
```

依赖方向单向：`server → sdk`；`ui` 只依赖事件形状，不 import SDK；SDK 不被任何包反向依赖。目标态的内部发布边从 5 条降到 **1 条**，SDK 硬运行时依赖 **0**。

**R295/R296 已落地的子集**（先读这一段，再看下面的目标形态）：合并完成，2 个发布单元、11 个导出条目、10 条业务子路径、内部边 1、SDK 硬依赖 0；`kernel` 并入 `./protocol`、`providers`+`delivery` 并入 `./transport`、`retrospect` 并入 `./distill`。R296 把这四处**物理折叠**（此前只是入口再导出，目录还留着，同一批模块因此有两扇门），于是「`src` 一级目录的 `index.ts` ↔ manifest 条目」成为 1:1 可断言的不变式，层序也随之纠正为 `protocol`（基座，不 import 任何层）`← core ← sql ← eval`。下面这段「15 + 2 + 3」是**目标**口径，差额是五个尚未有实现的子路径与 `ui`。

**计数口径**（读完这张图最容易对不上的地方）：SDK 有 **15 条业务子路径**（`./protocol`、`./capture`、`./apply`、`./distill`、`./memory`、`./memory/node`、`./factory`、`./grader`、`./runner`、`./eval`、`./sql`、`./control-plane`、`./store`、`./transport`、`./browser`）加 1 个包根；server 有 2 条（`./stores`、`./agui`）加 1 个包根；ui 有 3 条（`./agui`、`./catalog`、`./headless`）加 1 个包根。合计 **20 条业务子路径 / 23 个导出条目**。当前仓库是 **16 个导出条目、分散在 6 个包**里（core 10、protocol 2、sql 1、eval 1、node 1、browser 1）——这是两套口径，不要混用。

### 2.4 逐个单元的职能与用户使用方式

#### `@agentix-e/microglia` — 唯一的客户端 SDK

**它是什么**：一个包里装下 L0–L6 的全部职能，每个职能一条子路径。包根是门面（`openMicroglia` / `distill` / `buildPack` / `exportDataset` 这类最常用入口），子路径按需引入，`sideEffects: false`，零硬依赖，所有重依赖是可选 peer。

**用户怎么用**：

```bash
pnpm add @agentix-e/microglia
```

```ts
// 只用门面：采集 + 召回 + 反馈
import { openMicroglia } from '@agentix-e/microglia';

const mg = await openMicroglia({ dir: './.microglia', namespace: 'acme.support' });
const run = mg.begin({ task: 'refund.status', input: { question: '我的退款到哪了？' } });
// ... 宿主执行 ...
await run.complete({ output: '订单 #4821 已退款', outcome: 'failure' });
await run.edit({ after: '订单 #4821 的退款已于 3 月 2 日发出' }); // 采集即标注
```

```ts
// 只引一层，不把其余层带进视野
import { buildPack } from '@agentix-e/microglia/apply';
import type { MemoryPort } from '@agentix-e/microglia/memory';
```

**为什么 SDK 自带一个记忆，而不是把记忆全部交给 Cortex**：产品分工上，记忆的价值判定归 Cortex（记什么、什么时候该沉默），microglia 只做「这一次用不用」。但分工不等于可安装：`@agentix-e/cortex-*` 目前没有发布到 npm（registry 404），一个只装了 `@agentix-e/microglia` 的宿主如果连最小记忆载体都没有，「删掉 server 与 ui 仍能跑完整飞轮」这条 headless 判据当场不成立。因此 SDK 保留 `./memory` —— 985 行、零 `node:` 依赖、BM25 加词法索引加可证明删除 —— 并把它定位为**宿主没接 Cortex 时的参考载体**，不是与 Mem0 / Zep 竞争的记忆系统：它不报召回率、不做多跳检索、不索引百万级条目，它只保证「有东西可注入、注入的东西能被审计和删除」。接了 Cortex 的宿主可以把这一层整个替换掉，`MemoryPort` 是同一个端口。

**为什么是一个包**：这些层共享同一份契约、同一个哈希、同一个 `Policy`，没有独立发布节奏，也没有哪一层独占一个重依赖。把它们拆成 6 个包，用户要付出的成本是 6 个包名、6 份版本、6 次 bootstrap，而收益为零。

**实测支撑（证据 C）**：同一个 `core` 源码图，按子路径打包与按包根打包，体积差一个数量级 ——

| 入口 | 压缩后字节 | 相对包根 | 省下 |
|---|---|---|---|
| 包根 `src/index.ts` | 63,733 B | 1.000× | — |
| `./kernel` | 21,825 B | 0.342× | 65.8% |
| `./apply`（`pack.ts`） | 15,916 B | 0.250× | 75.0% |
| `./memory` | 11,576 B | 0.182× | 81.8% |
| `./delivery` | 5,003 B | 0.079× | 92.2% |

这不是理论值，是 esbuild 对真实源码做 tree-shaking 后的字节数（`minify`、ESM、`node:*` external）。

#### `@agentix-e/microglia-server` — 可选的部署壳

**它是什么**：把 SDK 的 effects 接到真实世界 —— 7 条 HTTP 路由、2 个 MCP 工具（`microglia_recall` / `microglia_feedback`）、AG-UI SSE；`./stores` 提供 SQLite / PG / JSONL / 外部平台适配器；`./agui` 提供事件编译。它**不持有状态**：进程重启后从宿主注入的 store 重建。

**用户怎么用**：

```ts
import { createServer } from '@agentix-e/microglia-server';
import { SqliteStore } from '@agentix-e/microglia-server/stores';

const store = new SqliteStore('./mg.db');       // 也可以自己实现端口
const server = createServer({ sdk, store });     // 返回描述 + 转发句柄
```

**为什么单独成包**：它有 SDK 没有的重可选依赖（Hono、`better-sqlite3`、`pg`），有独立部署位置与独立升级节奏。放进 SDK，浏览器与 CI 两个形状就被迫共享服务端依赖树。

#### `@agentix-e/microglia-ui` — 可选前端

**它是什么**：包根是自带看板（飞轮周期、Suite 浏览、实验对比、门徽章、人审台）；`./agui` 是事件解码器（供宿主自定义 UI，不拉 React）；`./catalog` 是 OpenUI Lang 组件契约与派生提示；`./headless` 是 hooks。所有 React / `@openuidev/*` / `@ag-ui/*` 都是可选 peer。

**用户怎么用**：

```ts
// 自带 UI
import { FlywheelBoard } from '@agentix-e/microglia-ui';
// 或者：只要解码器，自己写 UI
import { decodeAgUi } from '@agentix-e/microglia-ui/agui';
```

**为什么单独成包**：前端是不同构建目标（React 运行时、渲染器）。并进 SDK 会把浏览器与 CI 的形状绑死；并进 server 会让「换 UI 不改后端」失效。

### 2.5 从 6 个包迁到 3 个包：映射与验收

| 今天 | 目标落点 |
|---|---|
| `microglia-core` 的 `kernel` / `apply` / `distill` / `memory` / `capture` / `delivery` / `retrospect` / `providers` | SDK 的 `./protocol`（kernel 契约部分）、`./apply`、`./distill`、`./memory`、`./capture`、`./transport` |
| `microglia-protocol` | SDK `./protocol` |
| `microglia-sql` | SDK `./sql`（host lane adapter，不是产品赛道） |
| `microglia-eval` 的产品侧（runner / 统计 / 消融） | SDK `./runner`、`./eval` |
| `microglia-eval` 的研究侧（BIRD/SOTA 驱动、`bin/*`） | 留在仓库，不发布 |
| `microglia-node` | `microglia-server`（`.`、`./stores`、`./agui`） |
| `microglia-browser` | SDK `./browser`（依赖 SDK 的可移植内核） |

**验收不是「目录搬完了」，而是四个可测数字**：① 内部发布边 5 → 1；② SDK 硬运行时依赖 0；③ 删除 `server` 与 `ui` 后 SDK 全量测试通过；④ `entry-guard` 闭包游走证明 SDK 任何子路径都到不了 `node:fs` / `hono` / `react`。

### 2.6 本轮发现并修掉的两个边界缺陷

推荐结构不是纸上设计：在做证据 C 时，闭包游走抓到了两个真实缺陷。

**缺陷一：包根把 `node:fs/promises` 带进了「可移植」入口。** `memory/index.ts` 以**值**的形式再导出了 `JsonlJournal` 与 `MemoryJournal`，而 `journal.ts` 顶部 `import { mkdir, open, ... } from 'node:fs/promises'`。于是任何 `import ... from '@agentix-e/microglia-core'` 的浏览器 / 边缘打包都会拉进文件系统。修法：把纯内存的 `MemoryJournal` 与契约 `Journal` / `JournalSnapshot` 抽到 `memory/memory-journal.ts`（零 `node:`），文件实现留在 `memory/journal.ts` 并只从新子路径 `./memory/node` 暴露。修复前后：包根闭包 `forbidden=["node:fs/promises"]` → `forbidden=[]`；`./memory` 打包 13,948 B → 11,576 B。

**缺陷二：三个包的 exports 缺 `default` 条件。** `protocol`、`sql`、`eval` 的导出写成 `{ types, import }`，没有 `default`，违反「`types` 最前、`default` 殿后」的发布规范 —— 对只认 `default` 的打包器与工具链是硬失败。本轮补齐并保留三条子路径形态断言。

两个缺陷都由新增的 `packages/core/src/__tests__/portable-closure.test.ts`（5 个用例）守门：它走真实源码图，注释先剥掉，`node:` 一出现就红；同时断言 `./memory` 不再文本化地再导出文件类。

---

## 3. Cortex 与 microglia：谁负责什么，哪个子包引哪个

### 3.1 Cortex 的现状（按最新源码读，不按记忆读）

`AgentiX-E/cortex` 是 TypeScript 的价值驱动记忆内核，pnpm monorepo，MIT，五个包。2026-12-13 读取的 master：

| 包 | 显式入口 | 关键导出（实读） |
|---|---|---|
| `@agentix-e/cortex-core` | `.`、`./ontology` | `Storage`、`StorageTransaction`、`LLM`、`EmbeddingModel`、`MemoryValue`、`Fact`、`MemorySystem`、`decideWrite`、`decideRetrieval`、`defaultValueFunction`、`fitAbstentionCalibrator`、`MemoryGraph`、`EmbeddingMemo`、`strategicEvict`、`FederatedStorage`、`ReadSideAssembler`；`./ontology` 另有 `validateShapes`、`readShapesGraph`、`parseNTriples`、`runConformanceSuite`、`compileOntology` |
| `@agentix-e/cortex-memory` | `.` | `CortexMemory`、`DisclosureSession`、`SearchIndex`、`admitTurns`、`admitSessions`、`createOntologyGate`、`createShapesGate`、`classifyQuestionShape`、`planEvidenceRoom`、`planAbstentionRecovery`、`governedRead`、`CortexProductProvider` |
| `@agentix-e/cortex-ai` | `.`、`./agent`、`./local`、`./web` | `OpenAICompatibleLLM`、`OpenAIEmbedding`、`resolveLlmProfile`、`retryableFetch`、`createUsageTally`、`CachingEmbedding`；`./agent` 有 `retrieveStepwise`、`composeAgentPrompt`、`indexRetrieval`、`probeMultiStep` |
| `@agentix-e/cortex-eval` | `.` | `computeMetrics`、`exactMcNemar`、`mcnemarPValue`、`cohensD`、`runBenchmark`、`runAblation`、`compareRuns`、`compareArmsInRun`、`readWorkers`、`replaySystem`、`judgeScorer`、`createLlmJudge`、`buildJudgePrompt`、`parseJudgeResponse`、`planAudit`、`summariseAudit`、`nameScreen`、`numericScreen`、`scorerChannelStats`、`loadLoCoMo`、`loadLongMemEval`、`createLongMemEvalMini`、`fingerprintBytes`、`selectDatasetInstances`、`positionEffect`、`buildRecallCurve` |
| `@agentix-e/cortex-storage` | `.`、`./sqlite`、`./pg`、`./opfs`、`./opfs/worker`、`./idb` | 包根故意为空；每个后端一个子路径，native 模块只从对应子路径可达 |

**证据 D 的普查结果**：本文与推进计划将要引用的 **77 个** Cortex 符号，**77/77 全部存在**（6 个入口逐一解析）；同时扫描 microglia 的 **422** 个生产源文件，**对 `@agentix-e/cortex` 的运行时导入为 0**。这两句话合起来是协同关系的全部：**符号是真的，耦合是零的。**

### 3.2 协同关系的一句话与一张图

> **Cortex 是「认知记忆与科学测量」的内核与仪器；microglia 是「结果数据 → 考卷 → 阅卷 → 门禁 → 编排 → 呈现」的飞轮产品。**
> Cortex 决定一条记忆值不值得写、什么时候该沉默、两个事实是否矛盾、一次差异是否显著；microglia 决定这条经验变成谁的考题、谁有资格判、什么时候放行、下一轮怎样更好、成绩单给谁看。

```mermaid
graph LR
  subgraph CORTEX["Cortex（内核与仪器）"]
    CC["cortex-core<br/>Storage · LLM · MemoryValue · Fact<br/>decideWrite · decideRetrieval · strategicEvict"]
    CO["cortex-core/ontology<br/>SHACL 形状 · N-Triples · 一致性套件"]
    CM["cortex-memory<br/>CortexMemory · DisclosureSession · SearchIndex"]
    CA["cortex-ai<br/>LLM / embedding / retry / usage<br/>./agent retrieveStepwise"]
    CE["cortex-eval<br/>metrics · McNemar · benchmark · judge · 数据集"]
    CS["cortex-storage<br/>sqlite · pg · opfs · idb"]
  end
  subgraph MG["microglia（三发布单元）"]
    SDK["SDK<br/>./protocol ./capture ./factory ./distill<br/>./grader ./runner ./eval ./apply<br/>./control-plane ./store ./transport ./browser"]
    SRV["server<br/>./stores ./agui"]
    UI["ui<br/>./agui ./catalog ./headless"]
  end
  CC -. "结构化 import type / 宿主注入" .-> SDK
  CO -. "结构化 import type" .-> SDK
  CM -. "宿主注入 MemorySystem" .-> SDK
  CA -. "可选 peer" .-> SDK
  CE -. "结构化接口" .-> SDK
  CS -. "可选 peer（仅服务端）" .-> SRV
  SDK --> SRV
  SRV -. "AG-UI 事件" .-> UI
```

**关键约束**：`@agentix-e/*` 尚未发布到 npm（registry 404）。因此协同只用三种形态：**结构化契约**（在 `./protocol` 或 `./store` 声明同形接口，编译后消失）、**可选 peer**（发布后加 `peerDependenciesMeta.optional`）、**投影适配器**（`KnowledgeItem → MemoryValue` 的字段映射，仓库已有 `packages/node/src/store/cortex.ts` 的先例）。**不写 `dependencies`**，因为写死会把「Cortex 还在另一个会话活跃开发」变成 microglia 的发版阻塞。

### 3.3 逐子包引入清单（哪个子包引 Cortex 的哪个入口，做什么）

| microglia 子路径 | 引入的 Cortex 入口 | 具体符号 | 用途 | 形态 |
|---|---|---|---|---|
| `./protocol` | `cortex-core` | `Storage`、`StorageTransaction`、`LLM`、`EmbeddingModel`、`MemoryValue`、`Fact`、`MemorySystem` | 让端口与 Cortex 的六方法 KV 同形，宿主用一套后端实现两个端口 | `import type`，编译后消失 |
| `./protocol` | `cortex-core/ontology` | `validateShapes`、`readShapesGraph`、`parseNTriples` | 校验知识单元与考题 IR 的形状，而不引入一套新的 schema 语言 | `import type` + 可选 peer |
| `./capture` | `cortex-core` | `decideWrite`、`decideRetrieval`、`defaultValueFunction`、`fitAbstentionCalibrator`、`strategicEvict` | 一条纠正**值不值得写**、召回时**该不该沉默**、冲突时谁优先、容量满时先淘汰谁 | 宿主注入 |
| `./capture` | `cortex-memory` | `CortexMemory`、`DisclosureSession`、`SearchIndex`、`admitTurns` | 把「记忆」作为可替换后端；`DisclosureSession` 保证可删除且可证明已从上下文移除 | 宿主注入（Cortex 发布后可切 peer） |
| `./capture` | `cortex-ai/agent` | `retrieveStepwise`、`composeAgentPrompt` | 读者驱动的多步召回：先看问题需要什么，再去取，而不是先取再筛 | 可选 peer |
| `./distill` | `cortex-core` | `decideWrite`、`MemoryGraph`、`EmbeddingMemo` | 写入准入、冲突图、嵌入缓存；避免同一句话被反复蒸馏成多条 | 宿主注入 |
| `./factory` | `cortex-core/ontology` | `runConformanceSuite`、`compileOntology` | 考题 IR 与知识 IR 的一致性；把「形状不对」变成门禁而不是运行时异常 | 结构化接口 |
| `./factory` | `cortex-eval` | `fingerprintBytes`、`loadLoCoMo`、`loadLongMemEval`、`createLongMemEvalMini`、`selectDatasetInstances` | 数据集内容指纹、接入权威记忆测评集、生成受控合成题、按能力切片 | 结构化接口 |
| `./grader` | `cortex-eval` | `judgeScorer`、`createLlmJudge`、`buildJudgePrompt`、`parseJudgeResponse`、`planAudit`、`summariseAudit`、`nameScreen`、`numericScreen`、`scorerChannelStats` | 阅卷官骨架、阅卷官自身的可审计性、无需模型的筛查、评分通道统计 | 结构化接口 |
| `./grader` | `cortex-core` | `fitAbstentionCalibrator` | 低置信度转 `INCONCLUSIVE`，而不是硬判 | 结构化接口 |
| `./runner` | `cortex-eval` | `runBenchmark`、`runAblation`、`compareRuns`、`compareArmsInRun`、`computeMetrics`、`readWorkers`、`replaySystem`、`exactMcNemar` | 复用成熟执行器、消融、配对统计、worker 池与干净重放 | 结构化接口 |
| `./runner` | `cortex-memory` | `CortexMemory`（作为 conformance `MemorySystem`） | 把「记忆系统」当被测对象，而不是把 microglia 当记忆系统 | 宿主注入 |
| `./control-plane` | `cortex-core` | `Storage` 六方法形状 | `ControlPlaneStore` 的 `query` / `transaction` 与之同形，便于一套后端两用 | 结构副本 |
| `server/stores` | `cortex-storage`、`cortex-core`、`cortex-eval` | `./sqlite`、`./pg`、`./opfs`、`./idb`；`FederatedStorage`、`ReadSideAssembler`；聚合函数 | 参考适配器：把 Cortex 后端变成 `ControlPlaneStore`；按表前缀做租户路由；读侧组装 | 可选 peer；核心不引用 |
| `ui/*` | 无 | — | 前端与认知内核解耦 | — |

**三条边界**：不从 Cortex 复制题目或 gold；不改 `cortex-eval` 让它 import 产品；不把 Cortex 标为 `library` / `absent` 的能力（异步 consolidate、TD(λ)、Fact derivation）写进已上线功能。

### 3.4 数据流：一次纠正是怎么穿过两个系统的

```mermaid
sequenceDiagram
  participant H as 宿主 Agent
  participant C as microglia ./capture
  participant K as cortex decideWrite
  participant M as microglia ./distill
  participant F as ./factory
  participant R as ./runner
  H->>C: run.edit(after) / run.rate()
  C->>C: 五段完整性判定 + 污染标记 + 血缘
  C->>K: 候选事实（值 / 来源 / 信任 / 双时间轴）
  K-->>C: admit / reweight / abstain / reject
  C->>M: 通过准入的候选
  M->>M: 23 门 → 渲染 pack（条件先于陈述）
  M-->>H: 下一次召回注入
  M->>F: 带结果的候选（未污染）
  F->>F: G1–G7 → Suite（内容寻址）
  F->>R: Suite + Scorer
  R-->>R: AnswerMatrix + 配对区间
  R-->>M: 门判定 / 回滚 / 下一轮采集策略
```

---

## 4. 产品架构：把数据飞轮的五步映射到子包

### 4.1 与 NeMo 五步的对照

| NeMo Blueprint 的步骤 | 它解决什么 | microglia 的对应 | 差异 |
|---|---|---|---|
| 1 记录提取（OpenAI 兼容日志） | 把生产流量变成可分析的行 | `./capture` + `./transport` | 不只记 trace，还记**结果与人的纠正** |
| 2 分区标记（`workload_id`） | 按任务隔离，避免串味 | `namespace` / `task` / `scope` + 血缘 | 分区是检索的硬边界（跨租户不可见，有泄漏测试） |
| 3 去重生成数据集 | 把日志变成训练/评估集 | `./factory` 的 G1–G7 + `suiteRevision` | 数据集要过**双向门禁**：oracle 必须过、空补丁必须不过 |
| 4 微调（LoRA / DPO） | 把知识压进权重 | `./distill` 的 SFT/DPO/KTO 导出 | microglia **不训练**；它导出教材，训练归宿主 |
| 5 LLM-as-a-judge 评估 | 判断候选是否更好 | `./grader` + `./runner` | 阅卷官**先被验收**（κ、换序、异源），否则拒绝上岗 |
| 人审后推广 | 决定上线 | `./control-plane` + `./eval` 的四态判定 | 判定必须带区间；样本不足一律 `INCONCLUSIVE` |

一句话差异：NeMo 优化**成本与延迟**（把大模型蒸馏成小模型）；microglia 优化**「这一次该不该用这条记忆」的正确率**，并把这件事做成可回放的账。

### 4.2 分层与子包

```mermaid
graph TB
  subgraph DATA["带结果数据"]
    A["输入 · 工具调用 · 工具返回 · 最终输出 · 人的纠正/评分"]
  end
  A --> L1
  subgraph L1["L1 采集与反馈"]
    CAP["./capture<br/>CandidatePack · 血缘 · 污染"]
    BR["./browser<br/>outbox · 离线"]
    TR["./transport<br/>OTel span · 签名 webhook · 成本"]
  end
  L1 -->|"教材"| L3
  L1 -->|"考卷原料"| L2
  L1 -->|"阅卷校准样本"| L4
  subgraph L2["L2 数据管护与考卷工厂"]
    FAC["./factory<br/>G1–G7 · suiteRevision · holdout"]
    SQL["./sql<br/>host lane adapter"]
  end
  subgraph L3["L3 知识定制与注入"]
    DIS["./distill<br/>scoped knowledge · 23 门 · pack"]
  end
  subgraph L4["L4 评分与判定"]
    GRD["./grader<br/>ScorerPlugin · κ · 换序 · 异源"]
  end
  subgraph L5["L5 评估执行与发布门禁"]
    RUN["./runner<br/>RunSpec · AnswerMatrix · 配对区间"]
    EV["./eval<br/>消融 · 分析器"]
  end
  subgraph L6["L6 无状态编排"]
    CP["./control-plane<br/>纯函数 · 13 命令 · 事件重放"]
    ST["./store<br/>端口 · 内存/JSONL 适配器"]
  end
  subgraph L7["L7 呈现"]
    AG["server/agui"]
    U["ui/*"]
  end
  L2 --> L5
  L4 --> L5
  L3 -->|"被测对象"| L5
  L5 -->|"判定 / 区间 / 成本"| DEC{"推广 / 回滚"}
  DEC -->|"回流"| L1
  CP -. "编排（只读触发）" .-> L1 & L2 & L4 & L5 & DEC
  CP <--> ST
  CP --> AG --> U
  P0["./protocol<br/>契约 · 身份 · 门顺序"] -. "全层同形" .-> L1 & L2 & L3 & L4 & L5 & L6 & L7
```

---

## 5. 分层详解：每层交付什么、契约长什么样

> 贯穿实例：客服 Agent 回答「我的退款到哪了？」。样例取自仓库真实的类型定义与实验结果，不是虚构。

### L0 契约与身份 — `./protocol`

**给大一新生**：考试院先规定「准考证号怎么编、答卷怎么密封、成绩单有哪些栏」。每个考场自己定，两次考试就没法比。这一层不判分、不跑题，只规定名字、格式和身份。

**实现要点**：

- 内容寻址：`canonical()` 按键排序递归序列化（省略 `undefined`），`hash()` 用**纯 JS SHA-256**，不 import `node:crypto`，保证浏览器 / 边缘 / CI 同口径。
- **40 个**协议有效性门（`GATE_ORDER`，`inGateOrder` 排序，`blockingFailure` 决定是否终止发布）。
- `LaneAdapter` 五方法把「一个 lane 怎么出题、怎么跑、怎么判」固定下来；`strata(task)` 只接受任务本身，从签名上禁止按结果分层。
- 23 个运行时门（下一层展开）按固定顺序执行，顺序由测试锁定。

**输出契约**：

```ts
export type GateId = string;                 // 例如 'evidence-provenance'
export type GateFinding = {
  readonly id: GateId;
  readonly verdict: 'pass' | 'fail' | 'advisory';
  readonly detail: string;
  readonly blocking: boolean;
};
export type HarnessCard = {
  readonly runnerVersion: string;
  readonly laneVersions: Readonly<Record<string, string>>;
  readonly model: string;
  readonly seed: number;
  readonly retries: number;
  readonly concurrency: number;
  readonly timeouts: { readonly callMs: number; readonly caseMs: number };
  readonly budget: { readonly usd: number; readonly tokens: number };
  readonly isolation: 'no-recall' | 'frozen-pack' | 'live';
};
```

**怎么验证**：同一份 `{b:2,a:1}` 与 `{a:1,b:2}` 必须哈希相同；纯 JS 实现与 Node `crypto` 逐字节一致；`GATE_ORDER` 不允许重排（测试断言长度与唯一性）。

### L1 采集与反馈 — `./capture` + `./browser` + `./transport`

**给大一新生**：行车记录仪要录五段 —— 输入、每步工具调用与参数、工具返回、最终输出、结果标签。少一段就说不清是「查错订单」还是「答错话」。教练改过的答案**本身就是标准答案**，这就是「采集即标注」。

**实现要点**：

- `capture()` 把 `edit` 映射成 `expected = after`，把 `rate` 映射成 `expected = run.output`；`complete` 由五段齐全判定；`contaminated` 由「这条知识是否已被回注进评测运行」（`packedIntoRuns` 非空）判定。
- 血缘带 `eventIds / namespace / task / subjectModelId / judgeModelId`，让「这条题从哪来」可追。
- `/browser` 的 outbox 先入队再发送（关标签页不丢纠正），召回不排队。
- `/transport` 落 OTel / OpenInference 的 GenAI 语义属性、`SpanSink` 接口、`X-Microglia-Signature` 签名 webhook（对**已发布字节**签名、at-least-once、按任务有序、失败记账而不是抛异常）。

**输出契约**：

```ts
export type FeedbackEvent = {
  readonly schema: 'microglia.feedback/1';
  readonly id: string;
  readonly at: number;
  readonly namespace: string;
  readonly sessionId: string;
  readonly runId: string;
  readonly task: string;
  readonly kind: FeedbackKind;         // edit / rating / preference / outcome / clarification / abstention
  readonly actor: Actor;
  readonly trust: number;              // [0,1]，由信号推出，不由用户自报
  readonly signal: FeedbackSignal;
  readonly provenance: RunProvenance;
  readonly redactions: number;         // 持久化前被脱敏的 span 数；0 是常态
};

export type RunRecord = {
  readonly schema: 'microglia.run/1';
  readonly id: string;
  readonly namespace: string;
  readonly sessionId: string;
  readonly task: string;
  readonly taskId?: string;
  readonly attempt?: number;
  readonly parentRunId?: string;
  readonly input: JsonObject;
  readonly output: Json | undefined;
  readonly provenance: RunProvenance;
  readonly feedbackIds: readonly string[];
};
```

**真实样例**：

```json
{
  "schema": "microglia.feedback/1",
  "id": "evt-01hf7uaq52",
  "at": 1764000000000,
  "namespace": "acme.support",
  "sessionId": "s-42",
  "runId": "run-7",
  "task": "refund.status",
  "kind": "edit",
  "actor": { "type": "human", "id": "agent-17" },
  "trust": 0.9,
  "signal": { "before": "订单 #4821 已退款", "after": "订单 #4821 的退款已于 3 月 2 日发出" },
  "provenance": { "model": "deepseek-chat", "promptVersion": "support/7", "knowledgeIds": [] },
  "redactions": 0
}
```

**失败模式（必须有显式产物）**：解析失败 → `parseError`；缺段 → `complete: false`；已回注 → `contaminated: true`。三者都不能从分母里偷偷消失。

**质量 SLO（这一层唯一没有公认公开测评集，所以自建）**：轨迹完整率、纠正可归因率、κ、同源反馈占比、纠正采纳率、脏数据拦截率。拦截率长期为 0 说明门形同虚设；长期 > 30% 说明采集噪声过大或门太严。

### L2 数据管护与考卷工厂 — `./factory` + `./sql`

**给大一新生**：候选样本只是「有人提了个问题并给了答案」，还不能当考题。出题人检查：录像完整吗？答案验证过吗？有没有人能做出满分（oracle）？**交白卷必须不及格**，否则题目有漏洞。全过才装订考卷，并盖内容哈希钢印。

**实现要点**：

- G1–G7 门禁。两条最硬的：`G4.oracle-solver` 要求 `verifier(case, oracle)` 为真；`G5.empty-patch-fails` 要求 `verifier(case, emptyPatch)` 为假。只收 blocking 门全过的题。
- `suiteRevision` = 规范化 `{caseId, input, expected, scorer, strata, holdout}` 的 SHA-256：同一套题两次构建必须同哈希。
- `holdout` 显式指定，**永不进入搜索反馈**；回流数据默认进影子集。
- `/sql` 是 host lane adapter（M-Schema 渲染、schema linking、value samples、query diff、执行守卫），服务宿主任务，不是 microglia 的竞争领域。

**输出契约**：

```ts
export type EvalCase = {
  readonly caseId: string;             // ^[a-z0-9-]+#[0-9]{4}$
  readonly input: JsonObject;
  readonly expected?: Json;
  readonly rubric?: string;
  readonly strata: { readonly task: string; readonly signal?: string };
  readonly scorer: ScorerSpec;
  readonly timeoutMs?: number;
  readonly holdout: boolean;
  readonly oracle?: Json;
  readonly emptyPatch: Json | null;
  readonly sourceCandidateId?: string;
};
export type Suite = {
  readonly suiteId: string;
  readonly suiteRevision: string;
  readonly cases: readonly EvalCase[];
  readonly gateReport: readonly GateFinding[];
};
```

**真实样例**：

```json
{
  "caseId": "refund-suite#0001",
  "input": { "question": "我的退款到哪了？" },
  "expected": "订单 #4821 的退款已于 3 月 2 日发出",
  "strata": { "task": "refund.status", "signal": "edit" },
  "scorer": { "kind": "exact", "ref": "official/exact", "version": "1.0.0", "sourceHash": "aaaa…（64 位）" },
  "timeoutMs": 3000,
  "holdout": false,
  "oracle": "订单 #4821 的退款已于 3 月 2 日发出",
  "emptyPatch": null,
  "sourceCandidateId": "cand-7271e7a50eb24fa2"
}
```

**怎么验证**：故意让空补丁通过 verifier，G5 必须全失败、收编 0 条。这条反面测试是「门真的在工作」的唯一证据。

### L3 知识定制与注入 — `./distill` + `./apply`

**给大一新生**：考砸的题变成教材，但教材不能混进考卷。把人的纠正蒸馏成带 `scope`、带条件、带证据、带有效期的知识；下次同类问题注入 prompt。同时把 `edit/rating` 导出成 SFT/DPO/KTO，交给宿主自己的训练管线。

**实现要点**：`distill()` 产出候选，`apply` 的 23 个门决定**这一次请求**注入哪些：

| 顺序 | 门 | 它问的问题 | 它防的记忆病 |
|---|---|---|---|
| 1 | `ccGate` 组合污染 | 这几条放在一起会不会合成一条错误指令？ | 组合性幻觉 |
| 2 | `adGate` 采纳仲裁 | 两个互相矛盾的经验，该采信哪个？ | 冲突未裁决 |
| 3 | `sbGate` 范围边界 | 这条经验是不是越界到了别的租户/领域？ | 记忆陷阱 |
| 4 | `raGate` 检索准入 | 这条召回在当前问题下成立吗？ | 错误上下文 |
| 5 | `ggGate` 治理 | 这个主体有权限看这条吗？ | 共享池串权 |
| 6 | `cuGate` 反事实效用 | 去掉它，答案会变差吗？ | 无用注入 |
| 7 | `bsGate` 预算选择 | 预算只够一条时，选哪条？ | 预算挤占 |
| 8 | `evGate` 证据溯源 | 它的证据还在吗？ | 无源之谈 |
| 9 | `apGate` 适用性 | 它的前提在当前场景成立吗？ | 张冠李戴 |
| 10 | `ocGate` 过期竞争 | 有更新的竞争者吗？ | 陈旧优先 |
| 11 | `fmrGate` 假记忆抵抗 | 这是助手自己说的，还是人确认的？ | 自说自话 |
| 12 | `tvGate` 时间有效性 | 它的有效期过了吗？ | 临时规则永生化 |
| 13 | `riGate` 修订完整性 | 新值写入了，旧值撤销了吗？ | 旧值仍在 |
| 14 | `cfGate` 整合保真 | 摘要丢了关键限定词吗？ | 压缩失真 |
| 15 | `dtGate` 依赖牵引 | 它依赖的前提失效了吗？ | 非局部失效 |
| 16 | `sgGate` Schema 漂移 | 表/字段/工具签名变了吗？ | 经验腐烂 |
| 17 | `spGate` 稳定-可塑 | 遇到挑战该改写、保留还是存疑？ | 错误覆写 |
| 18 | `cpGate` 上下文污染 | 这是当前任务上下文，还是历史日志？ | 把日志当现状 |
| 19 | `cfrGate` 关键事实路由 | 这条决定性事实只能靠桥接检索到吗？ | 该常驻的没常驻 |
| 20 | `srGate` 过期撤销 | 新证据真的取代了它遇到的旧值吗？ | 旧值仍 active |
| 21 | `alGate` 抽象生命周期 | 这条规则值得长期保存吗？ | 规则复制自己的错误 |
| 22 | `caGate` 一致性准入 | 它的事实被来源支持吗？ | 无支撑的细节 |
| 23 | `egGate` 经验组合 | 综合以上，这次到底用不用？ | 判据齐全但不会用 |

**输出契约**：

```ts
export type KnowledgeItem = {
  readonly schema: 'microglia.knowledge/1';
  readonly id: string;
  readonly namespace: string;          // 租户硬边界，检索永不跨越
  readonly kind: 'constraint' | 'exemplar' | 'negative' | string;
  readonly scope: KnowledgeScope;
  readonly when?: string;              // 条件先于陈述渲染；缺省不等于「总是」
  readonly statement: string;
  readonly payload?: Json;
  readonly evidence: readonly EvidenceRef[];
  readonly support: number;
  readonly contradictions: number;
  readonly confidence: number;         // 融合置信度
  readonly trust: number;
  readonly validFrom: number;
  readonly validUntil: number;         // Infinity 表示仍然成立
  readonly systemFrom: number;
  readonly systemUntil: number;
  readonly status: KnowledgeStatus;
  readonly applied: number;
  readonly succeeded: number;
};

export type KnowledgePack = {
  readonly items: readonly KnowledgeItem[];
  readonly ids: readonly string[];
  readonly rendered: string;
  readonly tokens: number;             // 字符/4 的估算，处处标注为估算
  readonly hash: string;
  readonly budget: number;
  readonly truncated: number;
};
```

**真实样例（渲染后）**：

```text
当问题问的是「退款进度」时：
订单 #4821 的退款已于 3 月 2 日发出。
（来源：客服 agent-17 于 2026-03-02 的纠正；有效期至 2026-06-30）
```

**怎么验证（证据 E）**：负面效果回放 schema `@14`，**20 门 / 255 例**：120 条被中和、12 条 fail-closed、87 条干净通过、36 条降权、51 次消融翻转；五个假设（三读者一致、可达性、消融可测、最严顺序、不新增静默）全部 HELD；零模型调用、CNY 0。

### L4 评分与判定 — `./grader`

**给大一新生**：机器能判的用机器判，判不了再请阅卷官；阅卷官上岗前也要考试 —— 和人类专家一致率要够高，换 A/B 顺序不能改口，不能让出题人兼裁判。

**实现要点**：

- `ScorerPlugin { kind, version, score(ctx) }` 注册；`cascadeScore` 按注册顺序分派；没有插件就给 `passed: null` + `unsupported`，**绝不偷偷调远端 judge**。
- 校准线：一致率 ≥ 0.9 且 κ ≥ 0.8 才准上岗；换序检测位置偏置；长度偏置通过率；默认拒绝 `judge.model === candidate.model`（同源），override 必须写进 run 元数据。
- 低置信度转 `INCONCLUSIVE`，而不是硬判。

**输出契约**：

```ts
export type Score = {
  readonly value: number;
  readonly passed: boolean | null;     // null = 未判，不是失败
  readonly channel: 'exact' | 'execution' | 'rubric' | 'judge' | 'human-vote';
  readonly explanation?: string;
  readonly judgeModelId?: string;
};
export type ScorerSpec = {
  readonly kind: Score['channel'];
  readonly ref: string;
  readonly version: string;
  readonly judge?: { readonly model: string; readonly promptVersion: string };
  readonly sourceHash: string;
};
```

**怎么验证**：一组 10 例的人工对照，若一致率 0.9 但 κ = 0.78 < 0.8 → 判**不准上岗**（这是真实的拒绝案例，不是假想）。行业锚点：MT-Bench 上 GPT-4 judge 与人类一致率 85%，人类之间 81%；JudgeBench 在自生成偏差下把 Claude-3.5-Sonnet 从 64.3% 打到 44.8%；RM-Bench 在风格偏置下平均 46.6%（低于随机）。

### L5 评估执行与发布门禁 — `./runner` + `./eval`

**给大一新生**：考场保证每人同样的桌子、钟、草稿纸；交白卷和写乱码都算参加考试（进分母）；成绩单要带置信区间；退步亮红灯，样本太少就说「说不准」，绝不假装通过。

**实现要点**：

- `runSuite(spec, suite, deps)` 纯编排，`deps = { solve, parse, scorer, now? }` 全注入。
- **预算在途预占**：在 `await deps.solve()` 之前同步记账，否则 4 并发会在极小预算下超支数倍 —— 这是该字段存在的实验依据。
- 解析失败产出 `parseError` 且 `passed: null`，**计入分母**。
- 聚合：Wilson 区间、pass^k、配对 bootstrap（固定 seed、固定重采样次数、同批 case 逐条配对）。
- `decideGate` 四态：`PASS / REGRESSION / INCONCLUSIVE / IMPROVEMENT`；样本 < 30 或区间跨零一律 `INCONCLUSIVE`；退出码 0/1/2。
- QCRI 九项发布清单做成 `resultChecklist(matrix)` 的必填项（指标、幅度、区间、成本、harness、数据集版本、scorer 版本、judge 异源标记、原始轨迹引用）。

**输出契约**：

```ts
export type Cell = {
  readonly score: number;
  readonly passed: boolean | null;
  readonly attempts: number;
  readonly tokens: number;
  readonly costUsd: number;
  readonly latencyMs: number;
  readonly parseError?: string;
  readonly scorerVersion: string;
  readonly channel: string;
  readonly trajectoryRef?: string;
};
export type AnswerMatrix = {
  readonly runId: string;
  readonly harnessHash: string;
  readonly suiteRevision: string;
  readonly columns: readonly string[];
  readonly rows: readonly { readonly caseId: string; readonly strata: JsonObject; readonly cells: Readonly<Record<string, Cell>> }[];
  readonly aggregate: {
    readonly pass1: number;
    readonly passK: number;
    readonly ci95: readonly [number, number];
    readonly totalCostUsd: number;
    readonly parseRate: number;
  };
  readonly events: readonly RunnerEvent[];
};
export type GateVerdict = {
  readonly verdict: 'PASS' | 'REGRESSION' | 'INCONCLUSIVE' | 'IMPROVEMENT';
  readonly delta: number;
  readonly ci95: readonly [number, number];
  readonly reason: string;
};
```

**真实样例（单格）**：

```json
{
  "caseId": "refund-suite#0001",
  "strata": { "task": "refund.status", "signal": "edit" },
  "cells": {
    "host-agent@model-A": {
      "score": 1, "passed": true, "attempts": 2, "tokens": 100,
      "costUsd": 0.002, "latencyMs": 10,
      "scorerVersion": "1.0.0", "channel": "exact",
      "trajectoryRef": "trace/run-A/refund-suite#0001/0"
    }
  }
}
```

**怎么验证**：12 题、重复 2 次、2 题不可解析、1 次瞬时失败触发重试 → `parseRate = pass1 = passK = 0.8333`、`ci95 = [0.5520, 0.9530]`、有序事件 83 条、`case.attempt` 25 次、QCRI 9/9；`Wilson(8,10) = [0.4902, 0.9433]`；60 对配对里退化 20 题 → `REGRESSION`（Δ = −0.3333，CI = [−0.45, −0.2167]），持平 → `PASS`，3 例 → `INCONCLUSIVE`。

### L6 无状态编排 — `./control-plane` + `./store` + `server`

**给大一新生**：调度室管全部业务，但**不存档案**。每次办事前，从你自己选的柜子把档案复印一份到桌面（`rehydrate`），按规则盖章（`transition`），把「要往柜子里放什么」写成清单（effects），交给跑腿的人执行（`applyEffects`）。调度室换人、换办公室、重启电脑，只要柜子没变，结果完全一样。

**实现要点**：

- `ControlPlaneStore` 端口：`get / put / del / query / appendEvent / listEvents / transaction / close`（全异步）。`listEvents` 是读侧，让周期元数据能从事件流重建。
- 纯函数核心：`transition(state, command, ctx) → { state, effects }`；`fold` 串行折叠。源码禁 `node:fs` / `node:http` / `fetch(` / `Date.now` / `Math.random` / `crypto.randomUUID` / `process.env`。
- 13 类命令：`dataset.create`、`dataset.fromTraces`、`evaluator.register`、`online.rule`、`experiment.record`、`experiment.compare`、`prompt.version`、`prompt.promote`、`label.attach`、`ablation.record`、`cycle.assess`、`rollback.prepare`、`gate.evaluate`。
- 4 类 effects：`store.put` / `store.del` / `event` / `gate`。
- `experiment.compare` 强制同 `datasetRevision` 与同 `harnessHash`，否则 `INCONCLUSIVE` —— 这是防「拿两套不同的尺子比分数」。

**输出契约**：

```ts
export type FlywheelCycleReport = {
  readonly cycleId: string;
  readonly suiteRevision: string;
  readonly baselineRunId: string;
  readonly candidateRunId: string;
  readonly delta: number;
  readonly ci95: readonly [number, number];
  readonly costUsd: number;
  readonly contaminationRate: number;
  readonly verdict: 'PASS' | 'REGRESSION' | 'INCONCLUSIVE' | 'IMPROVEMENT';
  readonly rollbackReady: boolean;
};
```

**怎么验证**：13 条命令 → 26 个 effects（`store.put` / `store.del` 各若干条，加 13 个 `event`、2 个 `gate`）；`deterministic = true`；三种 store（内存 / JSONL / 外部 HTTP）跑同一组命令得到同一个 `stateHash` 与 `effectHash`；JSONL 重启后状态不变；`contaminationRate` 与 `rollbackReady` 由事件重放恢复；`REGRESSION` 自动置 `rollbackReady = true`。

### L7 呈现与交互 — `server/agui` + `ui/*`

**给大一新生**：后端只按标准格式喊话（AG-UI 事件），前端可以是驾校配的屏幕，也可以自己带一块。屏幕能显示什么零件，要先跟后端「对暗号」（catalog 协商）；后端不会塞进来没登记过的零件。

**实现要点**：

- AG-UI 1.0：一次请求进、一条有序类型化事件流出；`CUSTOM` 事件承载 catalog 协商、`actionResponse` 与人审 `interrupt`。
- `ui/catalog`：组件用 Zod 定义 props，系统提示由组件库派生，前向引用让渲染器先画骨架。
- 安全边界：catalog 里没有的组件，后端渲染阶段就过滤；流式内容**绝不**当可执行 markup。

**输出契约**：

```ts
export type AgUiEvent =
  | { readonly type: 'RUN_STARTED'; readonly runId: string }
  | { readonly type: 'TEXT_MESSAGE_CONTENT'; readonly delta: string }
  | { readonly type: 'CUSTOM'; readonly name: string; readonly value: Json }
  | { readonly type: 'STATE_SNAPSHOT'; readonly snapshot: Json }
  | { readonly type: 'RUN_FINISHED'; readonly runId: string };
```

**真实样例（一次周期汇报）**：

```text
root = Card(["header","metric","gate"])
header = CardHeader("退款飞轮", "第 7 轮")
metric = Metric("pass^1", 0.8333, 0.02)
gate = GateBadge("PASS", "区间不跨零")
```

**怎么验证**：13 个事件覆盖 10 种类型，其中 4 条 `TEXT_MESSAGE_CONTENT` 携带 OpenUI Lang；自带 UI 与自定义 UI 消费同一事件流，`customLines = bundledLines = 4`、`sameSemantics = true`；未注册组件零泄漏；`actionResponse` 带 64 位内容哈希。

---

## 6. 每一层：功能、可借鉴的源码、文献与测评集

| 层 / 子路径 | 功能列表 | 源码级可复刻的领军实现 | 前沿文献 | 权威测评集 / 排行榜 |
|---|---|---|---|---|
| **L0 `./protocol`** | 内容寻址身份、40 个有效性门与顺序、`LaneAdapter` 五方法、Harness Card 字段集、三读者契约 | `EleutherAI/lm-evaluation-harness` 的 YAML task 与 `@register_filter`（注册与聚合分离）；`huggingface/lighteval` 的 `SampleLevelMetric`；`stanford-crfm/helm` 的 Scenario/Adapter；`cortex-core/ontology` 的 SHACL 一致性套件 | OTel GenAI 语义约定；HAL（arXiv 2510.11977）；Harness Card（arXiv 2605.23950） | W3C SHACL conformance；HELM 可复现配方；Open LLM Leaderboard |
| **L1 `./capture` `./browser` `./transport`** | begin/recall/feedback/forget、候选包与血缘、污染标记、outbox、六端点只读面、MCP 两工具、OTel span、签名 webhook、成本记账 | `langchain-ai/langsmith-sdk`（tracing key、trace+feedback、在线 evaluator 采样）；`arize-ai/phoenix`（OTel/OpenInference、版本化 dataset、气隙自托管）；`braintrustdata/braintrust-sdk`（`Eval()`、local/remote 双模）；`promptfoo` 自定义 provider | SWE-bench Pro V2（arXiv 2610.24206）；ABC（arXiv 2507.02825）；MT-Bench / Chatbot Arena | 无公认 trace 质量榜（自建 SLO）；LongMemEval-S / LoCoMo 作行为锚 |
| **L2 `./factory` `./sql`** | 候选收编、G1–G7、`suiteRevision`、holdout、血缘与污染监测、组合造题、评估器进化 | `SWE-bench/SWE-bench`（fail-to-pass / pass-to-pass）；`sierra-research/tau2-bench`（组合原子动作 + pass^k）；`lmarena-ai/Arena-Hard-Auto`；`open-compass/opencompass`；`microsoft/EvalOpt` | ABC；SWE-bench Pro V2；Leaderboard Illusion（arXiv 2504.20879）；EvalOpt（arXiv 2612.02431）；τ²-bench（arXiv 2506.07982） | ABC 13 条；SWE-bench Pro V2（642 + Hard 51）；τ²-bench；BIRD（EX / R-VES）；Terminal-Bench；LongMemEval / LoCoMo |
| **L3 `./distill` `./apply`** | 价值准入、23 门、弃答、条件渲染、pack 预算、SFT/DPO/KTO 导出、可证明删除、review ledger | `cortex-memory`（`CortexMemory` / `DisclosureSession` / `SearchIndex`）；`cortex-core`（`decideWrite` / `decideRetrieval` / `strategicEvict`）；NVIDIA Flywheel（Customizer / Datastore / 人审推广） | WikiTrace（arXiv 2611.14320）；MemHarness（arXiv 2607.28272）；记忆税（2026-11）；Memory Curse（arXiv 2605.08060）；Selective Retention（arXiv 2606.29178）；SF-AMS（arXiv 2607.22562） | LongMemEval-S、LoCoMo、BEAM、MemoryAgentBench 的**记忆开关消融**；MemBench；成本/TCO 对照 |
| **L4 `./grader`** | ScorerPlugin、cascade、κ/一致率校准、位置与长度偏置、同源拒绝、judge 审计、低置信转 INCONCLUSIVE | `UKGovernmentBEIS/inspect_ai`（`@scorer` + async scorer）；`promptfoo`（assert → llm-rubric / javascript）；`openai/evals` model-graded registry；`cortex-eval` 的 `planAudit` / `summariseAudit` / `nameScreen` / `numericScreen` | MT-Bench（arXiv 2306.05685）；JudgeBench（arXiv 2410.12784）；RM-Bench（arXiv 2410.16184）；ABC O.c.1 | JudgeBench、RM-Bench、RewardBench、MT-Bench、Arena-Hard-Auto、EvalOpt held-out 决定性对 |
| **L5 `./runner` `./eval`** | runSuite、重试并发、预算预占、解析失败入分母、Harness Card、AnswerMatrix、Wilson/pass^k/配对 bootstrap、CI 退出码 | `promptfoo`（声明式 case + assert + CI 退出码，最该直接复刻）；`inspect_ai`（Task = dataset + solver + scorer、日志重试恢复、沙箱 provider）；`braintrust-sdk`（`bt eval --json` + reporter）；`harbor-framework/terminal-bench`；`princeton-pli/hal-harness` | Harness Card；HAL（21,730 rollout ≈ $40k）；QCRI《When the Benchmark Measures the Pipeline》；METR time horizons | SWE-bench Pro V2 双评分、HAL 日志与成本、τ² pass^k、BIRD、Terminal-Bench、WebArena / OSWorld / GAIA、HELM |
| **L6 `./control-plane` `./store` `server`** | dataset / evaluator / online rule / experiment / compare / prompt / label / ablation / cycle / rollback；纯函数 + 事件重放 | `langsmith-sdk` 自托管服务清单（反面账单）与其「可配置外部存储」（正面参照）；`braintrust-sdk` 的不可变实验快照；`phoenix` 的 prompt 管理与人审标注；NVIDIA Flywheel Orchestrator（统一控制平面） | 功能核心/命令式外壳（Functional Core, Imperative Shell）；Leaderboard Illusion 的数据访问对称性审计 | 跨客户污染率 / 漂移（自建）；Pro V2 的按系统分列与 Arena 审计口径 |
| **L7 `server/agui` `ui/*`** | AG-UI 事件编译/解码、catalog 协商、OpenUI Lang 编译、派生提示、骨架、actionResponse、interrupt | `ag-ui-protocol/ag-ui`（MIT，31 事件 8 族）；`thesysdev/openui`（MIT，OpenUI Lang、Zod 组件、catalog 协商）；`@openuidev/langchain`（stateless + Web 标准 + AG-UI SSE）；`CopilotKit` | AG-UI 1.0 规范；生成式 UI 的安全模型（catalog 即边界） | OpenUI 官方 token efficiency benchmark；AG-UI Dojo 一致性；自带 UI 与自定义 UI 同流语义等价实验 |

**科学验收的四条纪律**：

1. **先定尺子再冲榜**：任何分数必须随 `harnessHash`、`suiteRevision`、`scorerVersion`、judge 异源标记、成本与区间一起落盘。
2. **四层验收线**：L1 自建数据质量 SLO；L2 ABC 13 条 + Pro V2 双向门禁 + 污染审计；L4 一致率 ≥ 人类之间、κ ≥ 0.8、换序通过、同源禁用；L5 配对下界 > 0 才判显著，样本不足一律 `INCONCLUSIVE`。
3. **三个可发表位**：结果数据质量（行业空白）、评估器可进化（复刻并扩展 EvalOpt）、harness 可复现（Harness Card + pristine 重评）。
4. **反面实验每轮必跑**：trivial agent / 空回答 / oracle 三类对照、judge 换序、同源 judge、冻结主集 + 影子集、预算耗尽、污染注入、未注册组件、删掉 server 与 ui 后的 SDK 独立全链路。

---

## 7. 自研还是引入：逐层清单与 npm 裁决

**选型原则**：能被一个稳定接口替换的通用能力一律引入；**产品语义与测量口径一律自研**。引入项都能删掉而不影响 headless。

### 7.1 逐层

| 层 | 自研 | 引入 | 理由 |
|---|---|---|---|
| L0 | 契约、canonical 哈希与纯 JS SHA-256、门词表与顺序、Harness Card 字段 | `ajv`；Cortex 结构化 type-only | 契约是唯一真源；校验是通用能力；哈希必须同构 |
| L1 | 采集语义、候选包、三向分叉、污染标记、outbox、签名 webhook、质量 SLO | Cortex 记忆内核（宿主注入）、`@opentelemetry/api`、`hono`（仅 server） | 记忆准入是成熟内核；产品只定义「什么算带结果数据」 |
| L2 | G1–G7、`suiteRevision`、血缘与污染策略、holdout、`evolve()` 验收线 | Cortex ontology / eval 的指纹与加载器、`ajv`、`rca-bench-factory`（组织内唯一真源） | 门禁必须与组织质量协议同源 |
| L3 | 23 门、条件渲染、pack 预算、SFT/DPO/KTO 映射、可证明删除 | Cortex 价值门 / Platt / `MemoryGraph` / `strategicEvict` | 「纠正即知识」是差异点；认知算法交给已验证内核 |
| L4 | cascade 顺序、同源拒绝、INCONCLUSIVE 哲学、`evolve()` 冻结划分 | Cortex judge / audit / screen、`ajv` | 判定可插拔；「谁有资格判」是产品规则 |
| L5 | RunSpec、Harness Card、AnswerMatrix、预算预占、事件流、配对门禁、CI 退出码 | Cortex benchmark / ablation / 统计 / worker / replay；`p-limit`；`vitest` | 统计与执行器复用已发表仪器；测量口径自研 |
| L6 | 13 命令语义、纯函数核心、功能面、周期报告、回滚、污染与漂移、事件重放 | `ajv`（命令校验）、`hono`（仅壳）；**无数据库驱动** | 核心无状态、不耦合数据库 |
| L7 | AG-UI 编译器、catalog、OpenUI Lang 语句、骨架、actionResponse / interrupt | `@ag-ui/*`、`@openuidev/*`（全部可选 peer）、`zod` | 协议与渲染器是标准件；catalog 与事件语义是产品资产 |

### 7.2 多选项裁决（带本轮实测）

**（1）运行时契约校验：`ajv` vs `zod` vs `valibot`**

同一份 `EvalCase` 形状（正则 id、枚举 scorer、64 位哈希、嵌套对象、`additionalProperties: false`），预编译、20,000 次预热、200,000 次有效/无效交替、3 次取中位数（证据 B，Node v22.13.1）：

| 库 | ops/sec | 相对最快 | 备注 |
|---|---|---|---|
| **ajv 8.20.0（推荐）** | **4,385,618** | 1.00× | 默认 fail-fast |
| ajv 8.20.0（`allErrors: true`） | 3,010,285 | 0.686× | 需要全量错误时 |
| valibot 1.6.0 | 554,623 | 0.127× | 轻量、tree-shakable |
| zod 4.6.7 | 473,965 | 0.108× | DX 最好 |

三库对有效 / 无效 / 多键三个边界样本**判定完全一致**（`agreementAcrossLibraries = true`）。

裁决：**ajv**。理由是「JSON Schema 是唯一真源」——服务端、CLI、Python 侧可以共用同一份 schema；实测约为 zod 的 9.3 倍、valibot 的 7.9 倍，适合 factory 批量收编与 runner 装载用例的热路径。zod 保留在 OpenUI 组件 schema 与开发期 DX（生态本身用 Zod 定义组件）；valibot 作为浏览器侧可选轻量方案。

**（2）包结构：单包 + 子路径 vs 一层一包**

裁决：**单包 + 子路径**（服务端与前端独立）。实测：同一份源码，包根 63,733 B，`./delivery` 5,003 B；内部发布边可从 5 条降到 1 条；SDK 硬依赖 0。反方论点（「N 个包 = N 个可信发布者、N 次 bootstrap、版本锁定机器」）在 6 个包的规模上已经成立，而用户收益为零。

**（3）前后端协议：`AG-UI + OpenUI Lang` vs `json-render` vs `A2UI` vs 裸 HTML**

裁决：**AG-UI + OpenUI Lang**。`@openuidev/langchain` 官方就走「OpenUI through AG-UI」；行式 DSL 的前向引用天然给骨架渲染；catalog 协商 + 组件 schema = 安全边界（AG-UI 规范明确 MUST NOT 把流式内容当可执行 markup）；`CUSTOM` 与 `interrupt` 覆盖人审。`json-render` 渲染器更广但 token 更多、无 catalog 协商；A2UI 是互补层不是替代；裸 HTML 需 iframe 沙箱且输出不稳定。

**（4）测试框架：`vitest` vs `jest`** — vitest：原生 ESM/TS、零额外转换、与 Jest API 兼容；本仓库 7,600+ 测试在两核 CI 上限内稳定跑完。

**（5）并发闸：`p-limit` vs `bottleneck`** — p-limit：单职责、无后台队列，符合纯函数 Runner；预算预占自研。

**（6）嵌入存储：`better-sqlite3` vs `sqlite3`** — better-sqlite3（Cortex 同选）：同步 API 在事务插入上显著快于异步封装；作为可选 peer，只从 `server/stores` 可达。远程用 `pg`，浏览器用 OPFS / IndexedDB。

**（7）HTTP 面：`hono` vs `fastify` vs `express`** — hono：原生 TS、体量小、Web 标准 Request/Response（与 AG-UI SSE 对齐）、edge 兼容；只读面不追吞吐。**只在 server 包硬依赖**，SDK 闭包禁其可达。

**（8）可观测：`@opentelemetry/api` + OpenInference** — GenAI 语义属性标准化，可接 Phoenix / LangSmith / MLflow / Weave；自研只保留签名 webhook 语义与 `SpanSink`。

**（9）本地模型：`@huggingface/transformers`（可选 peer）** — 与 Cortex `./local` 档一致；浏览器用 `./web` 零依赖档；类型检查用 `tsc --noEmit`，脚本用 `tsx`，避免把 transformer 拖进发布产物。

---

## 8. 实验验证总表

| 编号 | 被验证的结论 | 实测 |
|---|---|---|
| A | 记忆税真实存在，但稀疏、且注入层面不可分 | dev −1.369pp（CI [−2.74, 0.00]）、train −0.714pp（p = 0.017）；oracle 上限 +3.064pp；拟合门 −0.065pp / 弃答 93.68%；AUC 0.5023 / 0.5050 / 0.5400 |
| B | 三库判定一致；ajv 最快 | 4,385,618 / 3,010,285 / 554,623 / 473,965 ops/s |
| C | 子路径确实省钱；包根可移植 | 65,360 / 21,950 / … B（R297 后包根 65,360，上限 65,600）；修复后 `forbidden = []`，`bare = []` |
| D | 文档引用的 Cortex 符号全部存在；运行时零耦合 | 77/77 符号；422 个源文件 0 导入 |
| E | 24 门可回放、可消融、三读者一致 | **24 个运行时门**；回放覆盖 20 门 / 255 例（120 中和 / 12 fail-closed / 87 干净 / 36 降权 / 51 翻转），H1–H5 全 HELD；签名门因 BIRD 上无方差而未进回放，贡献由族键对照与 13 个接线用例定价；CNY 0 |
| F | 全量测试与四维覆盖率 | `pnpm test`：7,600+ 用例全绿，四维 ≥ 95% |
| G | 包体预算不漂移 | core raw **65,360 / 65,600 B**；gzip **21,950 / 22,050 B**；`--probe` 证明减半预算被拒 |
| P | 可移植闭包有守门测试 | `portable-closure.test.ts` 5 用例（含「walker 能失败」的自检） |
| H | **换单位的增益属于粗化，不属于身份**（R298 修正 R297） | 纯函数回放（R297）：族 203 → 116、准入 6.4% → 14.7%、净 +0.09pp → +0.49pp（p=0.0005）。真写路径三臂（R298）：语句键 / family+守卫 / 仅形状 = items 187 / 186 / 22（dev）、939 / 929 / 113（train）；准入 6 / 6 / 7 与 6 / 6 / 13；净 +0.00 / +0.00 / +0.65 与 +0.36 / +0.36 / +1.21（p 1.0 / 1.0 / 0.121；0.063 / 0.063 / 0.0009）。**产品臂与语句臂相同 ⇒ +0.49pp 是「把同 (kind, scope) 下所有 claim 合成一条」买来的**，¥0 |
| I | 文本前提在归纳中不守恒 | `premise_every` = **0/116**（train）：没有任何一族做到「每一条表述都写了前提」。这是「前提必须是数据」的实证理由 |
| J | 第 24 门确有边际贡献（合成切片） | 20 schema × 6 规则、查询声明零 scope：gate off 跨 schema 泄漏 **95.0%**（342/360）、同 schema 保留 100%；gate on（`minFacets: 2`）泄漏 **0.0%**、保留 100%、弃答 100%。零模型调用，¥0 |
| K | 写路径的合并不静默吞掉相反规则 | `sameClaim` 拒绝 payload 不一致的合并（"cancel before shipping" vs "never cancel" 保持两条并计 `contradicted`=1）；`mergeFloor` 的 0.6 借自 0.700/0.533 标定；迁移在合成 store 上幂等（第二次 `collapsed=0` 且 store 逐字节不变） |

---

## 9. 风险与非目标

| 风险 | 一手依据 | 缓释 |
|---|---|---|
| 自污染 / 开卷考试 | Leaderboard Illusion 显示少量同分布数据可带来最高 112% 相对增益 | 血缘时间戳 + 冻结版本 + 影子集 + 异源替换 + 评测默认禁网 + pristine 重评 |
| 同源 judge | JudgeBench 64.3% → 44.8%；RM-Bench 46.6% | 默认拒绝同源；每 run 报异源标记与换序/长度偏置；关键场景只用确定性 scorer 或人工 |
| 记忆税不可见 | 实测 AUC ≈ 0.5；MemHarness 76.4 → 70.1 | 语义门而非预算门；每个门一个可证伪的消融；神谕上限公开（+3.06pp） |
| 文本前提不可用 | R297：`premise_every` = 0/116，同一族内有的表述写前提有的不写 | 前提搬到数据层（`signatureOf(scope)` 派生的 facet），fail-closed 求值；不再试图从文本判前提 |
| harness 漂移 | 单字段可致 > 80pp 差异；大量字段文档不可复现 | lane 版本进元数据并签名；2×2 Harness Card 矩阵；QCRI 九项必填 |
| 成本失控 | HAL 21,730 rollout ≈ $40k | 预算一等字段 + 在途预占 + 分层抽样 + judge 缓存 + 进化资源上限 |
| SDK 变服务 | 四个变质信号：`apiKey`、`organizationId`、`pollUntilDone`、无本地 fallback 的远端调用 | 静态守卫 + offline 文档 + 「删除 server 与 ui 后全量测试通过」合入门 |
| 控制面被塞进数据库 | LangSmith 自托管服务清单 | 核心禁用符号静态检查；端口全异步；三 store 同哈希 + 事件重放 |
| UI 锁死宿主 | AG-UI 把 producer/consumer 分角色约束 | 事件流为唯一后端契约；前端依赖全为可选 peer |
| 子路径边界腐化 | 本轮两条真实缺陷（`node:fs` 泄漏、缺 `default`） | 闭包游走 + `--self-test` + 闭包测试 + exports 形态断言 |
| Cortex 未发布 | registry 404 | 结构化契约 + 可选 peer + 投影适配器 |
| 与 `rca-bench-factory` 撞车 | 它已有 G1–G5、golden-master、官方 scorer | schema 与门禁注册表唯一真源；CI 含一致性检查 |

**非目标**：不做 Runtime Agent Harness；不内置 judge 服务 / 向量库 / 队列 / 数据库驱动；不把 node 面扩成可远程发起评测的服务；不自研 Elo 榜单；不复制基准题目或 gold；不做 UI 完整度竞赛；不把控制面做成有状态服务；**不做第三个 scope 或第二个 SDK 包**；不进入 nl2sql / text2charts / data2charts 赛道。

---

## 10. 术语与口径

| 术语 | 口径 | 归属 |
|---|---|---|
| 带结果数据 | 输入 + 执行轨迹 + 人的干预 + 最终结果 | L1 |
| 候选评测样本 | 未过门禁、未定 scorer、未划 holdout 的 eval 行 | L1 出口 |
| Suite / `suiteRevision` | 输入 + 「什么算对」+ 运行规则 + 内容寻址版本 | L2 |
| Scorer / Grader / Judge | 判定角色与实现；judge 是其中一种 | L4 |
| AnswerMatrix | 一次「版本 X 在数据集 Z 上得 Y」的完整矩阵 | L5 |
| GateVerdict | 四态判定：PASS / REGRESSION / INCONCLUSIVE / IMPROVEMENT | L5 |
| ControlPlaneStore | 控制面唯一持久化端口（8 个异步方法，含 `listEvents`） | L6 |
| 发布单元 / 子路径 | 三个安装单位 / 十六个显式职能入口 | 结构 |
| AG-UI 事件流 | 后端 → 前端唯一契约 | L7 |
| 记忆税 | 记忆带来的负净收益；本文用「注入导致的正确→错误」计数 | L3 |
| 三读者一致 | 同一 fixture 驱动 TypeScript 产品、独立 Python reader、认证 manifest，逐字段同判 | 全程 |

> **共同语言**：先把带结果数据分叉成教材、考卷原料、阅卷校准样本；让门禁在写入选、在检索选、在发布选；让每一次判定都带区间与成本；让核心零状态、存储归宿主、UI 可替换。**用户只装一个包，另外两个可选。**

---

## 11. 来源

**本仓库实读**：`packages/*/package.json`、`packages/core/src/**`（`kernel/types.ts`、`apply/pack.ts`、`memory/*`、`capture/*`）、`vitest.config.ts`、`scripts/bundle-size.mjs`、`eval/results/negative-effect-replay.json`、`eval/results/poc-sota-bird-{train,dev,R26-channels}.json`；`experiments/r293/{harm,validation,packaging,conformance}` 四个实验。

**外部（2026-12-13 读取）**：NVIDIA Data Flywheel Blueprint `docs/01-architecture.md` 与 NVIDIA 数据飞轮术语页；LongMemEval 榜单（lacuna.tiptreesystems.com）与 LoCoMo/LongMemEval 记忆系统横评（evermind.ai、p-0.io、wizwand）；LongMemEval-V2 榜单（benchmarklist.com）；MemHarness（arXiv 2607.28272）；WikiTrace（arXiv 2611.14320）；FGSE（arXiv 2611.14326）；The Memory Curse（arXiv 2605.08060）；Selective Memory Retention（arXiv 2606.29178）；「记忆税」（UIUC 等，2026-11）；AG-UI 1.0 规范；OpenUI（thesysdev/openui，MIT）；`@openuidev/langchain` API 文档；`AgentiX-E/cortex` master（五包源码与导出）。

---

## R299 · 产品侧：今天能承诺什么，不能承诺什么

### 今天能承诺的

**一个不会把宿主变差的记忆层。** 四条写侧规则是 fail-closed 的，读侧九道门是链式的、取最严标签的；在自己的 BIRD 录制上，原样服务的读数是 −1.37pp（dev，1,534 题）与 −0.71pp（train，7,000 题），两者都小于各自折叠能分辨的效应（1.96pp / 0.82pp）。

这句话的意思是：**它在测量精度内等于没有加**。对于把记忆层当作「风险项」来评估的客户，这是可以签的承诺——不是「提升 N 点」，而是「不会悄悄拖低」。

### 今天不能承诺的

**「提升任务成功率」。** R297/R298 报过的正数（+0.49 / +0.65 / +0.36pp）在本轮被证明是 in-fold ceiling：规则用条目在被评分那批题上的输赢来决定要不要服务那批题。把每条条目的引用分半、一半拟合一半打分之后，dev 从 +7.95pp/引用 变成 −0.73pp/引用，train 从 +21.36 变成 +1.99。

**「调 minCoverage 就能提升」。** 三条 outcome-blind 特征、七档阈值，dev 上最好的一档收益是 0.00；把 10% 保留率地板撤掉也一样。它买到的是静默，不是价值。

### 对用户的实际建议

1. 如果你的语料是「少量通用建议反复注入很多题」，预期是静默：这是规则在工作，不是配置错了。
2. `minCoverage` 用来防已知坏 pack，不要用来「提纯」。
3. 想知道自己的 store 是「大」还是「有料」：数不同语句，不要数条目。参考值：186 个条目 = 68 句 = 2,971 次注入。
4. 任何一份声称记忆带来个位数百分点提升的报告，先问它「拟合在哪一半、打分在哪一半」。

### 路线

写侧参照物（要求 claim 指名它约束的列/表/算子，`field` facet，指名率目标 ≥80%）是下一个 P0；随后是一次 400 题、¥3–4 的复蒸，用来验证「指名之后是否更可迁移」。在此之前，产品文档不会出现任何准确率增益声明。

---

## R300 · 产品侧：一个省 token 的开关，不是一条提分的开关

### 今天能承诺的

**一个可以把聚合 claim 挡在门外、并把已有的撤回的开关，它的价格已经被测过。**

```ts
await mg.distill({ rejectAggregates: true });            // 挡住新的
await retireAggregateClaims(store, { now: Date.now() }); // 撤回已有的
```

在 800 道配对 dev 题上，把这类 claim 从 pack 里全部拿掉：**准确率 −0.25pp（95% [−1.50, +1.00]）**，同时 pack 平均字符数 1,045 → 872（−18%）、中位数 2 → 1、8.75% 的题失去全部 claim。在 BIRD 录制上它撤回 store 的三分之一（186 → 120 条），仍有 91% 的题被服务。

所以它的卖点是**尺寸**：同样的准确率，更少的 token。这不是一个可以拿来宣传「记忆更聪明」的开关。

**一个可审计的撤回。** 被撤回的条目不删除，保留证据并写上 `statusReason: 'aggregate-screen'`。你随时能回答「为什么这条不见了」。

### 今天不能承诺的

**「打开它会提升准确率」。** 这是我们上一版许诺过的方向，这一轮把它测了，答案是 no：观察性的 −2.98pp 在配对臂上变成 −0.25pp，而在真的装着聚合 claim 的那 209 道题上是 0.00pp。原来那个数说的是**检索会把这类句子端给哪一类题**，不是这类句子在伤害。

**「更短的 pack 更好」。** 方向也反了：截断到一条是 **−1.75pp**，28 道坏 / 14 道好。如果你的产品里有一条「只发最相关的一条」的路径，这条读数是对它的反对票，不是支持票。

**「非聚合的 claim 一定有用」。** 那一半在 dev 读 +0.96pp、train 读 +0.21pp，都小于各自折叠的可分辨率。诚实的说法仍是「不伤害」。

### 对用户的实际建议

1. **先数**：store 里有多少条 statement 含 `count`/`sum`/`avg`/`min`/`max`？BIRD 录制里是 29%（窄口径）到 40%（宽口径）。
2. **再量**：`retireAggregateClaims(store, { dryRun: true })` 看会撤回多少、还剩多少题有 pack。
3. **只在为省 token 时开**：如果撤回后仍有 ≥80% 的题被服务、且你在意输入长度，打开它——预期是「同样的准确率，更少的字」。不要预期分数上升。
4. **不要为了「变短」而截断到一条**：那是目前唯一有负读数的形态。要看 pack 大小分布，不要看平均数。

### 路线

`rejectAggregates` 的默认值不跟随这一轮上升，因为它**已经是最终的 false**：R300 登记时写死了三值判决，读回落在 `null`，于是「翻默认」这个动作被永久取消——除非出现一个新的谓词，并且它能给出**同题、单变量、非从结果反推**的对照。

产品侧下一个动作不在写侧：第 25 门（`proposerValue`）已经接进 `buildPack`，接下来是它的两个消融与三个读者，然后才是宿主级的配对读数（cortex 作记忆层，≤ ¥40）。在拿到那笔读数之前，产品文档不会出现任何准确率增益声明。
