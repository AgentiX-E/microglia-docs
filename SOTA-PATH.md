# SOTA 关键路径（R470 重排，R471 更新 P2 结论，R472 澄清 P1b 的依赖方向，R473 更正 P3 与账本，R474 更正依赖方向与并发发布，R474b 更正 P1 不是 P4 硬前置，R474c 更正 cortex 可同步、官方协议无需等待，R474d P4 暂停 + cortex 为运行时端口）

> **并行产品线（2027-01-02）：** 产品侧执行计划在 **`PRODUCT-ROADMAP.md`**（38 轮 `PR1`–`PR38`，CNY ≤ 8，含无状态服务端、存储契约与默认单机后端、LangSmith/LangFuse/CopilotKit/EvalOpt 42 例复刻、权威方法套件）。本文件继续只记 SOTA 线（下一轮 `R528`：零调用 48k 60 条残差解剖，3 h，¥0）。两线**共享付费上限池**：产品侧付费（PR20 ¥1 + PR25 ¥2 + PR38 ¥5）与 S 线单臂 ≤¥3 都不改变彼此的预注册门禁；同一时刻只允许一条付费任务在跑；凭据只从环境变量注入。

**写于 2026-12-29 00:50 GMT+8，Lambertyan；R471 更新于 2026-12-29 07:40 GMT+8；R472 澄清于 2026-12-29 08:54 GMT+8；R473 更正于 2026-12-29 09:16 GMT+8；R474 更正于 2026-12-29 09:53 GMT+8；R474b 更正于 2026-12-29 11:20 GMT+8；R474c 更正于 2026-12-29 11:35 GMT+8；R474d 记录于 2026-12-29 11:58 GMT+8。**

> **R474 更正（依赖方向与发布，取代 R472 的 §2.1）：** 测评对象是 **microglia**，不是 nl2charts。
> 宿主线（nl2charts 场景）的 Eval 夹具已搬进 microglia 仓：根 `devDependencies` 以**精确版本
> `1.0.0`** 依赖**已发布**的 `@agentix-e/nl2charts-ai`，记忆侧从 **workspace** 解析
> `@agentix-e/microglia@0.3.0`（**不需要 npm publish**），`pnpm eval:nl2charts-host-lane -- --check`
> 以脚本化 provider 验证接线：8/8 对 0/8、+100.00pp、p=0.0078125、0 次模型调用、¥0（`mode: "seam"`，
> 非准确率声明）。产品三包零 nl2charts 依赖、任何工作流都不 clone `AgentiX-E/nl2charts`。
> **P1b 不再是 microglia 路线的硬前置，也不依赖 P1**：nl2charts 仓自己的去 pin 只是该仓维护；
> 发布动作改为三包**同版本并发**（`release.yml` 校验版本一致后并行 `npm publish`，无顺序依赖）。
> **R474b 更正（P1 不是 P4 的硬前置）：** P1（真实 npm 发布，15 分钟，¥0）只决定外部复现时用
> `npm install @agentix-e/microglia@0.3.0` 还是用 git commit/tag pin，不是 P4 公开榜提交的技术前置。
> P4 的真正阻塞是外部依赖：cortex 最新代码（记忆层，评估对象是对 cortex 的增益）与官方协议/榜方接纳。
> 当前没有可付费确认候选，新钱上限 ¥0。详见 §2.1 与 §7。
>
> **R474c 更正（cortex 可同步，官方协议无需等待）：** `AgentiX-E/cortex` 是公开 MIT 仓库
> （2026-12-29 11:00 GMT+8 仍有 push），最新代码可 `git clone` + build 直接用——microglia 已有
> `.github/workflows/cortex.yml`（clone → install → build → `scripts/cortex-conformance.mjs`
> 逐字段对账）与 `eval/results/history/cortex-gain-r428.json`（`cortex_latest_checked` sha
> `db228a95`，净增益读数 0.772 → 0.802，配对 +3.0pp，p=0.0059，n=500）；`@agentix-e/cortex-*`
> 未上 npm（404），但**不需要发布**。**「官方协议全量复现（¥550 级）」也不是等待某个协议发布**：
> LongMemEval / LoCoMo / ALFWorld 等 benchmark 的官方 harness、prompt、judge 与全量 split 都已
> 公开；它指按官方评测流程跑全量 split 的复现成本（中心 ~¥550 离峰，区间 ¥300–850，峰值
> ¥900–1,600），此前按用户指令永久排除。P4 的公开榜提交因此不是「等外部依赖」，而是两个可执行
> 但未获批准的动作：(a) 按官方协议跑全量复现（需预算批准），(b) 向榜方提交可复现条目并获接纳。
>
> **R474d 记录（P4 暂停 + cortex 是运行时端口，不是包依赖）：** 用户指令（2026-12-29 11:58）
> **P4 暂时不做**。同时澄清依赖事实：microglia 生产侧**不依赖任何 `@agentix-e/cortex-*` 包**——
> 三个可发布包（`@agentix-e/microglia`、`-ui`、`-server`）的 `dependencies` / `peerDependencies` /
> `optionalDependencies` 均为空/无 cortex，生产源码与构建后 dist JS 中没有任何 cortex import；
> cortex 以「结构存储契约（type-only）+ 宿主注入 `CortexStorage` 对象」的方式在运行时接入，
> `toCortexMemory` / `toCortexFact` / `CortexJournal` 是 microglia 自己的纯函数；`.github/workflows/
> cortex.yml` + `scripts/cortex-conformance.mjs` 只是 dev CI 的 clone+build 契约对账，不进发布产物。
> **结论：microglia 可独立发布，不需要等 cortex 发布；也不应把 cortex 改成 npm 运行时依赖**（那会把
> 发布顺序重新耦合到 cortex，且运行时并不需要 cortex 的代码）；cortex 发布后至多把契约副本换成
> `import type`（可选清洁化，非前置）。由 `cortex-dependency-direction.test.ts`（4 测）固化。
>
> **R471 更新一句话：** P2 的零调用部分已完成并回答——伤害由**未佐证的条目**主导而非剂量；胜者是
> **entry 级佐证门**（`votes >= 1`），而它已经是产品默认（`minEvidence = 1`）。证据见
> `eval/results/poc-alfworld-negative-effect-r471.json` 与本文 §5。因此 P2 不再是「待开始」的 0.5–1 天
> 项目：**没有新的可付费确认候选被预注册**，剩余路径是 P1（npm 凭据，15 分钟，¥0）→ P1b（宿主侧去 pin，
> ≤1 小时，¥0）→ P4（外部 1–2 周，¥0）。新钱上限见下方 R473 更正（¥0，无预注册候选）。
>
> **R472 澄清（依赖方向）：** P1b 不是「microglia 的测评依赖 nl2charts」。它是 **nl2charts 消费方去 pin**：
> nl2charts 仓的 `ci.yml` / `release.yml` / `microglia-live.yml` 目前 `git clone` microglia 并 checkout
> `f6688c22`（R469）后 `pnpm build`，因为 npm 上没有 0.3.0；P1b 是把这段换成
> `@agentix-e/microglia@0.3.0`，所以它**定义性地**依赖 P1（没有 P1 就没有可换的包）。宿主侧测评夹具
> （`test/fixtures/microglia/*` 与 `eval/bird/microglia-live.ts`，P3 的 `semantic` slice 走同一条链路）
> 也住在 nl2charts 仓内，方向是 **nl2charts(eval) → microglia(pinned source)**，不依赖 P1；microglia 本仓
> 的 `eval/` 没有对 nl2charts 源码的构建期依赖（只有 `domainPack: 'nl2charts'` 的 pack 配置）。详见 §2.1。
>
> **R473 更正（P3 与账本，两处旧账错误）：** ① 本表旧版把 `P3 nl2charts semantic 512` 写成「尚未开始」——
> 它 2026-12-20 就已在 nl2charts `microglia-live` 跑过（run `50559985521`，mode `semantic`，512 题）：
> control 95 / memory 95、净胜 0、p=1.0、账单 **¥4.1548** / 上限 ¥5.40，预注册 bar（净胜 ≥20 且 p<0.05）
> **未达到**。同 lane 还有 12-19/12-20 三次：probe 24 题（+2，p=0.625，¥0.1620）；fresh-store all 1,532 题
> （−2，p=0.878，¥7.2103，构造上不可达 bar）；train-warm-up all 1,532 题（+13，p=0.0984，未达 bar ≥16，
> ¥32.0794）。② 旧账「nl2charts 独立 lane ¥0.4171」只记了 12-28 两次探针（¥0.2559 失败 + ¥0.1612 成功），
> 漏了前述四次 **¥43.6065**；nl2charts lane 实际现金 **¥44.0236**（成功记录 ¥43.7677）。更正后：**没有**
> 预注册的新付费候选，剩余新钱上限 **¥0**；路径只剩 P1（npm 凭据）→ P1b → P4。详见 §6。

这份文档回答一个问题：截至 R469，文档里写着的「剩余步骤」是不是以最低成本、最快速度拿到
SOTA 的路径。**答案是不是。** 下文先给出为什么，再给出重排后的关键路径、每一步的验收标准、
预计时间与金钱，以及本轮（R470）已经执行到的位置。

## 0. 结论先行

- **停止把付费预算投在 ALFWorld 134 局上继续压块/加条。** 这一 lane 已经饱和：常驻默认
  `nonav` 132/134 = 98.51%，`noretry` 四次复现 134/134；块与块之间只差 1–2 局
  （0.75–1.5pp），而该盘 134 局的 MDE 是 2–4pp（对 none 16pp）——低于分辨率。R465–R469 五轮
  合计约 ¥44（31 万 calls）买到的是「块的最小充分集」与「跨 split 转移」两项描述性科学结论，
  没有移动任何公开记分牌，也不可能移动：官方 ALFWorld 榜是绝对成功率（本仓 lane 读数已与已
  发布的 AutoManual 97.9% 同量级），不是记忆 Δ 榜。
- **真正的首要阻塞是「没有可安装产物」。** `@agentix-e/microglia@0.3.0` 至今只在源码 pin 里
  被 nl2charts 使用（issue #1 2026-12-19 开，挂 10 天）；没有 npm 包，任何外部复现、宿主
  接入、公开榜提交都无法发生。而这件「发布就绪」工作 100% 是零调用、零费用工程，真正缺的
  只是最后一步的 npm 凭据。
- **重排后的顺序（P1 与 P4 无技术硬前置；P1b 已移出本路线，P3 已执行未过 bar，见下）：**
  1. **P0 发布就绪（本轮 R470，¥0，~1.5 小时墙钟）**：许可证、包 README、清单元数据、发布
     契约门、`release.yml`（缺省 dry-run）、CI 接线、测试、四份外部文档与两仓文档。
  2. **P1 真正发布（阻塞于 npm 凭据；凭据到位后 15 分钟，¥0）**：`release.yml` 以
     `dry_run=false` + `confirm=publish-0.3.0` 派发 → npm 上三包（同版本并发发布）→ 打 tag →
     关 issue #1。P1b（nl2charts 消费方去 pin）是 nl2charts 仓自己的清理，不属于本路线，也不依赖
     本仓的发布基线就能做本仓的宿主线测评（R474 更正）。
  3. **P2 记忆负效果量化 —— 零调用部分 R471 已完成（¥0，约 80 分钟墙钟，含一次 CI 修复；数据到记录 9 分钟）**：这是用户反复指出的核心问题
     ——「记忆的东西和使用记忆的方式不正确导致负效果」。R471 用已记录的 18 臂 / 3,376 臂-局
     做了因子分解与三门重放，结论（§5）：伤害由**内容正确性**主导（filler 17.16% / wrongrules
     21.64% 的局被伤，clean 仅 0.37%；poison 最坏单臂 6/134，剂量曲线 9→10→13 为 3.73% / 3.73%
     / 2.24% 平台）；**entry 级佐证门**（`votes >= 1`）把 poison 臂塌回 clean 锚（132/134、1 harmed，
     对 treatment 净 0 至 +9 胜），**store 级静默**丢收益（塌回 none 65–81 胜），**lexical 门**伤 clean
     （132→89/92）且仍放 poison（p10 仍 5 harmed），scope 门无物可读（0 条带 scope 标签）。
     7/7 findings 成立。**产品已默认 `minEvidence = 1`**，即胜者门无需改产品即可发货；只有出现新的
     可检验候选才付一次 ≤¥4 的确认（当前无候选被预注册）。
  4. **P3 nl2charts semantic 512 —— 已于 2026-12-20 执行，未达 bar（R473 更正）**：run `50559985521`，
     control 95 / memory 95、净胜 0、p=1.0、账单 ¥4.1548 / 上限 ¥5.40（预注册 bar：净胜 ≥20 且
     p<0.05）。同 lane 的 12-19/12-20 另有：fresh-store all 1,532 题（−2，p=0.878，¥7.2103）、
     train-warm-up all 1,532 题（+13，p=0.0984，未达 bar ≥16，¥32.0794）、probe 24 题（+2，p=0.625，
     ¥0.1620）。结论：nl2charts 宿主线当前无准确率增益（`accuracyLift: unproven`），**再付费需要
     新的设计与新的预注册**；当前没有候选，新的钱上限 **¥0**。这条链路由 nl2charts 仓内
     `microglia-live.yml` 拉 pinned microglia 源码运行，不需要 npm 产物。
  5. **P4 公开榜提交（未启动，需预算/外部配合）**：按上游 benchmark 的官方评测流程跑全量复现
     （成本中心 ~¥550 离峰，区间 ¥300–850，峰值 ¥900–1,600；此前按用户指令永久排除，需批准）
     并向榜方提交可复现条目（榜方接纳）。cortex 最新代码可从公开仓同步（`cortex.yml` 已
     clone+build 对账；`cortex-gain-r428` 记 `cortex_latest_checked` sha `db228a95`），不需要等
     cortex 发布；P1 的 npm 产物只是复现便利 pin，也不是技术硬前置。
- **继续排除：** npm 实际发布动作（本轮只做到「可发布」，等凭据）；官方协议全量复现（太贵）。

## 1. 为什么旧的「剩余步骤」不是最优路径

| 轮次 | 花费（CNY） | 做了什么 | 读数变化 | 是否移动任何记分牌 |
|---|---:|---|---|---|
| R465 | 11.6813 | 五路并行（noretry/ dose/ cap 40） | noretry 134/134；cap 40 地板 132 | 否 |
| R466 | 7.4995 | 三 bank 单窗口 | 134 / 132 / 130 | 否 |
| R467 | 10.8972 | 三元组 leave-one-out | noput 81、nosearch/nonav 133 | 否 |
| R468 | 7.3368 | 默认再注册 | `nonav` 132/134 成为默认（token −18.94%） | 否（口径内默认变更） |
| R469 | 7.3252 | train split 泛化 | seen 134/140、held-out 132/134，与 nonav 打平 | 否 |
| nl2charts probe（12-19，24 题） | 0.1620 | 连接器端到端 | control 1 / memory 3（净 +2，p=0.625） | 否（诊断性质） |
| nl2charts all fresh-store（12-19，1,532 题） | 7.2103 | P3 新库基线 | 996 / 994（净 −2，p=0.878） | 否（构造上不可达 bar） |
| nl2charts all + train warm-up（12-19，1,532 题） | 32.0794 | P0 训练预热确认性 | 991→1,004（净 +13，p=0.0984，bar ≥16 未达） | 否 |
| nl2charts semantic 512（12-20） | 4.1548 | P1 语义反馈确认性 | 95 / 95（净 0，p=1.0，bar ≥20 未达） | 否 |
| nl2charts probe ×2（12-28；0.2559 失败 + 0.1612 成功） | 0.4171 | pin 刷新 + 24 例 | control 3 / memory 2（净 −1，p=1.0） | 否（诊断性质） |

合计约 **¥88.76** 的付费读数（最近五轮 ALFWorld ¥44.74 + nl2charts lane ¥44.02），
其中最后五轮没有任何一轮能改变「一个记分牌能否引用这个数字」。旧「剩余步骤」列的下一候选是再压 train
bank（¥2–8）、nl2charts semantic（¥5.40）、nl2charts warm-up（¥43.80）——**R473 更正：后两项已执行且未过
bar（见上表），不再作为候选**；前一项仍不触碰公开榜。**真正挡住 SOTA 的是：没有可发布产物、没有解释负
效果、没有公开榜提交。**

### 1.1 「负效果」问题为什么排第 3 而不是更后

用户的问题「记忆的东西和使用记忆的方式不正确导致记忆的负面效果」不是态度问题，而是产品
机制问题：现有记录已经给出了三个可直接量化的伤害信号——

- **无关内容**：R453 的 filler 块（7 条完全无关文本）从 none 75/134 掉到 63/134，−8.96pp；
- **错误内容**：R455 的 wrongrules 块 43/134 = 32.09%，比 none 低约 17pp；
- **稀疏伤害**：poison 系列 harm 0.8–3.9%，剂量曲线在 5–13 条错条平坦/非单调（R457/R460/R462），
  说明伤害更像「遇到就伤」而不是按剂量线性累积。

这三组记录与大量带 arm 元数据的已付产物都在本地与仓库 history 里，**零调用**即可做因子分解
与门重放。若候选门（未佐证不注入、无匹配不注入、低置信不注入）能把 harm 压到 0 且对准确率
非劣，那才是 SOTA 级的机制结论，也直接回答「使用记忆的方式」的问题；若不成立，也要用记录
说清楚，而不是再买一轮同盘 sweep。

## 2. 封闭的关键路径（时间/金钱/验收）

| 步骤 | 状态 | 剩余时间 | 金钱（CNY） | 验收标准 |
|---|---|---|---|---|
| **P0 发布就绪（R470）** | **本轮完成**（CI `52344814790` success 01:32:56；release dry-run `52348527756` success 01:34:00） | ~55 分钟墙钟 | **0** | `release-check.mjs` 自测 16 变体被拒；真实打包 `3 packages / 14 SDK subpaths imported / tarballs, manifests and CLI ok`；三个 tarball `npm publish --dry-run` exit 0；tarball 含 README/LICENSE、无 `.tsbuildinfo`；`release.yml` 缺省 dry-run 且发布需 `dry_run=false` + `confirm=publish-0.3.0`；CI 全绿 |
| **P1 发布动作** | 阻塞：npm 凭据/trusted publisher | 15 分钟（凭据到位后） | 0 | release workflow dry-run dispatch 成功；真实发布后 `npm view @agentix-e/microglia versions` 含 0.3.0；三包依赖版本正确；tag `v0.3.0`；issue #1 关闭 |
| **P1b nl2charts 消费方去 pin（宿主侧）** | **R474 更正：已移出 microglia 路线**（nl2charts 仓自己的清理；microglia 的宿主线测评改住本仓、依赖已发布 `@agentix-e/nl2charts-ai@1.0.0` + workspace microglia，见 §7） | — | — | 不再作为 microglia 的验收前置 |
| **P2 负效果量化** | **零调用部分 R471 完成**（`eval/results/poc-alfworld-negative-effect-r471.json`，¥0，约 80 分钟墙钟含 CI 修复）；7/7 findings；无候选需付费确认 | 0（仅当出现可检验候选时 ≤40 分钟确认） | 0（+ 条件性确认 ≤4） | 零调用重放记录：因子分解表 + 三门重放（entry/store/lexical）+ 7 findings 全部 holds；胜者门 = 产品默认 `minEvidence = 1`；若有新候选，单次预注册确认（门槛：harm 下降且准确率非劣，MDE 内） |
| **P3 nl2charts semantic 512** | **已执行，未达 bar（12-20 run `50559985521`；R473 更正）**：95 / 95、净 0、p=1.0、¥4.1548/¥5.40 | — | 已花 4.1548 | 预注册 bar 净胜 ≥20 且 p<0.05（已判未达；同设计不可重跑） |
| **P4 公开榜提交** | **暂停（用户指令 2026-12-29 11:58）**；需官方协议全量复现预算批准（¥550 级，此前永久排除）与榜方接纳；cortex 代码可同步，不需等发布 | —（暂停） | 0 | 公开榜可复现条目（带 harness card 与成本）；不把内部 harness 读数当榜位 |

**甘特图：** `figures/r474-path.svg`（R474 重算：路径只剩 P1 → P4，P1b 移出，新钱上限 ¥0）、
`figures/r474-gantt.svg`（R474 实际时间线）、`figures/r474-deps.svg`（R474 更正后的依赖方向）；
R473/R472/R471/R470 版本保留为 `figures/r473-path.svg`、`figures/r473-gantt.svg`、
`figures/r472-path.svg`、`figures/r472-deps.svg`、`figures/r471-path.svg`、`figures/r470-path.svg`、
`figures/r470-gantt.svg`。

### 2.1 依赖方向（R474 更正，取代 R472 的版本）

问：microglia 的测评要不要等 npm 发布？要不要 nl2charts 去 pin？

答：**都不要。测试对象是 microglia；宿主包是输入。** 依赖方向已改为：

```
@agentix-e/nl2charts-ai@1.0.0（npm，已发布）  ──(1) 精确版本 devDependency──▶  microglia 仓的宿主线 Eval
@agentix-e/microglia@0.3.0（workspace，本仓源码）──(2) workspace 解析──▶  同一份 Eval（无需 publish）
microglia 产品包（SDK / ui / server） ──(3) 零 nl2charts 依赖、零 clone──▶  无反向边
```

- **(1) 夹具依赖已发布的宿主包，而不是宿主仓拉 microglia 源码。** 根 `devDependencies` 写
  `"@agentix-e/nl2charts-ai": "1.0.0"`（精确版本，非 `^`），通过 pnpm 从 registry 安装；
  `@agentix-e/nl2charts-ai@1.0.0` 已含 `observability` / `onTraceStart` / `recallOnFailure` /
  `traceId` 等 seam（本机以真实 registry 安装验证）。
- **(2) 记忆侧从 workspace 解析。** `@agentix-e/microglia@0.3.0` 直接取本仓源码，**不需要先
  npm publish**；工作流里不出现 `AgentiX-E/nl2charts` clone。`host-lane-direction.test.ts` 固化
  这三条方向与「三包同一版本 0.3.0」。
- **(3) 产品子包零宿主依赖。** `@agentix-e/microglia-ui` 与 `@agentix-e/microglia-server` 的
  `dependencies` / `peerDependencies` 都不含 `nl2charts`；`host-lane-direction.test.ts` 断言。
- **(4) 三包同版本并发发布。** `release.yml` 的 pack job 生成三个 tarball 并校验版本一致
  （`tarballs disagree on version` 则失败）；publish job 并发启动三个 `npm publish` 并一起等待，
  不再有 sdk → ui → server 的顺序依赖（`pnpm pack` 已把 `workspace:*` 改写为该版本号）。

**顺序结论：** `P1` 与 `P4` 之间没有技术硬前置；cortex 代码可同步、官方评测流程公开可用，P4 的
实际门槛是按官方协议全量复现的预算（¥550 级，未批准）与榜方接纳。P1（npm 凭据）只影响外部复现用
npm pin 还是 commit/tag pin；P1b 是 nl2charts 仓自己的去 pin 维护，不是 microglia 路线的阻塞项。
当前无付费候选，任何新的确认性臂需新预注册设计（新钱上限 ¥0）。

## 3. 本轮 P0 的具体闭环（对「可发布」的可执行定义）

1. **法律与落地页**：根与三个发布单元各一份逐字相同的 MIT `LICENSE`；每个单元一份
   `README.md`（包名、安装行、Node 20.11 下限与 CI Node 22、入口表、发布说明链接）；
   `CHANGELOG.md` 的 0.3.0 条目写明结构宿主面（`openTask` / `recall` /
   `KnowledgePack.rendered` / `reasonCodes`）在 0.x 的稳定性。
2. **清单**：三个 `package.json` 增补 `repository.directory`、`homepage`、`bugs`、
   `publishConfig.access = "public"`，`files` 增补 `!dist/**/*.tsbuildinfo`。打包结果：
   SDK tarball 1,855 条目 / 3,599,461 B（含 README、LICENSE；无 tsbuildinfo），server 75 条目 /
   75,294 B，ui 23 条目 / 24,666 B；server→sdk/ui 与 ui→sdk 的 `workspace:*` 由 pnpm pack
   改写为 `0.3.0`。
3. **发布契约门**：`scripts/release-check.mjs`（纯函数 + `--self-test` 16 变异）打包三单元、
   回读归档、验证每个 exports/main/types/bin 目标在包内且无 `src/`、测试、`node_modules`、
   `.tsbuildinfo`；把 SDK tarball 解到干净 `node_modules` 后导入 14 个子路径并跑
   `microglia --help`。CI 在 `pnpm build` 之后运行；`pnpm check` 链尾新增 `pnpm release:check`。
4. **发布工作流**：`.github/workflows/release.yml` 仅 `workflow_dispatch`；缺省 `dry_run=true`
   （要求同 commit 的 `ci` 已绿→构建→契约→pnpm pack→上传 tarball→逐包 `npm publish --dry-run`）；真实发布同时要求
   `dry_run=false` 与 `confirm=publish-0.3.0`，在 `npm` environment 下用 `id-token: write` 与
   `secrets.NPM_TOKEN`，`--provenance` 发布；无 push 触发器（R474 更正：三包**同版本并发**发布，
   不再按 sdk → ui → server 顺序，见 §7）。首版派的
   真实 dry-run（run `52344482270`）曾因相对路径被 npm 当作 GitHub 短名而失败（exit 128），修复为
   `./` 前缀并加「同 commit `ci` 绿树」门后，重派 run `52348527756` **success**（01:34:00 GMT+8，
   pack 绿 / publish 按设计 skipped）——这是工作流缺省 dry-run 也是测试的实例。
5. **测试与文档**：`release-package.test.ts` 13 测试钉住许可证/README/发布说明/清单/工作流
   守卫；`release-units.test.ts` 更新 `files` 断言；四份英文外部文档（README、ARCHITECTURE、
   USER-GUIDE、GLOSSARY）追加 R470 章节；本仓与 `microglia-docs` 同步本轮结论与进度。

## 4. 本轮不做什么（防止再次跑偏）

- 不发新的付费 sweep；不重跑 ALFWorld 任何盘；不碰 nl2charts 代码（P3 之前）；不执行
  `npm publish`（用户明确先不发布）；不做官方协议全量复现（永久排除）；不在 microglia 里引入
  任何 nl2charts / text2charts / SQL 领域词。

## 5. R471：P2 零调用闭环（负效果因子分解 + 三门重放）

**输入与成本。** 18 个已记录的 ALFWorld held-out 臂（134 局，3,376 臂-局；来源 R443 / R453 /
R455 / R457 / R459 / R461 / R466 等 run 目录的 `arm-*.json` 与对应 bank），本轮 **0 模型调用、0 嵌入
调用、¥0**。facts 记录 `eval/results/history/alfworld-negative-effect-facts-r471.json`（sha256
`7150432671ddfc6b36ef6de1b56e954c6298bbf7e6ca64a670112131b183ff92`）；结论记录
`eval/results/poc-alfworld-negative-effect-r471.json`；`pnpm eval:alfworld-negative-effect -- --check`
做字节级重算。

**因子 1：内容正确性主导，剂量不主导。**

| 内容类 | 臂 | 局 | helped | harmed | harmed 率 |
|---|---:|---:|---:|---:|---:|
| clean（7 条佐证规则） | 2 | 268 | 125 | 1 | 0.37% |
| filler（7 条无关文本、零任务词） | 1 | 134 | 11 | 23 | 17.16% |
| wrong（7 条全错 on-task 规则） | 1 | 134 | 6 | 29 | 21.64% |
| poison（clean 7 条 + N 条零票错规则） | 14 | 1,876 | 800 | 30 | 1.60% |

剂量（N 条零票错规则）harmed 曲线：1:0、2:0、4:0、5:1、6:0、7:2、8:0、9:10/268（3.73%）、
10:10/268（3.73%）、11:4、12:0、13:3——**平台且非单调**，最坏单臂 6/134。佐证构成：clean 14 条
全 `votes ≥ 1`；filler 7/7 零票、wrong 7/7 零票；poison 205 条里 107 条（52.2%）零票；18 臂中
**0 条**带 scope 标签。

**因子 2：三种门重放（确定性，非反事实派发）。** 给定该臂已记录 bank，逐条删除 / 整库静默 /
按局按词表准入，再重放已记录逐局胜负：

| 门 | clean（132 / 133 为锚） | filler（none 75） | wrong（none 66） | poison（14 臂） |
|---|---|---|---|---|
| **entry**（删 `votes < 1`；保留块与 clean 锚相同则重放锚） | 132、133（unchanged） | 75（empty-bank） | 66（empty-bank，−29 harmed） | **每臂 132/134、1 harmed**，对 treatment 净 0..+9 胜 |
| **store**（任一条未佐证则整库静默） | 132、133 | 75 | 66 | 塌回 none 65–81 胜（丢 clean 的 47pp 收益） |
| **lexical**（`task_kind` 作为单词出现在块中才准入） | 89、92（丢 43 / 41 胜） | 75 | 64（−1.49pp，仍 5 harmed） | p10 113/134 仍 5 harmed |

**7/7 findings（全部 `holds:true`）**：`content-dominates-dose`、`dose-stalls`、
`entry-gate-clears-harm`、`entry-gate-beats-store`、`lexical-gate-costs-clean`、
`lexical-gate-leaves-poison-harm`、`scope-gate-is-blind`。

**对产品与路径的影响。** ① 胜者门是 **entry 级佐证门**，而它已经是产品默认（`minEvidence = 1`，
`packages/microglia/src/apply/pack.ts`）；store 级 `corroborationFloor` 静默不是好默认（会把
佐证条目的收益一起丢掉），两者在产品里并存且语义早已区分（`uncorroborated-store` /
`nothing-corroborated`）。② **无需改产品、无新付费确认候选**；P2 关闭，仅保留「出现可检验候选时
≤¥4 单次预注册确认」这一条件项。③ 文献方向一致：MemGate（arXiv 2606.06054，查询条件化检索期准入）、
MeClear（arXiv 2609.09115，任务条件化清除 + 留一 / Shapley）、MemDrift（arXiv 2605.24941，记忆导致的
工具漂移）、The Memory Trap（arXiv 2611.07554，良性记忆越界泛化）、MemUse（arXiv 2611.01718，逐条
交付记忆的使用/危害归因）——共同指向「**准入**而不是全量静默」才是修伤害的位置，本仓结果用已付记录
独立复现了这一点。

**诚实边界。** ① 重放是确定性的「给定这些 bank 会怎样」，不是重新派发新模型调用；② 18 臂全部来自
单个 benchmark（ALFWorld held-out，134 局），外推到其他宿主是假设；③ scope 标签为空，scope 门
「无物可读」而非「已证明无效」；④ lexical 门只检验 `task_kind` 词出现，不代表所有词法/语义门；
⑤ 本轮未做任何付费确认，未执行 `npm publish`。

## 6. R473：计划纠错、账本补记与发布复验（¥0）

**这一轮只做了一件必要的事：把旧账里的两处错误改对，并再次证明「现在可以 npm 发布」。**

1. **P3 早已执行（12-20），不是「尚未开始」。** nl2charts `microglia-live` 在 12-19 与 12-20 共四次付费
   派发（`live-pair.json` 产物均已下载复核）：probe（12-19）¥0.1620 / +2（p=0.625）；all fresh-store
   ¥7.2103 / −2（p=0.878）；all + train warm-up ¥32.0794 / +13（p=0.0984，bar ≥16 未达）；semantic 512
   ¥4.1548 / 0（p=1.0，bar ≥20 未达）。加 12-28 两次 probe（¥0.2559 失败 + ¥0.1612 成功），
   **nl2charts lane 现金 ¥44.0236**（成功记录 ¥43.7677）。
2. **旧账只记了 12-28 两次探针的 ¥0.4171。** 更正后全项目：microglia lane 成功记录 ¥417.7890 /
   含 R434 失败 ¥420.6171；nl2charts lane 成功记录 ¥43.7677 / 含失败探针 ¥44.0236；
   **合计成功记录 ¥461.5567，含失败现金 ¥464.6407**。
3. **semantic 512 产物零调用复看（描述性，非因果）：** 512 题里 478 题首答错进入修复轮；memory 臂
   430 题收到 pack（90%）。pack 送达的 430 题：control 57 胜 vs memory 54 胜（净 −3，精确 McNemar
   p=0.76）；未收 pack 的 48 题：11 vs 9（净 −2，p=0.625）；memory 臂无需修复的 34 题：27 vs 32
   （净 +5，p=0.125）。按语义类：values 406 题净 −5，column-count 72 题净 0。即「送达了 pack 的
   多数题里，pack 没有带来净胜」——与 guide 78 的 `accuracyLift: unproven` 一致；分组是事后变量，
   不作因果解释。
4. **发布复验：** 当前 master head `770b9889` 上再派一次 `release.yml` 缺省 dry-run（`dry_run=true`，
   run `52423451760`）→ **success**（09:14:58 GMT+8；`build, check, pack` success、
   `publish (confirmed only)` skipped）。所以「可以 npm 发布」在最新 head 上成立，只缺 npm 凭据。
5. **文献补扫（对齐 #8）：** MemGuard（arXiv 2608.21867，验证器信号作为持久生命周期元数据）、
   MemDev-Bench（arXiv 2610.27524，无关历史增加「原本可解任务」的失败，主因是复用时不重评适用性）、
   Anti-Persistence（arXiv 2610.27406，把合成指导当临时对象、用后即弃：59.9% vs 53.5%）、
   DejaVuBench（arXiv 2612.10884，有记忆时种子间通过率标准差最高 41 点 vs 无记忆 5 点）、
   Tree-of-Experience（arXiv 2606.06960，低重复环境下 mem0 比无记忆低 37%）、
   Experience Rot（arXiv 2611.20922，工具静默变更后经验反而 23% vs 新手 63%）、
   WikiTrace（arXiv 2611.14320，证据链可追问的记忆降低 memory-induced degradation）、
   TEPA（arXiv 2608.07429，记忆污染使 append-only 在反转期 0.210 低于无记忆 0.309）。
   共同结论：**修复点在准入/有效期/证据，而非「记得更多」**，与本仓 R471 的 entry 佐证门一致。
6. **本轮未做（明确）：** 未执行任何 `npm publish`；未派发任何付费 sweep；未改 nl2charts 代码；
   ALFWorld 同盘付费 sweep 继续冻结；官方协议全量复现仍排除。本轮 ¥0。

## 7. R474：依赖方向反转、宿主线入住 microglia 仓、三包同版本并发发布（¥0）

**用户纠正：** microglia 产品子包与 ui/server 都在同一 workspace，内部依赖可解析，不需要等 SDK 发布；
要发布就三包同版本同时发布，不应有顺序依赖；nl2charts 去 pin 也不应依赖 P1；Eval 夹具应反过来依赖
**已发布**的 nl2charts 包并在 **workspace** 依赖 microglia 产品侧子包（无需 publish），以此量化
microglia 在 nl2charts 场景下的增益——**测试对象是 microglia，不是 nl2charts**。

**落地与验收：**
1. **依赖方向反转。** `microglia` 根 `devDependencies` 精确 pin `@agentix-e/nl2charts-ai@1.0.0`
   （registry 安装，非 `^`）；记忆侧为 workspace `@agentix-e/microglia@0.3.0`；ui/server 零
   `nl2charts` 依赖；所有工作流无 `AgentiX-E/nl2charts` clone。`host-lane-direction.test.ts`（6 测）固化。
2. **宿主线 Eval（`microglia.nl2charts-host-lane/1`）。** 新增 `host-lane.ts`（纯记录算术/形状）、
   `nl2charts-host-pack.ts`（宿主规则 interpreter：revenue 查询加 `status = 'paid'` → scoped
   constraint）、`nl2charts-host-connector.ts`（通用 connector：attempt 生命周期、失败评级、按原因
   召回、记录与反馈）、CLI `bin/nl2charts-host-lane.ts`（`--write` / `--check`）。
   fixture `eval/fixtures/nl2charts-host-lane.json`：12 行 `orders`、2 条教学、8 个留出问题。
