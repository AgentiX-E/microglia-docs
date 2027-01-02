# 产品侧推进计划（PRODUCT-ROADMAP）：数据接入 · 评测资产 · 评分执行 · 产品分析

**写于 2027-01-02 GMT+8，Lambertyan。** 本文件是 `Microglia产品设计优化与实现推进计划` 的**执行版**，并与 `ROADMAP.md`、`SOTA-PATH.md`、`IMPLEMENTATION-PLAN.md` 并列为仓库的第三份计划：`ROADMAP.md` 管「机制与 SOTA 线」，`IMPLEMENTATION-PLAN.md` 管「设计验收历史（M0–M8）」，本文件管「产品侧六条能力线的轮次、并行、成本与发布门」。

> **Abstract (EN).** The mechanism half of Microglia ships today; the product half — the layers a host
> needs to run an evaluation and analytics loop on top of it — does not. This plan converts the
> product design into 38 single-round deliverables (`PR1`–`PR38`) as phase `P0` plus six parallel lines (`A`–`F`), with a
> stateless server, one storage contract, a single-node default backend, a competitor parity matrix over
> 42 named cases, an authoritative-method test matrix, and a CNY cap of 8. Engineering is CNY 0; paid
> runs are capped per round and only after a zero-cost gate. The SOTA line (`R528` onward) runs in
> parallel and shares the paid-call budget.

---

## 0. 结论先行

1. **产品侧缺的不是骨架，而是六层能力**：`./ingest`（OTLP 归一化 + 宿主 profile）、`./factory`（评测集资产）、`./annotate`（标注队列 + 在线评估）、`./grader`（评分器 + 校准）、`./runner`（执行 + 比较）、`./analytics`（产品度量）。现有 13 条业务子路径、控制面 13 条命令、服务端 6 类存储适配器全部保留。
2. **服务端必须先变成「无状态 + 存储端口注入」**：`createMicrogliaApp({ storage, clock })` 返回一个自带 `fetch` 的 Hono 应用，不持有模块级可变状态，可独立监听，也可直接挂到 Express / Fastify / Next Route Handler / 任何 Node 后端；重启后状态只由存储决定。
3. **存储层一条契约**：`@agentix-e/microglia-server/storage` 定义能力切分的端口（`kv` / `log` / `tx?` / `scan`），宿主可实现并注入；**默认单机后端** `sqliteStorage` 默认走 `node:sqlite`（零依赖，仓库已在用），`better-sqlite3` 作为**可选 peer**（Node 20 宿主、需要扩展函数或事务助手时）。
4. **并行结构**：`P0`（5 轮，11.5 h，¥0）串行阻塞全部；之后 A–D 四条线可并行，E 跟随接口、F 跟随 A/B/C；产品侧合计 **38 轮 / 85.5 h 工作量 / 关键路径约 45 h（≈4 个工作日）/ CNY ≤ 8.0**。
5. **与 SOTA 线同跑**：`R528` 零调用 48k 残差解剖（3 h，¥0）与 `P0` 并行；付费臂仍按原门禁，单臂 ≤¥3。两线共享付费预算上限，任一超限即停。

---

## 1. 现状基线（读自代码，不是估计）

| 项 | 事实 | 依据 |
|---|---|---|
| 发布单元 | 3 个包：`@agentix-e/microglia`、`-server`、`-ui`；版本 1.0.0 | `packages/*/package.json` |
| SDK 子路径 | 13 条业务子路径（`./protocol` `./evaluator` `./capture` `./apply` `./distill` `./memory` `./memory/node` `./transport` `./browser` `./eval` `./sql` `./store` `./control-plane`）+ 包根；**运行时零第三方依赖** | `packages/microglia/package.json` |
| 服务端 | Hono 应用：`/v1/health`、`/v1/recall`、`/v1/feedback`、`/v1/distill`、`/v1/knowledge`、`/v1/forget`、`/v1/mcp`，另有 AG-UI / surface / parity 入口 | `packages/server/src/app.ts`、`server.ts` |
| 服务端存储 | `./stores` 六类适配器：`memory`、`jsonl`（`LineSink`）、`sqlite`（`node:sqlite` 动态导入、可注入句柄）、`pg`、`sql`（方言驱动）、`remote`、`cortex`；共享一套 conformance 测试 | `packages/server/src/stores/index.ts` |
| 控制面 | 13 条命令，纯函数转移，每事件带 `stateHash` / `effectHash`，仅 `store.put` / `store.del` / `event` / `gate` 四种效果 | `packages/microglia/src/control-plane` |
| 统计与校准 | `mcnemarExact`、`bootstrapCI`、`clusterBootstrapCI`、`wilsonLower`、`signTestP`、`comparePaired`、`agreementReport`（κ + 原始一致率 + MCC + 区间） | `./protocol/stats`、`./eval/agreement` |
| 自优化 | `EvaluatorProgram` / `EvaluatorEvolver`（FIT/CHECK/CONFIRM、三条编辑方向、门禁与回滚）、`createProviderProposer` | `./evaluator` |
| 测试规模 | 692 个测试文件、13,175 通过 / 3 skipped；四维覆盖 99.92 / 99.71 / 99.96 / 99.92 | 最近一次 `pnpm check` |
| **缺失** | 无 OTLP 摄入与 profile 契约；无 `TraceRecord`；无评测集条目存储/快照/split/导入导出；无标注队列与在线评估执行；无评分器校准；无实验执行器与 `pass^k`；无产品分析聚合；服务端装配是模块级单例，存储未上收为统一契约 | 见 §5 差距表 |

### 1.1 差距表（G1–G18）

