# SOTA 关键路径（R470 重排，R471 更新 P2 结论，R472 澄清 P1b 的依赖方向）

**写于 2026-12-29 00:50 GMT+8，Lambertyan；R471 更新于 2026-12-29 07:40 GMT+8；R472 澄清于 2026-12-29 08:54 GMT+8。**

> **R471 更新一句话：** P2 的零调用部分已完成并回答——伤害由**未佐证的条目**主导而非剂量；胜者是
> **entry 级佐证门**（`votes >= 1`），而它已经是产品默认（`minEvidence = 1`）。证据见
> `eval/results/poc-alfworld-negative-effect-r471.json` 与本文 §5。因此 P2 不再是「待开始」的 0.5–1 天
> 项目：**没有新的可付费确认候选被预注册**，剩余路径是 P1（npm 凭据，15 分钟，¥0）→ P1b（宿主侧去 pin，
> ≤1 小时，¥0）→ P4（外部 1–2 周，¥0）；P3（≤¥5.40）与 P1 **并行**，不依赖 npm 产物。新钱上限不变
> （≤ ¥9.40，其中 P3 5.40 + 条件性 P2b 4）。
>
> **R472 澄清（依赖方向）：** P1b 不是「microglia 的测评依赖 nl2charts」。它是 **nl2charts 消费方去 pin**：
> nl2charts 仓的 `ci.yml` / `release.yml` / `microglia-live.yml` 目前 `git clone` microglia 并 checkout
> `f6688c22`（R469）后 `pnpm build`，因为 npm 上没有 0.3.0；P1b 是把这段换成
> `@agentix-e/microglia@0.3.0`，所以它**定义性地**依赖 P1（没有 P1 就没有可换的包）。宿主侧测评夹具
> （`test/fixtures/microglia/*` 与 `eval/bird/microglia-live.ts`，P3 的 `semantic` slice 走同一条链路）
> 也住在 nl2charts 仓内，方向是 **nl2charts(eval) → microglia(pinned source)**，不依赖 P1；microglia 本仓
> 的 `eval/` 没有对 nl2charts 源码的构建期依赖（只有 `domainPack: 'nl2charts'` 的 pack 配置）。详见 §2.1。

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
- **重排后的顺序（箭头是硬前置：P1 → P1b、P1 → P4；P3 与 P1 并行）：**
  1. **P0 发布就绪（本轮 R470，¥0，~1.5 小时墙钟）**：许可证、包 README、清单元数据、发布
     契约门、`release.yml`（缺省 dry-run）、CI 接线、测试、四份外部文档与两仓文档。
  2. **P1 真正发布（阻塞于 npm 凭据；凭据到位后 15 分钟，¥0）**：`release.yml` 以
     `dry_run=false` + `confirm=publish-0.3.0` 派发 → npm 上三包 → 打 tag → 关 issue #1；
     之后才是 P1b（nl2charts 消费方去 pin，宿主侧 ≤1 小时，¥0）。
  3. **P2 记忆负效果量化 —— 零调用部分 R471 已完成（¥0，约 80 分钟墙钟，含一次 CI 修复；数据到记录 9 分钟）**：这是用户反复指出的核心问题
     ——「记忆的东西和使用记忆的方式不正确导致负效果」。R471 用已记录的 18 臂 / 3,376 臂-局
     做了因子分解与三门重放，结论（§5）：伤害由**内容正确性**主导（filler 17.16% / wrongrules
     21.64% 的局被伤，clean 仅 0.37%；poison 最坏单臂 6/134，剂量曲线 9→10→13 为 3.73% / 3.73%
     / 2.24% 平台）；**entry 级佐证门**（`votes >= 1`）把 poison 臂塌回 clean 锚（132/134、1 harmed，
     对 treatment 净 0 至 +9 胜），**store 级静默**丢收益（塌回 none 65–81 胜），**lexical 门**伤 clean
     （132→89/92）且仍放 poison（p10 仍 5 harmed），scope 门无物可读（0 条带 scope 标签）。
     7/7 findings 成立。**产品已默认 `minEvidence = 1`**，即胜者门无需改产品即可发货；只有出现新的
     可检验候选才付一次 ≤¥4 的确认（当前无候选被预注册）。
  4. **P3 nl2charts semantic 512 题（~1 天，ceiling ¥5.40；与 P1 并行，不依赖 P1）**：唯一低成本的
     外部宿主准确率读数（门槛：净胜 ≥20 且 p<0.05）。它是「记忆放大器」证据，不是 microglia 所在
     领域的公开榜；按第 7/8 问的边界，它只作宿主臂，不算领域排名。nl2charts 的 `microglia-live.yml`
     在 CI 内 `git clone` microglia 并 checkout pinned commit `f6688c22`（R469）再 build，**不需要
     npm 产物**，所以这条线在 P1 之前就能跑。
  5. **P4 公开榜提交（外部 1–2 周，¥0）**：依赖 P1 的 npm 产物、cortex 最新代码（记忆层，
     评估对象是对 cortex 的增益）与官方协议；不重做「官方协议全量复现（¥550 级）」。