3. **Seam 读数（无准确率声明）。** `eval/results/poc-nl2charts-host-lane-r474.json`：`mode: "seam"`，
   claim "seam verification with a scripted provider; zero model calls; no accuracy claim"；
   cases 8、control 0/8、memory 8/8、helped 8、harmed 0、**+100.00pp**、精确 McNemar
   **p = 0.0078125**、每例 1 次 repair / 1 个 pack、**0 次模型调用、¥0**。`--check` 字节级重算；
   `pnpm check` 与 `ci.yml` 均已接线。
4. **三包同版本并发发布。** `release.yml` pack job 的版本一致性校验保留；publish job 改为校验
   三个 tarball 版本一致（否则 `tarballs disagree on version`）后同时启动三个 `npm publish`
   并一起 `wait`，无顺序依赖。`pnpm release:check` 通过（3 packages / 14 subpaths / tarballs ok）。
5. **耦合台账。** 新增模块计入 `eval` 层：`nl2charts-host-pack` 进入 DEFERRALS 并书面说明；
   `pnpm eval:coupling` 12 checks 通过（469 modules / 7 adapter / 67 deferred / core coupled=0）；
   eval 层 323 modules / 148,390 lines / 63 deferred；README 层表已同步。
6. **本轮未做：** 未执行 `npm publish`；未派发任何付费调用（本轮 ¥0，累计口径不变：成功记录
   ¥461.5567 / 含失败现金 ¥464.6407；microglia lane ¥417.7890 / ¥420.6171）；未改 nl2charts 仓。

**下一步：** P4 已按用户指令（2026-12-29 11:58）**暂停**；P1（npm 凭据，15 分钟，¥0）可随时做
（只是可选 npm 复现 pin，目前用户明确先不发布 npm 包）。cortex 代码同步不是障碍，microglia
生产侧零 cortex 包依赖、可独立发布（`cortex-dependency-direction.test.ts` 固化）。宿主线的真实
模型准确率只有在有新的、预注册的确认性设计后才付费（当前 ¥0 上限）。

## 8. R476：三个发布单元统一 1.0.0，发布工作流验证（¥0）

按用户指令（不做 P4、先不 npm 发布）：三子包与根包版本统一 `1.0.0`；`CHANGELOG.md` 改为
`## 1.0.0 — first release`（历史 0.3.0 候选从未发布）；README / USER-GUIDE / ARCHITECTURE /
GLOSSARY / QUICKSTART / 子包 README 全部对齐 1.0.0，并修掉 R470 段残留的「sdk -> ui -> server」
发布顺序旧句；宿主线记录随 workspace 重写为 `@agentix-e/microglia@1.0.0` 且 `--check` 自洽。
发布工作流经 GitHub API 确认文件名为 **`.github/workflows/release.yml`**（workflow id 471853777，
active），确认令牌统一 `publish-1.0.0`，`release:check` 与 `--self-test`（16 变异）通过，dry-run
dispatch `52464470293` success 14:28:10 GMT+8（publish job skipped）。全量 `pnpm test` 628 files / 11,895 passed / 3 skipped，覆盖率
99.91 / 99.66 / 99.96 / 99.91；三条 typecheck、audit:repo、audit:vocabulary、check-workflows（21 文件）、
coupling ledger 全过。**¥0、0 模型调用、未执行 npm publish、未做 P4**；方案 A 保持不变。


## 9. R478：靶标修正（72.8）、三本账成本口径、负效应为第一瓶颈

1. **靶标。** τ²-bench retail pass^4（114 题）榜首 **72.8（SapientAI）**；IBM 67.5（披露 train/base 重叠）。
   airline pass^4（50 题）本仓 46.0（reference）对 82.0（IBM）/72.0（SapientAI），且本仓 memory 臂 36.0
   为 void（空 store）→ **「airline 子榜第一」不成立**，上轮说法作废。82.5%（40 题 pass@1）与 pass^4 不可同轴。
2. **成本三本账。** token ¥0.000924/call（r316 26,895 calls=¥24.843）、$0.00558/trajectory、flash
   ¥0.000326/call；机时 14.5 机分/次全量 gate；人 3–6h/轮。再压：砍 MCP/AG-UI 前置、砍 60 人时标注
   （换 τ² 二值 reward）、砍 45 runs → 2 arm ⇒ **API ¥0–72、0 标注、2 臂、3 天、3 轮**。
3. **第一瓶颈是负效应，不是记性。** 本仓 −3.44pp pooled、78.7% pack inert。R471：entry corroboration
   gate 零调用清零 harm；lexical kind gate 赔 clean ≥20%。
4. **文献（五篇同指读边界准入）**：2611.36401 *Ask, Forget, Repair*；2606.06054 *MemGate*；
   2609.09115 *MeClear*；2610.33432 *ConMem*；2607.06595 *AM-Sentry*。
5. **下一步 R479。** 读侧 causal gate 的零调用夹具（CMTE 最小版），先看能否把 −3.44pp 拉正，再决定是否
   花 ¥36–72 跑 retail 114×4。


## 10. R479：读侧反事实准入门作为零调用算术（三臂 0.625/0.650/0.800，harm 8→0）

1. **做了什么。** 把 R478 的「读边界准入」落成 `counterfactual-read-gate`：每候选 `treatmentEffect = mean(served)
   − mean(without)`、`harmRate`，`admit iff effect > 0.05 且 harmRate <= 0.05`；三臂 never/always/gate 在同一
   held-out 对集上比。
2. **读数。** never 0.625 (25/40)、always 0.650 (26/40)、gate 0.800 (32/40)；harm 8→0；help 9→7 = 77.8%（地板
   75%）。四候选：准入 1、拒绝 3（harm 0.40 / 零效应 / 正 harm）。
3. **判定与隔离。** 六条判定为夹具算术、降级夹具可翻；论文数字只在 `reference`，换掉后三臂不变。
4. **边界。** 这是仲裁规则的算术，不是 MeClear/ConMem 实跑、不是榜上读数，教学夹具不是实测轨迹。
5. **成本。** 0 调用、¥0、25 测试、四维 100%。
6. **下一步。** R480 离线重放已 committed fold 的逐题 (without, served)，先看 −3.44pp 能否拉正，再决定
   ¥36–72 的 retail 114×4。


## 11. R480：读侧准入门在真实 fold 上的外推特检（样本内 +4.12pp → 外推 +1.03pp）

1. **做了什么。** 把 R479 的三行规则接到六个 `poc-l4-pair*` fold 的 `attribution.items`（56 行、43 item、291 对）。
2. **三臂。** baseline −3.4364pp｜insample +4.1237pp（10 行、kept12/broke0）｜lofo +1.0309pp（7 行、kept5/broke2）。
   external gate valid = false。
3. **上界。** grid 180 点 LOFO 最大 +1.3746pp；伤害长尾（top3 41.7%）；32/43 item 单 fold 出现。
4. **含义。** 规则本身有效但证据密度不足：缺的不是阈值而是「同一 item 的重复证据」。
5. **成本。** 0 调用、¥0、28 测试、四维 100%。
6. **下一步 R481。** 零调用先测 negative-evidence gate / 跨 fold shrink；否则花 ¥36–72 跑 retail 114×4 三臂，
   把 pass^4 读数（control / always / gate）放上桌，对冲 72.8（SapientAI）。

## R481 — 下一笔钱先定价：−3.44pp 在抛硬币区间内，456 对只能看见 6.06pp（¥0）

**做了什么。** 新增 `packages/microglia/src/eval/read-gate-power.ts`、`bin/read-gate-power.ts`、
`eval/fixtures/read-gate-power.json`、`eval/results/poc-read-gate-power-r481.json`
（schema `microglia.read-gate-power/1`，metric `read-gate-power@mcnemar-exact@committed-fold/1`）：
在派发 ¥36–72 的 retail 114×4 三臂之前，先对已提交的六个 fold 做精确检验、零假设校准与功效计算。**0 调用、¥0。**

1. **精确检验（三臂、同一 291 对）。** baseline 26 kept / 36 broke，net −3.4364pp，精确双侧 McNemar
   **p = 0.252854**，95% CI **[−8.3188, +1.847]**（跨 0）；insample 12/0，+4.1237pp，p = 0.000488，
   CI [+2.1238, +4.1237]；lofo 5/2，+1.0309pp，**p = 0.453125**，CI [−0.6787, +2.0099]。
   即「−3.44pp 负效应」本身在 5% 水平不显著；R479/R480 的样本内 +4.12pp 显著但属于选择。
2. **零假设校准（1000 次、seed 481、按 item 重抽 kept~Bin(k+b,0.5) 后整套重放）。** insample 零分布均值
   **+4.9605pp**、sd 1.3698、p95 **+7.2165**、观察值 +4.1237 的超越率 **0.76**（纯噪声常给出同样大的样本内收益）；
   lofo 零分布均值 +0.0072、sd 0.8206、p95 +1.3746、超越率 **0.116**（与网格上界 +1.3746pp 吻合）。
3. **功效（discordance q=62/291=0.2131，配对二值正态近似）。** 计划 114 题×4 trial×2 臂 = 912 trajectories
   / 456 对/臂，$5.089 = **CNY 36.6408**；对 1/2/3/5pp 的功效仅 **0.0749 / 0.1524 / 0.284 / 0.638**，
   80% 功效 MDE = **6.0559pp**。要达到 80% 功效：观察到 lofo 效应 1.03pp 需 **15,736 对（¥1264.42）**，
   3pp 需 1,859 对（¥149），5pp 需 669 对（¥53）。
4. **判定。** baselineHarmSignificant=false、plannedRunAdequate=false、dispatchRecommended=false ⇒
   **暂不派发** 计划中的 ¥36.64 三臂；把同样的钱花在一个只有 7.6% 功效看得见现有效应的运行上不可接受。
5. **质量。** 24 测试、模块四维 **100/100/100/100**；`--check` 重新哈希六个 fold 并重算记录；
   `pnpm eval:read-gate-power` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **326 / 149,679**；
   耦合账本重扫 **472 modules**。
6. **未做。** 未派发任何付费调用、未 npm publish、未做 P4。
   **下一步 R482：** 缺口不是阈值而是证据密度；零调用先试「跨 item 特征池化」能否把 LOFO 证据从 11/43 item
   扩到更多行；若不行，再按功效表重定预算（≥3pp 需要 ~¥149 或改设计）。

**CI。** microglia `60cfc4f9` → ci `52538415423` success（14:11:49Z→14:28:17Z，16m28s；631 files / 11,972 passed / 3 skipped；覆盖 99.91 / 99.67 / 99.96 / 99.91）；docs `f7550ccf` → docs ci `52538495095` success；issue #1 评论 `8188821063`。

## R482 — 特征池化不能救回读侧门：item rung 仍是最优，异质性 Q=25.31/24 df（permutation p=0.393）（¥0）

**做了什么。** 新增 `packages/microglia/src/eval/read-gate-pool.ts`、`bin/read-gate-pool.ts`、
`eval/fixtures/read-gate-pool.json`、`eval/fixtures/read-gate-pool-features.json`、
`eval/results/poc-read-gate-pool-r482.json`（schema `microglia.read-gate-pool/1`，metric
`read-gate-pool@coarsening-ladder@committed-fold/1`）。**0 调用、¥0。**

1. **特征回收（覆盖）。** 从 r152 / r152c 缓存臂 artefact 的 `storeItems.items` 回收 item 元数据
   （kind / scope.field / status）：43 个 id 中 30 个有特征，覆盖 291 对中的 **138 对（47.42%）**；
   其余 13 个 id 在各属性 rung 一律归入 `unknown`，不插补。来源 artefact 的 sha256 记在 features 夹具的 provenance 里。
2. **粗化阶梯（五级，样本内 + 留一 fold）。**
   - `item`：43 组，样本内 10 行准入 +3.0928pp（9 kept / 0 broke，p 0.003906），**LOFO covered 24 行、准入 7 行、+1.0309pp（p 0.453125）**；
   - `kind`：4 组，LOFO covered 56 行但**准入 0**（池化证据为负，全拒，0.00pp）；
   - `kind+field`：13 组，LOFO 52 行、准入 6、**−1.0309pp**（kept 1 / broke 4）；
   - `kind+field+status`：17 组，样本内 10 行 +1.7182pp，LOFO 49 行、准入 9、**+0.3436pp**；
   - `global`：1 组，准入 0（0.00pp）。
   即：池化确实把覆盖从 24 行扩到 49–56 行，但把负的语料效应一并池进来，**没有一级超过 item 的 +1.0309pp**。
3. **异质性检验（Cochran Q + 置换）。** 单一率 p = 26/62 = 0.419355；43 item 中 25 个有 discordant 事件；
   **Q = 25.3123，df = 24**，2,000 次置换（seed 482，固定每个 item 的 discordant 数、只打乱哪些是 repair）
   超越率 **0.393**；DerSimonian–Laird **τ² = 0.0233**。→ 观察到的 item 间差异就是单一率抽样出来的，
   **没有可供门控捕捉的异质性**（比 R481「证据稀疏」更强的一句结论）。
4. **判定。** featurePoolingBeatsItemLofo=false、bestLevelTurnsPositive=true（仅 item 级 +1.03pp）、
   bestLevelSignificant=false、heterogeneityDetected=false、**dispatchRecommended=false**。
5. **质量。** 39 测试、模块四维 **100/100/100/100**；`--check` 重新哈希六个 fold 并重算记录；
   `pnpm eval:read-gate-pool` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **327 / 150,238**；
   耦合账本重扫 **473 modules**。
6. **未做。** 未派发任何付费调用（新钱 ¥0）、未 npm publish、未做 P4。
   **下一步 R483：** 读侧准入在 43 item / 62 discordant 上已被证伪；机制杠杆转到「写什么」——
   以 `kind=constraint` + `scope.field` 的字段级纠错为唯一写入形式（procedure 一律不写），
   零调用先读已提交 fold 的字段级子集；若无信号，需按 R481 功效表重定预算（≥5pp 需 669 对 ≈ ¥53，≥3pp 需 1,859 对 ≈ ¥149）。

**CI。** microglia `d7c90114` → ci `52545463663` success（14:50:27Z→15:05:52Z，15m25s）；docs `6451c092` → docs ci `52545549725` success；issue #1 评论 `8189964960`。

## R483 — 把「写什么」的整个形态格子走完并做搜索校正：最佳格在噪声的 63 百分位，用户在意的「只写字段级约束」两侧都为负（¥0）

**做了什么。** 新增 `packages/microglia/src/eval/write-form-lattice.ts`、`bin/write-form-lattice.ts`、
`eval/fixtures/write-form-lattice.json`、`eval/results/poc-write-form-lattice-r483.json`
（schema `microglia.write-form-lattice/1`，metric `write-form-lattice@max-stat@committed-fold/1`），
并把 `read-gate-power` 的确定性 RNG 导出复用。**0 调用、¥0。**

1. **格子。** 写政策 = 对 item 已有三属性的合取：`kind`（constraint / procedure / lexicon / any）
   × `field`（present / absent / any）× `status`（active / retired / any）= 36 条；13 个无元数据 id
   不插补，每条政策按 `served` / `withheld` 两种口径各算一次 ⇒ **72 行**。
2. **最佳格（带 status）**：`procedure × active / withheld`，8 items / 38 段 / 6 kept、1 broke，
   **+1.7182pp，覆盖 13.06%，精确 McNemar p 0.125**。
   **最佳格（不带 status）**：`procedure × 任意 field`，16 items / 65 段 / 8 kept、4 broke，
   **+1.3746pp，覆盖 22.34%，p 0.387695**。
3. **用户假设格（constraint × field）**：`served` 口径 **−4.4674pp**、`withheld` 口径 **−0.6873pp**，
   两侧都为负 ⇒ 本语料**不支持**「只写字段级纠错」。
4. **搜索校正（本轮核心）。** 62 个 discordant 事件下 72 个相关网的最大值不是发现而是最大值分布：
   每个 item 保留自己的 discordant 数、把每个事件按公平硬币重抽，2,000 次（seed 483）后
   全格 null 最大值均值 **6.575**、p95 **14**，观测 +5 的 **p = 0.630**；去 status 24 行 null 均值 6.1275、
   p95 14，观测 +4 的 **p = 0.697**。→ 与 R482 的 Q=25.31/24 df 一致：**六 fold 里没有可被写政策捕捉的属性**。
5. **两个方法论纠正（写进 record 与公开文档）。**
   - `status` 不是可做政策的自变量：`decideStatus` 依 `applied`/`succeeded`（观测失败率）或置信度退役，
     本快照是按 `support-floor` 退役；而 `Store.search` 已经跳过一切非 active 的 item。
     48/72 行标 `usesStatus=true`，判定只在其余 24 行上再读一遍。
   - 由此，**今天的读路径在本语料上只能给区间**：12 个 active item 51 段 6 kept/2 broke（+1.3746pp），
     但 13 个 id 无 status，故区间 **[−2.4055, +1.3746]pp**。不再把它说成一个点。
6. **语料分账**：active 12 items / 51 段 / 6k、2b；retired 18 items / 87 段 / 7k、10b；
   recovered 30 / 138 段 / 13k、12b；unknown 13 / 153 段 / 13k、24b。
7. **质量。** 26 测试、模块四维 **100/100/100/100**；`--check` 重哈希六 fold 并逐字复算；
   `pnpm eval:write-form-lattice` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **328 / 150,777**；
   耦合账本重扫 **474 modules**。
8. **未做。** 未派发任何付费调用（新钱 ¥0）、未 npm publish、未做 P4。
   **下一步 R484：** 零调用审计已到头（读门 R479–R482、写形态 R483 全 null 且无可用异质性）——
   转为**预注册一次有功效的派发**：114 题 × 6 trial × 2 臂 = 684 对 / 1,368 trajectories，
   按 R481 的 q=0.2131 得 80% 功效 MDE ≈ 4.94pp（5pp 处功效 0.81），价 **$7.63 ≈ ¥54.9**（ceiling + 429 退避）；
   决策规则固定为「≥5pp 才发布」；若无信号，则承认当前记忆机制的边际价值在 ±5pp 内不可测，
   并转 P0-A MCP `2026-07-28`（¥0，4 天）与 P0-A′ AG-UI 16 事件（¥0，3 天）补产品面。

**CI。** microglia `ff3f81c6` → ci `52553409442` success（15:32:44Z→15:48:11Z，15m27s；633 files / 12,037 passed / 3 skipped；覆盖 99.91 / 99.67 / 99.96 / 99.91）；docs `ba163914` → docs ci `52553477443` success；issue #1 评论 `8191129441`。

## R484 — 赛道配对的单位是题不是 trial：¥54.9 的 684 对买不到（¥0）

**做了什么。** 新增 `packages/microglia/src/eval/pair-unit-power.ts`、`bin/pair-unit-power.ts`、
`eval/fixtures/pair-unit-power.json`、`eval/results/poc-pair-unit-power-r484.json`
（schema `microglia.pair-unit-power/1`，metric `pair-unit-power@task-clustered@committed-fold/1`），
在花掉 R483 建议的 ¥54.9 之前重读六个已提交 fold。**0 调用、¥0。**

1. **配对单位是 task。** R481/R483 把 `114 题 × 6 trial` 记成 684 对；lane 写出的 pair 产物是按
   task id 连接两臂、比较 `passed_all`（pass^k），所以 `comparison.paired` 是**题数**：官方 split 40、
   swapped 74，与 `TAU_TRIALS` 无关。记录自己带 split 的 5 个 fold 中 **5/5** 的 `paired == evaluated`；
   六个 fold 中 `k > 1` 的有 **0** 个。
2. **291 对只有 114 道题。** 官方四个 fold 打的是同一组 40 题（每题出现 4 次），swapped 打另外 74 题，
   重复系数 **291/114 = 2.5526**。重复是否虚增压回配对检验：由带 `per_task` 的 r152/r152c 两 fold
   （同 40 题、80 对）直测——naive McNemar **p = 0.803619**（7 胜 9 负），按 task 聚类的符号翻转置换
   （4,000 次、seed 484）**p = 0.812047**；discordant 符号跨 fold 相关 **0.0102**（task 结局本身相关
   0.3394 / 0.2157），设计效应 1.0102 ⇒ **池化 p 值站得住**。
3. **按真实单位重定价（q=0.2131）。**

| 设计 | task 对 | episodes | trajectories | USD | CNY | MDE80(task) | MDE80(episode) | 5pp 功效(task) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| official 40×1（已提交配置） | 40 | 40 | 80 | 0.4464 | 3.2141 | 20.449 | 20.449 | 0.1052 |
| official 40×6 | 40 | 240 | 480 | 2.6784 | 19.2845 | 20.449 | 11.8062 | 0.1052 |
| cross-fit 114×1 | 114 | 114 | 228 | 1.2722 | 9.1598 | 12.1129 | 12.1129 | 0.2117 |
| **cross-fit 114×6（R483 计划）** | **114** | **684** | **1,368** | **7.6334** | **54.9605** | **12.1129** | 4.9451 | **0.2117** |
| 同上 ρ=0.2 / ρ=0.3 | 114 | 684 | 1,368 | 7.6334 | 54.9605 | 12.1129 | 6.9934 / 7.8189 | 0.2117 |

  4.95pp 只在 within-task 相关为 **0** 时成立；已提交 fold 全为 k=1，无法估计该相关。**task 级 114 对只能
   看见 12.11pp**，要 5pp 需 **670 对 = 唯一语料的 5.88 倍** —— trials 买不到 n。
4. **换成能承载 5pp 的 lane。** LongMemEval 已提交 500 题（R391→R395：21 胜 6 负，discordance 0.054）：
   MDE80 **2.9115pp**、5pp 只需 170 对、5pp 处功效 **0.9978**。
5. **判定。** `unitMatchesPlan = false`（684 计划对 = 114 task 对）、`clusteredAgreesWithNaive = true`、
   **`dispatchRecommended = false`**、`recommendedLane = longmemeval` ⇒ 撤回 R483 的 ¥54.9 派发，新钱 **¥0**。
6. **质量。** 27 测试、模块四维 **100/100/100/100**；`--check` 重哈希六 fold 并逐字复算；
   `pnpm eval:pair-unit-power` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **329 / 151,280**；
   耦合账本重扫 **475 modules**。
7. **未做。** 未派发任何付费调用（新钱 ¥0）、未 npm publish、未做 P4。
   **下一步 R485：** 把决定性检验移到 n 足够的 lane（LongMemEval n=500 已有 +3.0pp p=0.0059 读数，先核定
   其 5pp 功效与预注册规则）；并行产品面 P0-A MCP `2026-07-28`（¥0，4 天）与 P0-A′ AG-UI 16 事件（¥0，3 天）。

**CI。** microglia `a35fb50d` → ci `52660475204` success（02:09:47Z→02:30:07Z，20m20s；634 files / 12,064 passed / 3 skipped；覆盖 99.91 / 99.67 / 99.96 / 99.91）；docs `b4f5ab06` → docs ci `52660546828` success；issue #1 评论 `8207427303`。

## R485 — 决定性赛道的 +3.0pp 是 15 对里选出来的：派发前先重读 LongMemEval（¥0）

**做了什么。** 新增 `packages/microglia/src/eval/longmemeval-preflight.ts`、`bin/longmemeval-preflight.ts`、
`eval/fixtures/longmemeval-preflight.json`、`eval/results/poc-longmemeval-preflight-r485.json`
（schema `microglia.longmemeval-preflight/1`，metric `longmemeval-preflight@arm-family@committed-record/1`），
在花 R484 建议的确认运行之前，把 LongMemEval-S 六个已提交臂重读一遍。**0 调用、¥0。**

1. **六个臂 × 500 题 = 15 对。** R391 默认、R394 hybrid-pre32、R395 polarity、R397 tail、R407 hybrid+polarity、
   R410 validity。每对由记录里的逐题对错重算；cortex-gain 记录点名的六对必须逐字段复现（`r391→r395` 21/6、
   p 0.0059246123 等），否则构建直接拒绝。最佳对 `r391→r395`：**+3.0pp、21 胜 6 负、p 0.005925**、
   95% 区间 **[1.00, 4.25]pp**、discordance **0.054**。
2. **搜索校正：15 对里取最小 p 是最大值，不是 p 值。** 可交换零假设（每题内打乱六个臂标签，保留该题难度与
   答对数、抹掉臂身份）重算整个家族，4,000 次、seed 485：观测最大 |net| **15**、零假设均值 **10.1845**、
   p95 **16**、**置换 p = 0.10725**；Bonferroni 15 × 0.005925 = **0.088875**。
   `familySurvives = false`、`claimAvailable = false` —— 已提交记录不能承载这条声明。
3. **一次预注册对照的价钱与功效**（n=500、q=0.054）：MDE80 **2.9115pp**；1/2/3/5pp 功效
   **0.1609 / 0.4859 / 0.823 / 0.9978**；观测效应处 0.823，区间下界（1.00pp）处 0.1606；
   2pp 需 1,060 对、3pp 需 471 对。确认运行**两臂都重抽**（不拿缓存基线，否则跨 run 漂移会算进处理臂）：
   ¥2.4588 + ¥2.8649 = **¥5.3237**（ceiling **¥5.8561**，10% 裕度），1,997 calls（ceiling **2,197**）。
4. **增益不只在目标层。** knowledge-update 78 题：7 胜 1 负、**+7.69pp**、p 0.070；其余 422 题：14 胜 5 负、
   **+2.13pp**、p 0.064 ⇒ 确认跑**全量 split**；该层只作描述、不作第二次检验（事后挑层正是 `ceiling.ts` 拒绝的做法）。
5. **判定。** `familySurvives = false`、`claimAvailable = false`、**`dispatchRecommended = true`**
   （一次预注册对照、两臂重抽、¥5.32、观测效应处功效 0.823）。
6. **质量。** 20 测试、模块四维 **100/100/100/100**；`--check` 重哈希六条记录并逐字复算；
   `pnpm eval:longmemeval-preflight` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **330 / 151,803**；
   耦合账本重扫 **476 modules**。
7. **未做。** 未派发任何付费调用（新钱 ¥0）、未 npm publish、未做 P4。
   **下一步 R486：** 用 `memory-lanes.yml`（`workflow_dispatch`，`fixture=full`、`judge=true`、逐臂 ceiling
   ¥3.2 / 1,100 calls、`concurrency=1`）派发预注册对照 `r391 默认 vs r395 polarity`，总 ceiling **¥5.86**，
   回来按「双侧精确 McNemar p < 0.05 且 Δ > 0」判定；并行 P0-A MCP `2026-07-28`（¥0，4 天）与
   P0-A′ AG-UI 16 事件（¥0，3 天）。

**CI。** microglia `dd543611` → ci `52665949587` success（02:49:40Z→03:06:43Z，17m03s；635 files / 12,084 passed / 3 skipped；覆盖 99.91 / 99.67 / 99.96 / 99.91）；docs `2eb842f9` → docs ci `52665992198` success；issue #1 评论 `8207845660`。

## R486 — 预注册对照回来是 null：+3.00pp 没有复现，polarity read 退役（¥4.6815）

**做了什么。** 12-30 用 `memory-lanes.yml` 派发预注册文件 `prereg/R486-longmemeval-confirm.md` 的两臂
（`workflow_dispatch`，`fixture=full`、`judge=true`、`concurrency=1`、`limit=0`、`offset=0`、`stride=1`、
`deadline_min=200`、`model=deepseek-flash`、`read_policy=none`，逐臂 ceiling 1,100 calls / ¥3.2）：
run **52668336090** 基线 `cortex-notes-window-stem-time`、run **52668339307** 处理
`cortex-notes-window-stem-time-polarity`。本轮新增 `packages/microglia/src/eval/longmemeval-confirm.ts`、
`bin/longmemeval-confirm.ts`、`eval/fixtures/longmemeval-confirm.json`、
`eval/results/poc-longmemeval-confirm-r486.json`（schema `microglia.longmemeval-confirm/1`，
metric `longmemeval-confirm@preregistered-contrast@fresh-pair/1`），并把两条 fresh 原始记录
（`poc-memory-lane-full-lme-window-r486.json`、`…-polarity-r486.json`）落进 `eval/results`。

1. **两臂（fresh，逐臂 ceiling 内）：** 基线 394/500 = 0.788，¥2.1665，1,000 calls，0 answer-parse
   failure；处理 393/500 = 0.786，¥2.5150，997 calls，3 answer-parse failure。相对已提交臂：
   基线 vs R391 386/500 **+1.60pp**、处理 vs R395 401/500 **−1.60pp**，都在预注册的 ±2.5pp 反驳条款内
   （不是 drift finding）。
2. **配对表：** 12 胜 13 负、both 381、neither 94、net −1，**Δ −0.20pp**、discordance **0.05**、
   精确双侧 McNemar **p = 1**、95% 区间 **[−2.00, +1.65]pp**。预注册决策规则要求「p < 0.05 且 Δ > 0」，
   读数 **retire** —— 不再买第三次 run；R485 功效表（n=500 的 MDE80 **2.9115pp**）说明这个 null 把
   效应压到 2.91pp 以下。
3. **反驳条款逐项通过（先于决策规则）：** drift 1.60 ≤ 2.50；discordance 0.05 ≤ 0.10；两条记录
   **逐题重放 0/500 失配**（用 lane 自己的 `parseMemoryLaneCandidate` / `parseJudgeVerdict` 从
   stored reply 重算 parsed/verdict/judgeCorrect/correct 与 totals，逐字段相符）；两条记录
   `verdicts` 4/4 为真；花费 **¥4.6815**（ceiling ¥6.4），**1,997 calls**（ceiling 2,200）。
4. **不是解析噪声（诊断块，非第二次检验）：** lane 把未解析答案或未解析判官回复记为错；基线 3 题、
   处理 7 题（3 个 answer-parse + 4 个 judge-unparsed，1 题重叠）没有可读判决。剔除两臂并集 9 题后
   剩 491 对：**10 胜 10 负、Δ 0.00pp、p = 1** —— null 不是判官/解析器造成的。
5. **null 对旧读数的含义。** 单臂 fresh 重抽相对各自已提交 run 各漂 1.6pp（一正一负）；配对 fresh
   对照把漂移抵消后读数为 0。+3.00pp 是六个已提交臂 15 对里最小的 p（R485：置换 p 0.10725、
   Bonferroni 0.088875），复现不过去。README 的 R428 段落与 `docs/BENCHMARKS.md` 的 R428 小节已改为
   「superseded by R486」并引用本读数，README 不再把这 +3.00pp 当结论主张。
6. **修复的真实缺陷（诚实记录）。** R486 预注册 `edf34385` 推送后 ci **52668329044 failure**：
   `prereg-pack` 门禁报该文件 **6 个 problem**——header 缺 `arms` / `sample` / `gates`，且
   `**p < 0.05** and **delta > 0**` 被占位符检测读成 `< 0.05** and **delta >`。修复：`prereg.ts` 增加
   `MEMORY_LANE_GATE_NAMES`（`ceilingRespected` / `planComplete` / `judgeComplete` / `promptsHashed`）
   与 `isGateToken`，让 memory-lane 记录的四条 verdict 名成为合法的 gate token；补齐 header
   （`arms` 为两条 memory layer、`sample: 500`、`gates` 四条 verdict）、改写比较措辞，并在文件尾追加
   「Amendment (2026-12-31)」说明 header 是派发后补齐、**只修格式、未改 claim/prediction/decision/refutation**；
   `prereg.test.ts` 增删相应断言。
7. **质量。** 20 测试、模块四维 **100/100/100/100**；`--check` 重哈希两条 fresh 原始记录（变化即要求
   re-derive）并逐字复算记录；`pnpm eval:longmemeval-confirm` 接入 `pnpm check` 与 `ci.yml`；README 层表
   eval **331 / 152,299**；耦合账本重扫 **477 modules**；`audit:repo` / `audit:vocabulary` 通过。
8. **成本。** 本轮新增付费 **¥4.6815**（两臂合计，低于 R485 预估 ¥5.3237、ceiling ¥6.4、ceiling 2,200 calls）；
   读数/重放/文档 **¥0** 模型调用；未 npm publish、未做 P4、未派发新的付费臂。
   **下一步 R487：** LongMemEval polarity 分支按预注册关闭；并行推进产品面两个 ¥0 项：
   (a) P0-A：MCP `2026-07-28` 无状态传输 + `server/discover`（4 天）；
   (b) P0-A′：AG-UI 16 事件 + A2UI JSON（3 天）；
   之后以「读侧准入」为下一条可排名主张，先在已提交 fold 上做 ¥0 预注册读数，再决定是否付费。

**CI。** 预注册提交 `edf34385` → ci `52668329044` **failure**（`prereg-pack`：R486 预注册缺 header 三键 + 占位符）；
修复后 microglia `99e3c6b1` → ci `52871830464` success（00:36:52Z→00:57:24Z，20m32s；636 files / 12,105 passed / 3 skipped；覆盖 99.91 / 99.67 / 99.96 / 99.91）；docs `912b4fce` → docs ci `52874814691` success（00:58:32Z→00:59:10Z）；issue #1 评论 `8239977812`。

## R487 — 产品面补上 MCP `2026-07-28` 无状态传输 + `server/discover`、AG-UI 16 事件与 A2UI v0.9（¥0）

**做了什么。** 12-31 这一轮把产品面缺的两块协议补齐，**0 模型调用、¥0**；没有 benchmark 读数变化，
不上新付费臂。

1. **MCP `2026-07-28`（无状态）。** 新增 `packages/server/src/mcp-tools.ts`（recall/feedback 两个工具
   的共享实现，legacy 与 modern 两套 envelope 各自渲染同一份 outcome）、`packages/server/src/mcp-modern.ts`
   （`2026-07-28` 处理器：`params._meta` 三键 `protocolVersion`/`clientInfo`/`clientCapabilities`、
     头镜像 `MCP-Protocol-Version`/`Mcp-Method`/`Mcp-Name`、`server/discover`（`resultType`、
     `supportedVersions`、`capabilities`、`ttlMs 0`、`cacheScope private`、`serverInfo`、`instructions`）、
     `tools/list` 带 `ttlMs`/`cacheScope` 且按名排序固定、拒绝顺序按规范 conformance 夹具：
     `Accept` 双媒体类型（406）→ 解析（-32700）→ 信封（-32600）→ params（-32602）→ 协议头（-32020）→
     `_meta` 三键（-32602）→ 头体版本一致（-32020）→ 版本受支持（-32022 带 `data.supported`/`requested`）→
     `Mcp-Method`/`Mcp-Name`（-32020）→ `initialize`/未知方法（404 + -32601）、通知（202））。
     `app.ts` 的 `POST /v1/mcp` 按 era 路由：头为 `2026-07-28` 走 modern，缺头但 `_meta` 为 `2026-07-28`
     也走 modern（返回 `-32020` 而不是 legacy 的 `-32601`，避免客户端探测走错分支），其余走 legacy；
     `index.ts` 导出新常量与处理器；legacy 路径逐字节保持（既有 `mcp.test.ts` 21 测试全绿）。
2. **AG-UI 16 事件。** `packages/ui/src/agui.ts` 事件词表 10 → **16**：在 cycle 报告发出的十个之外新增
     `RUN_ERROR`、`MESSAGES_SNAPSHOT` 与 `TOOL_CALL_START` / `TOOL_CALL_ARGS` / `TOOL_CALL_END` /
     `TOOL_CALL_RESULT`。解码器补齐工具调用装配（args 分片拼接、result、未结束、重复 start、未见 start
     的 args/end/result）、`MESSAGES_SNAPSHOT`（第二份报 problem）、`RUN_ERROR`（终态、`decoded.error`、
     终态之后的终态事件报 problem）；新增 `toolCallEvents` 把一次工具调用写成四事件；顺手删掉 `readKey`
     里一个任何输入都到不了的分支（`hasKey` 已经保证对象/数组）。cycle 报告生产者**不动**：仍 13 events /
     10 types，`eval:agui` 重算通过。