| 编号 | 差距 | 影响 | 归属轮次 |
|---|---|---|---|
| G1 | 无 OTLP 摄入与 `POST /v1/ingest/otlp` | 宿主必须自己写转换 | PR6–PR11 |
| G2 | 无 `HostProfile` 契约（数据而非代码分支） | 产品名会渗进核心 | PR6–PR7 |
| G3 | 无统一 `TraceRecord`（span 树、usage、错误码、profile 来源） | 无法 trace→条目，无法算 token/可靠性 | PR7 |
| G4 | 反馈与 trace 无结构关联 | 无法从 HITL 晋升条目 | PR7、PR13 |
| G5 | 导出过简（`eval` 行无血缘/split/信任级） | 考卷不可复现 | PR15 |
| G6 | 无条目存储（控制面只有 `caseCount`） | 无法 CRUD/过滤 | PR13 |
| G7 | 无快照 / `tag` / `as_of` | 历史实验不可重放 | PR12 |
| G8 | 无 split 与污染治理 | holdout 形同虚设 | PR14、PR16 |
| G9 | 无标注队列（租约/仲裁/成对） | 人工标注不可运营 | PR21 |
| G10 | 无在线评估执行器（只有规则元数据） | 不能真采样、不能预算拦截 | PR22 |
| G11 | 无评分器与校准（`kappa` 自报） | 统计结论建在沙上 | PR18–PR20 |
| G12 | 无执行器（重复/种子/超时/重试/续跑/预算） | `pass@k`/`pass^k` 缺失 | PR23 |
| G13 | 比较缺来源守卫（revision/harness） | 两套卷可被对齐比较 | PR24 |
| G14 | 无产品分析（Activity/Reliability/Tokens/Memory） | 对标 CopilotKit 能力为零 | PR26–PR30 |
| G15 | 无契约测试与防耦合守卫 | 契约会漂移 | PR4、PR5 |
| G16 | EvalOpt 闭环未闭合（不读数据集/不写证据） | 自优化无法自动发生 | PR25 |
| G17 | **服务端非无状态**：应用装配依赖模块级状态与进程内单例，嵌入性只覆盖到「独立跑」 | 无法嵌入任意 Node 后端、无法多副本 | PR2 |
| G18 | **存储契约未上收**：领域存储（控制面事件、记忆）与新的资产/分析存储各自为政，宿主无单点可注入 | 宿主无法换后端、无法测 | PR1–PR3 |

---

## 2. 目标架构与子路径

```
宿主应用（装配层，唯一 import microglia 的位置）
  ├─ OTEL spans / OTLP HTTP ──▶ ./ingest ──▶ TraceRecord ──▶ ./factory ──▶ ./runner ──▶ ./control-plane(证据)
  ├─ HITL 反馈 ──▶ ./capture ──▶ ./factory / ./grader
  ├─ 标注 ──▶ ./annotate ──▶ ./grader
  └─ 产品分析 ──▶ ./analytics ──▶ 路由 + UI 数据契约
任何 Node 后端 ──▶ @agentix-e/microglia-server（createMicrogliaApp({ storage })）
                    └─ storage: host adapter | sqliteStorage（默认）| memoryStorage（测试）
```

新增 6 条子路径，SDK 合计 19 条业务子路径 + 包根，运行时依赖仍为 0：

| 子路径 | 角色 | 只允许依赖（同包内） | 关键导出 |
|---|---|---|---|
| `./ingest` | OTLP 归一化 + profile | `./protocol` | `createIngest`、`defineProfile`、`checkProfile`、`ingestOtlp`、`attachFeedback` |
| `./factory` | 评测集资产 + G1–G7 | `./protocol`、`./store` 端口 | `createDatasetStore`、`resolveRevision`、`selectItems`、`addItemsFromTraces`、`exportDataset`、`importDataset`、`checkDatasetQuality` |
| `./annotate` | 标注队列 + 在线评估 | `./protocol`、`./factory`、`./grader` | `createAnnotationQueue`、`claimTask`、`submitLabel`、`adjudicate`、`createOnlineEvaluator` |
| `./grader` | 评分器 + LLM 判官 + 校准 | `./protocol`、`./transport`（`LlmPort`） | `defineGrader`、`createExactGrader`、`createLlmJudge`、`calibrateGrader`、`positionSwapCheck` |
| `./runner` | 实验执行 + 比较 | `./protocol`、`./factory`、`./grader` | `runExperiment`、`runSuite`、`compareRuns`、`passAtK`、`passPowK`、`buildHarnessCard` |
| `./analytics` | 产品度量 | `./protocol` | `projectEvents`、`summarise`、`comparePeriods`、`DEFAULT_RETENTION`、`histogramBucket` |

硬规则（由 PR4 的守卫测试锁定）：`./ingest` / `./factory` / `./analytics` 只依赖 `./protocol`；`./grader` 不 import 任何模型 SDK；`./control-plane` 不 import 任何新子路径；核心源码、示例与指南**不出现任何具体宿主或竞品名字**；SDK 运行时依赖保持为空。

---

## 3. 服务端：无状态、可嵌入、单存储契约

### 3.1 无状态的定义（可测）

1. **零模块级可变状态**：`createMicrogliaApp(options)` 每次调用返回一个独立应用实例；同一进程可创建 N 个实例（不同 `storage`、不同 `scope`），互不干扰。
2. **状态全部在存储**：请求处理不依赖进程内缓存作为真值；`clock`、`ids`、`llm`（判官）都是注入端口，测试可固定。
3. **可嵌入**：返回值是 Hono 应用（`app.fetch(request, env, ctx)` 是标准 Fetch handler），三种形态共用同一份路由：
   - 独立：`serve({ fetch: app.fetch, port })`（现有 `server.ts` 保留为薄封装）；
   - 嵌入 Node 后端：`http.createServer((req, res) => app.fetch(toRequest(req)))` 或框架的 fetch 适配器；
   - 无服务器：直接导出 `app.fetch` 作为 handler。
4. **多副本**：无状态 + 存储提供 `compareAndSet` 与单调 `seq` 时，多实例可共享同一存储；进程内不锁、不做 leader 选举。
5. **回归**：现有 7 条路由的请求/响应字段逐字节不变，旧存储适配器通过适配层继续可用（用旧记录回放校验）。

### 3.2 存储契约（`@agentix-e/microglia-server/storage`）

一条端口，四种能力 + 两个可选能力；领域存储只能通过它读写，不允许自己碰驱动。

```ts
export interface StorageAdapter {
  readonly name: string;
  readonly capabilities: {
    readonly transactions: boolean;   // 多文档原子提交
    readonly rangeScan: boolean;      // 前缀 + 游标分页
    readonly timeBuckets?: boolean;   // 时间桶聚合（analytics 可选下推）
    readonly textSearch?: boolean;    // 全文检索（可选，缺失时上层回退到扫描）
  };
  open(scope: StorageScope): Promise<StorageSession>; // scope = { tenant, app, namespace }
}

export interface StorageSession {
  kv: {
    get(key: string): Promise<Uint8Array | undefined>;
    put(key: string, value: Uint8Array, opts?: { ifVersion?: string }): Promise<{ version: string }>;
    del(key: string, opts?: { ifVersion?: string }): Promise<void>;
    scan(prefix: string, page?: { after?: string; limit?: number }): Promise<{ rows: StorageRow[]; next?: string }>;
  };
  log: {
    append(stream: string, records: readonly LogRecord[], opts: { idempotencyKey: string }): Promise<{ seq: number[]; deduped: boolean }>;
    read(stream: string, from?: { seq?: number; afterKey?: string }, limit?: number): Promise<readonly LogRecord[]>;
  };
  tx?<T>(fn: (session: StorageSession) => Promise<T>): Promise<T>;
  close(): Promise<void>;
}
```