- **继续排除：** npm 实际发布动作（本轮只做到「可发布」，等凭据）；官方协议全量复现（太贵）。

## 1. 为什么旧的「剩余步骤」不是最优路径

| 轮次 | 花费（CNY） | 做了什么 | 读数变化 | 是否移动任何记分牌 |
|---|---:|---|---|---|
| R465 | 11.6813 | 五路并行（noretry/ dose/ cap 40） | noretry 134/134；cap 40 地板 132 | 否 |
| R466 | 7.4995 | 三 bank 单窗口 | 134 / 132 / 130 | 否 |
| R467 | 10.8972 | 三元组 leave-one-out | noput 81、nosearch/nonav 133 | 否 |
| R468 | 7.3368 | 默认再注册 | `nonav` 132/134 成为默认（token −18.94%） | 否（口径内默认变更） |
| R469 | 7.3252 | train split 泛化 | seen 134/140、held-out 132/134，与 nonav 打平 | 否 |
| nl2charts 探针 | 0.4171 | pin 刷新 + 24 例探针 | control 3 / memory 2（净 −1，p=1.0） | 否（诊断性质） |

合计约 **¥45.16** 的付费读数，全部落在同一 134 局盘（或 24 例探针）上；其中最后五轮没有
任何一轮能改变「一个记分牌能否引用这个数字」。旧「剩余步骤」列的下一候选是再压 train
bank（¥2–8）、nl2charts semantic（¥5.40）、nl2charts warm-up（¥43.80）——前两项仍不触碰
公开榜，第三项单价太高且不是最小路径。**真正挡住 SOTA 的是：没有可发布产物、没有解释负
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
| **P1b nl2charts 消费方去 pin（宿主侧）** | 依赖 P1（定义性：没有 npm 0.3.0 就没有可换的包；nl2charts `ci.yml` / `release.yml` / `microglia-live.yml` 现为 `git clone` + `checkout f6688c22` + build） | 0.5–1 小时 | 0 | nl2charts CI 用 npm 包而非 pinned source checkout，测试全绿 |
| **P2 负效果量化** | **零调用部分 R471 完成**（`eval/results/poc-alfworld-negative-effect-r471.json`，¥0，约 80 分钟墙钟含 CI 修复）；7/7 findings；无候选需付费确认 | 0（仅当出现可检验候选时 ≤40 分钟确认） | 0（+ 条件性确认 ≤4） | 零调用重放记录：因子分解表 + 三门重放（entry/store/lexical）+ 7 findings 全部 holds；胜者门 = 产品默认 `minEvidence = 1`；若有新候选，单次预注册确认（门槛：harm 下降且准确率非劣，MDE 内） |
| **P3 nl2charts semantic 512** | 尚未开始；**与 P1 并行，不依赖 P1**（宿主侧夹具 clone 并 checkout pinned microglia 源码） | ~1 天（含等待窗口） | ≤5.40 | 预注册净胜 ≥20 且 p<0.05；ceiling 触发即停 |
| **P4 公开榜提交** | 外部依赖（cortex 发布、官方评测） | 1–2 周+ | 0 | 公开榜可复现条目（带 harness card 与成本）；不把内部 harness 读数当榜位 |