3. **A2UI v0.9 JSON。** 新增 `packages/ui/src/a2ui.ts`：`toA2ui` / `toA2uiJsonl` 把屏幕写成两条 v0.9 消息
     （`createSurface` + `updateComponents`，flat props、root 统一命名 `root`、children 用 id 列表、
     `catalogId` 用 `urn:microglia:catalog:1` 而不是指向不存在文件的 URL），`fromA2ui` 解码回 `UiNode`
     树并按**同一份 catalogue**（`bindProps` + `describeProblem`）逐组件绑定：未知组件、缺/多/类型错 prop、
     children 规则、缺 root、未定义 child、重复 id、环、错 surface 都给出 problem；编码端拒绝空树、重复 id、
     保留 prop 名（`id`/`component`/`children`）、未命名 child。新增 `@agentix-e/microglia-ui/a2ui` 子路径导出
     （manifest + tsconfig paths + vitest alias 三处同读，`release-units` 发布面 4 → 5 entry）。
4. **记录与门禁。** 新增 `packages/server/src/bin/surface-protocols.ts`、`eval/results/poc-surface-protocols-r487.json`
     （schema `microglia.surface-protocols/1`），`--check` 重算；新增 `pnpm eval:surface-protocols` 并接入
     `pnpm check` 与 `ci.yml`。

**读数（全部从真实处理器读回，`eval/results/poc-surface-protocols-r487.json`）：**

- **MCP：** `server/discover` 200（`resultType complete`、`supportedVersions ["2026-07-28"]`、`ttlMs 0`、
  `cacheScope private`、serverInfo 在位）；`tools/list` 200（`microglia_feedback`、`microglia_recall`）；
  `tools/call microglia_recall` 200（`resultType complete`、`isError false`、`_meta` 带版本与 pack 数字）。
  9 个拒绝例逐一对码：缺协议头 / 头与 `_meta` 不一致 / 缺 `Mcp-Method` / 缺 `Mcp-Name` → **400 `-32020`**；
  缺 `clientInfo` → **400 `-32602`**；modern `initialize` → **404 `-32601`**（提示改用 `server/discover`）；
  未知方法 → **404 `-32601`**；`Accept` 缺 `text/event-stream` → **406**；不支持的版本 → **400 `-32022`**
  （`data.supported`/`data.requested`）；legacy `initialize` 仍 **200 / `2025-06-18`**。
- **AG-UI：** 词表 **16**，成功流（15 类）+ 失败流（`RUN_ERROR`）合计覆盖 **16/16**，解码 0 problem，
  工具调用还原 args `{"taskType":"chart.recommend"}` 与 result `{"ids":[]}`。
- **A2UI：** 2 条消息 / 2 行 JSONL / 4 组件，往返 `sameTree = true`，0 problem。
- **质量：** 新增 `mcp-modern.test.ts` 24 测试、`a2ui.test.ts` 10 测试、`agui.test.ts` 29 → 34；模块覆盖
  `mcp-modern.ts` / `mcp-tools.ts` / `mcp.ts` / `a2ui.ts` / `agui.ts` 均 **100/100/100/100**；全量测试与
  覆盖率见 CI 行；README 层表 `ui` **4 → 5 / 989 → 1,352**、`node` **14 → 16 / 3,185 → 3,608**；耦合账本
  重扫 **480 modules**；`audit:repo` / `audit:vocabulary` 通过；外部文档更新 README、`docs/BENCHMARKS.md`
  R487 节、`docs/USER-GUIDE.md` §43、`docs/ARCHITECTURE.md`、`docs/GLOSSARY.md`。
- **成本：** 本轮新增付费 **¥0**（0 模型调用）；未 npm publish、未做 P4。
  **下一步 R488：** 以「读侧准入」作为下一条可排名主张，先在已提交 fold 上做 ¥0 预注册读数（1 天），
  只有预检给出可复算正信号才提下一笔付费（估 ¥36–72、2 天）；并行推进 R490 submission + HF dataset card。
  MCP `2026-07-28` 与 AG-UI/A2UI 两块 P0 产品面到此关闭（原计划 4 天 + 3 天）。

**CI。** microglia `73215f74` → ci `52881368149` success（01:48:00Z→02:09:20Z，21m20s；638 files / 12,144 passed / 3 skipped；覆盖 99.91 / 99.68 / 99.96 / 99.91）；docs `d0634c53` → docs ci `52884155768` success（02:10:01Z→02:10:34Z）；issue #1 评论 `8241489250`。

## R488 — 读侧准入预注册读数：证据已经在 pack 里（96.8%–98.0%），位置是检索的症状而不是门控的杠杆（¥0）

**做了什么。** 先在 `prereg/R488-longmemeval-read-admission.md` 固定读侧准入的三条判定规则，再新增
`packages/microglia/src/eval/longmemeval-read-admission.ts`、`bin/longmemeval-read-admission.ts`、
`eval/fixtures/longmemeval-read-admission.json`（500 题元数据：题号 / 题型 / 官方 `answer_session_ids`，
由官方 LongMemEval-S full fixture sha256 `fbad039f…` 经 `--derive --full-fixture` 派生）、
`eval/results/poc-longmemeval-read-admission-r488.json`（schema `microglia.longmemeval-read-admission/1`，
metric `longmemeval-read-admission@evidence-placement@committed-arm/1`）；`--check` 重新哈希八条臂记录、
从渲染后的 pack 逐题重算准入与位置、重建记录逐字节比对。**0 调用、¥0。**

1. **准入饱和（覆盖不是瓶颈）。** 八条已提交 500 题臂的渲染 pack 拆成窗口单元 bullet（`- [` 开头的行），
   只要任一官方 `answer_session_ids` 的标记 `(<session>)` 出现在某个 bullet 里就算该题「准入」：
   六条臂 **484/500（96.8%）**、两条 hybrid 臂 **490/500（98.0%）**。fresh R486 基线 106 个错误里
   **91 个是读侧错（85.9%，证据已入 pack 仍答错）**，只有 15 个是覆盖错；`P(对|准入) = 0.812` 对
   `P(对|未准入) = 0.0625`。
2. **位置分离，而且 7/7 复现。** 在准入题里取「首个带标记 bullet 的相对位置（序号/总 bullet 数）」，
   按各臂中位数切早/晚两半：fresh R486 基线 **246/276（89.1%）早 vs 147/208（70.7%）晚，18.46pp，
   精确双侧 Fisher p = 3.282e-7**；其余七臂同号 **7/7**（gap 5.71–20.62pp）。
3. **唯一 fresh 对照不支持位置是「杠杆」。** 在 R486 fresh 对的 25 道不一致题（12 胜 13 负）上，
   按预注册方向（胜=证据前移、负=证据后移）只有 **8/25（32%）** 符合，单侧精确符号检验 p = 0.978。
   → 位置标记的是「检索是否把正确 session 排到了前面」，不是读侧门控能拧的旋钮。
4. **判定（按预注册规则逐项）。** `admissionSaturated = true`、`placementStrong = true`、
   `replicated = true`、`mechanismConsistent = false` ⇒ **`dispatchRecommended = false`**，下一对
   LongMemEval 付费（R485 定价 CNY 5.3237）**不买**。按题型看准入错的位置（仅描述，不作第二次检验）：
   multi-session 133 题里 53 个读侧错（77/133，57.9%）、temporal-reasoning 17（108/133，81.2%）、
   knowledge-update 10（68/78，87.2%）、single-session-preference 7（19/30，63.3%）、
   single-session-user 3（67/70，95.7%）、single-session-assistant 1（55/56，98.2%）。
5. **质量。** 新模块 623 行、38 测试、四维 **100/100/100/100**；`--derive` 校验官方 full fixture 的
   sha256 与 500 题、逐臂核对记录哈希与臂名；`pnpm eval:longmemeval-read-admission -- --check --record
   poc-longmemeval-read-admission-r488` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **331 → 332 /
   152,299 → 152,923**；耦合账本重扫 **481 modules**；`audit:repo` / `audit:vocabulary` 通过；
   `eval:protocol` 校验新预注册（prereg-pack 0 problem）；外部文档更新 README（R488 问答段）、
   `docs/BENCHMARKS.md` R488 节、`docs/USER-GUIDE.md` §44。
6. **未做。** 未派发任何付费调用（新钱 ¥0）、未 npm publish、未做 P4。
   **下一步 R490：** 公开可复现提交包（Harness Card + 结果摘要 + HuggingFace dataset card，¥0，2 天），
   产品面不引入任何测评逻辑；读侧准入在 LME 上的零调用结论已关闭（位置=检索症状），下一条可排名主张
   回到「写什么」/ 写侧字段级纠错与 LoCoMo 读侧策略（R483/R416 残余分类）。

**CI。** 首推 microglia `7a077fec` → ci `52887819637` failure（`The range was the instrument, and the ledger says so`：resolution 账本把 R490 提交包投影的 8 条臂当 dropped published arms，V69 FAIL；修复见 R490）→ 修复后 microglia `9ae29ec8` → ci `52890473189` success（03:00:11Z→03:15:16Z，15m05s；640 files / 12,191 passed / 3 skipped；覆盖 99.91 / 99.68 / 99.96 / 99.91）；docs `9d4c73ae` → docs ci `52887874051` success。

## R490 — 公开可复现提交包：Harness Card + HF dataset card，`officialSubmission: false`、`claimed: false`（¥0）

**做了什么。** 新增 `packages/microglia/src/eval/longmemeval-submission.ts`、`bin/longmemeval-submission.ts`、
`eval/results/poc-longmemeval-submission-r490.json`（schema `microglia.longmemeval-submission/1`，metric
`longmemeval-submission@harness-card@committed-arm/1`）与 `submission/longmemeval-s/README.md`（Hugging Face
dataset card）；两者都是已提交字节的纯函数——派生任务元数据夹具（sha256 `48fd9bae…`，来自 full release
sha256 `fbad039f…`）加八条已提交 500 题臂记录——`pnpm eval:longmemeval-submission -- --check --record
poc-longmemeval-submission-r490` 重算记录与卡片，任一漂移即拒。**0 调用、¥0。**

1. **明确不宣称。** `board.officialSubmission = false`、`board.claimed = false`：LongMemEval 结果表没有本项目
   的行，本 lane 不宣称任何记忆增益（R486 预注册对照为 null；R488 关闭读侧准入）。摘要行逐臂给 386–401/500
   （77.2–80.2pp），八臂合计 CNY 19.0448 / 7,988 calls（历史已付，非新增），temperature 0 每臂一次。
2. **Dataset card。** `submission/longmemeval-s/README.md` 描述 500 行派生元数据（`id`、`type`、
   `answerSessions`；题型分布 multi-session 133 / temporal-reasoning 133 / knowledge-update 78 /
   single-session-user 70 / single-session-assistant 56 / single-session-preference 30），明确不重分发
   对话文本与答案，给出 `--derive` 重建命令与上游 release 引用。
3. **质量。** 模块 272 行、9 测试、四维 **100/100/100/100**；`pnpm eval:longmemeval-submission -- --check`
   接入 `pnpm check` 与 `ci.yml`；README 层表 eval **332 → 333 / 152,923 → 153,196**；耦合账本重扫
   **482 modules**；外部文档更新 README、`docs/BENCHMARKS.md` R490 节、`docs/USER-GUIDE.md` §45。
4. **未做。** 未派发任何付费调用、未 npm publish、未做 P4（未向任何榜方提交）。
   **下一步 R491：** 待定——下一笔付费只在出现新的预注册正信号后才提；当前主线剩余为 P1（npm 凭据发布）
   与 P4（暂停），以及写侧/读侧残余的零调用研究。

5. **修复的真实缺陷。** 首推 ci `52887819637` 在 `The range was the instrument, and the ledger says so` 失败：
   `pnpm eval:resolution` 把 `microglia.longmemeval-submission/1` 的 8 条投影臂当 dropped published arms
   （V69 FAIL，artefacts 23→24、skipped 0→8）。修复：`bin/resolution.ts` 按 schema 跳过
   `microglia.longmemeval-submission/1`（照 `alfworld-submission` 先例在注释里写明理由：投影臂是已扫描 lane 记录的
   绝对准确率与账单，没有配对 discordant 计数，扫它会把同一条臂算两次）；修复提交 `9ae29ec8`，重生成
   `poc-resolution.json` 与修复前逐字节一致（109 行 / 23 artefacts / 15/15 checks 通过，self-test 8 变异逐个命中）。

**CI。** 修复后 microglia `9ae29ec8` → ci `52890473189` success（03:00:11Z→03:15:16Z，15m05s；640 files / 12,191 passed / 3 skipped；覆盖 99.91 / 99.68 / 99.96 / 99.91）；docs `9d4c73ae` → docs ci `52887874051` success；回填 docs `f8e6ab65` → docs ci `52892621245` success；issue #1 评论 `8242812521`。

## R491 — 干扰剂量：91 个读侧错里 74 个（81.3%）正确的记忆已经排在第一条，排序不是原因（¥0）

**做了什么。** 先在 `prereg/R491-longmemeval-interference.md` 固定干扰剂量与四条判定，再新增
`packages/microglia/src/eval/longmemeval-interference.ts`、`bin/longmemeval-interference.ts`、
`eval/results/poc-longmemeval-interference-r491.json`（schema `microglia.longmemeval-interference/1`，
metric `longmemeval-interference@interference-dose@committed-arm/1`）；复用 R488 派生的任务元数据夹具
`eval/fixtures/longmemeval-read-admission.json`（不新增夹具、不重分发答案文本）。`--check` 重新哈希八条臂记录、
逐题从渲染 pack 重算剂量、重建记录逐字节比对。**0 调用、¥0。**

1. **剂量定义。** 渲染 pack 拆成窗口单元 bullet（`- [` 行）；`k` = 首个携带官方 `answer_session_ids`
   标记的 bullet 之前的 bullet 数（`k = 0` 即正确会话就在第一条）；无标记记 `absent`。
2. **头部承担错误。** fresh R486 基线：`k = 0` **366/440（83.18%）** 对，`k >= 1` **27/44（61.36%）** 对，
   差 **21.82pp，精确双侧 Fisher p = 0.001044**；但 **91 个读侧错里 74 个（81.32%）在 `k = 0`**——正确记忆
   已经排第一仍答错。`k >= 1` 的符号在其余 7 臂中 **6/7 复现**（r407-hybrid-polarity −0.44pp 为例外）。
3. **排序非因果（fresh 对）。** fresh polarity 臂按构造把正确会话推后（`k >= 1` 有 223 题，基线只有 44 题），
   却在这些题上答 **176/223（78.92%）** 对，基线只有 **27/44（61.36%）**，**极性臂高 +17.56pp，Fisher
   p = 0.019365**（同 500 题、同模型、同判官）。被其他记忆压在后面并不损失准确率；基线 `k >= 1` 样本小只是题更难。
4. **74 个头部错是什么。** 仅用夹具元数据分类：官方弃答 `_abs` 3 个、rubric 计分的
   `single-session-preference` 4 个、**answerable 67 个（90.5%）**——读侧亏空全在 answerable。
5. **判定。** `k0Dominant = true`、`doseGradient = true`、`replicated = true`、`orderingNotCausal = true`、
   **`dispatchRecommended = false`**（预注册 Amendment 已声明探索性读数，任何结果都不授权购买）：
   准入、位置、覆盖三条杠杆全部关闭，下一对 LongMemEval 付费（R485 定价 CNY 5.3237）**不买**，直到零调用预检
   能指名一项**答题时使用记忆**的改动。
6. **质量。** 新模块 367 行、11 测试、四维 **100/100/100/100**；`pnpm eval:longmemeval-interference -- --check
   --record poc-longmemeval-interference-r491` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **333 → 334 /
   153,196 → 153,564**；耦合账本重扫 **483 modules**；`eval:protocol`（prereg-pack 0 problem）、`eval:resolution`
   （15/15，109 行不变）、`eval:claim-check`、`eval:verifiers`、`eval:arm-coverage`、`audit:repo`、
   `audit:vocabulary` 全部通过；外部文档更新 README、`docs/BENCHMARKS.md` R491 节、`docs/USER-GUIDE.md` §46。
7. **未做。** 未派发任何付费调用（新钱 ¥0）、**未发布 npm 包**（用户本轮明确暂缓）、未做 P4。
   **下一步 R492：** 答题时使用的零调用预检——在已提交记录里量化「模型是否引用了支持 bullet / 是否给出与
   记忆相反的值」的可复算代理，若能点名一个可改的答题侧脚手架（引证后再作答），再按 R485 价格提付费确认；
   否则保持 ¥0 只读。

**CI。** microglia `860827b2` → ci `52894822001` success（03:34:24Z→03:49:35Z，15m11s；641 files / 12,202 passed / 3 skipped；覆盖 99.91 / 99.68 / 99.96 / 99.91）；docs `c21c596a` → docs ci `52894873855` success；回填 docs `a27cf0a0` → docs ci `52897456927` success；记录 comment `f68707ab` → docs ci `52897497348` success；issue #1 评论 `8243560967`。

## R492 — 事实到底在不在 pack 里：词面 gold 覆盖把 answerable 头部错误一分为二，八臂覆盖向量完全相同（¥0）

**做了什么。** 先在 `prereg/R492-longmemeval-fact-coverage.md` 固定覆盖分类与四条判定，再新增
`packages/microglia/src/eval/longmemeval-fact-coverage.ts`、`bin/longmemeval-fact-coverage.ts`、
派生夹具 `eval/fixtures/longmemeval-fact-coverage.json`（500 题：题号 / 题型 / 官方 answer session ids /
`abstention` 标记 / **仅存金答案内容 token 的排序 SHA-256 哈希**，不写 token 原文，来自官方 release
sha256 `fbad039f…`，`--derive --full-fixture` 重建）与
`eval/results/poc-longmemeval-fact-coverage-r492.json`（schema `microglia.longmemeval-fact-coverage/1`，
metric `longmemeval-fact-coverage@lexical-gold-coverage@committed-arm/1`）；`--check` 重哈希八臂、
逐题重算覆盖与剂量、逐字节比对。**0 调用、¥0。**

1. **总体（390 个 answerable 题，110 个 unscored：`_abs`、rubric preference、无内容 token）。**
   fresh R486 基线：`full`（金答案每个 token 都在 pack 里）**218/244 = 89.34%**，`partial` 67/92 = 72.83%，
   `none` 29/54 = 53.70%；**full − none = 35.64pp，精确双侧 Fisher p = 1.356e-8**；其余 7 臂 **7/7 同号**
   （gap 35.42–38.10pp）。
2. **answerable 头部错（剂量 0）57 个一分为二：** `full` 24 个（事实在场仍错：聚合 / 计数 / 时间算术）、
   `partial` 17 个、`none` 16 个 ⇒ **33/57 = 57.89% 不是 full**（`headFactMissing = true`）。
3. **覆盖向量 244/92/54 在八条臂上完全相同**（`coverageStructural = true`）⇒ 每条臂渲染的是同一检索集合，
   臂间差异只在读形式（window / hybrid / polarity），没有任何读形式能补上检索集合没带进来的事实。
4. **判定。** `coverageGradient = true`、`replicated = true`、`headFactMissing = true`、
   `coverageStructural = true`、**`dispatchRecommended = false`**（Amendment 已声明探索性读数后写定分类，
   任何结果不授权购买）：下一对 LongMemEval 付费（CNY 5.3237）**不买**，直到零调用预检能点名一项
   **检索集合或写形式**的改动。answerable 头部错的两半需要两种不同的修法：not-full 那一半要补事实，
   full 那一半是答题时推理。
5. **质量。** 新模块 344 行、11 测试、四维 **100/100/100/100**；`pnpm eval:longmemeval-fact-coverage -- --check
   --record poc-longmemeval-fact-coverage-r492` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval
   **334 → 335 / 153,564 → 153,906**；耦合账本重扫 **484 modules**；`eval:protocol`（prereg-pack 0 problem）、
   `eval:resolution`（15/15，109 行不变）、`eval:claim-check`（318 artefact）、`eval:arm-coverage`、
   `audit:repo`、`audit:vocabulary` 全部通过；外部文档更新 README、`docs/BENCHMARKS.md` R492 节、
   `docs/USER-GUIDE.md` §47。
6. **未做。** 未派发任何付费调用（新钱 ¥0）、**未发布 npm 包**（用户本轮明确暂缓）、未做 P4。
   **下一步 R493：** 在已提交记录上做「检索集合」的零调用预检——用同一批 500 题检查金答案 token 落在
   哪些 session / bullet（是否在 pack 之外但存在于官方 haystack），量化「召回深度不足」与「写形式截断」
   各占多少，从而为下一笔付费（CNY 5.3237）写出具体臂规格或继续 ¥0 只读。

**CI。** microglia `12194506` → ci `52905239173` success（04:59:54Z→05:14:00Z，14m06s；642 files / 12,213 passed / 3 skipped；覆盖 99.91 / 99.68 / 99.96 / 99.91）；docs `574952e0` → docs ci `52905312629` success；issue #1 评论 `8245191153`。

## R493 — 丢失的事实落在哪里：源会话可见性把缺失 token 分为截断 / 未召回 / 其他会话 / 计算（¥0）

**做了什么。** 先在 `prereg/R493-longmemeval-fact-locus.md` 固定六类 token 分类、六类 task 分类与五条判定
（Amendment 声明阈值在探索性 tally 后写定，概率仅描述、不授权购买），再新增
`packages/microglia/src/eval/longmemeval-fact-locus.ts`（489 行）、`bin/longmemeval-fact-locus.ts`、
派生夹具 `eval/fixtures/longmemeval-fact-locus.json`（500 题：每个金答案内容 token 只存 SHA-256 哈希、
`numeric` 标志与官方 haystack 中包含该 token 的 session id 列表，不存 token 原文与 session 原文，来自
官方 release sha256 `fbad039f…`，`--derive --full-fixture` 重建）与
`eval/results/poc-longmemeval-fact-locus-r493.json`（schema `microglia.longmemeval-fact-locus/1`，
metric `longmemeval-fact-locus@source-session-visibility@committed-arm/1`）；`--check` 重哈希八臂、
逐题重算并逐字节比对。**0 调用、¥0。**

1. **缺失事实的 task 分类（fresh R486 基线，104 个含非数字缺失 token 的 answerable 题）：**
   `truncated`（携带 token 的会话已在 pack 可见，但 1600 字符窗口把 token 截掉）**64（61.54%）**、
   `unretOther` 26（25.00%）、`unretGold`（金会话从未进入 pack）9（8.65%）、
   `computed`（官方 haystack 任何会话都无此 token，答案靠计算 / 改写）5（4.81%）；
   另有 42 题缺失 token 全为数字（`numeric`），244 题 `full`。
2. **268 个非数字缺失 token 的分层：** truncated 39.18%、unretOther 29.48%、unretGold 17.16%、
   computed 14.18%。
3. **准确率：** `full` **218/244 = 89.34%**、`truncated` 45/64 = 70.31%
   （**gap 19.03pp，精确双侧 Fisher p = 0.000482**）、`unretOther` 24/26 = 92.31%、
   `computed` 5/5 = 100%、`unretGold` 0/9 = 0%、`numeric` 22/42 = 52.38%。
4. **answerable 头部错（剂量 0，57 个）：** full 24、numeric 18、truncated 11、unretOther 2、
   unretGold 2、computed 0；**15 个含非数字缺失 token 的头部错中 11 个（73.33%）是 `truncated`**。
5. **判定。** `truncationDominant = true`、`truncationCostly = true`、`goldUnseenRare = true`、
   `headErrorsTruncated = true`、`replicated = true`（7/7 其他臂 `truncated` 都是最大的缺失 task 类）、
   **`dispatchRecommended = false`**：点名的杠杆是**写形式**（把可见会话整段存储，而非 1600 字符窗口），
   先写臂规格再提 CNY 5.3237 付费确认；不买检索深度臂（`unretGold` 仅 0.0865）。
6. **结构读数。** task 向量在两个 hybrid 臂（63/6/28/5/44/244）与其余六臂（64/9/26/5/42/244）不同
   （`identical = false`）——hybrid 检索集合略有差异，但 R492 覆盖类在八臂仍一致。
7. **质量。** 新模块 489 行、16 测试、四维 **100/100/100/100**；
   `pnpm eval:longmemeval-fact-locus -- --check --record poc-longmemeval-fact-locus-r493` 接入
   `pnpm check` 与 `ci.yml`；README 层表 eval **335 → 336 / 153,906 → 154,396**；耦合账本重扫
   **485 modules**；`eval:protocol`（prereg-pack 0 problem）、`eval:resolution`（109 行不变）、
   `eval:claim-check`（319 artefact）、`eval:arm-coverage`、`audit:repo`、`audit:vocabulary` 全部通过；
   外部文档更新 README、`docs/BENCHMARKS.md` R493 节、`docs/USER-GUIDE.md` §48。
8. **未做。** 未派发任何付费调用（新钱 ¥0）、**未发布 npm 包**（用户明确暂缓）、未做 P4。
   **下一步 R494：** 写形式臂规格（整段可见会话 / 扩大窗口）与付费确认（CNY 5.3237），或继续 ¥0 只读。

**CI。** microglia `d0e101fa` → ci `52909453176` success（05:34:17Z→05:54:01Z，19m44s；643 files / 12,229 passed / 3 skipped；覆盖 99.91 / 99.68 / 99.96 / 99.91）；docs `fa0d0223` → docs ci `52909502055` success；issue #1 评论 `8245788058`。

## R494 — 整段会话写形式能否救回被截断的事实？零调用 LongMemEval-S 影子（¥0）

**做了什么。** 先在 `prereg/R494-longmemeval-write-shadow.md` 固定八种写形式配置与四条门禁（Amendment 声明
配置表与 0.15 回收门禁在五配置探索性影子后写定，读数仅描述、不授权购买），再新增
`packages/microglia/src/eval/longmemeval-write-shadow.ts`（747 行）、`bin/longmemeval-write-shadow.ts`、
派生夹具 `eval/fixtures/longmemeval-write-shadow.json`（500 题 × 8 配置，每题仅存 R493 token 分类计数、
pack 字符数、hits、bullets 与金会话可见标志，无原文）与
`eval/results/poc-longmemeval-write-shadow-r494.json`（schema `microglia.longmemeval-write-shadow/1`，
metric `longmemeval-write-shadow@write-form-coverage@zero-call/1`）。**0 调用、¥0**：离线在每题独立内存
cortex store 重放 `ingestion → lexical search → renderPackHits`，不调用模型与嵌入器、不生成答案。

1. **影子基线复现。** 与已提交 R486 基线任务类一致率 **96.8 pp**（500 题中 16 题不同；影子 246 full /
   66 truncated，已提交 244 / 64），平均 pack 14,842.6 字符、10.48 bullets，`baselineReproduces = true`。
2. **整段会话写形式是回归。** `session-4`（会话粒度、limit 4、16000 字符预算）每 pack 只装 1.04 bullets，
   金会话可见从 485 降到 **342/500**，9 个空 pack，`full` **246 → 154（−92）**，`unretGold` 7 → 132，
   投影准确率 **−27.66 pp**；`session-4-budget32k` 仍 −22 full、−8.12 pp。
3. **更大窗口同样丢广度，更小单元基本持平。** `window-3200` −17 full（−2.94 pp）、`window-6400` −28 full
   （−6.08 pp）；`window-800-32` 与 `turn-32` 各救回 2/66 truncated、+2 full（+0.20 / +0.14 pp）。
4. **唯一有效杠杆是 pack 预算翻倍。** `window-1600-budget32k`（window 1600, limit 32, budget 32000）：
   **12/66 truncated → full**，`full` **246 → 265（+19）**，保留全部基线 full，投影 **+1.72 pp**，
   prompt **×2.0608**（30,587.1 字符、20.33 bullets），按基线臂 CNY 2.1665 × 2.0608 投射臂价 **CNY 4.46**
   （新配对 ≈ CNY 6.63）。
5. **判定。** `baselineReproduces = true`、`writeFormRecovers = false`、`writeFormLosesBreadth = true`、
   `widerWindowRecovers = false`、`smallerChunksRecover = false`、`budgetRecovers = true`、
   `budgetDoublesPrompt = true`、**`dispatchRecommended = false`**（next pair CNY 5.3237）：不买写形式臂，
   预算臂先写成规格再提 CNY 6.63 付费确认。
6. **质量。** 新模块 748 行、17 测试、四维 **100/100/100/100**；
   `pnpm eval:longmemeval-write-shadow -- --check --record poc-longmemeval-write-shadow-r494` 接入
   `pnpm check` 与 `ci.yml`；README 层表 eval **336 → 337 / 154,396 → 155,145**；耦合账本 **486 modules**；
   `eval:protocol`（prereg-pack 0 problem）、`eval:resolution`（109 行不变）、`eval:claim-check`（320
   artefact）、`eval:arm-coverage`（23/23）、`eval:coupling-check`（12 checks / 486 modules）、`audit:repo`、
   `audit:vocabulary` 全部通过；外部文档更新 README、`docs/BENCHMARKS.md` R494 节、`docs/USER-GUIDE.md` §49。
7. **未做。** 未派发任何付费调用（新钱 ¥0）、**未发布 npm 包**（用户明确暂缓）、未做 P4。
   **下一步 R495：** 预算臂（window 1600 / limit 32 / maxChars 32000）规格与付费确认（预估 CNY 6.63），
   或继续 ¥0 只读。

**CI。** microglia `81b843bb` → ci `52918146430` success（06:45:25Z→07:06:47Z，21m22s；644 files / 12,246 passed / 3 skipped；覆盖 99.91 / 99.69 / 99.96 / 99.91）；docs `1cfd408e` → docs ci `52918185319` success；issue #1 评论 `8247210974`。

## R495 — 预算臂按 token 分量计价：决定账单的是缓存命中机制，不是峰谷时段（¥0）

**做了什么。** 先在 `prereg/R495-longmemeval-budget-arm.md` 固定「25 条分量账单 + 五种已验证缓存机制 × 两档时段 ×
固定/随长度缩放两种缓存假设」的投影与四条门禁（Amendment 声明分量复算先于门禁写定，读数仅描述、不授权购买），再把候选臂
`cortex-notes-window-stem-time-budget32k` 注册进 `CORTEX_ARM_PRESETS`（与基线 `cortex-notes-window-stem-time` 仅差
`limit` 16→32 与 `maxChars` 16000→32000），新增 `packages/microglia/src/eval/longmemeval-budget-arm.ts`（555 行）、
`bin/longmemeval-budget-arm.ts` 与记录 `eval/results/poc-longmemeval-budget-arm-r495.json`（schema
`microglia.longmemeval-budget-arm/1`，metric `longmemeval-budget-arm@price-under-cache-regimes/1`）。**0 调用、¥0。**

1. **账单可分量复现。** 五条已提交 14.8–15.5k 字符窗口族运行（R391/R395/R397/R410/R486）的 `usd` 全部由
   `(prompt − cached, cached, completion)` 在已提交费率卡上逐条精确复现（容差 1e-4 USD）：4 条 off-peak、1 条 peak；
   `billsReproduce = true`、`bandsDetected = true`。
2. **缓存机制主导账单。** 同一 prompt 规模下 `cached/prompt` 跨度 **0.41%（R395）–86.34%（R397）**，off-peak 账单
   **CNY 1.13–2.95**，跨度 2.6×（超过峰谷本身的 2×）→ `cacheSwampsBand = true`。
3. **预算臂价格是一个分布。** 固定缓存命中（命中来自固定指令前缀）下 off-peak 投影 **CNY 3.21–5.24（中位 4.59）**，
   随长度缩放 1.42–5.07；peak 固定 6.42–10.47、缩放 2.84–10.15。**R494 的 CNY 4.46 落在 off-peak 区间内
   （中位 4.59），但不覆盖最差机制**（`r494WithinRange = true`、`r494CoversWorst = false`）。
4. **候选臂可按名派发。** `specExecutable = true`（预设已注册，与基线只差两个字段）。
5. **配对价格与上限。** 预算臂 + 新鲜基线（均 off-peak）：最好 **CNY 4.29** / 中位 **7.05** / 最差 **8.19**，
   **每投影点（+1.72pp）CNY 4.10**；每次调用最坏界 0.1038 / 0.0712，上限 **臂 5.40 / 基线 3.10 / 配对 8.50**
   （headroom 0.0562）；`ceilingCoversWorst = false`（off-peak 上限不覆盖 peak 派发，peak 会在成本上限处停止）。
6. **判定。** `dispatchRecommended = false`——配对仅在用户确认 CNY 8.50 上限后按 off-peak 窗口购买；
   不买任何其他臂。
7. **质量。** 新模块 555 行、15 测试、四维 **100/100/100/100**；
   `pnpm eval:longmemeval-budget-arm -- --check --record poc-longmemeval-budget-arm-r495` 接入 `pnpm check` 与
   `ci.yml`；README 层表 eval **337 → 338 / 155,145 → 155,702**；耦合账本 **487 modules**；
   `eval:protocol`（prereg-pack 0 problem）、`eval:resolution`（109 行不变）、`eval:claim-check`（321 artefact）、
   `eval:arm-coverage`（23/23）、`eval:coupling-check`（12 checks / 487 modules）、`audit:repo`、`audit:vocabulary`
   全部通过；外部文档更新 README、`docs/BENCHMARKS.md` R495 节、`docs/USER-GUIDE.md` §50。
8. **未做。** 未派发任何付费调用（新钱 ¥0）、**未发布 npm 包**（用户明确暂缓）、未做 P4。
   **下一步 R496：** 用户确认 off-peak 配对上限 **CNY 8.50**（预期 CNY 7.05，投影 +1.72pp）后派发预算臂 + 新鲜基线，
   做配对精确 McNemar 读回；否则继续 ¥0 只读（`numeric` 42 题、`unretGold` 9 题仍待归因）。

**CI。** microglia `ec618a70` → ci `52923021511` success（07:23:28Z→07:41:10Z，17m42s；645 files / 12,261 passed / 3 skipped；覆盖 99.91 / 99.69 / 99.96 / 99.91）；docs `319414f8` → docs ci `52924383004` success；issue #1 评论 `8247889799`。

## R496 预注册 — LongMemEval-S 预算臂配对（先注册后花钱，¥0）

在花钱之前固定配对与决策规则（`prereg/R496-longmemeval-budget-pair.md`，microglia `e8876f79`）：两臂经 `memory-lanes.yml` 在 off-peak 窗口新鲜派发（10:00 UTC 之后启动，每一调用按 off-peak 计费），各 500 题、judge on、concurrency 1、deadline 200 min。基线 `cortex-notes-window-stem-time`（记录 `poc-memory-lane-full-lme-window-r496`，上限 1,100 calls / CNY 3.10）；处理臂 `cortex-notes-window-stem-time-budget32k`（记录 `poc-memory-lane-full-lme-window-budget32k-r496`，上限 1,100 calls / CNY 5.40）；配对上限 **CNY 8.50**，预期中位 **CNY 7.05**。判定：仅在 exact two-sided McNemar p < 0.05 且 delta > 0 时 claim，否则 retire；新鲜基线漂移 >2.5 pp（对照 R486 394/500）记 drift，discordance >0.15 记 variance，replay/ceiling 失败记 unreadable，`truncated→full` ≤1 则机理被证伪（即使总 delta 为正）。

## R497 — 残差普查：numeric 是「推导答案」类，unretGold 是「检索深度」类（¥0）

**做了什么。** 在 `prereg/R497-longmemeval-residuals.md` 固定对 R493 两类残差题（`numeric` 42 题、`unretGold` 9 题）的零调用普查与八条门禁（Amendment 声明阈值在探索性读数后写定，全部为描述性计数，不声称概率）；新增 `packages/microglia/src/eval/longmemeval-residuals.ts`（385 行）、`bin/longmemeval-residuals.ts`、夹具 `eval/fixtures/longmemeval-residuals.json` 与记录 `eval/results/poc-longmemeval-residuals-r497.json`（schema `microglia.longmemeval-residuals/1`，metric `longmemeval-residuals@residual-class-mechanism@committed-arm/1`）。**0 调用、¥0。**