契约的语义（由 conformance 套件逐条测）：

- `put` 无 `ifVersion` 是条件写「不存在才写」时的语义由 `ifVersion: ''` 表达；版本冲突抛 `StorageConflict`，由上层重试而不是静默覆盖；
- `log.append` 以 `idempotencyKey` 幂等：同键重放返回原 `seq` 且 `deduped: true`；不同内容同键报错（与现有控制面事件日志的序列规则一致）；
- `scan` 的游标在并发写期间稳定（不重不漏，新增项落在游标之后）；
- 键为 UTF-8 字节串，允许 `/` 与任意 Unicode；值不解释，由领域层做 JSON 编解码与内容哈希；
- `close` 幂等；`tx` 缺失时上层按「单文档原子 + 幂等重放」退化，并在 `capabilities.transactions=false` 时可被测试观测到。

领域存储与默认后端的关系：

| 领域 | 建在契约上的用法 | 域外不可见的东西 |
|---|---|---|
| 控制面（现有） | `log` 存事件、`kv` 存最新状态与快照；通过 `storageControlPlaneStore` 适配现有 `ControlPlaneStore` 端口 | `stateHash` / `effectHash` 重放逐字节不变 |
| 评测集（factory） | `log` 存 append-only 变更、`kv` 存 revision 根与 tag | 内容哈希 revision |
| 摄入（ingest） | `log` 存 `TraceRecord`、`kv` 存幂等键与隔离区 | 迟到合并、去重 |
| 标注（annotate） | `kv` + `ifVersion` 做租约与 CAS 抢占；`log` 存提交与仲裁 | 队列状态机 |
| 分析（analytics） | `kv` 存小时/天桶、`log` 存原始事件（TTL） | 隐私白名单、k-匿名 |
| 记忆（现有 `memory` 端口） | 不变；需要时由宿主在装配层把 memory 后端指向同一存储的第二个 scope | 保持现有端口语义 |

### 3.3 默认单机后端：`sqliteStorage`

- **一个内核，两个驱动**：`sqliteStorage` 复用现有 `SqlStore` 的方言抽象，提供 `SqliteDriver`（`node:sqlite` 默认，`better-sqlite3` 可选 peer，两种都可由宿主传句柄或由后端打开）；表结构固定为 `mg_meta`、`mg_kv(scope, key, version, value)`、`mg_log(scope, stream, seq, idempotency_key, payload)`、`mg_blob(hash, bytes)`，索引 `(scope, key)`、`(scope, stream, seq)`、`(scope, stream, idempotency_key)`。
- **默认值**：WAL、`busy_timeout`、`synchronous=NORMAL`、外键开、`schema_version` 表 + 单向迁移；打开即校验版本，不匹配报命名错误。
- **降级路径**：`engines` 保持 `>=20.11`；`node:sqlite` 在 Node 22.5 才出现（22.13 起免 flag）。`sqliteStorage` 的分辨顺序是：`options.driver` 显式指定 → `node:sqlite`（默认，动态 import）→ `better-sqlite3`（若宿主安装了该 peer）→ 抛出带修复指引的 `StorageUnavailable`。三条路径都要有测试（第三条用「未安装」的负向测试覆盖）。
- **测试形态**：`:memory:`（单测默认）、临时文件（重启持久化、崩溃恢复、WAL 并读）、真实多进程（两进程同时抢占同一租约，恰一个成功）。

### 3.4 为什么默认 `node:sqlite`，什么时候用 `better-sqlite3`

| 维度 | `node:sqlite` | `better-sqlite3`（v13.0.3，2026-08） |
|---|---|---|
| 依赖与安装 | Node 内置，0 字节安装体，0 编译 | 需 `npm install`，含原生模块；官方提供预编译二进制 |
| Node 版本 | 22.5 引入，22.13 起免 flag；Node 24.15 / 25.7 起标记 Release Candidate；Node 22 线仍为 Active development | Node 14+，覆盖 Node 20（本仓库 engine 下限） |
| 性能（2026 年公开实测） | 批量插入 10 万行 320 ms、随机查 5k 次 185 ms、JSON 查 1 万次 240 ms；比 better-sqlite3 快约 12–16% | 同场景慢 12–16%；但在另一独立基准（raw 驱动 10k 插入）better-sqlite3 为 23 ms 对 `node:sqlite` 40 ms，**差异是负载相关，不是量级差异** |
| 安装风险 | 无 | glibc/ABI 不匹配时要重编；CI 无障碍，宿主可能有 |
| 额外 API | 无 `db.transaction(fn)` 助手；大整数需 `readBigInts` 选项 | `db.transaction()`、`safeIntegers()`、自定义函数与扩展 |
| 许可 | Node（MIT 组件） | MIT |
| **结论** | **默认引擎**：零依赖、仓库现有 sqlite 适配器已在用、CI 与单机评测都免安装 | **可选 peer**：Node 20 宿主、需要事务助手/扩展函数、或发现某负载上 `node:sqlite` 更慢时切换；不写进默认依赖 |

**已评估并放弃**：

| 候选 | 放弃的原因 |
|---|---|
| `sqlite3`（npm） | 仓库归档、标记 deprecated，回调 API，性能与维护都差 |
| `sql.js`（WASM） | 每次结果跨 WASM 堆拷贝，公开实测比原生慢 6–9 倍（10 万插入 2,100 ms），只适合浏览器 |
| `@libsql/client` | 面向 Turso 远程/嵌入副本，带来协议与体积负担；作为**宿主自定义存储**可后续通过契约接入，不默认内置 |
| `lowdb` / `nedb` | 无 ACID、无索引、全表扫描；不满足 §3.2 的 `ifVersion`/`scan` 语义 |
| `pg` / `mysql2` 作为新依赖 | 现有 `pgStore` 已是「注入客户端」模式，宿主用已有驱动，不新增依赖 |

---

## 4. 竞品复刻全量测试矩阵（42 例，逐条可执行）