**甘特图：** `figures/r472-path.svg`（上表 6 个条目的相对时间与成本，R472 重算：P1b 标为依赖 P1，
P3 标为与 P1 并行）；依赖方向示意：`figures/r472-deps.svg`；R471 实际时间线：`figures/r471-gantt.svg`；
R471/R470 版本保留为 `figures/r471-path.svg`、`figures/r470-path.svg`、`figures/r470-gantt.svg`。

### 2.1 依赖方向（R472 澄清）

问：P1b 为什么依赖 P1？不应该是「我们的测评夹具依赖 nl2charts」吗？

答：**两条边都存在，但方向相反，且不是同一条边。** 全部依赖只有这三条：

```
AgentiX-E/nl2charts  ──(1) 宿主侧夹具/工作流──▶  AgentiX-E/microglia（源码 pin f6688c22）
AgentiX-E/nl2charts  ──(2) 产品/发布消费──▶  @agentix-e/microglia@0.3.0（npm，P1 之后）
AgentiX-E/microglia  ──(3) 只读引用/口径──▶  nl2charts 是领域边界与 pack 配置（无构建期依赖）
```

- **(1) 反事实方向是「nl2charts → microglia」**：`nl2charts/.github/workflows/{ci.yml,release.yml,microglia-live.yml}`
  都是先 `git clone https://github.com/AgentiX-E/microglia.git ../microglia`，
  `checkout f6688c22bd46f2ac7729d35ea70dd3a0c2574563`（R469 的 commit），`pnpm install --frozen-lockfile`
  后 `pnpm build`，再以 `--package ../microglia/packages/microglia` 驱动
  `test/fixtures/microglia/{bridge.ts,connector.test.ts}` 与 `eval/bird/microglia-live.ts`。
  这是「nl2charts 仓里的宿主侧夹具拉 microglia 源码」，不是 microglia 依赖 nl2charts 的源码。
  **P3 的 `semantic` slice 走同一条链路**（`CEILING=5.40` 对应本表 P3 的 ceiling ¥5.40），所以
  P3 不需要 npm 产物、不依赖 P1。
- **(2) P1b 就是把这第 (1) 条边里的「pin 源码」换成「npm 0.3.0」**：没有 P1 的真实 `npm publish`，
  npm 上就不存在 `@agentix-e/microglia@0.3.0`，nl2charts 无包可换——所以 P1b 对 P1 的依赖是
  **定义性的**，不是时序巧合。P1b 的验收也因此是「nl2charts CI 用 npm 包而非 pinned source checkout，
  测试全绿」。
- **(3) microglia 本仓没有任何构建期依赖反向指向 nl2charts**：`packages/microglia/src/eval/lanes/pairs.ts`
  里的 `domainPack: 'nl2charts'` 是 pack 配置/分域判定口径（README 与 ARCHITECTURE 的领域边界），
  不 import nl2charts 代码；microglia 的 CI 也不 clone nl2charts。因此「microglia 的测评夹具依赖
  nl2charts」在工程上不成立——真正测宿主增益的夹具住在 **nl2charts 仓内**，由它拉 microglia 的 pin。

**顺序结论：** `P1 → P1b`、`P1 → P4` 是硬前置；`P3 ∥ P1`（可并行），`P3` 与 `P1b` 互不阻塞。
今天就能做的是：等 npm 凭据做 P1/P1b；或者先做 P3（≤¥5.40，需预注册）。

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
   `secrets.NPM_TOKEN`，按 sdk → ui → server 顺序 `--provenance` 发布；无 push 触发器。首版派的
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