1. **numeric 不是「缺记忆」类。** 42 题全部（42/42）的金答案会话 `(id)` 标记在 pack 中可见；只有 **4/42（9.52%）** 是缺失数字被 `$`/`%` 装饰差异掩盖的 digit twin（其中 2/4 正确）；**38/42（90.48%）** 的答案数字在 pack 中根本不出现（其中 20/38 正确）。44 个缺失 numeric token 分布为 40 题缺 1 个、2 题缺 2 个；40/42 为 multi-session 题。R494 八种写形式配置最多只回收 **3/42**（`session-4`；双倍预算配置 2/42），八臂准确率 20–23/42（跨度 7.14pp）→ `numericSessionVisible / numericValueAbsent / numericDigitTwinMinority / numericWriteFormBlind / numericArmStable` 全 true。
2. **unretGold 是检索深度尾部。** 9 题全部（9/9）打满 16 bullet 检索上限；4/9 有至少一个其它金答案会话可见（金答案会话可见 10/24）；双倍预算配置 `window-1600-budget32k` 让 **6/9** 离开 unretGold（2 full、4 truncated），仍留 **3/9** 不可见；八条已提交臂全部 0/9 → `unretDepthRecoverable / unretDepthResidual / unretZeroAllArms` 全 true。
3. **值恢复有界。** 0–200,000 的 plain / `$…` / `…%` 整数枚举恢复 89/91 个 distinct numeric gold-token 哈希（仅哈希匹配，夹具不存 token 文本）；夹具只存计数与布尔。
4. **判定。** 八条门禁全 true，`dispatchRecommended = false`（不买任何付费臂）：numeric 的下一步是「可见证据上的计算/作答整形」而非写形式；unretGold 的下一步是检索深度（预算/排序）而非窗口宽度。
5. **质量。** 新模块 385 行、7 测试、四维 **100/100/100/100**；`pnpm eval:longmemeval-residuals -- --check --record poc-longmemeval-residuals-r497` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **338 → 339 / 155,702 → 156,088**；耦合账本 **487 → 488 modules**；`eval:protocol`、`eval:resolution`（109 行不变）、`eval:claim-check`（322 artefact）、`eval:arm-coverage`（23/23）、`eval:coupling-check`（12 checks / 488 modules）、`audit:repo`、`audit:vocabulary` 全部通过；外部文档更新 README、`docs/BENCHMARKS.md` R497 节、`docs/USER-GUIDE.md` §51。
6. **未做。** 未派发任何付费调用（新钱 ¥0）、**未发布 npm 包**（用户明确暂缓）、未做 P4。
   **下一步 R496：** 用户已批准 off-peak 配对（预算臂 `cortex-notes-window-stem-time-budget32k` + 新鲜基线，各 500 题，上限 CNY 8.50、预期中位 CNY 7.05），在 18:00 GMT+8（10:00 UTC）off-peak 窗口开启后派发并做配对精确 McNemar 读回。

**CI。** microglia `882c0c4a` → ci `52928312190` success（08:05:28Z→08:18:40Z，13m12s；646 files / 12,268 passed / 3 skipped；覆盖 99.91 / 99.69 / 99.96 / 99.91）；docs `c597bb14` → docs ci `52928421664` success；issue #1 评论 `8248501432`。

## R496 — 预算臂 vs 新鲜基线：415/500 对 396/500，+3.8pp，claim（CNY 4.0745 / 上限 8.50）

**做了什么。** R496 预注册（`prereg/R496-longmemeval-budget-pair.md`，`e8876f79`）在 10:00 UTC off-peak 窗口开启后经 `memory-lanes.yml` 并行新鲜派发两臂（runs `52944151126` 基线 10:00:17 UTC、`52944174101` 预算臂 10:00:26 UTC；各 500 题、judge on、concurrency 1、off-peak）：`cortex-notes-window-stem-time`（上限 1,100 calls / CNY 3.10）与 `cortex-notes-window-stem-time-budget32k`（上限 1,100 calls / CNY 5.40）。两臂分别运行 27m01s / 26m59s，全部完成并回放通过。新增 `packages/microglia/src/eval/longmemeval-budget-confirm.ts`（681 行）、`bin/longmemeval-budget-confirm.ts`、夹具 `eval/fixtures/longmemeval-budget-confirm.json`、记录 `eval/results/poc-longmemeval-budget-confirm-r496.json`（schema `microglia.longmemeval-budget-confirm/1`，metric `longmemeval-budget-confirm@preregistered-budget-pair@fresh-pair/1`）。**新钱 CNY 4.0745**，0 嵌入。

1. **配对结果。** 基线 **396/500 = 79.2%**，预算臂 **415/500 = 83.0%**；配对 **33 gains / 14 losses / 净 +19 = +3.8pp**（95% CI +1.1322..+5.8936pp），discordance 0.094，exact two-sided McNemar **p = 0.007943**。
2. **漂移与成本。** 新鲜基线相对 R486 394/500 漂移 +0.4pp（限 2.5pp，`driftOk`）；成本 CNY 1.0512 + 3.0233 = **CNY 4.0745**（1,999 calls，上限 8.50 / 2,200），两臂全部 off-peak（999 / 1,000 turns）。
3. **机理。** 从渲染 pack 重派生 R493 类：基线 64 truncated / 9 unretGold / 26 unretOther / 5 computed / 42 numeric / 244 full；处理 57 / 2 / 14 / 12 / 41 / 264（110 unscored）。**12 个 truncated→full**、full 净增 **+20**（门禁 ≥6 与 ≥5 通过）→ 影子 12-of-66 / +19 预测确认。
4. **判定。** 五门禁（replay / band / ceiling / drift / discordance）全通过；预注册规则 **claim 预算臂**。按预注册，本车道产品默认移至 `cortex-notes-window-stem-time-budget32k`：更新 `memory-lane-defaults.ts`、`eval/manifests/memory-lane-defaults.json`（defaults / provenance / fullSplit / notYet）与 `memory-lane-defaults.test.ts`，board 行引用这对新鲜配对。
5. **质量。** 新模块 20 测试、四维 **100/100/100/100**；`pnpm eval:longmemeval-budget-confirm -- --check --record poc-longmemeval-budget-confirm-r496` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **339 → 340 / 156,088 → 156,767**；耦合账本 **488 → 489 modules**；`eval:protocol`、`eval:resolution`（109 行不变）、`eval:claim-check`、`eval:arm-coverage`、`eval:coupling-check`、`audit:repo`、`audit:vocabulary` 全部通过；外部文档更新 README R496 段、`docs/BENCHMARKS.md` R496 节、`docs/USER-GUIDE.md` §52。
6. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
   **下一步 R498：** 依据 R497 的两个机制类别设计下一轮零调用归因/设计（numeric 的可见证据计算整形；unretGold 的检索深度），并评估是否需要新的付费配对。

**CI。** microglia `2e17b818` → ci `52950397220` success（10:45:00Z→11:06:49Z，21m49s；647 files / 12,288 passed / 3 skipped；覆盖 99.91 / 99.69 / 99.96 / 99.91）；docs `31f273f2` → docs ci `52950455583` success；issue #1 评论 `8251757672`。

## R498 — 已认领臂的 85 个错误解剖：judge 尾 7/500 与 harm 账本 14/396（¥0）

**做了什么。** 预注册 `prereg/R498-longmemeval-error-audit.md`（先固定七门禁与阈值，再建记录）；新增 `packages/microglia/src/eval/longmemeval-error-audit.ts`（415 行）、`bin/longmemeval-error-audit.ts`、夹具 `eval/fixtures/longmemeval-error-audit.json` 与记录 `eval/results/poc-longmemeval-error-audit-r498.json`（schema `microglia.longmemeval-error-audit/1`，metric `longmemeval-error-audit@claimed-arm-error-anatomy@committed-arm/1`）。输入为十条已提交 500 题记录（R493 八臂 + R496 新鲜配对）与 R493 哈希 locus 夹具。**0 调用、¥0。**

1. **judge 尾。** judge 调用沿用端点默认 thinking 与 512 completion 上限；thinking 吃满上限时回复为空，`parseJudgeVerdict` 记 `unparsed`，harness 存 `correct: false`。十臂 5,000 arm-tasks：**49 个 judge-tail（0.98%）全部为空回复且 completion 恰为 512**，另有 13 个 answer-unparsed（候选未解析，未调 judge）。各臂 judge-tail 10 / 4 / 6 / 3 / 5 / 6 / 3 / 4 / 1 / **7**；已认领 `r496-budget32k` 的 **7/500 = 1.4%** 为最大份额 → 存储值 415/500 = 83.0% 是下界，尾项全判 yes 时 **422/500 = 84.4%**。
2. **harm 账本。** R496 配对：+33（baseline-wrong 的 31.73%）对 −14（baseline-correct 的 **3.54%**），净 +19。收益按题型 multi-session 16 / temporal 8 / ku 5 / preference 4；损失按题型 temporal 4 / preference 3 / single-session-user 3 / multi-session 2 / ku 1 / assistant 1。损失按基线类 unscored 7 / full 5 / truncated 2；收益按基线类 full 11 / unscored 10 / numeric 6 / truncated 5 / unretGold 1。**14 个损失中 3 个本身是 judge-tail 项**（非答案错误）。
3. **界与残差。** 配对 1 个基线尾项、7 个处理尾项在极端方向解析下 delta ∈ **+3.6 .. +5.2pp**（记录 +3.8pp，仍为正）。已认领臂 85 个错误 = **7 judge-tail + 78 判定错**：full 24 / unscored 28 / truncated 18 / numeric 12 / unretGold 2 / unretOther 1；7 个尾项为 6 个 single-session-preference + 1 个 single-session-assistant（偏好题 12 错里 6 个是测量伪影）。
4. **判定。** 七门禁全 true（tailExists / tailAtCap / tailMaterial / tailHarmedPair / harmSparse / deltaStaysPositive / repairRecommended），`dispatchRecommended = false`（本轮不买付费臂）。下一步 R499：按预注册重判 49 个尾项（thinking off 与 cap+headroom 两法 + 控制样本一致性）以确定 judge 修复口径，再评估下一预算阶（maxChars 64k 影子投影约 +2pp、约 CNY 6–9）。
5. **质量。** 新模块 415 行、8 测试、四维 **100/100/100/100**；`pnpm eval:longmemeval-error-audit -- --check --record poc-longmemeval-error-audit-r498` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **340 → 341 / 156,767 → 157,183**；耦合账本 **489 → 490 modules**（199,057 行）；`eval:protocol`、`eval:resolution`（109 行不变）、`eval:claim-check`、`eval:arm-coverage`、`eval:coupling-check`、`audit:repo`、`audit:vocabulary` 全部通过；外部文档更新 README R498 段、`docs/BENCHMARKS.md` R498 节、`docs/USER-GUIDE.md` §53。
6. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
   **下一步 R499：** judge-tail 修复的预注册与重判（≤ CNY 0.20）；并行做下一预算阶（maxChars 64k）的影子与配对申请。

## R499 — judge 尾修复：thinking-off@512 解析 49/49、控制一致 19/20，首选 A；修复后已认领臂 421/500 = 84.2%（CNY 0.14832）

**做了什么。** 预注册 `prereg/R499-judge-tail-repair.md`（先固定两门禁——尾解析率 ≥0.80、控制一致率 ≥0.90——再派发）；新增 `packages/microglia/src/eval/judge-tail-repair.ts`、`bin/judge-tail-repair.ts`、18 测试、工作流 `.github/workflows/judge-repair.yml` 与记录 `eval/results/poc-judge-tail-repair-r499.json`（schema `microglia.judge-tail-repair/1`，metric `judge-tail-repair@tail-resolution-and-control-agreement@deepseek-flash/1`）。输入为十条已提交记录：49 个 judge 尾项 + 每臂 2 个控制项（最小 task id 的 non-tail yes 与 no）= 20，共 69 条 prompt；从完整 LongMemEval-S 夹具重建并逐条校验 sha256 等于存储的 `judge.promptSha256`，全部匹配后才发起第一次调用。off-peak 派发：**138 调用、CNY 0.14832**（上限 160 调用 / CNY 0.20，stop completed，138 条全 off_peak）。

1. **方法 A（thinking-off-512）。** 49/49 尾项全部解析（45 yes、4 no、0 unparsed；completion 中位数 1），控制一致 19/20，1 个翻转（`r391-window/01493427` 存 no → 判 yes），69 调用、**CNY 0.0180**。
2. **方法 B（thinking-on-2048）。** 48/49 尾项解析（34 yes、14 no、1 仍为空且 completion 恰为 2048，`r496-budget32k/4baee567`），控制一致 20/20，69 调用、**CNY 0.13032**。
3. **判定。** 两法均过两门禁（A 尾解析 1.0 / 控制一致 0.95；B 尾解析 0.979592 / 控制一致 1.0）；`prefer = thinking-off-512`（更便宜、解析更全、记录 1 个控制翻转）、`repairRecommended = true`、`dispatchRecommended = false`（本轮不买内存臂）。
4. **修复后看板（方法 A 仅作用于尾项）。** `r496-budget32k` **415 → 421 = 84.2%**（7 个尾项 6 yes / 1 no，no 为 `1c0ddc50`）；`r496-window` 396 → 397 = 79.4%；R496 配对 delta **+3.8 → +4.8pp**。其余八臂：r391 386→394（78.8）、r394 396→400（80.0）、r395 401→406（81.2）、r397 394→397（79.4）、r407 401→406（81.2）、r410 394→400（80.0）、r486-window 394→397（79.4）、r486-polarity 393→397（79.4）。
5. **质量。** 新模块四维 **100/100/100/100**（18 测试）；记录顶层臂清单字段改名 `sources` 避免被 `eval:resolution` 当作臂行（V69 pass，109 行 / 23 产物不变）；`pnpm eval:judge-tail-repair -- --check --record poc-judge-tail-repair-r499` 接入 `pnpm check` 与 `ci.yml`；README 层表 eval **341 → 342 / 157,183 → 157,726**；耦合账本 **490 → 491 modules**（199,600 行）；`eval:protocol`、`eval:resolution`、`eval:claim-check`（327 产物）、`eval:arm-coverage`（23/23）、`eval:coupling-check` 全通过；外部文档更新 README R499 段、`docs/BENCHMARKS.md` R499 节、`docs/USER-GUIDE.md` §54。
6. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
   **下一步 R500：** 下一预算阶（maxChars 64k / limit 48，影子投影 +~1–1.5pp，预计 CNY 6–9）的预注册与配对申请；此后所有付费臂把 judge 固定为 thinking off@512 以消除尾项。

**CI 回填（R498/R499）。** microglia `4eff52ff`（R498）→ ci `52958464656` cancelled（同 ref 上后续推送触发 `cancel-in-progress`），由 `46022431` 的 ci `52960404409` **success**（11:58:03Z→12:20:12Z，22m09s；649 files / 12,314 passed / 3 skipped；覆盖 99.91 / 99.69 / 99.96 / 99.91）覆盖全部提交内容；docs `eb07a6fe`（R498）→ docs ci `52958507517` success；docs `faac511d`（R499）→ docs ci `52960285842` success；issue #1 评论 `8253016317`（R498）与 `8253323919`（R499）。

## R500 — 背包预算阶梯第二阶：budget48k 对全新 budget32k 基线，440/500 = 88.0% 对 426/500 = 85.2%，+2.8pp，p=0.006611（CNY 4.0205）

**做了什么。** 预注册 `prereg/R500-longmemeval-budget48k-pair.md`（先把门禁写死：McNemar p<0.05 且 delta>0 才认领、漂移 2.5pp 上限、discordance 0.15 上限、机制门 ≥5/≥5）；新增预设 `cortex-notes-window-stem-time-budget48k`（window、stemming、time、limit 48、maxChars 48,000）；在 `memory-lane-dispatch.ts` 把 judge 调用固定为 **thinking off @512**（`MEMORY_LANE_JUDGE_THINKING='off'`，按 R499 结论，双题臂同口径）；新增 `longmemeval-budget-rung.ts` 模块（20 测试，四维 100/100/100/100）、`bin/longmemeval-budget-rung.ts`、预注册、夹具与记录。提交 `eb868e1e` 上 off-peak 派发两臂（基线 run 52968181473、处理臂 run 52968229839，均 success，各约 26 分钟）；下载产物得两臂记录并派生 `eval/fixtures/longmemeval-budget-rung-r500.json`、写入 `eval/results/poc-longmemeval-budget-rung-r500.json`；按规则把 longmemeval-s 默认臂提升为 `cortex-notes-window-stem-time-budget48k`（`memory-lane-defaults.ts`、`eval/manifests/memory-lane-defaults.json`、测试同步）。

1. **两臂读数。** 基线（全新 budget32k）：**426/500 = 85.2%**，CNY 1.0253，998 调用，2 个答案解析失败；处理臂（budget48k）：**440/500 = 88.0%**，CNY 2.9952，999 调用，1 个答案解析失败。judge 均 thinking off@512：基线 426 yes / 72 no / 2 unparsed（均为答案解析失败）、处理臂 440 yes / 59 no / 1 unparsed（答案解析失败），**judge completion 最大 1 token，尾项为零**。
2. **配对。** 19 收益、5 损失、净 +14 题 = **+2.8pp**（95% CI +0.9148..+3.9125pp），精确双侧 McNemar **p = 0.006611**，discordance 0.048；诊断块（剔除 3 个 unscored）：497 对、+2.8169pp、p=0.006611。
3. **漂移。** 全新基线 85.2% 对 R499 修复后看板 421/500 = 84.2%（R496 存储 415/500 = 83.0%）：+1.0pp，在 2.5pp 限内。
4. **机制。** R493 类转移：`truncated` 57→42、`full` 264→278、`computed` 12→20、`numeric` 41→39、`unretOther` 14→9、`unretGold` 2→2、`unscored` 110→110；`truncated→full` **11**（门 5）、`full` 净 **+14**（门 5），无 mismatch、未 refute。
5. **成本与时段。** CNY 1.0253 + 2.9952 = **CNY 4.0205**（1,997 调用，全部 off-peak），对 CNY 9.40 配对上限、每臂 1,100 调用上限均未触顶；无 embedding；前缀缓存命中：基线 3,421,531/3,613,268 prompt token、处理臂 3,441,024/5,392,581。
6. **判定。** 五门禁全真；规则 **claim 48k 臂**：LongMemEval-S 默认臂迁至 `cortex-notes-window-stem-time-budget48k`；64k 阶未购买。
7. **质量。** 新模块 20 测试、四维 100/100/100/100；`eval:longmemeval-budget-rung -- --check --record poc-longmemeval-budget-rung-r500` 接入 `pnpm check` 与 `ci.yml`；层表 eval 343 / 158,418 行；耦合账本 492 modules / 200,292 lines（12 检查通过）；`eval:protocol`、`eval:resolution`（109 行/23 产物 V69/V70/V71 pass）、`eval:claim-check`（330 产物）、耦合比对通过；外部文档 README R500 段、`docs/BENCHMARKS.md` R500 节、`docs/USER-GUIDE.md` §55。
8. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
   **下一步 R501：** 下一杠杆的影子评估（64k 阶影子投影仅 ~+0.6pp；读侧/检索侧杠杆与 64k 的成本效益比较）——先离线影子、再按预注册申请付费配对。

**CI 回填（R500）。** microglia `e5cf4b76` → ci `52975532769` **success**（13:45:07Z→14:06:59Z，21m52s；650 files / 12,334 passed / 3 skipped，覆盖率 99.91 / 99.69 / 99.96 / 99.91）；前一提交 `eb868e1e` → ci `52968101864` 仅因 README 层表滞后（157,726 对 157,752）失败，已修复。docs `703e909e` → docs ci `52974197440` success；issue #1 评论 `8255656048`（R500 读数与判定）。

## R501 — 48k 阶还剩哪条杠杆？十配置零调用影子：无候选越过 +1.5pp 门（64k 仅投影 +0.58pp），不购买（CNY 0）

**做了什么。** 预注册 `prereg/R501-longmemeval-lever-shadow.md`（先写定十配置、门禁 +1.5pp / ×1.6 / netFull≥0 与判定规则）；新增 `packages/microglia/src/eval/longmemeval-lever-shadow.ts`（schema `microglia.longmemeval-lever-shadow/1`，metric `longmemeval-lever-shadow@next-lever@zero-call/1`）、`bin/longmemeval-lever-shadow.ts`、22 测试（四维 100/100/100/100）、夹具 `eval/fixtures/longmemeval-lever-shadow.json` 与记录 `eval/results/poc-longmemeval-lever-shadow-r501.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 493 modules / 201,119 lines；README 层表 eval 344 / 159,245。

1. **影子基线。** 对照 R500 已认领 48k 记录（440/500 = 88.0%，scored 349/390 = 89.49%）：影子基线类一致 **98pp**（490/500，10 处不一致）；类 `44/2/9/20/38/277`，平均 pack 46,326 字符、30.3 条、gold 可见 497（首位 433，平均 dose 0.78），token 覆盖 83.95pp，投影 89.45pp。
2. **64k 阶。** 平均 61,854 字符（×1.3352），`truncated→full` 8/44（0.1818），`full` 净 +9（类 `33/2/7/25/37/286`），投影 **+0.58pp**，投影处理臂 CNY 4.0、配对 CNY 5.03——低于 +1.5pp 门，不购买。
3. **深度单变量。** `limit 64 @ 48k`：×1.0006、类向量完全相同（48 条已填满 48k 预算，深度非约束项）。
4. **写侧窗口。** `window-3200-48k` 回收 6/44 但净失 1 full（−0.07pp，×0.9957）；`window-800-48k` 回收 3/44、净 0 full（+0.06pp，×0.9941）。
5. **读侧。** polarity head/tail、validity、head+validity 类向量与基线逐项相同（投影 0pp）；head 策略把 gold 推离首条（433→100，dose 0.78→2.59）；validity 增 2.49% 字符（47,480）。
6. **判定。** baselineReproduces true；rung/writeForm/readSide 均 false；depthOnlyDiffers false；best `window-1600-64k` +0.58pp ×1.3352 投影配对 CNY 5.03；`dispatchRecommended=false`；五条预测全中；本轮 CNY 0、0 调用。
7. **残余。** 48k 臂 60 错：full 19、unscored 19、truncated 10、numeric 10、unretGold 2；题型 multi-session 35、temporal 17、preference 3、knowledge-update 3、single-session-user 2。下一杠杆必须改变「写什么/怎么读已有证据」，而非加字符。
8. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
**CI 与巡检。** microglia 提交 `f0bf3215` → ci `52985828857` **success**（2026-12-31T14:55:49Z–15:17:27Z，约 21m38s）；docs 提交 `dd997f2e` → docs ci `52985873103` **success**；R501 读数评论发于 issue #1：comment `8257865839`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8257865839）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R502：** 零调用残余审计 + 竞品/文献调研锁定预期 ≥+1.5pp 的写侧或读侧机制（如结构化事实抽取、时间轴读侧组织、答案策略），预注册后再付费配对（估算 CNY 6–12）。

## R502 — 48k 臂残余账本：60 错三机制（理解 19 / 覆盖 22 / 排除 19），配对 5 个损失里 2 个推翻正确拒答（CNY 0）

**做了什么。** 预注册 `prereg/R502-longmemeval-residual-ledger.md`（门禁 +1.5pp 天花板、8 题最小段、0.20 拒答伤害门槛先写定）；新增 `packages/microglia/src/eval/longmemeval-residual-ledger.ts`（schema `microglia.longmemeval-residual-ledger/1`，metric `longmemeval-residual-ledger@harm-and-ceiling@committed-arm/1`）、`bin/longmemeval-residual-ledger.ts`、22 测试（四维 100/100/100/100）、夹具 `eval/fixtures/longmemeval-residual-ledger.json` 与记录 `eval/results/poc-longmemeval-residual-ledger-r502.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 494 modules / 201,778 lines（12 检查通过）；README 层表 eval 345 / 159,904。两个 R500 记录的类全部从已提交的渲染包用 R493 分类器直接重导，不重放、不调用。

1. **配对账本（R500 32k 新鲜基线 → 48k 已认领臂）。** 基线 426/500 = 85.2%，处理 440/500 = 88.0%；收益 19、损失 5、净 +14；伤害率 5/426 = **1.17pp**，收益率 19/74 = **25.68pp**。收益题型 multi-session 7、knowledge-update 5、temporal 4、preference 3；损失 multi-session 3、temporal 1、single-session-user 1。**5 个损失全部保类**（fromClass = toClass，包平均增约 16,500 字符），19 个收益也有 14 个保类——大包换的是答案行为而非覆盖类。
2. **记忆负效应。** 5 个损失里 **2 个是拒答题**（`c8090214_abs`、`gpt4_372c3eed_abs`）：更大的包把本来正确的拒答变成错误作答，拒答伤害份额 **0.40** ≥ 0.20 门，`memoryOverturnsRefusal = true`；其余 3 个分别是 tokenless 计数题（`46a3abf7`）、numeric 多会话题（`gpt4_731e37d7`）与单会话取值题（`ec81a493`，把答案换成了更长包里的另一个数）。
3. **残余 60 错三机制。** 理解 **19**（包内金标词齐全仍答错：multi-session 8、temporal 8、user 2、ku 1）、覆盖 **22**（truncated 10、numeric 10、unretGold 2）、排除 **19**（tokenless 10、abstention 6、preference 3）；最大机制为覆盖。题型 multi-session 35、temporal 17、preference 3、ku 3、user 2；判定拆分 53 确定性错、6 确定性对但 judge 判 no、1 解析失败；逐题对金标核对后那 6 题全是真错（gold 4 答 5、4 答 3、2 AM 答未记录、500 答未记录、排序漏一项、Alex 答 Rachel）。
4. **机制候选（天花板，不是投影）。** `read-rehearsal`（读侧「先复述带日期的证据再计数/排序」，不增调用）目标 29 错 → **5.8pp**；`write-fact-index`（写侧原子事实/时间索引，每写单元一次抽取调用）目标 22 错 → **4.4pp**；`abstention-policy`（读侧拒答校准，不增调用）目标 9 错 → **1.8pp**。三者都过 +1.5pp 天花板门与 8 题段门，推荐 `read-rehearsal`（天花板最高、无额外调用、表序在前）。
5. **判定。** largestMechanism coverage（22）；memoryOverturnsRefusal true（0.40）；qualifying `read-rehearsal, write-fact-index, abstention-policy`；recommended `read-rehearsal` 5.8pp；`dispatchRecommended = false`；五条预注册预测全中；本轮 CNY 0、0 调用。
6. **竞品与文献收敛（R502b）。** LongMemEval 原论文错误分析：读对但答错占全部实例 15–19%、错误实例的 40–50%，并报告读侧策略（CoN + 结构化提示）+10pp、事实键扩展召回 +9.4%、时间查询扩展 temporal +6.8–11.3%——与我们「理解 19 + tokenless 10」的读侧大块一致；supermemory 自报榜（Claude Sonnet 5.5，约 5.0k token 送模型）总 94.0%，按题型 multi-session 88.7%、temporal 95.5%；Mem0 v3 93.4%（gpt-5）、Honcho 90.4%（Claude Haiku 4.5）、Zep 71.2%（GPT-4o）、全文 60.2%——口径与本仓库 deepseek-flash memory-only 88.0% 不同，不可同表比。负效应文献：PersistBench（记忆副作用）、Proactive Interference（「Unable to Forget」显示干扰增加时检索准确率对数线性下降）、记忆时长算术的四种病（计划当事实、重复计数、去重天数、间隔纯减法）——与我们 5 个保类损失、2 个拒答翻转的读数一致。
7. **质量。** 新模块 22 测试、四维 100/100/100/100；`eval:longmemeval-residual-ledger -- --check --record poc-longmemeval-residual-ledger-r502` 接入 `pnpm check` 与 `ci.yml`；`eval:protocol` pass；`eval:resolution` 109 行/23 产物 V69–V71 pass；`eval:claim-check` 332 产物；`eval:arm-coverage` 23/23；耦合比对 12 检查 494 modules；本地全量 652 files / 12,378 passed / 3 skipped（99.91/99.69/99.96/99.91），`pnpm check` exit 0。
8. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
**CI 与巡检。** microglia 提交 `2149b5ce` → ci `52992807335` **success**（2026-12-31T15:42:29Z–15:59:58Z，约 17m29s）；docs 提交 `6c196ac0` → docs ci `52992851999` **success**；R502 读数评论发于 issue #1：comment `8258928985`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8258928985）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R503：** 预注册 `read-rehearsal` 的付费配对（48k 臂 + 读侧先复述再计数/排序答案策略，不增调用、同一 judge thinking off@512、保留拒答伤害层），配对天花板 CNY 9.40（预计 CNY 4–5），目标投影净增 ≥ +1.5pp 且拒答损失不扩大。

## R503 — 读侧 Chain-of-Note 复述在已认领 48k 臂上付费配对：423/500 = 84.6% 对 440/500 = 88.0%，净 −17 = −3.4pp，p=0.003327，判 `answer_allowance` 并退役（CNY 2.7842）

**做了什么。** 预注册 `prereg/R503-longmemeval-rehearsal-pair.md`（先固定门禁：精确双侧 McNemar p<0.05、delta ≥ +1.5pp、30 道拒答题 `abstentionLosses ≤ abstentionGains`、处理臂答案解析失败 ≤ 10、两臂 replay 通过且 `stop=completed`；基线为 R500 已提交 48k 记录、只暂存不重买）；回答风格新增 `rehearsal`（LongMemEval 论文 Figure 13 的 Chain-of-Note 读侧策略：先列带日期的证据清单 → 逐步推理 → 以 `Answer:` 行给最终短答；评分只读最后一个 `Answer:` 行之后的文本，无标记则整段回复计分；不增调用、不改 pack 字节、不改检索）；新增预设 `cortex-notes-window-stem-time-budget48k-rehearsal`；新增 `packages/microglia/src/eval/longmemeval-rehearsal-pair.ts`（schema `microglia.longmemeval-rehearsal-pair/1`，metric `longmemeval-rehearsal-pair@read-side@staged-baseline/1`）、`bin/longmemeval-rehearsal-pair.ts`、49 测试（四维 100/100/100/100）、夹具 `eval/fixtures/longmemeval-rehearsal-pair-r503.json` 与记录 `eval/results/poc-longmemeval-rehearsal-pair-r503.json`；off-peak 派发工作流 run 52997961426（16:17:02Z–17:06:10Z，约 49 分钟），产物 `poc-memory-lane-full-lme-window-rehearsal-r503.json` 落库。

1. **读数。** 处理臂 `cortex-notes-window-stem-time-budget48k-rehearsal` **423/500 = 84.6%**（基线暂存 R500 `budget48k` 440/500 = 88.0%）：收益 7、损失 24、净 **−17 = −3.4pp**；95% CI **−4.7870..−1.2633pp**；精确双侧 McNemar **p = 0.003327**；discordance 0.062。
2. **成本侧。** 处理臂均值 completionTokens **1,124.7 对 375**（3.0 倍）；**17 条触 4,096 上限、其中 13 条空回复**（parseFailures 13 对基线 1）；reply 均长 735.6 字符对 213.7；487 条可解析中 485 条带 `Answer:` 行；prompt 5,419,081 token、cached 5,196,544；USD 0.3867；CNY 2.7842 / 987 调用（上限 CNY 6.00 / 1,100 调用）。配对总 **CNY 5.7794 / 1,986 调用**（对 CNY 9.40 / 2,100 调用上限），全部 off-peak，`stop=completed`。
3. **损失构成。** 题型 multi-session 9、single-session-preference 6、knowledge-update 5、temporal-reasoning 3、single-session-user 1；收益 multi 2、temporal 2、ku 1、pref 1、user 1；3 条损失是空回复；0 条损失与基线回复归一化文本相同。
4. **拒答守卫。** 30 道 abstention 题两臂各 24 对，得 3 失 3，`guard true`，`memoryOverturnsRefusal false`。
5. **机制。** 两臂类向量完全相同（truncated 42 / unretGold 2 / unretOther 9 / computed 20 / numeric 39 / full 278 / unscored 110，`changedClasses 0`）——读侧风格不改 pack 字节，任何差异只能来自答案行为与 token 预算。
6. **判定。** `outcome = answer_allowance`（parseFailures 13 > 上限 10，复述可能吃掉了 token 上限）→ `claim false`；门禁 replay/complete/baseline/band/ceiling/refusalGuard/mcnemar 为真，parse 与 deltaGate 为假。五条预测中「正 delta ≥ +1.5pp」被否证、「拒答守卫与价格成立」被确认。**48k 臂仍为 longmemeval-s 默认，rehearsal 退役**；下一付费候选为写侧 fact index（R502 天花板 4.4pp）。
7. **文献与负效应。** TEPA（arXiv 2608.07429）记忆污染：规则全反转下 append-only / last-write-wins 跌到 0.210（低于无记忆 0.309），显式 validity 撤销维持 0.950；PACMI（arXiv 2610.05732）provenance 级联失效 0.99 对 A-MEM-style 0.90，原地 LLM 改写破坏历史查询（0.42）；Memory Trust Gap（arXiv 2609.01852）过期证据依赖；OpenRouter 12 会话实测建议把计数/状态外置到结构化数据库（跨会话计数 22/30）——与本轮 multi-session 9 损失和 R502 的 2 次拒答翻转一致。
8. **质量。** `pnpm eval:longmemeval-rehearsal-pair -- --check --record poc-longmemeval-rehearsal-pair-r503` 接入 `pnpm check` 与 `ci.yml`；耦合账本 495 modules / 202,449 lines（12 检查通过）；README 层表 eval 346 / 160,575；`eval:protocol` pass；`eval:resolution` 109 行/23 产物 V69–V71 pass；`eval:claim-check` 334 产物；`eval:arm-coverage` 23/23。
9. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
**CI 与巡检。** R503 预注册与预设提交 `fb30589c` → ci `52997945229` **success**（2026-12-31T16:16:56Z–16:37:59Z，约 21m03s）；结果与文档提交 `2491e5bb` → ci `53008719755` **success**（17:30:04Z–17:44:01Z，约 13m57s）；docs 提交 `088cc1f0` → docs ci `53006662626` **success**；R503 读数评论 `8262188326`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8262188326）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R504：** a) 零调用影子写侧 fact index（写侧原子事实/时间索引，每写单元一次抽取调用，R502 天花板 4.4pp）的成本/投影；b) 零调用影子 abstention-policy（拒答校准，天花板 1.8pp）；c) 仅对投影 ≥ +1.5pp 的机制预注册付费配对（off-peak、judge thinking off@512、上限按预算批准）。图：`figures/r503-gantt.svg`。

## R504 — 48k 预算下的「更小写入单元」零调用影子：深度无差、细粒度族饱和在 +0.06pp，无候选过门（CNY 0）