原则：**只按公开文档与公开协议验收行为，不依赖竞品运行时，不把未实现能力写成已实现**。每个用例有固定编号，测试名带编号，`pnpm check` 必须全绿。

### 4.1 LangSmith 语义（LS-1..LS-12，归属 `./factory` + `./runner` + `./annotate`）

| 编号 | 用例 | 轮次 |
|---|---|---|
| LS-1 | 创建数据集与示例（`inputs` / `outputs` / `metadata` / `split`），读取、更新 | PR13 |
| LS-2 | 从 trace 创建示例并保留 `source.runId` 血缘 | PR13 |
| LS-3 | 按 `as_of` 解析到确定快照；不同时刻同一数据集可读不同快照 | PR12 |
| LS-4 | 按 `tag` 解析到发布快照；tag 可移动但已解析结果不变 | PR12 |
| LS-5 | 旧快照下的实验可重放并复现同一分数 | PR12、PR24 |
| LS-6 | 按 `split` 过滤；按结构化条件过滤；按标签过滤 | PR14 |
| LS-7 | 导出/导入 JSONL，字段映射往返一致 | PR15 |
| LS-8 | 导出/导入 CSV，含转义与多行字段往返一致 | PR15 |
| LS-9 | 导出 OpenAI evals 风格的 `input`/`ideal` 列并可导回 | PR15 |
| LS-10 | 实验可设重复次数，逐示例汇总器与整体汇总器分别给出 | PR23 |
| LS-11 | 两实验比较：同 revision 同 harness 才允许；配对统计与回归判定 | PR24 |
| LS-12 | 反馈配置：布尔 / 数值 / 分类三类，越界值被拒并给出字段路径 | PR19 |

### 4.2 LangFuse 语义（LF-1..LF-8）

| 编号 | 用例 | 轮次 |
|---|---|---|
| LF-1 | 条目字段含 `input` / `expectedOutput` / `metadata` / `sourceTraceId` / `sourceObservationId` | PR13 |
| LF-2 | 数据集运行（名称、描述、元数据）与逐条运行项关联到 trace | PR17 |
| LF-3 | 分数可挂在 trace / observation / dataset item / run 四个主体上 | PR18、PR24 |
| LF-4 | 分数类型与范围校验（数值区间、分类枚举、布尔） | PR19 |
| LF-5 | CSV / JSON 导入导出往返（与 LF-1 的字段集合一一对应） | PR15 |
| LF-6 | LLM-as-a-judge 规则接入在线评估并可被校准 | PR19、PR22 |
| LF-7 | 按 session 维度聚合（`sessionId` 过滤与指标） | PR27 |
| LF-8 | 条目版本化：读旧版本血统可解释到具体变更 | PR12 |

### 4.3 CopilotKit Product Analytics 口径（CK-1..CK-14；按公开文档的视图与定义）

公开文档给出的口径（2027-01 读取）：四个标签页 **Activity / Reliability / Tokens / Memory**；时间范围 1 小时 / 1 天 / 3 天 / 7 天 / 自定义；**桶规则**：1h / 1d / 3d 按小时，7d 按天；自定义 ≤3 天按小时、>3 天按天；**原始事件保留 90 天**；「空范围」与「尚无指标」是两种不同状态；Memory 标签页读 User Memories 而非 runtime events。

| 编号 | 用例 | 轮次 |
|---|---|---|
| CK-1 | Activity：Runtime events、Active users、Avg volume、Peak volume 四个卡片 | PR27 |
| CK-2 | Activity 图：每桶事件量、活跃用户、工具使用占比（按工具名分组、显示名映射） | PR27 |
| CK-3 | Reliability：Error rate、Error events、Tool calls、Clean runs | PR27 |
| CK-4 | Error rate 按总活动量归一；趋势上升在卡片上显示为负向 | PR27 |
| CK-5 | Tokens：Total tokens、Avg response、Peak response、Output tokens | PR27 |
| CK-6 | Tokens 图：token 量、响应耗时、输出/输入拆分比例 | PR27 |
| CK-7 | Memory：Created、Invalidated、Net new、Retention（读记忆操作而非 runtime 事件） | PR27 |
| CK-8 | 桶大小：1h/1d/3d 按小时；7d 按天；自定义 3 天边界两侧切换 | PR28 |
| CK-9 | DST 与时区：跨夏令时切换日不重不漏，桶键为 UTC 起点 + 显示时区 | PR28 |
| CK-10 | 保留：原始事件 90 天后过期，查询降级到汇总并标注 `approximate` | PR29 |
| CK-11 | 空态：有存储无本范围事件 → `no-data-in-range`；无任何事件 → `no-project-metrics` | PR27、PR30 |
| CK-12 | 隐私：事件永不包含 prompt/output 原文；用户标识为加盐哈希；小计数被抑制 | PR26 |
| CK-13 | 上用 `runtime.event` 投影自同一份 `TraceRecord`，宿主无需二次埋点 | PR26 |
| CK-14 | 作用域隔离：不同 `scope`（tenant/app/namespace）查询互不可见 | PR30 |

### 4.4 EvalOpt 协议复刻（EO-1..EO-8，归属 `./evaluator` 闭环）

| 编号 | 用例 | 轮次 |
|---|---|---|
| EO-1 | FIT / CHECK / CONFIRM 三分裂互不重叠且对同一输入确定 | PR25 |
| EO-2 | 三条编辑方向（reweight / discover / correct）均可被提案、校验、应用 | PR25 |
| EO-3 | 决定性对准确率作为唯一主指标；CONFIRM 只评估一次并记访问日志 | PR25 |
| EO-4 | 确认集上的配对检验与区间由现有统计函数给出 | PR25 |
| EO-5 | 反作弊：CONFIRM 泄漏检测、重复提案计数、空操作编辑计数 | PR25 |
| EO-6 | 偏好对来源：从数据集标签与标注队列构造，不手填 | PR25 |
| EO-7 | 周期写入控制面并生成可回放记录（哈希稳定） | PR25 |
| EO-8 | 拒绝与回滚路径：gate 失败时旧程序保留且证据可查 | PR25 |

**验收命令**：`pnpm check` 中的 `test` 步骤覆盖 42 例；`pnpm docs:matrix`（新增脚本）输出逐条通过表并检查编号唯一。

---

## 5. 权威测试方法与测评集（产品侧验收专用）