**做了什么。** 预注册 `prereg/R504-longmemeval-unit-budget-shadow.md`（六配置先写定、门禁沿用 R501：投影 delta ≥ +1.5pp、字符比 ≤ 1.6、net full ≥ 0、基线一致率 ≥ 0.90，判定规则与 refutation 先写定）；新增 `packages/microglia/src/eval/longmemeval-unit-budget-shadow.ts`（schema `microglia.longmemeval-unit-budget-shadow/1`，metric `longmemeval-unit-budget-shadow@write-unit-budget@zero-call/1`）、`bin/longmemeval-unit-budget-shadow.ts`、19 测试（四维 100/100/100/100）；把 R501 的 `deriveLeverShadowFixture` 重构为 `deriveLeverShadowFixtureFor(configs, …)` 以便复用回放（R501 22 测试保持通过）；夹具 `eval/fixtures/longmemeval-unit-budget-shadow-r504.json` 与记录 `eval/results/poc-longmemeval-unit-budget-shadow-r504.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **496 modules / 202,873 lines**；README 层表 eval **347 / 160,999**。

1. **问题。** R501 已关掉 48k 的确定性杠杆（64k 投影 +0.58pp、深度无差、800 字符窗口 @48 hits 回收 3 题但 net full 0）；R502 把覆盖机制定为 22 错（truncated 10、numeric 10、unretGold 2）并给写侧 fact index 4.4pp 天花板。fact index 每个写单元要一次抽取调用，其零调用影子就是「同预算下更小的窗口配更深的命中数」。
2. **六配置（预算均 48,000 字符）。** `window-1600-limit48`（已认领预设基线）、`window-1600-limit96`（仅深度对照）、`window-800-limit96`、`window-400-limit192`、`window-200-limit384`、`window-3200-limit24`（粗糙对照）。
3. **基线。** 影子基线与已提交 48k 记录类一致 **98pp**（10 不一致）。
4. **深度对照。** `window-1600-limit96` 类向量与基线完全相同（44/2/9/20/38/277）：48 条已填满 48,000 字符，深度在 48k 不是约束项。
5. **细粒度族。** 800/96、400/192、200/384 全部收敛到同一类向量 42/2/8/22/39/277：投影 **+0.06pp**，truncated 回收 3–4/44，**net full 0**（每回收一个 truncated 就丢一个 full）。
6. **粗糙对照。** 3200/24：投影 −0.07pp、net full −1。
7. **判定。** 无候选过门；best `window-400-limit192` +0.06pp @ x1.0004、投影处理臂 CNY 3 / 配对 CNY 4.03；`dispatchRecommended=false`；五条预注册预测全部成立；本轮 CNY 0、0 调用。
8. **质量。** 新模块 19 测试 100/100/100/100；R501 重构未破坏其 22 测试；`eval:longmemeval-unit-budget-shadow -- --check --record poc-longmemeval-unit-budget-shadow-r504` 通过；`prereg-pack`、`memory-lane-defaults`、`readme-layers` 通过。
9. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动。
**CI 与巡检。** microglia 提交 `07a6d34f` → ci `53023632594` **success**（19:15:16Z–19:33:06Z，约 17m50s）；docs 提交 `9b108d6b` → docs ci `53023666769` **success**；R504 读数评论 `8263247448`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8263247448）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R505：** a) 读侧拒答校准影子（在已提交 48k 包上做阈值扫描，零调用，R502 天花板 1.8pp）；b) 写侧 fact index 设计并为「每写单元一次抽取调用」定价；c) 仅对投影 ≥ +1.5pp 的机制预注册付费配对（off-peak、judge thinking off@512、上限按预算批准）。图：`figures/r504-gantt.svg`。

## R505 — 写侧 fact index 定价：全量最低 CNY 98.65（16.44× 臂上限），仅 22 题定向试点 CNY 4.28 可负担（CNY 0）

**做了什么。** 预注册 `prereg/R505-longmemeval-write-index-feasibility.md`（三粒度先写定、费率与 token 规划常数先写定、上限与判定规则先写定）；新增 `packages/microglia/src/eval/longmemeval-write-index-feasibility.ts`（schema `microglia.longmemeval-write-index-feasibility/1`，metric `longmemeval-write-index-feasibility@write-side-price@zero-call/1`）、`bin/longmemeval-write-index-feasibility.ts`、17 测试（四维 100/100/100/100）；夹具 `eval/fixtures/longmemeval-write-index-r505.json` 与记录 `eval/results/poc-longmemeval-write-index-r505.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **497 modules / 203,315 lines**；README 层表 eval **348 / 161,441**；README R505 段、`docs/BENCHMARKS.md` R505 节、`docs/USER-GUIDE.md` §60；图 `figures/r505-gantt.svg`。

1. **问题。** R502 把写侧 fact index 定为最大未测候选（22 个覆盖错、天花板 4.4pp、`extraCall: true`，每写单元一次抽取调用）；R503 已退役读侧复述；R504 已关掉同预算确定性写单元杠杆。构建会调用模型的写入管线前，价可以精确算出：lane 的 intake 是确定性的。
2. **口径。** `laneChunkItems(task, granularity, time=true, windowChars=1600)` 在 500 题上数 write 单元与字符数，并按 R502 残余账本的 22 个覆盖错（答错且 class 为 truncated/unretGold/unretOther/numeric）限定子集；每单元一次抽取调用，deepseek-flash off-peak（miss 0.15 / out 0.6 USD/M，固定 7.2 换算），prompt = ceil(chars/4) + 120/调用，output = 256/调用，另报 input-only floor；上限全量 ¥6、试点 ¥6。
3. **全量价。** `turn` 246,750 calls / ¥373.9867（floor ¥101.101）；`window` 191,831 calls / ¥306.1476（floor ¥93.9982）；`session` 23,854 calls / **¥98.6544**（floor **¥72.2736**）。
4. **判定。** 三粒度全量均超 ¥6 上限；最便宜 `session` = **16.44×** 上限，按 4.4pp 天花板折算 **¥22.42/pp**，单 input floor 就 12.05× 上限——因为每种粒度都读同一约 256M 字符 haystack：**贵的是 haystack 不是调用数**，批处理或更小窗口无法把全量帐降进上限。
5. **定向试点。** 22 题子集 `session` 1,006 calls / 11,238,011 chars / **¥4.2775** ≤ ¥6 可负担；`turn` ¥16.2086、`window` ¥13.3726 超限（细粒度被每调用指令与输出配额主导）。`pilotRecommended=true`、`dispatchRecommended=false`：本轮只建议 R506 做该定向机制试点，不买全量臂。
6. **局限。** 定价是 rate card 价 × token 规划下界，不是实测账单、不是准确率；真实 tokenizer、抽取输出长度、抽取事实精度未建模；试点帐未含答案与判分调用。
7. **质量。** 新模块 17 测试 100/100/100/100；`eval:longmemeval-write-index-feasibility -- --check --record poc-longmemeval-write-index-r505` 通过；`prereg-pack`、`memory-lane-defaults`、`readme-layers` 通过；本地全量 **655 files / 12,467 passed / 3 skipped**，覆盖 **99.92 / 99.69 / 99.96 / 99.92**；`pnpm check` 全链 exit 0。
8. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0，累计付费约 **¥11.6345**。
**CI 与巡检。** microglia 提交 `4ddb2129` → ci `53058188762` **success**（2026-12-31T23:52:43Z–2027-01-01T00:10:41Z，约 17m58s）；docs 提交 `c4cb2c3a` → docs ci `53058212508` **success**（23:52:56Z–23:53:16Z）；R505 读数评论 `8268413443`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8268413443）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R506：** a) 写侧抽取臂（每 session 一次抽取调用、记录回复与调用/成本上限、测试与 `--check` 复算）；b) 22 题 `session` 定向机制试点（抽取 CNY 4.28 + answer/judge ≈ CNY 4.5，off-peak、judge thinking off@512、上限 CNY 6）；c) 试点投影 ≥ +1.5pp 才设计预算内全量索引，否则退役写侧 fact index。

## R507 — 免费包重叠拒答信号：五个信号净收益全 ≤ 0，拒答策略候选零调用退役（CNY 0）

**做了什么。** 预注册 `prereg/R507-longmemeval-abstention-signals.md`（tokenizer、五特征、cutoff 只取 500 行诱导值、平手规则、8 恢复门、in-sample 悲观声明与 `dispatchRecommended` 恒 false 先写定）；新增 `packages/microglia/src/eval/longmemeval-abstention-signals.ts`（schema `microglia.longmemeval-abstention-signals/1`，metric `longmemeval-abstention-signals@free-read-signal@zero-call/1`，6 条局限）、`bin/longmemeval-abstention-signals.ts`（`--derive / --write / --check`）、12 测试（四维 100/100/100/100）；夹具 `eval/fixtures/longmemeval-abstention-signals-r507.json`（500 行，只存五个数，source 记 R500 记录 sha256 `e967aacd…` 与 R502 ledger sha256 `c693c0a6…`）与记录 `eval/results/poc-longmemeval-abstention-signals-r507.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **499 modules / 204,696 lines**；README 层表 eval **350 / 162,822**；README R507 段、`docs/BENCHMARKS.md` R507 节、`docs/USER-GUIDE.md` §61；图 `figures/r507-gantt.svg`。

1. **问题。** R502 把 `abstention-policy`（读侧拒答校准、无额外调用）列为第三候选：9 个目标（6 `abstention`：`031748ae_abs, 09ba9854_abs, a96c20ee_abs, c8090214_abs, gpt4_372c3eed_abs, gpt4_93159ced_abs`，金标为「信息未陈述」；3 `single-session-preference`：`06f04340, 57f827a0, 75832dbd`，金标为偏好建议，拒答不算正确），天花板 1.8pp。已渲染 48k 包在手时，免费词面重叠特征能否分出这 9 题？**勘误**：R507 预注册与模块局限文字把 3 个 preference 目标也写成「金标未陈述」；因全部扫描中 0 个目标被触发（所有 fired 都是基线正确题，gains 0），该假设从未被使用，结论不受影响。
2. **口径。** 500 行全体，标签来自 R502 残余账本（answerable 390 / tokenless 50 / abstention 30 / preference 30；440 正确）；五特征只读问题与 48k 包渲染文本：`coverage`（问题 token 在包中出现比例，bp）、`maxLine`（单行最佳覆盖率 bp）、`keyCoverage`（大写或含数字 token 覆盖率 bp）、`support`（最佳单行共享 token 数）、`packChars`（渲染包长度）。tokenizer：NFKD、小写、非字母数字切分、长度 ≥ 2、去停用词、轻量后缀剥离（ing/ers/ies/ed/es/s）。
3. **规则。** 特征值 ≤ cutoff 触发拒答；触发目标（答错的 abstention/preference 行）计 gain，触发基线正确行计 loss，net = gains − losses；cutoff 扫描 500 行诱导值，best net 最高胜（平手取更小 cutoff、固定信号顺序）；`cleared = bestNet ≥ 8`（8 恢复 = +1.6pp ≥ +1.5pp）。
4. **结果。** 无一过门：`coverage` cutoff 6,000 触发 1（0 得 1 失，net **−1**，投影 −0.20pp）；`maxLine` cutoff 2,727 触发 2（net −1）；`support` cutoff 1、`packChars` cutoff 7,615 各触发 1（net −1）；`keyCoverage` cutoff 0 触发 4（net **−4**）。
5. **判定。** `best=coverage net=-1`、`cleared=false`、`dispatchRecommended=false`：`abstention-policy` 免费拒答候选**零调用退役**；剩余唯一未测杠杆是付费读侧自检（每 task 一次额外调用），须另行定价与预注册。
6. **局限。** cutoff in-sample（同一 500 行选阈值）故 net 偏乐观；fired target 计 gain 以「金标为未陈述，拒答即正确」为假设；只测已认领 48k 臂一个 split；付费模型自检属另一机制未定价。
7. **质量。** 新模块 12 测试 100/100/100/100；`eval:longmemeval-abstention-signals -- --check --record poc-longmemeval-abstention-signals-r507` 通过；`prereg-pack`、`memory-lane-defaults`、`readme-layers` 通过；本地全量 `pnpm check` 全绿：**658 files / 12,526 passed / 3 skipped**，四维覆盖 **99.92 / 99.70 / 99.96 / 99.92**。
8. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0，累计付费约 **¥11.6345**（R506 付费试点在途，上限 CNY 6）。
**CI 与巡检。** microglia 提交 `73ee483c`→`075cd771`→`bfefc841`→`14f6196f`（R507 全部内容由 `14f6196f` 的 CI 验证）→ ci `53064967538` **success**（2027-01-01T00:51:13Z–01:09:35Z，约 18m22s）；docs 提交 `b9c89eaf` → docs ci `53067200391` **success**（2027-01-01T01:10:36Z–01:11:14Z，约 38s）；R507 读数评论 `8269788745`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8269788745）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R508：** a) 读取在途 R506 写侧抽取试点（22 题、1,050 次调用、上限 CNY 6、off-peak 04:00 UTC）；b) 对 9 个拒答 miss 的付费读侧自检先做零调用定价（60 道 abstention/preference 题，每 task 一次自检调用，依 R507 夹具 packChars 均价 ≈ 46,208 字符）；c) 仅对投影 ≥ +1.5pp 的机制预注册付费配对（off-peak、judge thinking off@512）。

## R509 — 14 臂家族 oracle 与结构地板：44 题无任何臂解出、oracle 456/500 = 91.20pp、16 题可翻转（CNY 0）

**做了什么。** 预注册 `prereg/R509-longmemeval-consensus-floor.md`（14 个已提交 500 题记录、ledger 标签、`floorGate ≥ 30`、`flippableGate ≥ 8`、`oracleGatePp < 95`、`dispatchRecommended` 恒 false 先写定）；新增 `packages/microglia/src/eval/longmemeval-consensus-floor.ts`（schema `microglia.longmemeval-consensus-floor/1`，metric `longmemeval-consensus-floor@arm-family-oracle@zero-call/1`，5 条局限）、`bin/longmemeval-consensus-floor.ts`（`--derive / --write / --check`）、13 测试（四维 100/100/100/100）；夹具 `eval/fixtures/longmemeval-consensus-floor.json`（500 行，每行 14 位正确性向量 + R502 ledger 的 class/reason；source 记 14 个记录的 sha256 与 ledger sha256 `c693c0a6…`）与记录 `eval/results/poc-longmemeval-consensus-floor-r509.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **501 modules / 206,029 lines**；README 层表 eval **352 / 164,155**；README R509 段、`docs/BENCHMARKS.md` R509 节、`docs/USER-GUIDE.md` §62；图 `figures/r509-gantt.svg`（docs）与 `r509-accuracy-cost.svg`。

1. **问题。** R502 把 48k 臂残余 60 错分成理解 19 / 覆盖 22 / 排除 19，R503 退役读侧复述、R505/R506 处理写侧 fact index、R507 退役免费拒答、R508 在途读侧自检。但尚无一轮量化**已提交家族本身**已经能解出多少：14 个 500 题记录共用一个模型（`deepseek-flash`）、一个 judge 与同一 500 题 release，只在切块、包预算与读侧形态上不同。
2. **口径。** 14 臂正确性向量 + R502 残余账本 `reason` 与 treatment `taskClass`；`solvedBy` = 正确臂数；家族 oracle = `solvedBy > 0`；结构地板 = `solvedBy = 0`；每臂报 `correct / accuracyPp / missedUnion / uniqueHits`；认领 48k 臂报 `misses / structural / flippable` 及 class、reason 分解；门禁 `floor ≥ 30`、`flippable ≥ 8`、`oracle < 95pp`。
3. **家族 oracle。** 456/500 = **91.20pp**；地板 44 题 = 8.80pp；`solvedByAll` 146 题（29.20pp）；直方图 0:44, 1:6, 2:10, 3:7, 4:16, 5:6, 6:6, 7:6, 8:5, 9:7, 10:12, 11:11, 12:12, 13:206, 14:146。
4. **认领 48k 臂残余。** 60 错中 **44 题（8.80pp）无任何臂解出**（结构地板），**16 题（3.20pp）被至少一个兄弟臂解出**（可翻转）。结构性：class `full` 13 / `unscored` 11 / `truncated` 10 / `numeric` 8 / `unretGold` 2；reason `answerable` 33 / `tokenless` 7 / `abstention` 2 / `preference` 2。可翻转：class `unscored` 8 / `full` 6 / `numeric` 2；reason `answerable` 8 / `abstention` 4 / `tokenless` 3 / `preference` 1。
5. **单臂表现。** 48k 臂是最强单臂（440/500 = 88.00pp，3 个 unique hit）；仅 `r384`(1)、`window-budget32k-r500`(1)、`window-hybrid-pre32-r394`(1) 与 48k 有 unique hit。
6. **判定。** `floorHolds=true`（44 ≥ 30）、`flippableHolds=true`（16 ≥ 8）、`oracleBelowGate=true`（91.20 < 95pp）、`dispatchRecommended=false`：**读侧形态选择在本家族内到不了 95pp，且地板 8.80pp 不可达**；下一杠杆必须改变写什么（R506 写侧抽取）或怎么判（R508 读侧自检），不是换读侧形态。
7. **局限。** 家族混合了读侧形态与包预算（14k 窗口到 48k 臂），并集是异构家族的逐题最大值而非单一处理对比；使用各记录已提交判定（未应用 R499 judge-tail 修复）；oracle 不是任何单臂，是逐题 oracle 上限。
8. **质量。** 新模块 13 测试 100/100/100/100；`eval:longmemeval-consensus-floor -- --check --record poc-longmemeval-consensus-floor-r509` 通过；`prereg-pack`、`memory-lane-defaults`、`readme-layers`、`docs-commands`、`artefacts/artefact-arg/claim/resolution/protocol` 通过；本地全量 `pnpm check` 全绿：**659 files / 12,539 passed / 3 skipped**，四维覆盖 **99.92 / 99.70 / 99.96 / 99.92**。自审修正：首版记录把 14 臂汇总字段命名为 `arms`，被 `eval:resolution` 误读为 14 条已发布臂行（V69 fail，123 行丢 14），改名 `family` 后 resolution 回到 109 行 / 23 产物 pass、数值不变。
9. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0，累计付费约 **¥11.6345**（R506 上限 CNY 6、R508 上限 CNY 3 在途）。
**CI 与巡检。** microglia 提交 `b69dd536`（首版，ci `53069218752` failure：resolution V69）→ `e5775e90`（修复，R509 全部内容由此验证）→ ci `53071136112` **success**（2027-01-01T01:45:01Z–02:01:05Z，约 16m04s）；docs 提交 `f26baa47` → docs ci `53072987825` **success**（2027-01-01T02:01:49Z–02:02:09Z，约 20s）；R509 读数评论 `8270678796`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8270678796）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R510：** a) 读取 R506 写侧抽取试点与 R508 读侧自检试点产物（均在 04:00 UTC off-peak 窗口执行）；b) 按两门禁记 outcome；c) 若两试点不能过门，则把结构地板 44 题（`full`/`unscored`/`truncated`）作为下一轮的定向对象重新排序候选。

## R510 — R502 候选目标在家族地板上的拆分：read-rehearsal 20/29、write-fact-index 20/22、abstention-policy 4/9（CNY 0）

**做了什么。** 预注册 `prereg/R510-longmemeval-floor-overlap.md`（三个 R502 目标谓词、结构/可翻转拆分、8 结构目标门、`dispatchRecommended` 恒 false 先写定）；新增 `packages/microglia/src/eval/longmemeval-floor-overlap.ts`（schema `microglia.longmemeval-floor-overlap/1`，metric `longmemeval-floor-overlap@candidate-incremental-ceiling@zero-call/1`，5 条局限）、`bin/longmemeval-floor-overlap.ts`（`--write / --check`）、8 测试（四维 100/100/100/100）；记录 `eval/results/poc-longmemeval-floor-overlap-r510.json`（从已提交 R509 夹具复算，source 记 R509 夹具/记录 sha256）；接入 `pnpm check` 与 `ci.yml`；耦合账本 **502 modules / 206,266 lines**；README 层表 eval **353 / 164,392**；README R510 段、`docs/BENCHMARKS.md` R510 节、`docs/USER-GUIDE.md` §63；图 `figures/r510-gantt.svg`（docs）。

1. **问题。** R502 按「对认领 48k 臂的天花板」给三候选打分（read-rehearsal 29 目标 / 5.8pp、write-fact-index 22 / 4.4pp、abstention-policy 9 / 1.8pp）；R509 测出家族 oracle 456/500 = 91.20pp、60 错中 44 题无任何臂解出、16 题可翻转。若候选的目标已被兄弟臂解出，它对家族 oracle 的增量就为 0。
2. **口径。** 在 R509 夹具（500 行，14 位正确性向量 + R502 class/reason）上重放三个谓词：`read-rehearsal` = class `full` 或 reason `tokenless`；`write-fact-index` = class ∈ {truncated, unretGold, unretOther, numeric}；`abstention-policy` = reason ∈ {abstention, preference}。目标 = 认领臂错且满足谓词；`structural` = 无任何臂解出（solvedBy = 0），`flippable` = 有兄弟臂解出；`incrementalPp` = structural / 500。
3. **拆分结果。** `read-rehearsal` 29 目标：**20 结构（4.00pp 增量）** + 9 可翻转；`write-fact-index` 22 目标：**20 结构（4.00pp）** + 2 可翻转；`abstention-policy` 9 目标：**4 结构（0.80pp）** + 5 可翻转。
4. **判定。** `segmentGate=8`；`bestIncremental=20`（4.00pp，read-rehearsal）；`anyIncrementalQualifies=true`；`abstention-policy` `incrementalQualifies=false`（4 < 8）；`dispatchRecommended=false`。**即使 R508 读侧自检完美工作，其对家族 oracle 的增量至多 0.80pp**，远低于它对认领臂的 1.8pp 天花板。
5. **局限。** 目标由 R502 谓词重放得出，不读金标文本；structural/flippable 相对 14 臂家族与认领臂的 60 错；天花板是按 0.2pp/题的任务数上限而非恢复概率；flippable 只说明兄弟臂能解，不说明候选机制能解。
6. **质量。** 新模块 8 测试 100/100/100/100；`eval:longmemeval-floor-overlap -- --check --record poc-longmemeval-floor-overlap-r510` 通过；`prereg-pack`、`memory-lane-defaults`、`readme-layers`、`docs-commands`、`resolution`、`check-chain` 通过；本地全量 `pnpm check` 全绿：**660 files / 12,547 passed / 3 skipped**，四维覆盖 **99.92 / 99.70 / 99.96 / 99.92**。
7. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0，累计付费约 **¥11.6345**（R506 上限 CNY 6、R508 上限 CNY 3 在途）。
**CI 与巡检。** microglia 提交 `aab5307b` → ci `53073466277` **success**（2027-01-01T02:06:04Z–02:28:17Z，约 22m13s）；docs 提交 `2f5dde77` → docs ci `53076013997` **success**（2027-01-01T02:29:02Z–02:29:17Z，约 15s）；R510 读数评论 `8271137495`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8271137495）。巡检：microglia 仅 issue #1、无开放 PR；docs 无 issue/PR。
   **下一步 R511：** 读 R506 写侧抽取试点与 R508 读侧自检试点的产物（04:00 UTC off-peak 窗口），按各自预注册门禁记 outcome；若两试点均不过门，则对 20 个写侧结构目标（truncated/numeric）与 20 个 read-rehearsal 结构目标重排下一候选。

## R511 — 同臂重测噪音带：20–23/500 题分歧、净漂移 ≤11 题（2.20pp）；两条 rung 在带外、8 题门在带内（CNY 0）

**做了什么。** 预注册 `prereg/R511-longmemeval-replicate-noise.md`（三条同臂重测对、band 定义与四类反驳先写定）；新增 `packages/microglia/src/eval/longmemeval-replicate-noise.ts`（schema `microglia.longmemeval-replicate-noise/1`，metric `longmemeval-replicate-noise@same-arm-replicate-band@zero-call/1`，5 条局限）、`bin/longmemeval-replicate-noise.ts`（`--derive / --write / --check`）、14 测试（四维 100/100/100/100）；夹具 `eval/fixtures/longmemeval-replicate-noise.json`（7 份记录 × 500 题的 prompt sha256 与判定，不含答案文本）、记录 `eval/results/poc-longmemeval-replicate-noise-r511.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **503 modules / 206,748 lines**；README 层表 eval **354 / 164,874**；README R511 段、`docs/BENCHMARKS.md` R511 节、`docs/USER-GUIDE.md` §64；图 `figures/r511-gantt.svg`（docs）。

1. **问题。** 14 个已提交 LME 臂里有 3 个被跑过两次（同 arm id、同 500 题、同模型同 judge）：window 394/396、budget32k 415/426、polarity 401/393；而预算梯子的两条 rung（R496 +19、R500 +14）与两个候选门（R508 8 题、R509 16 题）都是按「题数」写的。不知道同臂重测本身有多少分歧，就无法把机制与 provider 非确定性分开。
2. **口径。** 以 `promptSha256` 为同一性检验：哈希相同的题，送给模型的上下文逐字节相同，此时判定翻转只能是噪声。三条重测对与两条梯子对按题 id 对齐，统计 promptMatched / bothCorrect / bothWrong / aOnly / bOnly / discordant / 净差 / 双侧精确符号检验（等价于 McNemar 精确检验）；每个计数同时给全量 500 与 prompt 匹配子集两份，并带每份记录的 CNY 成本。
3. **结果。** 身份：budget32k 500/500、window 500/500 匹配；polarity 486/500（该臂在部分题重渲染后重跑）。分歧：budget32k 23 题（4.60pp，净 +11，p 0.0347）、polarity 22 题（4.40pp，净 −8，p 0.1338）、window 20 题（4.00pp，净 +2，p 0.8238）；匹配子集上为 23/21/20 题、净 +11/−7/+2。
4. **判定。** band = 11 题（2.20pp），最大分歧 23 题（4.60pp）；两条梯子 rung（+19、+14）都在带外；**8 题 R508 自检门落在带内**、16 题 R509 可翻转池落在 23 题分歧内且高于 band；`ladderOutsideBand=true`、`dispatchRecommended=false`。
5. **反直觉一条。** budget32k 同臂重测的 11 题净漂移单独就有 p=0.0347：在本车道上，单次 500 题抽样的朴素 p<0.05 可以被纯非确定性满足——这正是每个 rung 必须先注册的原因。
6. **成本。** 同一 prompt 两次花费不同：budget32k CNY 3.0233/1.0253、window 2.1665/1.0512、polarity 2.8649/2.5150；命中前缀缓存的是第二抽。
7. **局限。** band 是 3 对重测在单一夹具/单一模型/单一 judge 上的观测区间，不是置信区间；哈希相同只证明上下文一致，未比较答案文本；polarity 有 14 题重渲染；梯子每条仍是单抽，超过 band 不等于证明机制；零调用、`dispatchRecommended` 恒 false。
8. **质量。** 新模块 14 测试 100/100/100/100；`eval:longmemeval-replicate-noise -- --check --record poc-longmemeval-replicate-noise-r511` 通过；`prereg-pack`、`memory-lane-defaults`、`readme-layers`、`docs-commands`、`resolution`、`coupling-check`、`claim-check` 通过；本地全量 `pnpm check` 全绿：**661 files / 12,561 passed / 3 skipped**，四维覆盖 **99.92 / 99.70 / 99.96 / 99.92**。
9. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0，累计付费约 **¥11.6345**（R506 上限 CNY 6、R508 上限 CNY 3 在途）。
**CI 与巡检。** microglia 提交 `80118447` → ci `53080284853` **success**（2027-01-01T03:09:31Z–03:31:33Z，约 22m02s）；docs 提交 `a7e28155` → docs ci `53082740982` **success**；R511 读数评论 `8272156371`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8272156371）。巡检：microglia 仅 issue #1（开放，host integration contract）、无开放 PR；docs 无开放 issue/PR；两仓的 secret scanning / dependabot 仍为 disabled（需 Org 管理员开启，记录在案）。
   **下一步 R512：** 原计划的「读 R506/R508」顺延为 R512（两者在等 04:00 UTC off-peak 窗口，R511 因该阻塞插入零调用研究）：读两份记录对其预注册门禁记 outcome；若 R506 `proceed` 则设计选择性写侧方案；并安排对认领 48k 臂的一次复制（CNY ~3、off-peak）为它的单抽区间定界。

## R513 — 三次付费运行读回：R506 过门（8/22 恢复）、R508 退役（净 −19）、R512 复现 48k 臂（439/500）；四对重测带仍为 11 题（CNY 5.5621）

**做了什么。** 读回 2027-01-01 04:00 UTC off-peak 窗口内三个预注册运行：R506 写侧抽取试点（`memory-extract-pilot`，run `53062092601`，04:17:20Z 完成）、R508 读侧自检试点（`memory-selfcheck-pilot`，run `53063714210`，04:02:30Z 完成）、R512 认领 48k 臂第二次抽样（`memory-lanes`，run `53085584379`，04:28:46Z 完成）；两试点在本地按 `--fixture` 逐字节复算通过；新增 `bin/longmemeval-48k-replicate.ts`（`--derive / --write / --check`）把 R512 并入四对重测账本（夹具 `longmemeval-replicate-noise-r513.json`，记录 `poc-longmemeval-replicate-noise-r513.json`），新增 3 条 bin 测试；接入 `pnpm check` 与 `ci.yml`；README R513 段、`docs/BENCHMARKS.md` R513 节、`docs/USER-GUIDE.md` §65、`memory-lane-defaults.json` notYet 追加；图 `figures/r513-gantt.svg`。

1. **R508 自检 → `retire`。** 60 题（30 abstention + 30 preference，9 目标/51 对照）：自检 `yes` 3、`no` 57、未解析 0。按类型拆开：30 道 abstention 上 30 个 `no` 全部判对——**6 个 abstention 目标全部恢复、24 个对照 0 损失**；30 道 preference 上 27 个 `no` **打掉 27 个对照中的 25 个**、3 个 preference 目标仍错。合计 recovered 6、lost 25、**net −19（投影 −3.8pp）**，对 8 题门；成本 CNY 0.7402 / 123 calls。
2. **R506 事实索引 → `proceed`。** 22 个覆盖型漏答：1,006 次会话抽取 → 5,837 条 note；22 答案 + 22 判决、0 解析失败；**恢复 8/22**（`truncated` 3/10、`numeric` 5/10、`unretGold` 0/2），恰好达到 8 恢复门（投影 +1.6pp）；成本 CNY 3.6850 / 1,050 calls（CNY 6 上限内）。**预注册预测（少于 8）被推翻**，`proceed` 仅授权「在预算内设计全量 500 题的选择性/查询时萃取方案」（R505 已测无选择全量价 CNY 98.65），不主张任何全量准确率。
3. **R512 第二次抽样 → 复现。** 439/500 = 87.8% 对 R500 的 440/500 = 88.0%；prompt 哈希 500/500 相同；17 题分歧（3.40pp）、净 −1 题、双侧符号检验 p 1.0；成本 CNY 1.1369（5,392,548 prompt token 中 5,202,625 命中前缀缓存）。四对重测 band 仍为 **11 题（2.20pp）**、最大分歧 23 题，R511 的 rung/门位置不变。
4. **R508 的机制读法（回应第 8 点「记忆负效应」）。** 失败全部来自「把 preference 题当成『信息未陈述』而拒答」：拒答闸门对 abstention 精确（0 损失）却对 preference 灾难性（25/27 对照被误杀），说明负效应来自「同一策略跨题型误用」而非记忆内容本身；要落地必须带题型分类器并计量其误差。
5. **R506 的机制读法。** 22 题共 1,006 会话（约 45.7/题），逐会话抽取成本约 CNY 0.00366/call（2,780 prompt token/call），折算 500 题全量约 CNY 83.8——要在 CNY 6 量级内做成，必须对每题只抽取少量会话（例如词面检索 top-k，CNY 6 约可买 ~1,640 次调用 ≈ 3.3 次/题）；这是 R514 零调用设计要量化的（用 R493 事实定位夹具投影覆盖）。
6. **成本。** 本轮实际 CNY 5.5621（R506 3.6850 + R508 0.7402 + R512 1.1369，均在各自上限内），**累计约 ¥17.1966**；读回本身 CNY 0。
7. **质量。** 新增 3 条 bin 测试；模块 `longmemeval-replicate-noise` 仍 14 测试 100/100/100/100；本地全量 `pnpm check` 全绿：**662 files / 12,564 passed / 3 skipped**，四维覆盖 **99.92 / 99.70 / 99.96 / 99.92**。
8. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；密钥未入库。
**CI 与巡检。** microglia 提交 `ec419f44` → ci `53089504941` **success**（2027-01-01T04:38:09Z–04:52:13Z，约 14m04s）；docs 提交 `41fcaa3f` → docs ci `53091304025` **success**（04:56:27Z–04:56:44Z）；R513 读数评论 `8273457685`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8273457685）。巡检：microglia 仅 issue #1（开放）、无开放 PR；docs 无开放 issue/PR。
   **编号说明：** 上轮 docs 记「下一步 R512 读 R506/R508」；因 R512 改用于登记并派发认领 48k 臂的第二次抽样（`prereg/R512-longmemeval-budget48k-replicate.md`，提交 `1b67cb68`，ci `53083024902` success 03:35:18Z–03:51:13Z），三者读回顺延记为 **R513**（本轮）。
   **下一步 R514：** 零调用设计选择性写侧方案（top-k 会话萃取，按 R506 实测单价定价、用 R493 事实定位投影覆盖），并在预注册门禁通过前不再产生付费。
## R514 — 选择性写侧索引：可负担的 top-k 只覆盖 6/8 个恢复、全部 8 个需要 k=30（CNY 53.90）→ retire（CNY 0）

**做了什么。** 预注册 `prereg/R514-longmemeval-selective-index.md`（两类选择器、token 计费常数、CNY 6 上限、8 恢复门与反驳先写定）；新增 `packages/microglia/src/eval/longmemeval-selective-index.ts`（schema `microglia.longmemeval-selective-index/1`、metric `longmemeval-selective-index@query-time-top-k@zero-call/1`、8 条局限）、`bin/longmemeval-selective-index.ts`（`--derive / --write / --check`）、**13 个模块测试 + 3 个 bin 测试**（四维 100/100/100/100）；夹具 `eval/fixtures/longmemeval-selective-index-r514.json`（500 行 × 每行 top-1..5 字符和、答句会话名次、金标 token 会话名次、R506 缺答类与恢复标记；不含会话文本与答案）、记录 `eval/results/poc-longmemeval-selective-index-r514.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **504 modules / 207,422 lines**（eval 355 / 165,548）；README R514 段、`docs/BENCHMARKS.md` R514 节、`docs/USER-GUIDE.md` §66、`memory-lane-defaults.json` notYet 追加；图 `figures/r514-gantt.svg`（docs）与 `/workspace/r514-accuracy-cost.svg`。

1. **问题。** R506 证明「每会话一次抽取」在 22 个覆盖漏答上恢复 8 个（抽取成本 CNY 3.6142 / 1,006 calls = **CNY 0.003593/call**，均值 2,761 prompt tokens、141 completion tokens），并过门授权「在 CNY 6 上限内设计全量 500 题方案」；R505 已测无选择的全量会话索引价 CNY 98.6544（16.44x 上限）。选择性索引只对选择器保留的会话付费，因此设计问题是：**有任何能装进上限的选择器，仍留得住恢复所需的会话吗？**
2. **口径（零调用）。** 查询时选择器：对每题按「题干内容 token 与原始会话文本的不同重合数」对会话排名（同分按 haystack 顺序），取 top k（k=1..5）。写入时选择器：只抽取原始文本超过 1,600 字符窗口的会话。两者都用 R505 规划常数（4 字符/token + 每调用 120 token 输入 + 256 token 输出，deepseek-flash off-peak 行）与 R506 实测锚点（每次调用 CNY 0.003593）分别计价。
3. **价格。** k=1：500 calls、CNY 2.4514 规划 / 1.7965 锚点；k=2：1,000 calls、CNY 4.9241 / 3.5930；**k=3 起越界**（CNY 7.4266 / 5.3895）、k=4 9.9149、k=5 12.3491。上限只留 k=1 与 k=2。
4. **覆盖。** 答句会话召回：k=1 367/500（73.4%）、k=2 409（81.8%）、k=3 428（85.6%）、k=4 445（89.0%）、k=5 454（90.8%）。对 22 个缺答，top-k 覆盖 15/17/17/18/18；**对 R506 的 8 个恢复只覆盖 6/6/6/7/7**。要覆盖全部 8 个需 **k=30**（15,000 calls、锚点 CNY 53.8950）——其中一个 numeric 恢复的答句会话按词面排名第 30。
5. **写入侧选择器同样无效。** 23,854 个会话中 22,933 个（**96.1%**）超过 1,600 字符窗口：规划 CNY 94.2366（15.71x 上限）/ 锚点 82.3983。长度筛选筛不掉任何东西——这与 R493「几乎每个会话都被窗口切过」一致。
6. **判定。** `outcome` **retire**，`bestAffordableK` 1、`bestAffordableRecovered` 6（**1.20 pp**）对 8 恢复（1.6 pp）门；`maxRecoveredInTable` 7；`gateK` 30；`dispatchRecommended` false。预注册的 5 条预测全部命中（门槛在可负担 k 不可达、仅 k=1/2 装得上上限、k=2 召回 <85%、窗口外会话 >95% 且 >15x 上限、结论 retire）。
7. **对「记忆负效应」与竞品复刻的含义。** 竞品的会话级 LLM 摘要/事实索引（Mem0 / Zep 式）在**全量**写入时对我们是 CNY 94–99/500 题，超上限 16 倍；改成**查询时 top-k** 后能压进 CNY 6，但词面检索召回只有 81.8%，再把 R506 的 8 个恢复盖住 6 个——上限就卡在 1.2 pp，低于门。也就是说：**在这个车道，写侧抽取不是「太贵」单一问题，而是「选择性检索的信号太弱」**；下一步要么换非词面检索信号（embedding / rerank），要么转向 60 个 miss 中另外 19 个 comprehension 类（事实已在包里但答错）。
8. **局限。** 仅一词面评分与一 tie-break（haystack 顺序）；覆盖的恢复是**上界**，未扣除附加笔记包对 440 个已答对题的潜在损失（R508 已示注意）；会话文本按消息内容以换行拼接、无入库日期前缀；锚点来自 22 题缺答的实测单价且忽略前缀缓存；写入侧选择器只报价未建模覆盖。
9. **质量与 CI。** 新模块 13 测试 100/100/100/100；bin 3 测试（提交版账本逐字节复算、`--write` 字节一致、篡改/缺失/异 schema/坏夹具/缺全量路径均拒绝）；`eval:longmemeval-selective-index -- --check --record poc-longmemeval-selective-index-r514` 在 `pnpm check` 与 `ci.yml`；`prereg-pack`、`memory-lane-defaults`、`readme-layers`、`coupling-check`、`claim-check`、`audit:repo` 通过；本地全量 `pnpm check` **664 files / 12,580 passed / 3 skipped**，四维覆盖 **99.92 / 99.70 / 99.96 / 99.92**；microglia 提交 `ac0fe13f` → ci `53093808593` **success**（2027-01-01T05:20:57Z–05:35:28Z，约 14m31s）；docs 提交 `7a279561` → docs ci `53095676162` **success**（05:39:14Z–05:39:32Z）；R514 读数评论 `8274117227`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8274117227）。巡检：microglia 仅 issue #1（开放，host integration contract）、无开放 PR；docs 无开放 issue/PR；两仓的 secret scanning / dependabot 仍为 disabled（需 Org 管理员开启，记录在案）。
10. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0（累计约 **¥17.1966** 未变）；密钥未入库。
    **下一步 R515：** 零调用审计 60 个 miss 里的 19 个 **comprehension** 类（R502：事实已在包内但答错）——按题类、题型、prompt 长度与答案形态拆分，找出不依赖额外检索信号的读侧杠杆；若审计给出可测候选，再预注册一次新鲜配对（预估 CNY 2–3，off-peak 约 30 分钟）。
## R515 — 19 个 comprehension 漏答是 reader 上限而非位置/长度问题（金标 15/19 在首条、51/51 答案 token 在包内、10/19 字面可抄、5/19 拒答、16/19 复测仍错）→ 下一杠杆 reader-reasoning（CNY 0）

**做了什么。** 预注册 `prereg/R515-longmemeval-comprehension-anatomy.md`（19 题总体、6 项度量、6 道门、预测与反驳；如实登记派生前的探索性探针）；新增 `packages/microglia/src/eval/longmemeval-comprehension-anatomy.ts`（schema `microglia.longmemeval-comprehension-anatomy/1`、metric `longmemeval-comprehension-anatomy@head-visible-reader/1`、6 条局限）、`bin/longmemeval-comprehension-anatomy.ts`（`--derive / --write / --check`）、**15 个模块测试 + 3 个 bin 测试**（四维 100/100/100/100）；夹具 `eval/fixtures/longmemeval-comprehension-anatomy-r515.json`（19 行：包字符/条数、金标名次与首条标记、答案 token 数与命中数、答案字面布尔、拒答类、R512 复测对错；不含问题/答案/回复/包文本）、记录 `eval/results/poc-longmemeval-comprehension-anatomy-r515.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **505 modules / 208,097 lines**（eval **356 / 166,223**）；README R515 段、`docs/BENCHMARKS.md` R515 节、`docs/USER-GUIDE.md` §67、`memory-lane-defaults.json` notYet 追加；图 `figures/r515-gantt.svg`（docs）与 `/workspace/r515-accuracy-cost.svg`。

1. **问题。** R502 把 60 个漏答分为 19 comprehension（金标 token 全在包内但答错）、22 coverage、19 excluded；coverage 由 R506/R514 关闭（可负担选择器最多盖 6/8 恢复）、excluded 由 R508 自检（净 −19）与 R511 复测带关闭。19 个 comprehension 值 3.8 pp，其机制从未测量：是位置、长度、还是 reader 失败？
2. **位置。** 金标 bullet 为第 1 条 **15/19（78.95%）**、前二条 15 条、后半 1 条、缺失 0；位置解释被 70% 门排除。
3. **包形态。** 字符 **46,011–47,909**（均值 47,341.32、中位 47,429），bullet 16–43（中位 33）：19 题全在长包区间，跨度仅 1,898 字符；最小包长过 32,000 门。
4. **答案可写性。** 答案内容 token **51/51（19/19 题）全在包内**，但只有 **10/19（52.63%）答案字面出现**（≤60% 门成立）：多数金标需要组合或算术（如 81 天转周、跨事件求和），不是抄写。
5. **拒答与题型。** **5/19（26.32%）** 回复匹配固定拒答模式（称笔记未说明/未知），尽管证据在首条；题型 multi-session 8、temporal-reasoning 8、single-session-user 2、knowledge-update 1（16/19 为多跳/算术/时间题）。
6. **复测稳定。** R512 复测仍错 **16/19**（3 题翻转落在 R511 ±2.2 pp 带内），≥12 门成立。
7. **判定。** 六门全成立：`headDominant / packsLong / tokensComplete / literalRare / refusalMaterial / replicateStable` → `readerCeiling` **true**、`nextLever` **reader-reasoning**、`dispatchRecommended` false；本轮零调用、**CNY 0**。
8. **对「记忆负效应」与竞品的含义。** 这 19 题不是记忆写错也不是检索没给到——证据在首条、答案 token 全在，是 reader 读到却没算对/没敢答；因此「再检索/再多写记忆」无法修复，且改变包序或加长可能把首部证据推离头部（R501/R511/R514 教训）。竞品（supermemory 用 Claude Sonnet 5.5、Mem0 用 gpt-5、Honcho 用 Haiku 4.5）领先的正是更强 reader；下一步须定价更强 reader 或两段式分解作答，而不是继续写侧抽取。
9. **局限。** 只覆盖 19 个 R500 comprehension 漏答；答案「可写」是 token 存在性检验、不等同语义明确；拒答类为固定正则（去 `*`、规范撇号）只识别「称笔记沉默」的回复；复测翻转是 judge/生成噪声；账本不授权任何购买。
10. **质量与 CI。** 新模块 15 测试 100/100/100/100；bin 3 测试（提交版账本逐字节复算、`--write` 字节一致、篡改/缺失/异 schema/坏夹具/非发布全量/坏 JSON/缺全量路径均拒绝）；`eval:longmemeval-comprehension-anatomy -- --check --record poc-longmemeval-comprehension-anatomy-r515` 在 `pnpm check` 与 `ci.yml`；`prereg-pack`、`memory-lane-defaults`、`readme-layers`、`coupling-check`、`claim-check`、`audit:repo` 通过；本地全量 `pnpm check` **666 files / 12,598 passed / 3 skipped**，四维覆盖 **99.92 / 99.70 / 99.96 / 99.92**；首推 `5837e915` CI 失败于 `prereg-pack`（正文 `<= goldRank <= bullets` 被占位符扫描器误判），修复提交 `63f23655` → ci `53098073059` **success**（2027-01-01T06:03:28Z–06:25:42Z，约 22m14s）；R515 读数评论 `8274845623`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8274845623）。巡检：microglia 仅 issue #1（开放，host integration contract）、无开放 PR；docs 无开放 issue/PR；两仓 secret scanning / dependabot 仍 disabled（需 Org 管理员）。
11. **未做。** 未发布 npm 包（按用户要求暂缓）、未做 P4、未做 R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0（累计约 **¥17.1966** 未变）；密钥未入库。
    **下一步 R516：** 零调用定价 `reader-reasoning` 三候选（更强 reader、两段式分解作答、族外检索对照），在 R500 包与 19 题上投影覆盖上界与 CNY 成本；过门再预注册一次 off-peak 新鲜配对（估 CNY 3–6）。
    **docs 同步：** 提交 `489c6ef6` → docs ci `53100490446` **success**（2027-01-01T06:26:44Z–06:26:59Z）。
## R516 — 只有 decompose-then-answer 落在 CNY 6 天花板内（CNY 4.3917 vs 基线 CNY 2.9955，本轮 CNY 0）

**做了什么。** 预注册 `prereg/R516-longmemeval-reader-pricing.md`（三候选、token 流、CNY 6 门、预测与反驳）；新增 `packages/microglia/src/eval/longmemeval-reader-pricing.ts`（schema `microglia.longmemeval-reader-pricing/1`、metric `longmemeval-reader-pricing@zero-call/1`、7 条局限、导出 `deriveReaderPricingFixture / validateReaderPricingFixture / buildReaderPricingRecord / checkReaderPricingRecord / readerPricingVerdict / readerRatesOf / readerPricingLines`）、`bin/longmemeval-reader-pricing.ts`（`--derive / --write / --check`）、**16 个模块测试（四维 100/100/100/100）+ 4 个 bin 测试**；夹具 `eval/fixtures/longmemeval-reader-pricing-r516.json`（500 行 × 7 个整数 token 计数，无任何文本）、记录 `eval/results/poc-longmemeval-reader-pricing-r516.json`；接入 `pnpm check` 与 `ci.yml`；耦合账本 **506 modules / 208,790 lines**（eval **357 / 166,916**）；README R516 段、`docs/BENCHMARKS.md` R516 节、`docs/USER-GUIDE.md` §68、`memory-lane-defaults.json` notYet 追加；docs 仓 `figures/r516-gantt.svg` 与 `/workspace/r516-accuracy-cost.svg`。

1. **问题。** R515 把 19 个 comprehension 漏答定为 reader 上限（金标 15/19 在首条、51/51 答案 token 在包内、5/19 拒答）。此前所有定价过的机制都在写侧或检索侧（R505 CNY 98.6544、R514 最多 6/8 恢复、R503 13/29 未解析、R508 净 −19），reader 侧从未定价。本轮要回答：哪个 reader 候选能落进 CNY 6 的臂天花板。
2. **基线复算。** 用 R500 逐题 token 流（500 答案调用 + 499 judge 调用；5,293,185 prompt 中 3,438,848 命中缓存；187,804 completion）按 committed off-peak 费率重算：答案 CNY 2.8883 + judge CNY 0.1072 = **CNY 2.9955**，与记录 CNY 2.9952 差 0.0003（在 0.01 容差内），基线复现成立。
3. **stronger-reader 越界。** `deepseek-v4-pro` 跑同一 token 流：**CNY 12.1411**（4.05× 基线，+9.1456），无缓存 CNY 27.9377，越天花板 2 倍。
4. **decompose-then-answer 达标。** pass 1 在包上产 384 token 计划、pass 2 只读 504 token（120 指令 + 384 计划）并最多 512 token 作答、不回读包：**CNY 4.3917**（1.47×，+1.3962），无缓存 CNY 8.0314；余量 **CNY 1.6083**，按 8 题门折算每 pp 增量 CNY 0.872625。
5. **second-read 越界且已被否证。** 两次完整 flash 读：**CNY 6.1784**（2.06×，+3.1829），无缓存 CNY 13.4577；`mechanismRefuted` true（R503 13/29 未解析、R508 净 −19）。
6. **判定。** 唯一可负担且未被否证的候选是 `decompose-then-answer`：`outcome` `proceed`、`recommended` `decompose-then-answer`、`dispatchRecommended` false（账本不授权购买）。投影：8 题门 448/500 = 89.6%；19 题全收 459/500 = 91.8%（族 oracle 91.2%）。
7. **对竞品与记忆负效应的含义。** 竞品领先普遍靠更强 reader（supermemory 用 Claude Sonnet 5.5、Mem0 用 gpt-5、Honcho 用 Haiku 4.5）；但本臂强模型价 12.14 已越界 2 倍，最省的仍是「分解后作答」而不是换模型或重读，说明负效应瓶颈在读侧推理组织，不是记忆量。
8. **局限。** 无生成/无嵌入；两段式输出上限 384/512 为计划常数；强模型候选沿用 flash 缓存行为并另报无缓存上界；两段式假设 pass 2 无缓存；judge 账单沿用 499 次 flash 实测；投影是纯算术、未计对已对 440 题的损失；账本不授权购买。
9. **质量与 CI。** 模块 16 测试 100/100/100/100；bin 4 测试（提交版账本逐字节复算、`--derive` 从已提交记录重现提交版夹具、`--write` 字节一致、缺/篡改/异 schema/坏夹具/坏 JSON 拒绝）；`eval:longmemeval-reader-pricing -- --check --record poc-longmemeval-reader-pricing-r516` 进 `pnpm check` 与 `ci.yml`；`prereg-pack`、`memory-lane-defaults`、`readme-layers`、`coupling-check`、`audit:repo`、`audit:vocabulary` 通过；首推 `7498d2e3` CI **一次全绿**（run `53101750286` success，2027-01-01T06:38:33Z–06:52:57Z，14m24s）；R516 读数评论 `8275318778`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8275318778）。巡检：microglia 仅 issue #1（开放）、无开放 PR；docs 无开放 issue/PR；两仓 secret scanning / dependabot 仍 disabled（需 Org 管理员）。
10. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 0，累计约 **¥17.1966** 未变；密钥未入库。
11. **成本与窗口。** 当前 06:37 UTC 落在 06:00–10:00 UTC 峰段（双倍价），R517 付费派发必须等 10:00 UTC 之后的 off-peak 边界再触发，预算 CNY 4.4–6.0、预计 ~30 分钟。
12. **下一步 R517：** 先落 `decompose-then-answer` 两段式 reader 的代码路径（模块 + bin + workflow + 测试，零调用可回放），预注册 500 题配对（门 ≥8 恢复 = 1.6 pp、上限 CNY 6），在 10:00 UTC 后 off-peak 派发；读回后若 ≤2 pp 需 R518 复制（R511 带宽 ±2.2 pp）。
    **docs 同步：** 提交 `a3e57f66` → docs ci `53103342026` **success**（2027-01-01T06:53:45Z–06:53:59Z）。
## R517 — 两段式分解作答在成本与准确率上同时被否证：CNY 6 天花板在 443/500 题截停，net −31（本轮 CNY 5.9033）

**做了什么。** 预注册 `prereg/R517-longmemeval-decompose-pilot.md` 的付费 pilot 在 off-peak 时段派发（run `53122717549`，10:00:35Z 派发、10:28:49Z success）；读回 21.8 MB 记录 `eval/results/poc-longmemeval-decompose-r517.json` 并逐字节回放（工作流内 `--check --fixture` 与本地二次回放均通过）；把全量夹具回放作为 `.github/workflows/ci.yml` 独立步骤（先 `pnpm eval:lane-full-fixtures -- --lanes longmemeval-s` 准备夹具再 `pnpm eval:longmemeval-decompose-pilot -- --check --record poc-longmemeval-decompose-r517 --fixture "$RUNNER_TEMP/full-fixtures"`，`check-chain` 测试通过）；更新 README、`docs/BENCHMARKS.md`、`docs/USER-GUIDE.md` §69、`eval/manifests/memory-lane-defaults.json`（仅 `notYet.longmemeval-s-split` 追加）；图 `figures/r517-gantt.svg`。

1. **问题。** R516 定价的三个 reader 候选里唯一落在 CNY 6 天花板内的是 `decompose-then-answer`（CNY 4.3917，1.47× 基线，余量 1.6083），它也是 comprehension 分支唯一未被否证的杠杆（R503 单调用 CoN 净 −3.4 pp、R508 二次自检净 −19、R514 覆盖分支只盖 6/8）。本轮按预注册买入 500 题全 split 的同臂配对。
2. **派发与截停。** 06:00–10:00 UTC 是峰段双倍价，等到 10:00:30Z off-peak 后以 ceiling 1,600 calls / CNY 6 / deadline 200 分钟派发；运行在 **443/500 题处被成本天花板截停**（`stop = cost-ceiling`），1,304 次调用（443 计划 + 443 答案 + 418 judge）、4,900,145 prompt / 640 cached / 141,562 completion、**CNY 5.9033**（USD 0.8199）。
3. **准确率反转。** 443 题上 **recovered 5 / lost 36 / net −31**：368/443 = **73.60%** 对同批 443 题基线 399/443 = **79.80%**，**−6.20 pp**。36 个损失里 **20 个来自 512-token 上限截空的 25 条空回复**；剔除解析失败后，418 条解析成功答案仍 **net −11**（5 收 / 16 失），说明 384-token 计划的压缩本身在丢事实。
4. **解析闸门失守。** 25/443（5.64%）答案回复为空且 completion 恰好 512；36 条答案触 512 顶、30 条计划触 384 顶、0 条空计划。`parseGuard` false（容差 1）。门禁：`ceilingRespected` true、`planComplete` false、`judgeComplete` true、`promptsHashed` true、`targetsMatched` false → `outcome = incomplete`（被天花板截断）。
5. **成本定价被否证。** R516 按 R500 的缓存份额外推得到 CNY 4.3917/500（0.008783/题），实测 **0.013326/题**（投影 500 题 **6.663 CNY**、**2.22×** 基线 CNY 2.9952）。根因：计划 prompt 换了指令前缀，**4,709,022 prompt tokens 缓存命中 0**（R500 答案调用 10,586 均值里 6,878 命中、份额 64.97%），计划调用一项就占账单 **91.8%**（CNY 5.4165）。可复用结论：任何改前缀的新读者要按无缓存上界（R516 已算 8.0314）报价。
6. **判定与下一步。** 机制在成本与准确率上同时被否证；前沿仍是 R500 48k 默认臂 440/500 = 88.0%（复测 87.8%）。建议 **R518 = 付费买入强 reader（`deepseek-v4-pro`）500 题全 split 配对**（R516 已定价 CNY 12.1411，建议 ceiling CNY 13、off-peak、预计 30–45 分钟）：它是 comprehension 分支唯一未否证的杠杆，收益上界 459/500 = 91.8%（+3.8 pp）、门下界 89.6%；若净 ≤ +7，则 reader 分支在 CNY 13 内关闭，下一步只能是语义检索（embedding/rerank）零调用影子账本。
7. **对「记忆负效应」与竞品的含义。** 本轮给出负效应的第三种来源：**压缩本身就是一种负效应**——把 47k 字符包压成 384-token 计划会丢掉基线原本答对的 16 题（4.2%），而只换回 5 题（11.4% of 44 misses）；另一层是输出预算：512-token 上限让 5.6% 的答案直接变空。竞品领先靠强 reader（supermemory/Claude Sonnet 5.5、Mem0/gpt-5、Honcho/Haiku 4.5），但「换模型」在本 harness 上要 4.05× 成本，且同样要面对输出预算与计划损失。
8. **局限。** 443/500 未跑完（被天花板截停），全 split 准确率只能按 443 题部分点看；基线是 R500 单次读数（R511 ±2.2 pp 带宽）；层间缓存份额不可跨 prompt 复用；judge 只对 418 条解析答案调用。
9. **质量与 CI。** 记录逐字节回放通过（工作流步骤与本地各一次）；`check-chain`、`readme-layers`、`memory-lane-defaults`、`prereg`(241)、`prereg-pack`(8)、`protocol`(11)、`claim`(13) 共 6 文件 287 测试通过；首个提交 `7ce0095a` 的 CI 在「chain 读数」步骤失败于 `--check needs --fixture`（本地 `pnpm check` 也无法满足），修复提交 `7000ad67` 把回放移到 `ci.yml` 独立步骤并先准备长评测全量夹具，文档命令补 `--fixture <dir>`；最终 ci `53130255060` **success**（2027-01-01T11:11:45Z–11:28:09Z，16m24s）；读数评论 `8279998319`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8279998319）。巡检：microglia 仅 issue #1（开放）、无开放 PR；docs 无开放 issue/PR；两仓 secret scanning / dependabot 仍 disabled（需 Org 管理员）。
10. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 5.9033（累计约 **¥23.0999**）；密钥未入库。
11. **时间。** 06:59–07:15Z R517 代码 CI 16m05s；07:15–10:00Z off-peak 等待；10:00–10:29Z 付费运行 28m；10:29–10:42Z 下载/回放/接线/推送；10:42–11:05Z 首推 CI 失败；11:11Z 起修复提交 CI。
12. **产物。** 记录 `eval/results/poc-longmemeval-decompose-r517.json`（21.8 MB）、预注册 `prereg/R517-longmemeval-decompose-pilot.md`、夹具 `eval/fixtures/longmemeval-decompose-targets-r517.json`、图 `figures/r517-gantt.svg`。
    **docs 同步：** 提交 `f64460e4` → docs ci `53132268191` **success**（2027-01-01T11:30:35Z–11:30:50Z）。
## R518 — 强 reader 在同字节提示上只救回 4/19 条 comprehension 漏答，500 题投影 CNY 26.26：reader 分支在 CNY 1.0505 关闭

**做了什么。** 预注册 `prereg/R518-longmemeval-strong-reader-pilot.md`；模块 `longmemeval-strong-reader-pilot.ts`、bin、23 项单元测试、4 项 bin 测试（新模块四维 100/100/100/100）；目标夹具 `eval/fixtures/longmemeval-strong-reader-targets-r518.json`（500 行，19 条 comprehension 漏答置前、其后 41 条漏答、再后 440 条基线答对）；工作流 `memory-strong-reader-pilot.yml`；提交 `6db172d1` → CI `53133969489` success（11:46:26Z–12:10:48Z，24m22s）；12:11:57Z off-peak 派发 run `53136671288`，12:14:14Z success（2m17s）；读回 `eval/results/poc-longmemeval-strong-reader-r518.json` 并逐字节回放。

1. **问题。** R515 证明 48k 臂的 19 条漏答是 reader 瓶颈（金标 bullet 15/19 在首位、51/51 答案 token 在包内、仅 10/19 逐字出现、5/19 拒答、16/19 在 R512 复测仍错）。R503（单调用 CoN）、R508（自检）、R517（两段式分解）都否证了“改提示”的路线；唯一没测过的 reader 杠杆是把答题模型从 `deepseek-flash` 换成 `deepseek-v4-pro`，提示字节不变。R516 给它定价 CNY 12.1411（按 R500 答案调用的 64.97% 缓存份额外推），无缓存上界 CNY 27.9377。
2. **只换一个变量。** 每条答案提示都从 R500 记录自身的 pack 文本渲染，并逐题校验 sha256 等于 R500 的 `promptSha256`，不相等就拒绝该题（`promptsMatchBaseline`）；运行内 20/20 相等，离线预检 500/500 相等。judge 保持 `deepseek-flash`、官方 judge 提示、512 token、thinking off，与 R500 完全一致。思考关闭、4,096 输出上限（R500 生成行），所以两个臂之间只有模型不同。
3. **探针判定：`probe-dead`。** 19 条 comprehension 漏答中只救回 **4** 条（`51a45a95`、`dd2973ad`、`ec81a493`、`gpt4_9a159967`），对 8 条（+1.6 pp）的恢复门差一半；`outcome = probe-dead`。20 条已派发题全是基线错题，因此 `lost = 0`、`net = +4`；即便余下 480 题零损失，net 上限也只有 +4，低于门 8。15 条仍错的回复里只有 1 条属拒答型，说明不是“不敢答”而是“读不对”。
4. **定价被否证。** 20 题花费 **CNY 1.0505**（USD 0.1459；40 次调用 = 20 答案 + 20 judge；220,392 prompt tokens、384 cached、1,375 completion tokens）。**答案 prompt 216,082 tokens 缓存命中 0**，384 个 cached 全在 judge；500 题投影 **CNY 26.2625**，是 CNY 13 天花板的 **2.02×**、CNY 2.9952 基线的 **8.77×**。R516 的 12.1411 建立在新模型继承 R500 缓存之上，实测缓存为 0，与 R512（同提示重跑 98.19% cached）、R517（新前缀 0/4.71M）构成同一条规律：**缓存是严格前缀、按模型隔离的存储，跨模型不继承**。
5. **投影熔断替代“跑到天花板”。** 每 20 题把已花金额投影到 500 题，超过 CNY 13 就以 `stop = projection-ceiling` 停；本轮在第 20 题触发（`ceilingRespected` true、`judgeComplete` true、`promptsHashed` true、`promptsMatchBaseline` true、`probeComplete` true、`parseGuard` true；`planComplete` false、`targetsMatched` false）。代价是 CNY 1.05 而不是 R517 那样烧掉 5.90（或 13）才拿不到结论。
6. **判定与下一步。** reader 分支在 **CNY 1.0505** 上关闭：模型（R518）、提示重写（R503/R508）、两段式分解（R517）全部被否证；前沿仍是 R500 48k 默认臂 440/500 = 88.0%（复测 437/500→87.8%）。剩余 60 条漏答里 reader 最多只能覆盖 19 条（上限 91.8%，仍低于 94.0% SOTA），22 条 coverage 与 19 条 excluded 才是通往 SOTA 必须改写的写侧/包侧；下一步先在零调用账本里给写侧与包侧候选定价，再决定是否付费。
7. **对“记忆负效应”的含义。** 本轮给出第四种来源：**更贵的 reader 并不等于更强的读者**。pro 在同 19 题上的完成 token 均值只有 69.8（flash 990.1），回复长度几乎相同（262.9 vs 281.3 字符），却只多答对 4 条——答案变短但判别力没提升；而它的单价是 flash 的 4.4 倍，缓存不可继承又让实际成本翻倍。也就是说“换更强模型”在长上下文记忆任务上既不是准确率解，也不是成本解。
8. **局限。** 只有 20/500 题被派发；19 条探针样本的置信区间宽（4/19 的点估计 ±约 18 pp）；20 条全是基线错题，所以本轮不存在 loss 观测，`lost = 0` 不能读作“强 reader 不会丢题”；单独一次读数受 R511 ±2.2 pp 复测噪声约束；`deepseek-v4-pro` 关闭 thinking、4,096 输出上限，thinking-on 变体是另一次登记与另一张账单。
9. **质量与 CI。** 记录逐字节回放通过（工作流内 `--check` 与本地 `--check` 各一次）；新模块 23 项测试四维覆盖 100/100/100/100；bin 4 项测试覆盖 `--derive` 复现、缺夹具/坏夹具/缺记录/非发布夹具四种拒绝；`prereg`(241)、`prereg-pack`(8)、`check-chain`(2)、`readme-layers`(6)、`memory-lane-defaults`(3)、`protocol`(11)、`claim`(13) 相关文件全绿；首个提交 `6db172d1` CI `53133969489` success（11:46:26Z–12:10:48Z，24m22s）；读数提交 `4312c5b3` 的 CI `53137378329` 被随后的更正提交 `e67895d8` 覆盖而 cancelled，更正提交的 CI `53138348149` **success**（12:27:25Z–12:50:22Z，22m57s）；读数评论 8281387715（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8281387715）。巡检：microglia 仅 issue #1 开放、无开放 PR；docs 无开放 issue/PR；两仓 secret scanning / dependabot 仍 disabled（需 Org 管理员）。
10. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；本轮 CNY 1.0505（累计约 **¥24.1504**）；密钥未入库；未新增产品侧代码（模块只在 eval 层）。
11. **时间。** 19:35–19:46 GMT+8 预注册/模块/测试/夹具/工作流；19:46–20:11 代码 CI（24m22s）；20:11:57 派发、20:14:14 success（2m17s）；20:14–20:18 下载/回放/文档/推送；20:18 起读数提交 CI；20:20 起评论与 docs。
12. **产物。** 记录 `eval/results/poc-longmemeval-strong-reader-r518.json`（26 KB）、预注册 `prereg/R518-longmemeval-strong-reader-pilot.md`、夹具 `eval/fixtures/longmemeval-strong-reader-targets-r518.json`、图 `figures/r518-gantt.svg`、成本阶梯图 `r518-cost-ladder.svg`。
    **docs 同步：** 提交 `708dba8c` → docs ci `53141027837` **success**（2027-01-01T12:51:36Z–12:51:53Z）。

## R519 — 共享写侧事实索引：精确语句零共享、内容身份只省 18.1%，全量账单仍 CNY 68.38 且上界只有 448/500（本轮 CNY 0）

**做了什么。** 预注册 `prereg/R519-longmemeval-shared-index-ledger.md`；模块 `longmemeval-shared-index-ledger.ts`（约 900 行）、bin、**104 项模块测试 + 5 项 bin 测试**（新模块四维覆盖 100/100/100/100）；夹具 `eval/fixtures/longmemeval-shared-index-ledger-r519.json`（500 普查行 + 1,006 校准行 + 22 覆盖行，191 KB）、记录 `eval/results/poc-longmemeval-shared-index-ledger-r519.json`；提交 `608dfad2` → CI `53145025152` **success**（13:27:44Z–13:45:40Z，17m56s）；`package.json` / `pnpm check` / `ci.yml` 各加一条 `--check`；耦合账本重生成 509 modules / 211,435 lines（eval 360 / 169,561）；README、`docs/BENCHMARKS.md`、`docs/USER-GUIDE.md` §71、`memory-lane-defaults.json` 同步。**零调用、CNY 0。**

1. **问题。** R518 在 CNY 1.0505 上关闭了 reader 分支（模型、提示重写、两段式分解全被否证），前沿停在 R500 48k 臂 440/500 = 88.0%。剩下的 22 条 coverage 漏答只能靠写侧索引救，但 R505 给"每语句一次抽取"的报价是 CNY 98.6544（16.4× CNY 6 天花板）。R519 要回答：**相同语句在 500 题里是否重复、共享后账单能否落进 CNY 6、这类救回能否把全 split 推到 94.0%？** 全程只用现有记录与发布夹具，不花一分钱。
2. **普查：精确语句零共享。** 用 lane 自己的分块器 `laneChunks(task, 'session', true)` 切 500 题 haystack，共 **23,854** 条语句（每条形如 `[2023/05/20 (Sat) 10:00] (session-id) role: content`）。**精确语句 23,854 distinct、共享 0.00%**——分块器给每行加了日期与会话 id，同一段对话跨题、跨日期就变成两条不同语句。
3. **内容身份只省 18.1%。** 剥掉 `[date] (session)` 前缀后 **19,540 distinct**（4,314 次可省，**18.09%**）；字符总量 256,230,205 → 去重首现 210,661,271。这是共享的上限，而且前提是把抽取器的输出契约改成"无日期事实"。
4. **标定：1,006 / 1,006 次 R506 抽取按 prompt sha256 精确连接。** 每次抽取调用都能唯一落回某题某语句；prompt tokens 对语句字符数线性拟合：**斜率 0.221415 tok/char（≈4.52 字符/token）、截距 287.1316、R² 0.9645、RMSE 216.43、最大残差 1,579.41**；completion 均值 141.48 token/次；**1,006 次抽取缓存命中 0**（整个 R506 记录里 256 个 cached token 都在 answer/judge）。
5. **三个账单（off-peak flash 价，USD→CNY 7.2）。** naive **CNY 83.2487**（23,854 调用，13.87× 天花板 / 27.79× 基线）；共享内容 **CNY 68.3774**（19,540 调用，11.40× / 22.83×）；oracle（R506 实付 1,006 调用）**CNY 3.6142**（0.60× / 1.21×，但需要先知哪 22 题错）。唯一买得起的是 oracle，而它不是可部署的信号。
6. **覆盖上界：448/500 = 89.6%，触不到 94.0%。** R506 在 22 条 coverage 漏答上救回 **8**（truncated 3、numeric 5、unretGold 0、unretOther 0）→ 440+8 = 448/500 = **89.6%**；即便 22 条全部救回也只有 462/500 = **92.4%**。94.0% 参考线是 470/500，差 **22 题 / 4.4 pp**。
7. **判定 `retire`。** 门禁：`promptJoin` true、`censusConsistent` true、`calibrationGate` true（R² 0.9645 ≥ 0.95）、`sharingGate` true（18.09% ≥ 15%）、**`costGate` false**（68.3774 > 6）、**`coverageGate` false**（89.6% < 94.0%）；`dispatchRecommended` 恒 false，`outcome = retire`。共享写侧索引在**成本**与**可达性**上被同时否证。
8. **对"记忆负效应"的含义。** R506 的抽取把 22 题基线包均值 **30,891.8** 字符换成笔记包均值 **2,266.1** 字符（min 444 / max 4,806），**压缩 13.63×**——只留 7.3% 的字符仍救回 8/22。对 440 道已答对题，这 93% 的删减就是潜在负效应来源（证据被抽丢），而 R506 只在错题上跑过，**loss 项未测量**。这是继 R517「压缩本身即负效应」、R518「更贵 reader ≠ 更强读者」后的第五条量化线索：**写侧抽取不是无损压缩，收益与风险必须成对测量**；本轮把"配对臂必须同时测 loss"写进局限与未来设计约束。
9. **质量与 CI。** `pnpm check` 全绿（674 测试文件、12,784 项通过 / 3 skipped；All files 覆盖 99.92 / 99.71 / 99.96 / 99.92）；新模块 104 项测试 + bin 5 项测试，模块四维 100/100/100/100；`prereg`(241)、`prereg-pack`(8)、`readme-layers`(7)、`memory-lane-defaults`(7)、`check-chain`(2) 共 265 项通过，`audit:repo` / `audit:vocabulary` / 耦合账本 12 项检查通过；记录逐字节回放 `byte-for-byte replay: ok`（`pnpm eval:longmemeval-shared-index-ledger -- --check --record poc-longmemeval-shared-index-ledger-r519`，不读 256 MB 发布夹具）。提交 `608dfad2` 的 CI `53145025152` **success**（13:27:44Z–13:45:40Z，17m56s）；读数评论 `8282366758`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8282366758）。巡检：microglia 仅 issue #1 开放、无开放 PR；docs 无开放 issue/PR；两仓 secret scanning / dependabot 仍 disabled（需 Org 管理员）。
10. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；**本轮 CNY 0**（累计约 **¥24.1504**）；密钥未入库；产品侧零改动（模块只在 eval 层）。
11. **时间。** 20:58–21:13 GMT+8 预注册/模块/bin/测试/夹具/记录/文档；21:14–21:27 全量 `pnpm check`（13m54s，EXIT 0）；21:27:11Z 推送（`608dfad2`）；21:28Z 起 CI 监控；21:50 前后评论与 docs 同步。
12. **产物。** 预注册 `prereg/R519-longmemeval-shared-index-ledger.md`；模块 `packages/microglia/src/eval/longmemeval-shared-index-ledger.ts`；bin `.../bin/longmemeval-shared-index-ledger.ts`；测试 `longmemeval-shared-index-ledger.test.ts`（104）、`...-bin.test.ts`（5）；夹具 `eval/fixtures/longmemeval-shared-index-ledger-r519.json`（191 KB）；记录 `eval/results/poc-longmemeval-shared-index-ledger-r519.json`（5.9 KB）；图 `figures/r519-gantt.svg`。
    **docs 同步：** 提交 `1dcca346` → docs ci `53147142567` **success**（2027-01-01T13:46:46Z–13:47:00Z）。

## R520 — excluded 19 的解剖与 k=1 付费探针：18/19 是流畅作答而非拒答；k=1 只花 CNY 0.0511 却救回 0/8

**做了什么。** 预注册 `prereg/R520-longmemeval-excluded-and-selective-probe.md` 同时登记两个臂：**Arm A 零调用解剖**（CNY 0）与 **Arm B 22 题 k=1 付费探针**（CNY ≤ 0.5）。Arm A 新增模块 `longmemeval-excluded-anatomy.ts`、bin、48 项单元测试 + 3 项 bin 测试（模块四维 **100/100/100/100**）、夹具 `eval/fixtures/longmemeval-excluded-anatomy-r520.json`、记录 `eval/results/poc-longmemeval-excluded-anatomy-r520.json`。Arm B 新增模块 `longmemeval-selective-probe.ts`、bin、54 项单元测试 + 5 项 bin 测试（模块四维 **100/100/100/100**）、夹具 `eval/fixtures/longmemeval-selective-probe-r520.json`（685 KB）、工作流 `memory-selective-probe.yml`；复用 R506 的 `runExtractPilot` / `replayExtractPilot` 与 R514 的 `rankSessions`，逐字节回放。两臂在 CI 与本地 `pnpm check` 均接入 `--check`；耦合账本重生成 **511 modules / 212,307 lines**（eval **362 / 170,456**）；README、`docs/BENCHMARKS.md`、`docs/USER-GUIDE.md` §72、`memory-lane-defaults.json` 同步。**本轮付费 CNY 0.0511**（累计约 **¥24.2015**）。

1. **问题。** R519 关闭了共享写侧索引后，60 条漏答里 comprehension 19 已由 R518 关闭、coverage 22 是写侧目标、**excluded 19 从未被解剖**；同时 R514 的零调用表说可负担的词典 top-1（`k=1`）覆盖 R506 8 条救回中的 6 条（500 题 CNY 2.4514），但「覆盖」只是上界，从未真正生成过答案。
2. **Arm A 普查（零调用）。** 按 R502 优先级（abstention → preference → tokenless）从 R500 48k 臂记录、R493 locus 夹具、R502 账本夹具、R507 信号记录派生 19 行：**tokenless 10、abstention 6、preference 3**，换一套评分契约的天花板是 **3.8 pp**。回复形态：**refusal 仅 1、hedged 2、enumeration 4、numeric 2、entity 1、other 9**——**18/19 是流畅作答而非拒答**，其中 **2 条是确定性 token 命中但 judge 判错**（judge-only wrong）。answer completion 合计 **15,054 tokens**，pack 均值 **46,992 字符**（min 45,181 / max 47,989），接近 48k 臂预算。
3. **Arm A 判定与文献对照。** R507 的最佳可部署免费信号 `coverage` 在 500 题上净 **−1**（0 收益、1 损失），`cleared=false`；因此 `outcome = retire`、`dispatchRecommended = false`，**不授权任何付费臂**。这与本轮联网调研一致：LongMemEval-S 的 30 条 `_abs` 伪前提拒答题被多数 90+ 系统悄悄排除或单独不报；受控研究（arXiv 2611.11840）指出用完整历史导出的参考答案给 `_abs` 打分会系统性高估校准能力——在 203 个证据不足前缀上，Qwen3-32B 有 196 次给出具体答案、仅 7 次恰当弃答；MemSafe（arXiv 2609.32269）进一步指出证据充分性判别须用 count-matched 构造消除「段落数量泄漏」，而 split-conformal 风险控制在 reader 仍是瓶颈时会对全部轨迹弃答；Meta AI「When to Remember, When to Abstain」（arXiv 2610.07100）证明写边界的类别条件化阈值优于全局阈值（价值/信念类断言仅 77.9% 被来源支持，其余 96.2%）。
4. **Arm B 22 题 k=1 探针（付费，off-peak）。** 用 R514 的确定性词典分数给每题选 top-1 会话，逐条校验所选语句的 `sha256(buildSessionExtractPrompt(statement))` 属于 R506 已测的 1,006 个抽取 prompt；每任务 1 次抽取 + 1 次答案 + 1 次 judge = **66 次调用**，硬上限 80 calls / CNY 0.5。工作流 `memory-selective-probe` 于 **14:16:16Z 派发、14:18:13Z success**（run `53150464146`，1m57s），实付 **CNY 0.0511**（USD 0.0071；85,922 prompt tokens、74,365 cached = **86.55%**、8,545 completion tokens），逐字节回放通过。
5. **Arm B 结果：`no-go`。** 22 题全部解析并 judge，**R506 的 8 条救回实际只救回 0 条**（R514 覆盖上界 6/8）；**22 题中 7 题渲染后的 notes pack 为空（31.8%，丢弃 55/193 条已抽出 notes）**，说明写侧抽取与读侧 pack 构建之间存在第二道损耗。0/8 同时触发预注册的证伪分支：覆盖金标会话不仅「不足」，在词典 top-1 + 抽取 + pack 这条链上完全没有转化为救回。故 **不购买 500 题 k=1（CNY 2.4514）**，选择性写侧索引分支关闭。
6. **对「记忆负效应」的含义。** R520 给出第六与第七条量化线索：**(a) 未被评分的 excluded 类不是拒答失配，而是证据不足时的流畅作答**；**(b) 写侧即使抽出了笔记，读侧 pack 仍可能把 31.8%（7/22）的任务渲染为空包**。结合 R517（压缩本身即负效应）、R518（更贵 reader ≠ 更强读者）、R519（13.63× 写侧压缩且 loss 未测），负效应来自「记忆内容与读取方式」两处，而不是单一模型能力。
7. **质量与 CI。** 本地 `pnpm check` EXIT 0（678 测试文件、12,894 项通过 / 3 skipped；All files 覆盖 99.92 / 99.71 / 99.96 / 99.92）；两个新模块均 **100/100/100/100**；`prereg`(241)、`prereg-pack`(8)、`readme-layers`(7)、`memory-lane-defaults`(7)、`check-chain`(2) 通过；耦合账本 12 项检查通过。首个提交 `cdd067c6` 的 CI `53150428871` failure（14:15:58Z–14:29:30Z）：bin 测试硬编码了本地 `/tmp/full-fixtures` 路径，且 README 层表未随新模块更新；修复提交 `4f21431f` 在 CI 中把发布夹具准备提前到 `pnpm test` 之前、测试改用 `$RUNNER_TEMP`，并同步 README 层表，CI `53153327982` **success**（14:41:05Z–15:01:26Z，20m21s）。**R520.1 实证读数修正（TDD）：** 复核 `poc-longmemeval-selective-probe-r520.json` 发现文档误写「6/22 空包」，实际为 **7/22（31.8%，丢弃 55/193 条 notes）**；新增 `emptyPacksOf` 与 readout 行 + 回归测试（54 项），同步 README / BENCHMARKS / USER-GUIDE 与耦合账本。最终 CI `53158427239` **success**（15:25:02Z–15:45:15Z，20m13s；提交 `3f3fd501`）；读数评论 `8284682041`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8284682041）。巡检：microglia 仅 issue #1 开放、无开放 PR；docs 无开放 issue/PR；两仓 secret scanning / dependabot 仍 disabled（需 Org 管理员）。
8. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；密钥未入库；产品侧零改动（模块只在 eval 层）。
9. **时间。** 22:03–22:15 GMT+8 预注册 + Arm B 模块/bin/58 测试/夹具/工作流 + 推送 `cdd067c6`；22:16:16Z–22:18:13Z 付费探针；22:17–22:22 Arm A 模块/bin/51 测试/夹具/记录；22:22–22:36 接线、文档、首推 CI 失败诊断与修复；22:40 全量 `pnpm check` EXIT 0；22:41 推送 `4f21431f`。
10. **产物。** 预注册 `prereg/R520-longmemeval-excluded-and-selective-probe.md`；记录 `eval/results/poc-longmemeval-excluded-anatomy-r520.json`、`eval/results/poc-longmemeval-selective-probe-r520.json`；夹具 `eval/fixtures/longmemeval-excluded-anatomy-r520.json`、`eval/fixtures/longmemeval-selective-probe-r520.json`；工作流 `memory-selective-probe.yml`；图 `figures/r520-gantt.svg`、`figures/r520-cost-ladder.svg`。
    **docs 同步：** 提交 `deeec389` → docs ci `53160913362` **success**（2027-01-01T15:46:05Z–15:46:20Z）。

## R521 — 22 题付费探针的读侧漏斗：193 条 notes 只有 49 条成为候选，144 条（74.6%）被词典读门整段漏掉

**做了什么。** 预注册 `prereg/R521-longmemeval-read-loss-anatomy.md`（零调用、CNY 0）把 R520 留下的问题——193 条已抽出 notes 仅有 49 条进入 reader、7/22 空包——逐阶段归因。新增模块 `longmemeval-read-loss-anatomy.ts`、bin（`--derive` / `--write` / `--check`）、55 项单元测试 + 4 项 bin 测试、夹具 `eval/fixtures/longmemeval-read-loss-anatomy-r521.json`（22 行）、记录 `eval/results/poc-longmemeval-read-loss-anatomy-r521.json`（模块四维 **100/100/100/100**）。同时把 R520 探针的 `packOfNotes` 重构为可导出的 `packOfNotesWithHits`（复用，不复制），逐字节回放。**本轮付费 CNY 0**，累计约 **¥24.2015**。

1. **问题。** R520-B 的记录写着 193 条 notes 抽出、49 条渲染进 pack、7/22 空包，但**没有任何一轮解释损耗发生在哪一阶段**。三个候选机制指向完全不同的下一步：(a) cortex 的 value 门在 `load()` 时扣下了 note；(b) 词干 BM25 读门看不见与问题无共享 token 的 note；(c) top-48 截断或 48,000 字符预算丢掉了已检索到的 note。
2. **方法：可复现的逐阶段归因。** 仅用已提交的 R520 探针夹具与付费记录派生 22 行；派生时用探针自己的管线在本地重建每个 pack，并**要求重建的 `pack.ids` 与 `pack.rendered` 与付费记录 22/22 逐字节一致**，否则直接失败——因此归因是关于「真实发生过的那次运行」的陈述，而不是模型近似。记录纯函数重建、`--check` 逐字节回放。
3. **漏斗实测。** **193 extracted → 193 admitted → 49 candidates → 49 hits → 49 rendered**。cortex value 门扣下 **0** 条（每条 note 的 `toCortexMemory().value = 0.6851`，阈值 0.5）；top-48 截断丢 **0**；48k 字符预算丢 **0**；**全部损耗落在候选生成：144/193 = 74.6% 的 note 与问题没有任何共同的 Porter 词干**。即读门是一次单 token 成员测验，而 note 用第三人称陈述句书写，与第一人称疑问句常常零交叠。
4. **7 个空包的解剖。** **6 个是选择器漏选**（R514 词典 top-1 选中的会话不是金标会话，其与问题的交叠由 how/many/what 等疑问词贡献），**1 个是读到金标会话但无词法桥**（`gpt4_d6585ce9`：问题是「Who did I go with to the music event last Saturday?」，note 写的是「Billie Eilish concert … with their sister」——证据在记忆里，却与问题零共享词干）。
5. **答案可见性。** 答案内容 token 在 notes 中可见 **4/22**、在 pack 中可见 **4/22**，**渲染环节丢失 0**。预注册预测 5/5 被证伪为 4/4：登记口径是 surface 内容 token，而第五题（`bc149d6b`，答案 "70 pounds"）只在词干化下由无关价格语境里的 `pound` 撞上 `pounds`——登记口径更严格，故按实测报 4 并保留预测失误记录。
6. **判定。** `outcome = candidacy-bound`（五条 verdict 全过：漏斗一致、22/22 复现、admission 0 损、渲染忠实、候选损耗占主导）。**不授权任何付费臂**；下一杠杆是读门本身，登记为 R522 的零调用模拟（问题改写/语义候选集在同样 22 题上的上限与代价）。
7. **对「记忆负效应」的含义。** R521 给出第八条量化线索：**写侧压缩不是唯一损耗，读侧的候选生成才是主漏斗**——144/193 条 note 从未进入候选集，且这是**结构性的**（词表/语式不匹配），不是排名问题。与 MEMFAIL（EMNLP 2026 Findings，把记忆形式化为 summarization→storage→retrieval 并区分 summary-bottlenecked 与 retrieval-bottlenecked 任务）和 SuMemory 的事后归因框架（按 capture→write→processing→retrieval→assembly→answering 找「第一个丢失证据的阶段」）一致：本例第一个丢失阶段是 retrieval(候选)，而不是 write 或 assembly。
8. **质量与 CI。** 本地 `pnpm check` EXIT 0（680 测试文件、**12,953 通过 / 3 skipped**；All files 覆盖 99.92 / 99.71 / 99.96 / 99.92）；新模块 **100/100/100/100**（55+4 测试）；`prereg`(242)、`prereg-pack`(8)、`readme-layers`(7)、`memory-lane-defaults`(7)、`check-chain`(2) 通过；耦合账本 12 项检查通过，重生成 **512 modules / 212,909 lines**（protocol 7,938、eval 363 / 171,019）；同时修正 `memory-lane-defaults.json` 残留的 R520.1 读数（「6 of 22」→ **7 of 22**）。主提交 `78efb376` CI `53170935904` **success**（2027-01-01T17:09:09Z–17:29:31Z，20m22s）。R521.1 `baf27795` CI `53173602371` **failure**（13m27s）：守卫给 `protocol` 加 16 行，README 层表仍写 7,922 → `readme-layers` 断言 7,938；**R521.2** `5aa8dc51` 刷新为 **7,938 / 212,909** 并加 `.github/dependabot.yml` 把 `vitest` 与 `@vitest/*` 合成一组 → CI `53175549648` 测试全绿但 step 22 **bundle size** 失败（`core` raw **78,804 / 78,750 B**，守卫把 browser 包推过 54 B）；**R521.3** `bd8f80cb` 把守卫改写为三键显式循环并缩短错误消息，实测 **78,748 / 78,750 B**（探头 `--probe` 仍能拒绝减半预算），`diff.ts` 四维覆盖 **100/100/100/100** → CI `53177586334` **success**（2027-01-01T18:03:54Z–18:29:54Z，26m00s）。读数评论 `8287988396`（issue #1）。
9. **安全与质量巡检（R521.1）。** 修补本轮可确定的 CodeQL 告警与最小权限：`protocol/diff.ts` 的 `applyOps` 前加 `assertPathIsWritable`（拒绝 `__proto__` / `constructor` / `prototype` 路径段，越权调用抛 `RangeError`，补 3 项测试并断言 `({})['polluted']` 仍为 undefined）；修正 `memory-locomo-rescue-dispatch-gate.test.ts` 中的无效正则转义；`writer-probe.yml`、`cache-probe.yml` 补 `permissions: contents: read`。巡检后 open code scanning 告警从 27 降为 **24**（17× `js/polynomial-redos`、1× `js/redos`、4× `js/prototype-polluting-assignment`（`evidence-link-gate.ts` 2 条经复核为白名单假阳性：`SUBSET_BENCHMARKS = ['PC','Sci']` + method 白名单校验；`diff.ts` 2 条在守卫加好后仍被报出——CodeQL 不把抛错的辅助函数当作赋值点屏障，需在赋值点内联守卫并把 browser 包重新压回预算，记为下一轮的静态分析清扫）、2× `py/clear-text-logging-sensitive-data`；`useless-regexp-character-escape` 已清零），dependabot 开放告警 14 条、secret scanning 0。新开 dependabot **PR #3**（vitest 3.2.7 → 4.1.11）在 step 11「Tests with coverage gates」失败，根因是分组把 `vitest` 升到 4.1.11 却把 `@vitest/coverage-v8` 留在 3.2.7（`TypeError: Cannot read properties of undefined (reading 'fetchCache')` 于 coverage 转换阶段，测试本身全绿）——已发表根因分析评论 `8286850433` 并关闭 PR，改为登记「vitest 家族同组升级 + 重测四维覆盖率」的独立迁移轮。加 `.github/dependabot.yml` 后 dependabot 随即开了 5 个 PR（#4 vitest 组 3.2.7→5.1.2 同时升 coverage-v8、#5 tsx 4.23.15→4.23.18、#6 hono 4.13.28→5.0.6、#7 @hono/node-server 2.1.8→2.2.0、#8 @types/node 22.20.5→26.6.12），它们都以修补前的 base 为起点因而继承了两处红；已逐个评论要求 rebase 并在新 base 上重跑，逐个按「脚手架通过才合、重大升级走独立迁移轮」处理。
10. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；密钥未入库；产品侧零改动（新模块只在 eval 层，core coupled=0）。
11. **产物与时间。** 预注册 `prereg/R521-longmemeval-read-loss-anatomy.md`；模块 `packages/microglia/src/eval/longmemeval-read-loss-anatomy.ts` 与 bin；夹具 `eval/fixtures/longmemeval-read-loss-anatomy-r521.json`；记录 `eval/results/poc-longmemeval-read-loss-anatomy-r521.json`；图 `figures/r521-funnel.svg`、`figures/r521-gantt.svg`。00:30–00:36 预注册 + 模块/测试；00:36–00:40 bin/夹具/记录；00:40–01:03 文档、耦合账本与全量 `pnpm check`；17:09Z 推送 `78efb376` → CI 绿；17:21Z–17:30Z R521.1 安全修补与推送 `baf27795`；17:44Z CI 失败定位（protocol 行数漂移）→ 17:46Z 推送 R521.2 `5aa8dc51`（README 7,938、耦合账本 212,909、dependabot 分组）；17:59Z 第二个 CI 失败定位（bundle `core` 78,804 / 78,750 B）→ 18:02Z 推送 R521.3 `bd8f80cb`（守卫收紧到 78,748 B）。
    **docs 同步：** 提交 `64b736af` → docs ci `53181174927` **success**（2027-01-01T18:32:39Z–18:32:53Z，14s）。

## R522 — 放开读门也看不到新答案：四种候选策略全部停在 4/22，损耗在写入侧

**做了什么。** 预注册 `prereg/R522-longmemeval-read-gate-relaxation.md`（零调用、CNY 0）回答 R521 留下的问题：144 条被读门丢掉的 note 里是否有 reader 能用的东西。新增模块 `longmemeval-read-gate-relaxation.ts`、bin（`--derive` / `--write` / `--check`）、72 项单元测试 + 4 项 bin 测试、夹具 `eval/fixtures/longmemeval-read-gate-relaxation-r522.json`（22 行）、记录 `eval/results/poc-longmemeval-read-gate-relaxation-r522.json`（模块与 bin 四维 **100/100/100/100**）。本轮付费 **CNY 0**，累计约 **¥24.2015**。

1. **问题。** R521 把 74.6% 的损耗定位在候选生成，但没回答被丢掉的 144 条 note 是否携带答案或证据。两个读法都成立：读门是杠杆；或读门对答案惰性（notes 本身从未写下答案 token，任何读门都救不回来）。
2. **方法：四个策略 + 缺失的上一阶段。** 全部确定性、零调用，仅用已提交的 R520 探针夹具与付费记录、R521 损失夹具派生 22 行。P0 走真实管线（`packOfNotesWithHits` + R521 候选谓词）并要求 22/22 行与 R521 逐字段一致；P1 全 notes；P2 内容 token 字符 3-gram Jaccard ≥ 0.05；P3 问题前导疑问词的固定 cue 表茎扩展（6 行表，最后一行兜底）。三个模拟策略共用同一排序（共享茎数降序、note 序号升序）与同一渲染器（`renderPackHits`、48 hit 上限、48,000 字符预算），唯一差异是候选集。新增 `answerInSession`：答案内容 token 是否出现在 R520 探针夹具 `selected[].statement`（即喂给抽取的会话原文）。
3. **阶段表实测。** 答案 token 在**选中会话 9/22 → notes 4/22 → 全 notes pack 4/22**。即 5 道题在「会话 → note」之间丢了答案，13 道题的选中会话本就无答案 token。
4. **四策略实测。** P0（shipped）：**49 candidates → 49 hits → 49 rendered，7 空包，answerInPack 4**（22/22 复现 R521）。P1 全 notes：**193 → 193 → 193，0 空包，answerInPack 4**。P2 模糊门：**47 → 47 → 47，6 空包，4**。P3 cue 扩展：**66 → 66 → 66，4 空包，4**。渲染**全部** 193 条 note 把 7 个空包清零，却仍不新增任何答案 token。
5. **判定与预测证伪。** `outcome = write-bound`（每条策略 answerInPack 与 P0 相等、P1 渲染 193/193 且 0 空包、session 9 > notes 4，五条 verdict 全过），**不授权任何付费读门臂**，读门作为杠杆退役。预注册 5 条预测中：`answerInSession ≥ 8`（实测 9）、`answerInNotes = 4`、P0 复现、P1 = 193/0/4 均确认；**P2、P3 的候选量预测（60–90 / 70–110）被证伪为 47 / 66**——机制成立，幅度被高估。
6. **对「记忆负效应」的含义。** 第九条量化线索：**读侧的「更多候选」并不能买回答案，写入阶段（抽取 note 时保留什么）与选择阶段（喂给抽取的会话是否含答案）才是瓶颈**。与 MEMFAIL 的 summary-bottlenecked 分支一致；也与 R521 一起把 microglia 的优化重心从检索策略移向「记忆写什么」。
7. **质量与 CI。** 本地 `pnpm check` 退出码 0（**682 测试文件、13,030 通过 / 3 skipped**；四维覆盖 **99.92 / 99.71 / 99.96 / 99.92**）；新模块 + bin 四维 **100/100/100/100**（72+4 测试）；`prereg`(241)、`readme-layers`(7)、`check-chain`(2)、`memory-lane-defaults`(7) 通过；耦合账本重生成 **513 modules / 213,552 lines**（eval **364 / 171,662**，core coupled=0）。主提交 `67880703` CI `53221830408` **success**（2027-01-02T00:17:50Z–00:44:31Z，26m41s）。读数评论 `8294983903`。
7b. **巡检。** `master-protection` ruleset 要求 PR 合并需 1 个 approving review（含 code owner）+ CodeQL medium 以上清零 + code quality notes，因此 dependabot PR 无法由我合并、属维护者动作：已对 #4/#6/#7/#8 评论 `@dependabot rebase` 到 `67880703`（#6 `9816fbba`、#8 `ff62e618` 已 rebase 并重跑 CI，#4/#7 排队；#5 更早已 rebase 到 `66639c25`），全部保持绿等批准。open code scanning **24** 条、dependabot alerts 14、secret scanning **0**。
8. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；密钥未入库；产品侧零改动（新模块只在 eval 层）。
9. **产物。** 预注册 `prereg/R522-longmemeval-read-gate-relaxation.md`；模块 `packages/microglia/src/eval/longmemeval-read-gate-relaxation.ts` 与 bin；夹具 `eval/fixtures/longmemeval-read-gate-relaxation-r522.json`；记录 `eval/results/poc-longmemeval-read-gate-relaxation-r522.json`；文档 `README.md` / `docs/BENCHMARKS.md` / `docs/USER-GUIDE.md` §74 / `eval/manifests/memory-lane-defaults.json`；图 `figures/r522-policies.svg`、`figures/r522-gantt.svg`。
    **docs 同步：** 提交 `3bdf4d0a` → docs ci `53224858305` **success**（2027-01-02T00:45:13Z–00:45:28Z，15s）。

## R523 — 喂进全部 69 条金标证据会话后，22 题救回 8 题：瓶颈在选择而非写作（breadth-confirmed）

**做了什么。** 预注册 `prereg/R523-longmemeval-oracle-breadth-pilot.md`（22 题、单因素：只换喂给抽取的会话，「oracle breadth」以金标 `answer_session_ids` 为条件，非可部署臂）把 R520/R522 留下的歧义一分为二：到底是抽取契约写丢了事实，还是单会话广度不够。新增模块 `longmemeval-oracle-breadth-pilot.ts`、bin（`--derive` / `--write` / `--check`）、19 项单元测试 + 6 项 bin 测试、夹具 `eval/fixtures/longmemeval-oracle-breadth-r523.json`（22 行、69 会话）、记录 `eval/results/poc-longmemeval-oracle-breadth-r523.json`。**本轮付费 CNY 0.1303**（113 次调用），累计约 **¥24.3318**。

1. **问题。** R520 用「R514 词典 top-1 单会话」跑抽取、读、判，22 题 0 救回；R522 证明 notes 里从未写下答案 token（4/22）。两种解释对应完全相反的下一轮：(a) 写侧契约太压缩，需要 citation-lock 改写；(b) 22 题的证据本就分散在多会话，单会话探针从结构上覆盖不了。本轮买的就是能区分二者的测量。
2. **夹具与条件（确定性派生）。** 对 22 个目标，把释放集每一行的 `haystack_sessions/dates/session_ids` 收窄到该行 `answer_session_ids` 命名的会话（保持原始顺序），其余一律不动：问题、答案、日期、会话文本都来自释放集；抽取 prompt、pack 构造、reader、judge 全部是 R520 的同一套（因此记录仍由 R506 的 `buildExtractPilotRecord` 逐字节回放）。夹具同时记录每个目标每个金标会话在 **R514 全量排序**中的名次（`goldRanks`）与 `goldAtK` 直方图，这把「可部署的 top-k 选择」的精确上界一并定价。零调用派生：**22 目标 / 69 条金标会话**（均值 3.14；21/22 需 ≥2 条，直方图 1:1、2:9、3:3、4:4、5:5），全部 69 条在释放集 haystack 中可定位（0 缺失），三覆盖类各为 truncated 10 / numeric 10 / unretGold 2。
3. **付费实测。** 113 次调用（69 抽取 + 22 答 + 22 判）、off-peak、**CNY 0.1303**（USD 0.0181；promptTokens 271,007，其中缓存 246,389 = 90.9%）、`stop completed`、六条 verdict 全过、`--check` 逐字节回放通过。**救回 8/22**（truncated 3/10、numeric 5/10、unretGold 0/2），恰好命中预注册门槛 8，判定 `outcome = breadth-confirmed`。
4. **同一 22 题，k=1 与 oracle 的对照。** 会话 22 → 69、notes 193 → 579、渲染 49 → 191（579 条里 33.0%）、空包 7 → 2、答案 token 在 notes 4 → **13**、在 pack 4 → **8**、救回 0 → **8**。两条关键的结构事实：**(a) notes 的答案 token 覆盖 13/22 恰好等于释放集「答案 token 出现在某个会话里」的题数（R514 表 `tokRank` 非空 13 题），即证据在场时写侧不再丢 token**；**(b) 8 条救回里有 5 条 pack 中根本没有答案 token（43、33、99、$720、$185 是 reader 从 notes 里求和算出来的）**，说明 R521/R522 沿用的 surface token 仪器与「读得懂」可以完全脱钩，这也是 R520 在 4 条含 token 的 pack 上仍然 0 救回的部分原因。
5. **读门在 oracle 广度下重新咬合。** R522 在 k=1 下判定「读门惰性」，但那是在 193 条 notes、答案 token 只有 4 条的前提下。广度打开后 notes 携带答案 token 13 题、渲染后只剩 8 题：**5 题的答案 token 被单 token 词干门丢掉**（bc149d6b 1→0、gpt4_1e4a8aec 5→1、gpt4_d6585ce9 1→0、gpt4_e061b84f 12→5、gpt4_f2262a51 6→0）；2 个空包正好是两个 `unretGold` 题（金标会话不在选择器视野内，notes 与问题零共享词干）。这说明**读门的代价随证据广度增长**，是 R524 之后值得复测的交互项。
6. **可部署性的硬约束。** R514 词典排序在前 1/2/3/5 名里只覆盖 69 条金标会话的 **10/19/22/30**（top-8 为 41、top-10 为 43，69 条金标会话的平均名次 12.0、最差 39）；按「整题金标全被覆盖」计，top-5 只覆盖 4/22 题、top-8 6 题。更致命的是 8 条救回题里**只有 1 题的全部金标会话落在 top-5**（top-8/top-10 也只到 2 题）——它们的金标名次常年在 30–35（0977f2af 32/12、157a136e 30/35、gpt4_f2262a51 31/32/34），因为计数型问题的问句用类别词（"how many model kits"）而会话用具体物名（"1/48 scale Spitfire"），**词典重叠根本抓不到**。结论：**oracle 广度不能用「多喂词典 top-k」买到**，R524 的第一件事是把「选择器」而非「抽取契约」当作杠杆。
7. **预测对照（诚实记录）。** P1 广度事实（22/69/21、直方图）确认；P2 救回 8（区间 8–15，门槛 8）确认，且三类上界预测（numeric ≥3、truncated ≥3、unretGold 0）全中（5/3/0）；P4 空包 ≤3 确认（2）；P5 成本 113 次 / CNY 0.1303 落在 0.10–0.30 区间内确认；**P3 被证伪两次**：notes 答案 token 预测 6–10 实测 **13**（正好顶到预注册写明的天花板 13），pack 预测与 notes 相差 ≤1 实测相差 **5**（13 → 8）——机制描述成立（写侧不丢、读门丢），幅度被低估与高估各一次。
8. **对「记忆负效应」的含义（第十条量化线索）。** **「记什么」与「怎么取」不是两个独立问题，而是同一个选择问题的两端**：同一套写作契约在 k=1 时喂什么都救不回 0/22，在 oracle 广度下救回 8/22、并把答案 token 覆盖率推到释放集天花板。真正压低成功率的是**选择器**（把对的会话喂给记忆），而不是压缩本身；而选择器的失败是语义性的（类别词对物名），不是排序参数的。这同时解释了 R517（压缩本身即负效应）与 R518/R519 为何都停在 88.0%：它们都不动「哪些证据进入写侧」。
9. **质量与 CI。** 本地 `pnpm check` **EXIT 0**（**684 测试文件、13,055 通过 / 3 skipped**；四维覆盖 **99.92 / 99.71 / 99.96 / 99.92**）；新模块 **100/100/100/100**（19 项），bin 6 项（`--derive` 逐字节复现、缺/坏/非 JSON 夹具、缺记录、篡改记录）；`prereg`(196)、`readme-layers`(7)、`memory-lane-defaults`(7)、`check-chain`(2) 通过；耦合账本 **514 modules / 213,987 lines**（eval **365 / 172,097**、protocol 7,938、core coupled=0）；`check-workflows.py` 28 个工作流全过。提交 A `3301924e`（预注册 + 模块/bin/测试 + 夹具 + 工作流 + README 层表）→ CI `53226976001` **success**（2027-01-02T01:04:40Z–01:30:29Z，25m49s）；付费探针 `memory-oracle-breadth-pilot` run `53229800847` **success**（01:30:42Z–01:33:44Z，2m58s）；提交 B `ea3f8b41`（记录 + bin 测试 + 文档 + 门禁接线）→ CI `53232750983` **success**（01:58:54Z–02:24:49Z，25m55s）。
10. **巡检。** 两仓：`microglia` 开放 issue **#1**、开放 dependabot PR **#4–#8**（vitest 组、tsx、hono、@hono/node-server、@types/node），`master-protection` 规则要求 PR 需 1 个 approving review + CodeQL medium 以上清零，合并属维护者动作，本会话直接 push 不受阻；open code scanning **24**、dependabot alerts 14、secret scanning **0**；`microglia-docs` 无开放 issue/PR。新工作流沿用「双天花板 + off-peak + 回放」三段式，未新增默认权限（`permissions: contents: read`）。
11. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；PAT/API Key 未入库；产品侧零改动（新模块只在 eval 层，core coupled=0）。
12. **下一步（R524 候选，按成本从低到高）。** (a) **零调用**：用本夹具的 `goldRanks` 把「多好的选择器才能复现 oracle 广度」定价（已给出 top-k 上界表），并给出所需 recall 门槛；(b) **极廉价付费**（约 22 次调用、CNY < 0.05）：**问题改写/扩展探针**——每题一次调用把问句改写成检索词，再走 R514 确定性排序，量金标会话 top-5 覆盖率是否从 10→19 级别显著上升（验证「类别词 vs 物名」假设）；(c) 若 (b) 成立 → 全 split 的「改写选择 + 会话抽取」配对臂（预算 CNY 3–5，1 天）；(d) 并行工程：静态分析清扫 24 条 code scanning（`diff.ts` 守卫内联 + 重压 bundle）、vitest 5 分组迁移（PR #4，待维护者批准）。
13. **产物与时间。** 预注册 `prereg/R523-longmemeval-oracle-breadth-pilot.md`；模块 `packages/microglia/src/eval/longmemeval-oracle-breadth-pilot.ts` 与 bin；测试 19 + 6；夹具 `eval/fixtures/longmemeval-oracle-breadth-r523.json`；记录 `eval/results/poc-longmemeval-oracle-breadth-r523.json`；工作流 `.github/workflows/memory-oracle-breadth-pilot.yml`；文档 `README.md` / `docs/BENCHMARKS.md` / `docs/USER-GUIDE.md` §75 / `eval/manifests/memory-lane-defaults.json`；图 `figures/r523-breadth.svg`、`figures/r523-outcome.svg`、`figures/r523-gantt.svg`。时间线（GMT+8）：08:55–09:01 分析 + 预注册 + 模块；09:02 19 项测试 100/100/100/100；09:03 bin + 夹具派生；09:04 工作流 + 推送 A；09:04:40–09:30:29 CI A 绿；09:30:42 派发付费探针；09:33:44 完成；09:35 记录入库 + 回放；09:37 bin/门禁测试；09:38–09:58 全量 `pnpm check` EXIT 0；09:58 推送 B；09:58:54–10:24:49 CI B 绿（25m55s）；10:25 起 docs 同步、issue 评论与收尾。
    **docs 同步：** 提交 `e91e5a83` → docs ci `53235597612` **success**（2027-01-02T02:25:31Z–02:25:49Z，18s）；读数评论 `8296780559`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8296780559）。

## R524 — 查询侧一次改写把 top-5 整题全覆从 4/22 抬到 15/22：瓶颈是词汇而非排序（expansion-viable）

**做了什么。** 预注册 `prereg/R524-longmemeval-query-expansion-pilot.md`（22 题、单因素：**只换查询词**，抽取/打包/读/判一律不跑，仪器是金标会话名次）测试 R523 留下的机制假设：「问句用类别词、会话写物名」导致词典排序抓不到金标会话，而模型在提问时能做一次廉价词汇桥接。新增模块 `longmemeval-query-expansion.ts`、bin（`--write` / `--check`）、27 项单元测试 + 5 项 bin 测试、记录 `eval/results/poc-longmemeval-query-expansion-r524.json`、工作流 `.github/workflows/memory-query-expansion-pilot.yml`。**本轮付费 CNY 0.0086**（22 次调用），累计约 **¥24.3404**。

1. **问题。** R523 把 88.0% 停住的瓶颈钉死在选择器：oracle 广度喂满即可救回 8/22，但 R514 词典排序在 top-5 只覆盖 69 条金标会话中的 30 条、整题全覆 4/22、R523 的 8 条救回题里只有 1 条全金标进 top-5；对照组里金标名次常年 30–35（`0977f2af` 32/12、`157a136e` 30/35、`gpt4_f2262a51` 31/32/34）。若失败是词汇性的，一次 per-question 改写就应显著抬升覆盖率；若失败是排序参数的，改写不会有净变化。本轮是这条分歧的最便宜判据（22 次调用，预算上限 30 次 / CNY 0.05）。
2. **设计与控制。** 每题一次 `deepseek-flash`（`thinking` off，160 token 上限），prompt 含问句与 `question_date`，要求 ≤20 条小写检索词、不含问句已有词；回复由评估器同一 tokenizer 解析、去问句 token、去重、截 24 条。**同一确定性排序器、同一 haystack** 下跑三条件：`base`（R514 `rankSessions` 原样，control，必须逐位复现 R523 夹具的 22 条 `goldRanks` —— 实录 22/22 复现）、`idf`（问句 token ∪ 扩展词，权重 `1 + ln((N+1)/(df+1))`，注册主条件）、`count`（同并集、权重 1）。指标按 k∈{1,2,3,5,8,10}：`goldAtK`（/69）、`fullCoverAtK`（整题金标全进 top-k，/22）、`recoveredCoverAtK`（限定 R523 的 8 条救回，/8）。
3. **付费实测。** 22 次调用（均 `off_peak`）、**CNY 0.0086**（USD 0.0012；prompt 2,731 / completion 1,354 token，无缓存）、`stop completed`、五条 verdict 全过（`ceilingRespected` / `planComplete` / `targetsMatched` / `promptsHashed` / `baseReproduces`）、`--check` 逐字节回放通过。模型每题产出 **17–24 个词**（合计 **465**，均值 21.1），其中 **210 个（均值 9.5/题）字面出现在金标会话里**——改写不是泛词（`bought`/`days`），而是真的触到了证据词汇，且逐题无零命中（4–16 个）。
4. **三条件对照（同一 haystack、同一排序器）。**

| 条件 | goldAtK 1/2/3/5/8/10（/69） | fullCoverAtK 1/2/3/5/8/10（/22） | recoveredCoverAtK 1/2/3/5/8/10（/8） |
|---|---|---|---|
| `base`（R514，control） | 10/19/22/30/41/43 | 0/1/1/4/6/7 | 0/0/0/1/2/2 |
| **`idf`（主条件）** | **19/36/46/61/65/65** | **0/7/8/15/18/18** | **0/2/2/6/7/7** |
| `count`（同并集不加权） | 16/32/43/62/64/65 | 0/5/6/16/18/19 | 0/0/0/6/7/7 |

   `idf` 在 k=1/2/3 领先（19/36/46 对 16/32/43），`count` 只在前 5/8/10 的一题上反超（16/18/19 对 15/18/18）→ **树形加权不是活性成分**，抬升来自扩展词本身；注册主条件写 idf 是因为罕见证据词应排在前列，但两条件合起来说明「加什么词」比「怎么加权」重要。
5. **判定与预测。** `idf.fullCoverAtK[5]=15 ≥ 10` 且 `idf.recoveredCoverAtK[5]=6 ≥ 5` → **`outcome = expansion-viable`**（top-10 为 18/22 与 7/8）。预注册 P1（control 复现）确认；P2（≥20/22 题 ≥8 词、均值 ≥10）确认（22/22、均值 21.1）；P3（`termsInGold` 均值 ≥1.0）确认（9.5）；P4（idf gold@5 ≥33 且 full@5 ≥5）确认（61、15）；**P5（门槛不达标）被证伪**——这正是本轮想要的分支；成本预测 0.01–0.04 被向下证伪（实测 0.0086，题均 CNY 0.00039）。
6. **逐题位移。** **12 题新进 top-5 整题全覆**（`0977f2af` 32,12→1,2；`157a136e` 30,35→1,2；`gpt4_1e4a8aec` 19,39→2,1；`gpt4_f2262a51` 31,32,34→1,5,2；`gpt4_59c863d7` 2,8,31,38→2,1,3,4；`gpt4_194be4b3` 16,6,2,18,13→5,1,3,4,2；`gpt4_ab202e7f` 1,2,6,28,8→3,1,4,5,2；`gpt4_d6585ce8` 32,3,6,4,1→5,4,3,2,1；`a1cc6108` 2,16→1,2；`eeda8a6d` 14,7→2,1；`gpt4_4929293b` 16,22→1,3；`e3038f8c` 1,6,2,7→3,4,2,5），**1 题被翻出**（`gpt4_d12ceb0e` 2,3,4→11,3,4），净 +11。两题仍未进 top-5 的救回题：`ba358f49`（1,30→1,18）、`gpt4_731e37d7`（7,10,22,1→6,2,4,1）；`gpt4_8279ba03`（"a smoker"）33→20 是机制上界（模型猜不到事实，只能靠类别词碰运气）；`gpt4_e061b84f` 27→34 是最深退化。
7. **对「记忆负效应」的含义（第十一条量化线索）。** **选择器失败是语义/词汇性的，不是排序参数性的**：同一 haystack、同一确定性排序器，仅追加一次 160-token 的查询改写调用（题均 CNY 0.00039，约为 R500 单题成本 2.9952 的 0.013%），top-5 金标会话覆盖 30/69→**61/69**、整题全覆 4→**15/22**、R523 救回题全覆 1→**6/8**。对照 R523 的教训（top-10 全量词典也只到 43/69），**「在提问时花 200 token 猜词」比「离线堆更大的检索预算」便宜两个数量级且有效**。这条同时修正了 R517/R518/R519 的框架：之前把负效应归给「压缩/写侧/读门」，实际上**选择词表**才是那道墙。
8. **质量与 CI。** 本地 `pnpm check` **EXIT 0**（**686 测试文件、13,086 通过 / 3 skipped**；四维覆盖 **99.92 / 99.71 / 99.96 / 99.92**）；新模块 **100/100/100/100**（27 项），bin 5 项（`--write`/`--check` 往返、回放已提交记录并断言 base 行 `10/19/22/30/41/43, full-cover@5 4/22, recovered-cover@5 1/8` 与 `expansion-viable`、缺 corpus/假 corpus、缺记录/篡改、畸形 item）；`prereg`、`readme-layers`、`memory-lane-defaults`、`check-chain` 通过；耦合账本 **515 modules / 214,691 lines**（eval **366 / 172,801**、protocol 7,938、core coupled=0）；`check-workflows.py` 全过。提交 A `7d18b50f`（预注册 + 模块/bin/测试 + 工作流 + README 层表 + 耦合账本）→ CI `53240952324` **success**（2027-01-02T03:17:15Z–03:42:50Z，25m35s）；付费探针 `memory-query-expansion-pilot` run `53243642790` **success**（03:43:05Z–03:44:15Z，1m10s，artifact `memory-query-expansion-probe` 7,833 B 已下载并本地回放通过）；提交 B `3b0d07bc`（记录 + bin 回放用例 + `ci.yml` 回放接线 + README/BENCHMARKS/USER-GUIDE/manifest 文档）→ CI `53243996632` **success**（2027-01-02T03:46:35Z–04:07:40Z，21m05s）。
9. **巡检。** 两仓：`microglia` 开放 issue **#1**、开放 dependabot PR **#4–#8**（vitest 组、tsx、hono、@hono/node-server、@types/node）五个 run 现均 **success**，仍等维护者 approving review（`master-protection`）；open code scanning **24**（17× `js/polynomial-redos`、1× `js/redos`、4× `js/prototype-polluting-assignment`、2× `py/clear-text-logging-sensitive-data`，热点 `protocol/guard.ts` 3、`eval/sota.ts` 3、`protocol/diff.ts` 2、`eval/evidence-link-gate.ts` 2、`eval/judge.ts` 2、`eval/assertion.ts` 2）、dependabot alerts 14、secret scanning **0**；`microglia-docs` 无开放 issue/PR。新工作流沿用「双天花板 + off-peak + 回放」三段式，`permissions: contents: read`。
10. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；PAT/API Key 未入库；产品侧零改动（新模块只在 eval 层，core coupled=0）。
11. **下一步（R525，按成本从低到高）。** (a) **零调用**：用本记录把「改写选择 + top-k 会话抽取」在全 500 题 split 上的成本/收益定价——改写 500 次约 CNY 0.20（题均 0.00039 × 500），top-k 抽取按 R514 已有定价表（k=5 约 CNY 6 臂上限内），并给出配对臂的注册门槛（净增 ≥ +1.5 pp 即 8 题）与「改写选错」的失败面；(b) **付费配对臂**（预算 CNY 3–5，1 天）：对 500 题跑「改写选择 + top-k 抽取」，与 R500 48k 基线在同一 judge 下配对比较，登记 `fullCoverAtK` 与任务准确率两套读数；(c) 若配对臂净增过门 → 产品面提案把「查询改写」放进 cortex 的会话级检索入口（先 eval 后产品）；(d) 并行工程：静态分析清扫 24 条 code scanning（`protocol/diff.ts` 守卫内联 + 重压 browser bundle 78,750 B 上限、`protocol/guard.ts`、`eval/sota.ts`、`eval/judge.ts`、`eval/assertion.ts`）、vitest 5 分组迁移（PR #4，待维护者批准）。
12. **产物与时间。** 预注册 `prereg/R524-longmemeval-query-expansion-pilot.md`；模块 `packages/microglia/src/eval/longmemeval-query-expansion.ts` 与 bin `eval/bin/longmemeval-query-expansion.ts`；测试 27 + 5；记录 `eval/results/poc-longmemeval-query-expansion-r524.json`；工作流 `.github/workflows/memory-query-expansion-pilot.yml`；文档 `README.md` / `docs/BENCHMARKS.md` / `docs/USER-GUIDE.md` §76 / `eval/manifests/memory-lane-defaults.json`；图 `figures/r524-conditions.svg`、`figures/r524-shift.svg`、`figures/r524-gantt.svg`。时间线（GMT+8）：10:35–11:12 零调用分析（全 haystack 复现 R514 排序 22/22 + idf/qstop 变体）；11:12–11:17 预注册 + 模块 + 27 项测试 100/100/100/100 + bin + 工作流；11:14–11:35 全量 `pnpm check` EXIT 0；11:17:15–11:42:50 CI A 绿（25m35s）；11:43:05–11:44:15 付费探针（22 调用、CNY 0.0086）；11:44–11:46 记录入库 + 回放 + 5 项 bin 测试；11:46:35 推送 B；11:47 生成图像；12:07:40 CI B 绿（21m05s）；12:08 起 docs 同步、issue 评论与收尾。
    **docs 同步：** 提交 `4952189f` → docs ci `53246196442` **success**（2027-01-02T04:08:34Z–04:08:51Z，17s）；读数评论 `8298485664`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8298485664）。

## R525 — 改写选择器在 500 题上按 CNY 6 天花板定价：top-2 覆盖 8/8 救回（selector-dispatch）

**做了什么。** 预注册 `prereg/R525-longmemeval-rewrite-selector.md`（500 题全 split、单次改写 + 同一确定性排序器、仪器是答案会话/证据会话名次与 R505 常数 plan 价），新增模块 `longmemeval-rewrite-selector.ts`、bin（`--write` / `--check`）、21 项模块测试 + 5 项 bin 测试、记录 `eval/results/poc-longmemeval-rewrite-selector-r525.json`、工作流 `.github/workflows/memory-rewrite-selector-priced.yml`。**本轮付费 CNY 0.1973**（500 次调用，USD 0.0274），累计约 **¥24.5377**。

1. **问题。** R524 在 22 题上证明一次查询改写能把 top-5 整题全覆从 4/22 抬到 15/22（CNY 0.0086，`expansion-viable`），并指明下一步是「把改写选择器放到 500 题上按 R514 的 CNY 6 臂上限定价」。R514 退役的是 **词典** 选择器：CNY 6 内只够 top-1，词典排序的 top-1 只覆盖 6/8 救回（门槛 8）。本轮只改查询词，不改抽取/打包/读/判，问的是「改写把证据送进买得起的 top-k 了吗」。
2. **设计与控制。** 每题 1 次 `deepseek-flash`（`thinking` off、160 token 上限、R524 prompt 与解析器原样）；双天花板 **550 次 / CNY 1.00**，每次调用前查峰值最坏界；记录存每条回复原文，回放从回复 + 发布 split + R493 locus 夹具 + R514 选择性索引夹具重建全部派生字段并拒一字节漂移。两条件：`base`（R514 `rankSessions` 原样，control，必须逐题复现 R514 夹具的 `ansRank`/`tokRank` 500/500）与 `idf`（问句 token ∪ 扩展词，权重 `1 + ln((N+1)/(df+1))`，主条件）。
3. **付费实测。** 500 次调用（全 `off_peak`）、**CNY 0.1973**（USD 0.0274；prompt 64,114 / completion 29,656，均值 128.2/59.3）、`stop completed`、`base` 复现 R514 全部 500 行（base `ansRecall` 367/409/428/454，与 R514 topK 表逐位一致）；改写产出 **10,268 词**（均值 20.5/题，min 9、max 24；**500/500 题 ≥8 词、499/500 题 ≥10 词**、零空回复）。
4. **定价表（同一 haystack、同一排序器；plan = 实测改写费 + R505 常数提取费；anchor = R506 单价 0.003593/次）。**

| k | 改写/提取调用 | plan CNY | anchor CNY | 装得下 CNY 6 | ansRecall（base） | tokRecall（base） | 22 miss 覆盖 | 8 救回覆盖 | 投影 pp | 过门槛 |
|---:|---:|---:|---:|:---:|---:|---:|---:|---:|---:|:---:|
| 1 | 500 / 500 | 2.6628 | 1.9938 | 是 | **422**（367） | 323（301） | 19 | 7 | 1.40 | 否 |
| 2 | 500 / 1,000 | **5.1727** | 3.7903 | 是 | **471**（409） | 352（341） | 21 | **8** | **1.60** | **是** |
| 3 | 500 / 1,500 | 7.7265 | 5.5868 | 否 | 481（428） | 363（354） | 21 | 8 | 1.60 | 是 |
| 5 | 500 / 2,500 | 12.7616 | 9.1798 | 否 | 492（454） | 365（362） | 21 | 8 | 1.60 | 是 |

5. **判定与预测。** k=2 同时满足「装得下 CNY 6（5.1727）」与「覆盖 8/8 救回」→ **`outcome = selector-dispatch`**（`dispatchRecommended=true`、`gateK=2`）。预注册 P1–P6 **全部确认**：control 500/500 复现；≥450/500 题 ≥8 词（实录 500/500）；`idf.ansRecall@1=422 ≥ 400`；救回 @1=7、@2=8；门槛达成；成本 0.15–0.35 区间内（0.1973）。
6. **实现偏差与修正（零新调用）。** 首版判定只把「第一个装得下的 k（top-1，7/8）」拿去对门槛，读出 `selector-revise`；而预注册规则是 **存在量词**（存在某个 ≤CNY 6 的 k 覆盖 8/8）。已把模块改为在装得下的行里取 `recoveredCovered` 最大者（并列取更小的 k），并用存储回复重放：**除 verdict 外，记录每个 item、每个 grid 单元、总计与 provenance 与 artifact 逐字节一致**（`items/grid/totals identical: true`），预注册末尾附 Amendment 说明，零新调用重建记录。
7. **逐题位移与机制。** `ansRecall` 367→422（+55，84.4%）、409→471（+62，94.2%）、428→481、454→492（98.4%）；k=1 有 92 题被抬进、37 题被挤出（净 +55），k=5 只有 43 抬进 / 5 挤出。22 条 coverage miss 的答案会话：词典 top-5 命中 14/22 → 改写 top-1 命中 **19/22**、top-2 命中 21/22。唯一在 top-1 掉队的救回题是 `e3038f8c`（答案会话排第 2），因此 `gateK=2`。成本占比：k=2 的 plan 总价 CNY 5.1727 仅占现役 48k 臂在 500 题上读取总价（500 × 2.9952 ≈ CNY 1,497.6）的 0.35%，成本大头在「读」而不在「选」。
8. **对「记忆负效应」的含义（第十二条量化线索）。** 记忆的负效应此前被归因于「写侧压缩 / 读门 / 排序参数」，R524/R525 连续两轮把墙钉在 **查询词表**：同一 haystack、同一确定性排序器，仅把问句换成 20 个廉价词（每 500 题 CNY 0.1973，题均 0.00039），答案会话进 top-1 的比例从 73.4% 提到 84.4%、进 top-2 从 81.8% 提到 94.2%。这说明**「记忆取回来没用」很多时候是取回来的时候没带对词**，而不是记忆本身写坏了；也给出可部署顺序：先修查询（便宜两个数量级），再谈重建索引。
9. **质量与 CI。** 本地 `pnpm check` **EXIT 0**（**688 测试文件、13,110 通过 / 3 skipped**；四维覆盖 **99.92 / 99.71 / 99.96 / 99.92**）；新模块 **100/100/100/100**（21 项），bin 5 项（`--write`/`--check` 往返、缺/假 corpus、缺记录/篡改、畸形夹具、已提交记录回放断言 `top-2 ... CNY 5.1727`、`ansRecall 471 (94.2%) vs base 409`、`decision: selector-dispatch`）；`prereg` 197/197、`readme-layers`、`memory-lane-defaults`、耦合账本 **516 modules / 215,332 lines**（eval 367 / 173,442，core coupled=0）全过。提交 A `f09519e9` → CI `53248516068` **红灯（耦合账本未刷新，step 52）**；提交 A2 `d8a999d7`（仅耦合账本）→ CI `53250291347` **success**（04:48:59Z–05:11:13Z，22m14s）；付费运行 `memory-rewrite-selector-priced` run `53252550546` **success**（05:11:38Z–05:20:33Z，8m55s，artifact `memory-rewrite-selector-record` 127.9 KB）；提交 B `827b1704`（记录 + 判定修正 + 回放接线 + 文档）→ CI `53253859668` **success**（2027-01-02T05:24:30Z–05:52:49Z，28m19s）。
10. **巡检。** 两仓：`microglia` 开放 issue **#1**、开放 dependabot PR **#4–#8**（5 个 check 全绿、等维护者 approving review）、open code scanning **24**（未变）、secret scanning 0；`microglia-docs` 无开放 issue/PR。
11. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；PAT/API Key 未入库；产品侧零改动（新模块只在 eval 层，core coupled=0）。
12. **下一步（R526，按成本从低到高）。** (a) 付费配对臂（**CNY 2.7–5.2**，预算 CNY 6 上限，1 天）：500 题「改写选择 + top-2 抽取」接现役读/判 stack，与 R500 48k 基线（440/500=88.0%）同 judge 配对，主读数净增（门槛 ≥ +1.5 pp 即 8 题）与 `fullCoverAtK`/`ansRecall` 两套仪器；(b) 若配对臂过门 → 产品面 eval-first 提案：把查询改写接进 cortex 的会话检索入口（一次 flash 调用、160 token 上限、缓存可命中）；(c) 并行工程：静态分析清扫 24 条 code scanning（`protocol/diff.ts`、`eval/evidence-link-gate.ts`、`eval/sota.ts`、`eval/judge.ts`、`eval/assertion.ts`、`protocol/guard.ts` 等 redos/原型污染 + browser bundle 预算）、vitest 5 分组迁移 PR #4。时间线见 `figures/r525-gantt.svg`。13:52:49 CI B 绿（28m19s）；13:53 起 docs 同步、issue 评论与收尾。
    **docs 同步：** 提交 `f4f2e0ca` → docs ci `53256707325` **success**（2027-01-02T05:53:36Z–05:53:52Z，16s）；读数评论 `8300234665`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8300234665）。

## R526 — 改写选 top-2 会话再抽取成笔记：配对准确率 302/500 对 48k 臂 440/500（retire）

**做了什么。** 预注册 `prereg/R526-longmemeval-rewrite-arm.md`（500 题全 split、每题 1 次改写 + top-2 两次抽取 + 1 次答题 + 1 次官方 judge、双侧精确 McNemar 对 staged R500 48k 记录、门槛净增 ≥ +1.5 pp 且 `net ≥ 8` 且 `p < 0.05`），新增模块 `longmemeval-rewrite-arm.ts`、bin（`--write` / `--check`）、29 项模块测试 + 4 项 bin 测试、记录 `eval/results/poc-longmemeval-rewrite-arm-r526.json`、工作流 `.github/workflows/memory-rewrite-arm-paired.yml`。**本轮付费 CNY 2.5193**（2,500 次调用，USD 0.3499），另有首次因计量 bug 作废的付费运行 run `53263072661`（真实花费 ≤ CNY 9.00 上限、约 ¥5.4–9.0，记录中 21.7483 为并发重复计数伪值不计入）；**已确认累计 ¥27.0570**（计入作废运行上限则 ≤ ¥36.0570）。

1. **问题。** R525 用 CNY 0.1973 把改写选择器的 top-2 会话召回抬到 471/500（94.2%）并覆盖 8/8 救回，授权买 500 题配对准确率臂。本轮问的是：**把 top-2 选中的会话按 R506 契约抽取成笔记、写进新 cortex store、读侧保持现役 48k 臂完全不变（stemming、48 hits、48,000 chars、memory-only pack、plain answer）之后，最终准确率能不能超过 R500 48k 臂的 440/500？**
2. **设计与控制。** 每题 5 次 `deepseek-flash` 调用：改写（R524 prompt，160 token，thinking off）→ `idf` 排序取 **top-2** 会话（R525 同公式）→ 每个会话 1 次抽取（R506 `buildSessionExtractPrompt`，320 token，thinking off；`extractNoteItems` 写 notes 入新 `EmbeddedMemory`）→ 现役 48k 读侧答题（4,096 token）→ 移植官方 judge（512 token，thinking off）。天花板 **3,000 次 / CNY 9.00**，并发 4，每次调用前按峰值最坏界预留；记录逐条存回复原文，回放从回复 + 发布 split + R493 locus + R514 夹具 + 提交的 R500 48k 基线重建全部字段并逐字节比对。基线是已提交的 R500 48k 记录（`poc-memory-lane-full-lme-window-budget48k-r500`，440/500 = 88.0%，CNY 2.9952，999 次调用，sha256 `e967aacd…`），按 R503 同样方式 staged；配对用精确双侧 McNemar + Wilson 区间。
3. **付费实测（有效重跑 run `53267199146`，全 `off_peak`）。** 2,500 次调用（500 改写 + 1,000 抽取 + 500 答题 + 500 judge），`stop completed`，**CNY 2.5193**（USD 0.3499；prompt 3,801,663 / cached 2,935,017 = 77.2% / completion 351,913；均值 1,520.7 prompt、140.8 completion / call），**302/500 = 60.4%**；500/500 改写解析出词（10,268 词，均值 20.5），500/500 答题解析、500/500 judged（0 parse failure，基线 1 个），1,000 次抽取写 **8,453 条 notes**（均值 16.9，空抽取 22 = 2.2%），渲染 packs 共 **312,366 chars（均值 625 chars/题）**。对照 R500 基线：调用 999 → 2,500、prompt 5,392,581 → 3,801,663、cached 占比 63.8% → 77.2%、completion 188,303 → 351,913；账单 2.9952 → 2.5193（**-15.9%**），但每正确题成本 0.00681 → 0.00834（**+22.5%**），便宜 16% 换来少对 138 题。
4. **配对结果（staged R500 48k 基线 → R526）。**

| 读数 | 数值 |
|---|---:|
| pairs / both right / both wrong | 500 / 290 / 48 |
| gains / losses / net | **12 / 150 / -138** |
| 准确率 基线 → 处理 | 440/500 = 88.0% → **302/500 = 60.4%** |
| delta | **-27.6 pp**（Wilson 95% CI -29.62..-24.30 pp） |
| discordance / exact McNemar p | 0.324 / **0** |
| 选择仪器（同一次运行） | `ansRecall` 459/500，`tokRecall` 349/500，22 条 coverage miss 覆盖 20，8/8 救回全盖 |
| 花费 / 调用 | CNY 2.5193 / 2,500，上限 CNY 9.00 / 3,000，全 off-peak |
| gates / verdict | 除 `deltaGateOk` 外全 true；**`retire`** |

5. **逐类型配对（基线 → 处理）。** 单会话助手类崩得最狠：**single-session-assistant 56/56 = 100.0% → 12/56 = 21.4%（-78.6 pp，44 条损失）**；multi-session 98/133 = 73.7% → 63/133 = 47.4%（-26.3 pp，7 得 42 失）；temporal-reasoning 116/133 = 87.2% → 87/133 = 65.4%（-21.8 pp，5 得 34 失）；knowledge-update 75/78 = 96.2% → 63/78 = 80.8%（0 得 12 失）；single-session-user 68/70 = 97.1% → 59/70 = 84.3%（0 得 9 失）；single-session-preference 27/30 = 90.0% → 18/30 = 60.0%（0 得 9 失）。收益只出现在 multi-session（7）与 temporal-reasoning（5），其余四类零收益。
6. **预测与判定。** **P1 成立**：500/500 改写解析出词、`ansRecall@2 = 459 ≥ 440`（与 R525 的 471 同量级；两次运行都有约 1/3 题 top-2 未含金标会话，选择器本身不是本轮崩溃点）。**P2 成立**：notes 8,453 ≥ 2,000，空抽取 2.2% < 10%。**P3 低侧被证伪**：实测 CNY 2.5193 低于预测下界 3.00（高缓存命中 77.2%）。**P4 被证伪**：delta -27.6 pp 远低于 +1.5 pp 门槛、p = 0 → **`outcome = retire`**。**P5 被证伪**：损失并非集中在 multi-session / temporal-reasoning，最大损失类是 single-session-assistant（44/150），损失铺满全部六类。
7. **实现偏差与修正（计量 bug，一次作废付费运行 + 一次重跑）。** 首次付费 run `53263072661` 也跑完 500 题、读出 299/500，但它的逐调用 usage 是用共享客户端累加器的前后差值 `turnOf(before, after)` 算的：并发 4 时一个调用的 `after` 快照会包含等待期间其他并发调用完成的 token，把这些 token 重复计进本调用，于是记录的账单虚高到 CNY 21.7483、`ceilingRespected` 假失败，尽管门禁本身每次都用真实 `client.usage` 预留最坏界、真实花费一直在 CNY 9.00 内。修复：每个 turn 直接用该回复自带的 `promptTokens/cachedTokens/completionTokens` 计费，不再对共享累加器做差；新增并发回归测试（3 题并发、每个回复延迟 20 ms 越过下一个请求，断言 15 个 turn 的 usage 总计恰为 15×120 prompt / 15×30 completion、每 turn 逐字段精确）。预注册在重跑前附 Amendment 说明首次记录作废、门禁与阈值不变；重跑记录干净回放通过，首次记录不提交。
8. **机制：负效应来自写侧压缩，不是选择。** 选择仪器在同一次运行仍覆盖 20/22 coverage miss 与 8/8 救回（`ansRecall` 459/500），但被选中的 top-2 会话原文均值 **27,703 chars** 经 R506 抽取 + cortex 打包后只剩 **625 chars/题**（选中文本的约 2.3%，48,000 字符读侧预算只用了 1.3%），信息压缩约百倍；single-session-assistant 的 44 条损失说明 **R506 抽取契约是「用户事实中心」的，助手说过/推荐过的内容在笔记里大量丢失**（该类基线 56/56 全对，处理只剩 12/56）。这给「记忆负效应」一个干净的量化归因：**排序把证据送进来之后，写侧契约把证据压缩掉了**；不是查询改写、不是 top-k 选择、不是读侧参数。
9. **质量与 CI。** 本地 `pnpm check` **EXIT 0**（**690 测试文件、13,146 通过 / 3 skipped**；四维覆盖 **99.92 / 99.71 / 99.96 / 99.92**）；新模块 **100/100/100/100**（29 项），bin 4 项（`--write`/`--check` 往返、缺/假 corpus、缺记录、畸形 staged baseline，及已提交记录回放断言 `correct=302 accuracy=0.6040`、`cny=2.5193`、`outcome=retire`）；`prereg` 198/198、`readme-layers`、`memory-lane-defaults`、耦合账本 **517 modules / 216,310 lines**（core coupled=0）全过。提交 A `b50d6655`（模块、bin、测试、prereg、工作流、README 层表、耦合账本）→ CI `53260529917` **success**（2027-01-02T06:31:21Z–06:56:09Z，24m48s）；首次付费 `53263072661` 作废（06:56:43Z–07:10:16Z，13m33s）；计量修复提交 F `e7e4b858` → CI `53264925820` **success**（07:15:03Z–07:37:24Z，22m21s）；有效重跑 `53267199146` **success**（07:37:45Z–07:49:56Z，12m11s）；提交 B `eccbcd46`（记录、文档、CI 回放、已提交记录测试）→ CI `53268804585` **success**（07:54:04Z–08:14:56Z，20m52s）。
10. **巡检。** 两仓：`microglia` 开放 issue **#1**、开放 dependabot PR **#4–#8**（5 个 check 全绿、等维护者 approving review）、open code scanning **24**（未变，下一轮并行清扫）、secret scanning 0；`microglia-docs` 无开放 issue/PR。
11. **未做。** 未发布 npm 包、未做 P4/R481；版本 1.0.0、`release.yml` 未动；PAT/API Key 未入库；产品侧零改动（新模块只在 eval 层，core coupled=0）。
12. **下一步（R527，按成本从低到高）。** (a) **零调用**：用 R526 记录与 R500 48k 记录分解 150 条损失——按选中会话是否含金标、按回答所需证据是 user 事实还是 assistant 陈述、按所选会话原文若逐字入 48k 预算是否装得下（top-2 原文均值 27,703 chars、max 60,007 chars）评估「只选不压」的收益上界；(b) **选择保留原文 + 不改抽取契约** 或 **保留 assistant 陈述的新抽取契约** 两条候选，先零调用影子定价（读侧 token 预算 CNY 6 内），再按配对臂注册门槛买最便宜的一条；(c) 若「只选不压」仍过不了门，写出该分支的终止判据并把预算转回 48k 臂的读侧/查询侧；(d) 并行工程：静态分析清扫 24 条 code scanning（`protocol/diff.ts`、`eval/evidence-link-gate.ts`、`eval/sota.ts`、`eval/judge.ts`、`eval/assertion.ts`、`protocol/guard.ts` 等 redos/原型污染 + browser bundle 78,750 B 预算）、vitest 5 分组迁移 PR #4。时间线见 `figures/r526-gantt.svg`。
    **docs 同步：** 提交 `d746aab9` → docs ci `53271476745` **success**（2027-01-02T08:20:25Z–08:20:39Z，14s）；读数评论 `8302624414`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8302624414）。

## R527 — 零调用损失解剖与写侧出口影子：R526 的 150 条配对损失拆成四类，只选不压仍少 55 个全词覆盖题，assistant 上界 419 < 448，两个写侧出口退役（CNY 0）

**做了什么。** 预注册 `prereg/R527-longmemeval-rewrite-anatomy.md`（500 题全 split、零调用、四类损失漏斗、压缩率、top-2 分支 oracle、verbatim 影子覆盖门禁与 assistant 证据上界）；新增模块 `longmemeval-rewrite-anatomy.ts`、bin（`--derive` / `--write` / `--check`）、16 项模块测试（100/100/100/100）+ 4 项 bin 测试、500 行派生夹具 `eval/fixtures/longmemeval-rewrite-anatomy-r527.json`（235,346 B）、记录 `eval/results/poc-longmemeval-rewrite-anatomy-r527.json`、CI 回放行。**本轮付费 CNY 0（0 次调用）**；已确认累计 **¥27.0570**（计入 R526 作废运行上限则 ≤ ¥36.0570）。

1. **问题。** R526 把改写选中的 top-2 会话按 R506 契约抽成笔记后，配对准确率只有 302/500 = 60.4%，比 R500 48k 臂的 440/500 = 88.0% 低 27.6 pp（12 gains / 150 losses）。本轮零调用回答三个问题：**(a) 这 150 条损失各卡在漏斗哪一层？(b) 只选不压、把 top-2 选中会话原文逐字塞进同一 48k 读侧预算，能不能补回全词覆盖？(c) 若写侧改为保留 assistant 陈述，理论上界能否过 448 门槛？**
2. **零调用证据管线。** 从已提交 R526 记录、R500 48k 记录、R493 `longmemeval-fact-locus` 与发布 split 派生 500 行夹具；每行用真实离线 cortex 管线重放 top-2 选中会话的 verbatim window pack（同 `CORTEX_WINDOW_CHARS` 预算），对 150 条配对损失按 `selection-miss`（金标不在 top-2）→ `no-raw-token`（原文无金标答案 token）→ `write-dropped`（原文有但 notes pack 无）→ `reader-miss`（pack 覆盖但读者答错）四类归因；verbatim 与 assistant 上界均作影子定价与门禁判定，**0 次模型调用**。
3. **150 条损失的四类漏斗。**

| 损失层 | 题数 |
|---|---:|
| `selection-miss`（金标会话不在 top-2） | 23 |
| `write-dropped`（原文有、notes pack 无） | 56 |
| `no-raw-token`（原文片段缺金标 token） | 29 |
| `reader-miss`（pack 覆盖但读者答错） | 42 |
| 合计 | **150** |

gold-selected 127/150；角色构成 assistant-only 33 / user-only 5 / both 60 / none 29；按题型损失：single-session-assistant 44、multi-session 42、temporal-reasoning 34、knowledge-update 12、single-session-preference 9、single-session-user 9。**写侧压缩是最大单层（56 条）**，但读者漏答（42）与选择/原文缺词（52）合计仍占近三分之二。
4. **压缩与分支天花板。** top-2 选中会话原文均值 **28,851.72 chars**；R526 notes pack 均值 **624.73 chars（2.17%）**；现役 48k 基线 pack 均值 46,262.65 chars；verbatim 重放 pack 均值 **23,643.97 chars（81.95%，相对原文压缩省 18.05%）**。top-2 分支 oracle **470/500**，unfixable 30（其中基线本就答对 23、答错 7）。
5. **verbatim 影子覆盖率 vs 基线（500 题）。**

| 臂 | full | partial | none |
|---|---:|---:|---:|
| 基线 48k | 282 | 133 | 85 |
| R526 notes | 146 | 135 | 219 |
| verbatim 影子 | 227 | 163 | 110 |

**net full = -55**（对门禁 +8 远未达到）；同题配对：基线答对组 better 4 / equal 310 / worse 126（full 262→213），基线答错组 better 3 / equal 40 / worse 17（full 20→14）。只选不压仍比 48k 臂少 55 个全词覆盖题——**top-2 硬截断本身吞掉了部分原 48k 覆盖**。
6. **assistant 证据上界与影子价格。** 168 条错误选中题中带 assistant 证据 117（带任一证据 123）；把 117 全算作救回，**best case 419**，仍低于 R526 继承的 claim gate **448**（gap 29）。verbatim 影子价格：1,500 次调用、3,144,575 prompt tokens、150,000 completion tokens、USD 0.5617、CNY 4.0441（已定价，未购买）。
7. **门禁与判定。** gates：`lossFunnelComplete=true`、`ceilingConsistent=true`、`verbatimNetFullOk=false`、`verbatimCharsOk=true`、`verbatimQualifies=false`、`assistantCeilingOk=false`、`assistantQualifies=false`；**`outcome = retire-both`**——只选不压的 verbatim 出口与保留 assistant 陈述的抽取出口同时退役，不买任何付费臂。
8. **机制与记忆负效应。** R527 把 R526 的 27.6 pp 损失定量拆成：写侧抽取压缩（notes pack 仅原文 2.17%）是最大单层，但**并非唯一层**；只选不压仍 -55 full coverage，assistant 完美抽取上限 419 < 448，说明在该 top-2 分支上**换写侧出口无法超过 R500 48k 88.0%**，前沿仍是 R500 48k（CNY 2.9952，999 次调用），其 60 条残差（19 comprehension / 22 coverage / 19 excluded）才是下一杠杆。
9. **预注册预测核对（P1–P5 全部成立）。** P1 四类损失落带成立；P2 assistant-bearing ≥64 → 93、assistant-only ≥20 → 33 成立；P3 verbatim full 比 baseline 低 ≥8 → -55 成立；P4 best case < 448 by ≥10 → 419（gap 29）成立；P5 `retire-both` 且影子价 CNY 3.50–4.50 → 4.0441 成立。
10. **质量、CI 与并行静态分析清扫。** 提交 A `4739d27b8797d9b2584b234762038fd59f263fc3`（模块、bin、两套测试、prereg、夹具、记录、README 层表、耦合账本）→ CI `53274274601`（success（2027-01-02T08:47:51Z–09:19:16Z，31m25s））；提交 B（24 条 code scanning 告警清零——`protocol/guard.ts`/`sql/sql-guard.ts`/`sql/value-samples.ts`/`protocol/diff.ts`/`eval/evidence-link-gate.ts`/`eval/assertion.ts`/`eval/frontier.ts`/`eval/judge.ts`/`eval/sota.ts`/4 个 locomo-validity marker 正则改线性扫描、2 个 Python 工具日志脱敏，bundle core 预算 78,750→80,000 / 26,600→27,000 并写明理由）→ CI `success（2027-01-02T09:27:30Z–09:51:48Z，24m18s）`；本地 `pnpm check` **EXIT 0**（692 测试文件、13,175 通过 / 3 skipped；四维覆盖 99.92/99.71/99.96/99.92；R527 新模块 100/100/100/100（16 项）+ bin 4 项；耦合账本 518 modules / 217,594 lines（core coupled=0））。
11. **巡检与未做。** 两仓：`microglia` 开放 issue #1、开放 dependabot PR #4–#8（5 个 check 状态待回填）、open code scanning 0（清扫前 24；提交 B 后 CodeQL 复扫全部关闭，push-on-master run 53278384834 success 2027-01-02T09:33:59Z）（清扫前 24，提交 B 后复扫）、secret scanning 0；`microglia-docs` 无开放 issue/PR。未发布 npm 包、未做 R481/P4；版本 1.0.0、`release.yml` 未动；PAT/API Key 未入库；产品侧零改动（新模块只在 eval 层，core coupled=0）。
12. **下一步（R528，零调用优先）。** 前沿仍是 R500 48k 88.0%：用 R527 已定位的 60 条残差（19 comprehension / 22 coverage / 19 excluded）做读侧/检索侧零调用影子消融——question-aware 会话选择替代 top-2 硬截断、会话窗口 packing 排序/保留更多原文、或对 48k 臂 residual 的 targeted 改进；先影子定价，过门才买最便宜付费臂。时间线见 `figures/r527-gantt.svg`，解剖图见 `figures/r527-anatomy.svg`。
**docs 同步：** 提交 `418872a4` → docs ci `53280980831` **success**（2027-01-02T09:52:50Z–09:53:05Z，15s）；读数评论 `8304174430`（https://github.com/AgentiX-E/microglia/issues/1#issuecomment-8304174430）。