| 类别 | 方法 / 数据集 | 用途 | 验收判据 |
|---|---|---|---|
| 协议 | OTLP/HTTP JSON 与 protobuf、OpenTelemetry GenAI 语义约定、OTel Collector 转发 | `./ingest` | 用官方 OTel SDK 产生真实 span，直连与经 Collector 两条路径归一化结果逐字段相等；未装 protobuf 解码器时 415 |
| 判官校准 | JudgeBench（困难对）、RM-Bench / RewardBench（成对偏好）、MT-Bench（位置与长度偏差） | `./grader` | 双序评估报告翻转率；与人工标签给 κ、原始一致率、MCC；无效解析与弃权入表 |
| 执行统计 | τ²-bench 的 `pass^k`、SWE-bench Verified 的 fail-to-pass / pass-to-pass、BIRD 的执行准确率、BFCL 的调用判定 | `./runner` | 公式穷举对照；已知成功矩阵逐项核对；分母口径一致 |
| 统计性质 | 第一类错误校准、功效曲线、区间覆盖率模拟（零效应 + 效应梯度 + 簇结构） | `./runner`、`./grader` | 零效应拒绝率在蒙特卡洛误差内接近名义水平；功效单调；簇数不足时拒绝下强结论 |
| 长程/记忆 | LongMemEval、LoCoMo、ALFWorld（复用仓库既有适配） | `./factory`、`./runner`、`./evaluator` 的跨域复现 | 同一报告格式；保留现有协议与分母 |
| 报告 | HELM 风格多切片报告、Harness Card | `./runner` | 字段完整性检查；解析失败/超时/中止全部入分母不静默剔除 |
| 竞品 | §4 的 42 例，叠加 §4.3 的视图口径 | 全域 | 每例必有负向用例；编号唯一且都被执行 |

**纪律**：不跳过测试、不用 `continue-on-error` / `|| true` 掩盖、不 mock 关键行为（存储用真实 SQLite 文件、HTTP 用真实 socket、模型用真实调用且凭据只从环境变量读取）；属性测试用 `fast-check`（归一化顺序无关、revision 哈希稳定、分桶守恒、导入导出往返、分位数误差界）。

---

## 6. 阶段与轮次（38 轮，每轮 = 一次提交 + CI 全绿 + 文档同步）

约定：一轮 = 1 个 PR 级提交（或少量内含提交）+ CI 全绿 + `microglia-docs` 同步一条 `PROGRESS.md` 记录；时间按单执行器估算（有并行槽时按关键路径计）。

### P0 — 契约、无状态服务端与默认存储（串行，阻塞全部；11.5 h，CNY 0）

| 轮次 | 内容 | 依赖 | 时间 | 退出判据 |
|---|---|---|---:|---|
| PR1 | `@agentix-e/microglia-server/storage` 契约（§3.2）+ 手写守卫 + JSON Schema + conformance 套件 + `memoryStorage` | — | 2.5 h | conformance 在 `memoryStorage` 全绿；注入违规（缺 `log`、乱序 `seq`、覆盖写）时套件失败并给出路径 |
| PR2 | 无状态装配：`createMicrogliaApp({ storage, clock, ids, llm? })`；`server.ts` 变薄封装；旧路由回归 | PR1 | 2.5 h | 旧 7 条路由响应字段逐字节不变；同进程双实例互不干扰；嵌入 4 形态（独立 / raw `http` / Express / Next Route Handler）同输入同输出 |
| PR3 | 默认单机后端 `sqliteStorage`（`node:sqlite` 默认 + `better-sqlite3` peer + 未安装负向测试）+ 迁移 | PR1 | 3.0 h | 三驱动路径测试；重启持久化、WAL 并读、崩溃半写恢复、两进程租约恰一个成功；`pnpm bundle:size` 不破预算 |
| PR4 | 测试基建与守卫：OTel SDK 真实 span 夹具、录制模型响应（合法/畸形/截断/越界）、`fast-check` 属性套件骨架、耦合/零依赖/产品词守卫、CI 门 | PR2 | 2.0 h | 注入违规样例（核心出现产品名、SDK 引入运行时依赖）时守卫红；生成夹具可离线复现且无凭据 |
| PR5 | 接口冻结：6 个子路径导出清单与签名、服务端路由表与错误模型、控制面 15 条命令（新增 `dataset.publish`、`evaluator.calibrate`） | PR1–PR4 | 1.5 h | 契约测试能对未实现模块运行并按预期失败（驱动实现）；旧事件重放哈希不变 |

### 线路 A — `./ingest`（13.0 h，CNY 0）

| 轮次 | 内容 | 依赖 | 时间 | 退出判据 |
|---|---|---|---:|---|
| PR6 | `HostProfile` 定义、校验、注册、解析顺序；`defineProfile` / `checkProfile` | PR5 | 2.0 h | 正负 profile 断言；三仓（占位名）span 夹具全部通过校验 |
| PR7 | 归一化核心：展平、根选择、per-span 映射、状态优先级、usage、耗时、维度、`attachFeedback` | PR6 | 2.5 h | 顺序无关与幂等属性测试；`skill.refine` 独立 trace 断言正确 |
| PR8 | 内容策略（`none` / `metadata` / `full`）、脱敏、截断、内容元数据；幂等、迟到合并、隔离区 | PR7 | 2.5 h | 三策略逐字段断言；重复与乱序测试；隔离区上限与淘汰测试 |
| PR9 | `POST /v1/ingest/otlp`（JSON + 可选 protobuf 解码注入，缺省 415；`partialSuccess` 不丢成功项）+ `GET /v1/profiles` | PR8、PR2 | 2.0 h | 协议与错误模型测试；未装解码器 415；部分失败语义 |
| PR10 | 端到端：官方 OTel SDK 直连与经 Collector 两条路径；属性/性能/包体基准 | PR9、PR4 | 2.5 h | 两条路径归一化结果相等；吞吐/内存/p95 基线化并设回归门；`./ingest` 打包体积入预算 |
| PR11 | 接入报告字段 + 防耦合守卫 + 外部文档（`microglia/docs` 用户指南一节） | PR10 | 1.5 h | 报告按 profile/taskType/隔离原因；守卫全绿；外部文档示例可复制运行 |

### 线路 B — `./factory`（14.0 h，CNY 0）

| 轮次 | 内容 | 依赖 | 时间 | 退出判据 |
|---|---|---|---:|---|
| PR12 | append-only 事件日志、内容哈希 revision、`tag` / `as_of` 解析、完整性校验 | PR5 | 2.5 h | 冻结向量 + 双存储交叉结果一致；改任一事件必变哈希；LS-3/4/5、LF-8 |
| PR13 | 条目模型（`input` / `expected` / `metadata` / `split` / `source` / `labels`）、去重、血缘、`addItemsFromTraces` | PR12、PR7 | 2.5 h | 去重与来源测试；LS-1/2、LF-1 |
| PR14 | split 显式/确定性分配、holdout 保护、声明式过滤、`diff` | PR13 | 2.0 h | 分配确定性、holdout 拒绝、diff 正确；LS-6 |
| PR15 | 五种格式导入导出（JSONL / CSV / OpenAI evals / 内部富格式 / LangFuse 字段集）与冲突策略 | PR13 | 2.0 h | 往返测试；字段映射逐项断言；LS-7/8/9、LF-5 |
| PR16 | 质量门 G1–G7（含精确与近重双路污染检测） | PR14 | 2.0 h | 每门正负例 + 泄漏注入用例 |
| PR17 | 控制面 `dataset.publish` 接线 + Dataset Run 视图 + 规模/流式基准 | PR16、PR12 | 3.0 h | 发布/拒绝路径；旧命令哈希不变；大文件内存受控；LF-2 |

### 线路 C — `./grader` → `./annotate` → `./runner` → EvalOpt 闭环（19.0 h，CNY ≤ 3.0）

| 轮次 | 内容 | 依赖 | 时间 | CNY | 退出判据 |
|---|---|---|---:|---:|---|
| PR18 | 评分器契约 + 确定性评分器（精确、结构、数值、名称、级联骨架） | PR5 | 2.0 h | 0 | 接口与确定性评分测试；LF-3 挂载点 |
| PR19 | LLM 判官（经 `LlmPort`）：提示构建、严格解析、换序双评、长度/同族检查、预算；反馈配置校验 | PR18、PR4 | 2.5 h | 0 | 五类录制响应解析；换序翻转断言；真实模型集成（≤¥0.5 上限，未触发则记录跳过原因不跳过测试）；LS-12、LF-4/6 |
| PR20 | `calibrateGrader` 报告（κ、原始一致率、MCC、区间、换序不一致率、弃权率、无效解析率）+ 控制面 `evaluator.calibrate` | PR19 | 2.0 h | 1.0 | 与 `agreementReport` 一致；κ 不可估计时给原因；小样本 live 校准（预注册，≤¥1.0） |
| PR21 | 标注队列状态机：租约、成对视图与方向还原、提交、仲裁、一致性报告 | PR14、PR20 | 2.5 h | 0 | 并发/租约/仲裁/一致性测试；两进程抢租约恰一个成功 |
| PR22 | 在线评估器：采样、过滤、预算、窗口告警、回填 | PR20、PR10 | 2.0 h | 0 | 采样率统计、幂等、预算与告警测试；LF-6 |
| PR23 | 执行器：重复次数、确定性种子、超时、重试、中止、断点续跑、预算、`pass@k` / `pass^k` | PR12、PR18 | 2.5 h | 0 | 执行语义与续跑；公式穷举对照 τ² / SWE-bench / BIRD / BFCL；LS-10 |
| PR24 | `compareRuns`（配对、聚类、非劣判定、来源守卫）、Harness Card、控制面 `experiment.compare` / `cycle.assess` / `gate.evaluate` 接线 | PR23、PR20、PR17 | 2.5 h | 0 | 同 revision 同 harness 才可比；全部负例拦截；LS-11；LF-3 |
| PR25 | EvalOpt 闭环：偏好对来源、周期编排、检查点、控制面写入、消融分解；权威协议与统计验证套件（零效应/功效/覆盖率模拟） | PR24、PR14 | 3.0 h | 2.0 | EO-1..8；零效应拒绝率接近名义水平；功效单调；CONFIRM 一次性与反作弊路径（live 预算 ≤¥2.0） |

### 线路 D — `./analytics`（11.0 h，CNY 0）

| 轮次 | 内容 | 依赖 | 时间 | 退出判据 |
|---|---|---|---:|---|
| PR26 | 事件投影（trace / feedback / score / memory）与白名单、隐私（哈希用户、无原文） | PR5 | 2.0 h | 投影确定性；CK-12、CK-13；负向隐私用例 |
| PR27 | 聚合核心：Activity / Reliability / Tokens / Quality / Memory 五组指标 | PR26 | 2.5 h | 黄金用例逐项相等；守恒性质；CK-1..7、CK-11、LF-7 |
| PR28 | 分桶与时区：每小时/每天切换、DST、分位数（小样本精确、大样本直方图 + 误差界） | PR26 | 2.0 h | 边界与 DST 用例；分位数误差 ≤5% 且 `exact` 标记正确；CK-8、CK-9 |
| PR29 | 保留与汇总：原始 TTL 90 天、小时/天汇总、过期拼接、`approximate` 标注 | PR27 | 2.0 h | 原始与汇总一致；跨期拼接不重不漏；CK-10 |
| PR30 | 服务端查询路由 + UI 数据契约 + 规模基准 + CopilotKit 口径对照表 | PR27、PR2 | 2.5 h | 路由契约与快照字段；作用域隔离 CK-14；查询 p95 基线化 |

### 线路 E — 服务端、MCP 与 UI 契约（8.0 h，CNY 0）

| 轮次 | 内容 | 依赖 | 时间 | 退出判据 |
|---|---|---|---:|---|
| PR31 | 统一作用域模型、错误模型、请求限制与安全响应（不回显正文） | PR5 | 2.5 h | 鉴权与错误结构；错误体不含请求内容 |
| PR32 | 数据路由（数据集 / 标注 / 在线规则 / 实验 / 分析）与各线联调 | PR31、PR17、PR21、PR25、PR30 | 2.0 h | 路由契约测试；跨线联调 |
| PR33 | MCP 工具扩展与授权开关（只读默认） | PR32 | 1.5 h | 工具清单、权限与只读默认测试 |
| PR34 | UI 无头数据钩子与视图契约 + 流式导入导出、大小限制、幂等分页 | PR32 | 2.0 h | 字段级测试；大文件内存受控；重复请求幂等 |

### 线路 F — 通用装配指南、示例宿主与试点（9.0 h，CNY ≤ 5.0）

| 轮次 | 内容 | 依赖 | 时间 | CNY | 退出判据 |
|---|---|---|---:|---:|---|
| PR35 | 通用装配指南（`docs/guides/host-assembly.md`）+ 通用示例宿主 `examples/generic-host`（全部占位名） | PR11、PR17、PR21 | 2.5 h | 0 | 示例宿主 CI 端到端；静态扫描无具体产品名 |
| PR36 | conformance kit（`runHostConformance`）与夹具模板、三形态同输入同输出 | PR35 | 2.0 h | 0 | 两个自造样例宿主通过；错配 profile 失败并给字段路径 |
| PR37 | 新宿主接入演练（不用示例代码）+ 卡点回写指南 | PR36 | 1.5 h | 0 | 仅凭指南完成接入；卡点全回写 |
| PR38 | 外部宿主试点（仅部署方宿主应用装配层）：预注册指标、基线与处理臂、Harness Card 与价值报告 | PR35–PR37、PR30 | 3.0 h | 5.0 | 产品库 0 改动 0 依赖；区间与样本量齐备；无切片回归（live 预算 ≤¥5.0） |

**产品侧合计**：38 轮，工作量 **85.5 h**；工程 **CNY 0**；付费上限 **CNY 8.0**（PR20 ¥1.0 + PR25 ¥2.0 + PR38 ¥5.0）。

---

## 7. 并行结构、关键路径与甘特

```mermaid
flowchart LR
  P0["P0 契约 + 无状态服务端 + 默认存储<br/>PR1–PR5 · 11.5 h · ¥0（串行）"] --> A["A ./ingest<br/>PR6–PR11 · 13.0 h"]
  P0 --> B["B ./factory<br/>PR12–PR17 · 14.0 h"]
  P0 --> C["C grader→annotate→runner→闭环<br/>PR18–PR25 · 19.0 h · ¥3"]
  P0 --> D["D ./analytics<br/>PR26–PR30 · 11.0 h"]
  P0 --> E["E server/MCP/UI 契约<br/>PR31–PR34 · 8.0 h"]
  A --> F["F 指南 + 示例宿主 + 试点<br/>PR35–PR38 · 9.0 h · ¥5"]
  B --> F
  C --> F
  D --> E
```

```mermaid
gantt
    title 产品侧关键路径（相对小时，单执行器估算；PR 编号为轮次）
    dateFormat X
    axisFormat %s
    section P0（串行）
    PR1 存储契约           :p1, 0, 2.5
    PR2 无状态装配         :p2, after p1, 2.5
    PR3 默认 SQLite 后端   :p3, after p2, 3
    PR4 测试基建与守卫     :p4, after p3, 2
    PR5 接口冻结           :p5, after p4, 1.5
    section A/B/C/D（并行槽）
    A ingest PR6-PR11      :a, after p5, 13
    B factory PR12-PR17    :b, after p5, 14
    C grader..闭环 PR18-25 :c, after p5, 19
    D analytics PR26-30    :d, after p5, 11
    section E/F（汇合）
    E server/MCP/UI        :e, after d, 8
    F 指南+试点            :f, after c, 9
```

| 阶段 | 可并行 | 串行约束 | 关键路径 |
|---|---|---|---|
| P0 | 仅 PR4 与 PR5 部分可交叠；一般视为串行 | 阻塞 A/B/C/D/E | 11.5 h |
| A / B / C / D | **四线全并行**（不同子路径、不同测试文件） | C 的 PR21 需 B 的 PR14；D 的 PR30 需 PR2 | C = 19.0 h（最长） |
| E | 与 A/B/C/D 并行，PR32 需各线接口 | PR31 只需 PR5 | 8.0 h |
| F | 可在 A/B/C 完成后立即开始；PR38 需 D 完成 | PR35 需 PR11/17/21 | 9.0 h |

**时间结论**：单执行器串行 85.5 h；双并行槽约 48 h；四并行槽关键路径 **11.5 + 19 + 9 + 合并/CI ≈ 45 h（≈4 个工作日，按 11 h/日）**。加 S 线的 R528（3 h，¥0，可与 P0 并行）不改变关键路径。

---

## 8. 里程碑与发布门

| 里程碑 | 内容 | 入口 | 出口判据 |
|---|---|---|---|
| M1 | 外部宿主 trace 归一化并晋升为评测条目 | PR11、PR17 | 夹具与真实运行都产出带血缘条目；G1–G3 通过 |
| M2 | 标注队列与评分器校准闭环 | PR21、PR20 | 双标 κ 可算；校准证据写控制面；未校准评分器被门禁拒绝 |
| M3 | 执行、比较与 Harness Card | PR24、PR17 | 同 revision 双臂可复现；守卫与统计验证通过 |
| M4 | 产品分析快照 | PR30 | 与 CopilotKit 视图口径对照通过；隐私与空窗语义通过 |
| M5 | EvalOpt 周期写入控制面并通过门禁 | PR25 | 确认集显著性报告完整；拒绝/回滚可复现 |
| M6 | 外部宿主试点与价值报告 | PR38、PR30 | 预注册指标有区间与样本量；无切片回归 |
| M7 | 发布就绪 | 全部轮次 | 下列发布门 |

**发布门（全部满足才可交付；缺一不发布）**：

1. 四维覆盖率不低于仓库既定阈值（当前 99.9 级），新增子路径 ≥95% 且无跳过、无容错掩盖；
2. 耦合守卫、零依赖守卫、包体预算、确定性扫描、依赖审计全绿；
3. 竞品复刻 42 例逐条通过（§4）；
4. 权威方法套件通过（§5）；
5. 安全与隐私测试通过；仓库与日志无凭据；导出物无敏感原文；
6. 通用装配指南与 conformance kit 通过；被集成产品库零改动零依赖；
7. 价值报告带基线、区间、样本量与回退条件。

---

## 9. 成本、预算与与 SOTA 线的融合

### 9.1 产品侧成本

| 项 | 金额 | 说明 |
|---|---:|---|
| 工程（38 轮） | CNY 0 | 全部本机断网完成；测试用真实 SQLite/HTTP/OTel，不产生费用 |
| PR20 判官校准（live 小样本） | ≤ CNY 1.0 | 预注册 n 与 token 上限 |
| PR25 权威协议与统计 live 部分 | ≤ CNY 2.0 | 仅在零调用门通过后花 |
| PR38 外部宿主试点 | ≤ CNY 5.0 | 预注册双臂、固定种子、复算可回放 |
| **合计上限** | **≤ CNY 8.0** | 任一轮超限即停并回退为影子定价 |

### 9.2 与 SOTA 线（R528+）的并行与预算共享

| 线 | 当前前沿 | 下一步 | 轮次 | 时间 | CNY |
|---|---|---|---|---|---:|
| S 线（`SOTA-PATH.md`） | R500 48k **88.0%**（CNY 2.9952，999 calls）；R527 `retire-both` | R528 零调用解剖 48k 60 条残差（19 comprehension / 22 coverage / 19 excluded）→ 读侧/检索侧影子定价 | R528 | 3 h | 0 |
| S 线（条件） | 若 net full ≥ +8 且预示 ≥88.4% | R529 影子定价确认 | R529 | 2 h | 0 |
| S 线（条件） | 过门才花 | R530 最便宜配对臂（≤¥3） | R530 | 2 h | ≤3 |
| S 线（条件） | 正结果 | R531 第二种子复现 | R531 | 2 h | ≤3 |

**共享规则**：两线共用环境变量注入的凭据与同一付费上限池；S 线的付费臂门禁（预注册、配对、区间）与产品线的付费门禁互相独立但都需在 `PROGRESS.md` 记账；任意时刻只允许一条付费任务在跑，避免并发挤占配额；智谱 429 一律按限流退避重试，不退化成重试风暴。

### 9.3 与既有文档的融合方式

- `ROADMAP.md`：Stage map 增产品侧一行并指向本文件；不改动 S0–S3 与候选登记表。
- `IMPLEMENTATION-PLAN.md`：头部加一句「产品侧执行计划见 `PRODUCT-ROADMAP.md`」。
- `PROGRESS.md`：状态表增产品侧一行；每次 PR 轮次结束后追加一条记录（与 R 轮次同格式：结论先行、数字、文件、CI、成本、未做）。
- `SOTA-PATH.md`：§9.2 的共享预算与并发规则写入其阅读入口，`R528` 起照旧记账。
- 外部仓库 `AgentiX-E/microglia`：只在其发布面真的出现新子路径时才更新用户指南；本轮是计划，不动外部文档（外部文档只描述已发布能力）。

---

## 10. 剩余步骤总表（S 线与 P 线，标注并行）

| # | 线 | 步骤（轮次） | 并行性 | 时间 | CNY |
|---|---|---|---|---:|---:|
| 1 | P | P0 契约 + 无状态服务端 + 默认 SQLite 后端 + 测试基建 + 接口冻结（PR1–PR5） | 串行，阻塞全部 P | 11.5 h | 0 |
| 2 | S | R528 零调用 48k 60 条残差解剖 | **与 P0 并行** | 3 h | 0 |
| 3 | P | A `./ingest`（PR6–PR11） | 与 B/C/D/E 并行 | 13.0 h | 0 |
| 4 | P | B `./factory`（PR12–PR17） | 与 A/C/D/E 并行 | 14.0 h | 0 |
| 5 | P | C `./grader` → `./annotate` → `./runner` → EvalOpt（PR18–PR25） | 与 A/B/D/E 并行（最长线） | 19.0 h | ≤3.0 |
| 6 | P | D `./analytics`（PR26–PR30） | 与 A/B/C/E 并行 | 11.0 h | 0 |
| 7 | P | E 服务端路由 + MCP + UI 契约（PR31–PR34） | 与 A/B/C/D 并行；PR32 需各线接口 | 8.0 h | 0 |
| 8 | S | R529 影子定价确认（条件：R528 过门） | 与 P 并行 | 2 h | 0 |
| 9 | P | F 通用装配指南 + 示例宿主 + conformance + 试点（PR35–PR38） | 需 A/B/C 完成；PR38 需 D | 9.0 h | ≤5.0 |
| 10 | S | R530 / R531 付费配对臂与复现（条件：影子门通过） | 与 P 并行，付费串行 | 4 h | ≤6.0 |
| 11 | 合并 | 汇合里程碑 M1–M7 + 发布门 + 两仓文档同步与巡检 | 每轮尾随 | 约 5.5 h | 0 |

**合计**：P 线 38 轮 / 85.5 h / ≤¥8.0；S 线最多 4 轮 / 11 h / ≤¥6.0；并行后墙钟约 44–48 h。

---

## 11. 风险与回退

| 风险 | 触发信号 | 回退 |
|---|---|---|
| `node:sqlite` 在某宿主不可用 | 动态 import 失败 | 自动退到 `better-sqlite3` peer，再退到 `StorageUnavailable` 并给出修复指引（不崩溃） |
| 无状态改造破坏旧路由 | 响应字段 diff 非空 | PR2 即冻结回归快照；不过门不合入 |
| 竞品口径随时间变化 | §4 的公开文档口径更新 | 用固定版本口径 + 用例编号；变更走新编号并保留旧编号弃用记录 |
| 付费臂超预算或 429 风暴 | 调用数或金额超预注册上限 | 立即停、记账、回退为影子零调用路径 |
| 新子路径侵蚀零依赖与包体 | `audit:repo` / `bundle:size` 红 | 门禁即红；不得调整预算了事，除非像 R527 一样写明理由并单独评审 |
| 产品侧引入评测逻辑 | 守卫扫到 `./eval` 被产品子路径 import | 守卫失败；产品与评测严格分层 |

---

## 12. 完成定义（产品侧）

1. 六个新子路径按 §2 存在、导出与依赖方向正确，SDK 运行时零依赖保持。
2. 服务端无状态、可嵌入四种形态、存储单一契约、默认单机后端可一键起（`:memory:` 或文件）。
3. 三条产品线（宿主遥测、HITL 反馈、产品分析）在**不改被集成产品库**的前提下接入。
4. 评测集具备条目 CRUD、快照、`tag`/`as_of`、split、过滤、diff、五格式导入导出与 G1–G7。
5. 评分器先校准后上岗；校准证据进控制面；未校准被门禁拒绝。
6. `pass@k` / `pass^k`、配对统计、聚类重采样、功效与 Harness Card 可复现且经模拟验证。
7. 分析快照覆盖四个标签页口径并加 Quality；分桶、保留、隐私、空态语义完整。
8. EvalOpt 周期从数据集与标注取偏好对，在确认集上一次性评估，证据可回放。
9. 单元/契约/属性/集成/协议/竞品/安全/性能八类测试通过，覆盖率与门禁达标。
10. 指南、示例宿主、conformance kit 与试点报告齐备；凭据只经环境变量或宿主注入。
