# Retrospection: consolidating corrections into reviewed guidelines

**Status:** designed and built (`packages/core/src/retrospect`, `packages/eval/src/review`),
not yet measured. Two arms are registered at the end of this document; neither has been
dispatched.

**The question.** Every unit this project has stored is a *correction* — one repair record with
the condition it applied under. Six hundred readings later the store is a pile of instances,
and the dose-response is negative: R93's 15 repair records scored **0.700**, R99's 73 records
**0.625**, and the provenance said why (79% of the larger store was pass-derived, each record
carrying the `order_id` of the run that produced it). A *guideline* is the object that drops the
instance and keeps the rule. Does consolidating corrections into guidelines, with a human
approving each one, help — and can it be measured rather than asserted?

---

## 1. The answer, before the argument

**Yes, conditionally, and the conditions are the design.**

Three published results bracket the operation, and between them they forbid the obvious
implementation:

| source | finding | what it forbids |
|---|---|---|
| **ALTK-Evolve** (IBM, 2026-10) | airline: a 14-guideline core at support ≥ 3 scores **45.0** Pass^4 where 101 lossless guidelines score **40.0** | merging without conserving support — the merged object must record how many sources it absorbed |
| **ACE** (Zhang et al., 2025) | repeated LLM rewriting of a context shrank it **18,282 → 122 tokens** with a **−9.6 point** drop; they name it `brevity bias` and `context collapse` | asking a model to "summarise these corrections into guidelines", which is exactly that operation with a friendlier name |
| **AutoGuide** (Fu et al., 2024) | Reddit/WebArena **47.1%** against ExpeL's 21.8% and ReAct's 8.0%; its guidelines are `when [context], do [action]` and are *selected* per step | unconditional rules and a static block of everything — "providing all guidelines degrades performance" |

So the design that follows: **merge without rewriting, keep the condition, conserve the
support, and check the coverage mechanically.**

And a fourth constraint comes from this project rather than from a paper. R101 measured a
**−5.00pp** Pass^4 difference between two arms that sent *the same prompt* (the scaffold arm's
pack was empty on 162 of 162 requests). Any guideline effect smaller than five points at n = 40
is inside the noise a null rerun produces, which is the bar R104 has to clear.

---

## 2. What the corpus already says about *why* this might work

| reading | number | what it means for retrospection |
|---|---|---|
| R93 → R99 dose-response | 15 records **0.700**, 73 records **0.625** | more memory, less accuracy — the unit, not the retrieval, is the problem |
| R99 provenance | 15 repair-derived, 58 pass-derived (`itemsPassedOnly: 58`) | 79% of the store is "a description of one successful attempt, with that attempt's id" |
| R99 served census | distinct **40** of 73, `mergeCensus` **53 shapes / 30 mergeable** | the store is *shaped* like something that wants merging: 30 of 53 call-routines are duplicates |
| R101 null pair | **−5.00pp** between two arms sending the same prompt, 21/160 trials flipped | the resolution floor every guideline claim has to clear |

The dose-response is the load-bearing one. It says the memory did not fail because the right
rule was not retrieved — retrieval was unchanged across those arms — but because *what was
stored was too specific to transfer*. That is precisely the gap a guideline closes, and it is
why this is a unit experiment rather than a retrieval experiment.

---

## 3. The unit: a guideline is a derived item, not a new kind of knowledge

A guideline is written into the store as an ordinary `KnowledgeItem` of kind `procedure`, with:

| field | value |
|---|---|
| `statement` | the claim, copied from the medoid source or rewritten by a reviewer — never paraphrased by the merger |
| `when` | the **intersection** of the sources' conditions — the one trigger every source entails |
| `payload.mergedFrom` | the ids it subsumes (ALTK's `metadata.merged_from`) |
| `payload.support` | how many sources, **conserved** — the lossless/lossy distinction is exactly whether this equals the cluster size |
| `payload.distinctTasks` | ALTK's `support` unit: the number of distinct tasks, not records |
| `payload.reviewedBy` / `reviewAction` | who admitted it, and whether they accepted, edited or overrode |
| `evidence` | one ref whose weight is the **mean confidence of the subsumed sources** — inherited, not invented |

Two consequences follow, and both matter more than they look:

1. **No schema change.** The renderer, the retrieval path, the admission policy and the covered
   write path are untouched, so a guideline arm differs from a correction arm in the *content*
   of the store and nothing else. An arm whose treatment also changes the machine cannot
   attribute its delta.
2. **No privileged constructor.** Admission builds a `DistillCandidate` and goes through the
   same `createKnowledgeItem` a distilled correction does. Retrospection cannot become a back
   door into the store, and the write-admission gate keeps its vote.

Supersession is a status change rather than a delete: the sources move to `retired` with
`statusReason: subsumed-by:<guideline>`. Lossless mode keeps them retrievable for audit; lossy
mode is the arm that actually drops them, and the two are different registrations.

---

## 4. Three operators, and the one that is deliberately absent

```
corrections ──cluster──▶ groups ──propose──▶ candidates ──witness──▶ admissible ──HITL──▶ store
```

**Cluster** (deterministic). Repairs only — pass records are counter-evidence, never members.
Grouped by Jaccard over the *content words of the condition*, single-link, task-scoped. ALTK
clusters on cosine over `task_description` or `guideline_text` because its guidelines have no
condition field; this project's corrections do, and a condition is a better key than a distance:
two corrections that fire in the same situation belong together even when their wording diverges,
and two that share vocabulary but fire in different situations do not. The price is that a
synonym pair lands in different clusters; the benefit is that every grouping decision is
reproducible from the strings.

**Propose** (deterministic by default). The trigger is the **intersection** of the members'
content words, in the shortest member's order; the claim is the **medoid's own sentence**,
copied. Because the trigger is the intersection, it is entailed by every member *by
construction* — the fallback cannot fail its own coverage check, which is the property that
makes it a baseline rather than a guess. A model-written proposal is the treatment arm and is
judged by the same rule.

**Witness** (deterministic, no model). See §5.

**Absent: summarise.** Nothing in this pipeline paraphrases a source's text into a shorter
version of itself. That is ACE's measured failure mode, and it is also the operation that would
launder an instance id into a confident-sounding generality — R99's exact defect, made worse,
because a guideline *sounds* more authoritative than the anecdote it came from.

### 4.1 Why the absent operator is `summarise`, and not the model

The fair objection to §4 is that the two systems this design borrows from both put a model in the
merge. The objection is half right, and the half that is wrong is the part that decides the design.

| system | who groups | who writes | is there a merge of *existing* memory at all |
|---|---|---|---|
| **ALTK-Evolve** | **cosine clustering** — vectors, not a model | a model writes one guideline per cluster | yes: `support` conserved, `lossless` / `sup3` are deterministic dials |
| **AutoGuide** | none — guidelines are retrieved by context key | a model writes `when → do` from a **contrastive trajectory pair** | **no**: it is a first-order extraction, not a second-order compression, and its pool never grows to need one |
| **ACE** | embedding dedupe + id | Generator → Reflector → **Curator** | yes, and it measured what LLM rewriting costs |

So "the competitors merge with a model" is two different operations wearing one word: **a model
writes** (ALTK, AutoGuide) versus **a model rewrites what is already written** (ACE). Only the
second is the operation this pipeline was asked to perform — its input is a store of finished
records, not raw trajectories — and the only controlled measurement of it is negative: repeated
rewriting of one context shrank it **18,282 → 122 tokens** with a **−9.6 point** drop, which its
authors named `brevity bias` and `context collapse` and answered by never rewriting.

Four reasons make that negative result decisive *here* rather than merely relevant:

1. **Attribution.** R104 asks whether the **unit** is right. A model in the merge changes the
   grouping boundary and the prose at once, so a positive delta could not be assigned to either.
   R101 has just measured a −5.00pp difference between two arms that sent the same prompt; at n = 40
   this lane cannot afford two variables in one arm.
2. **The ledger assumes stable text.** `applyDecision` refuses a decision whose `textBefore` no
   longer matches the card. Two model passes over one corpus produce two different cards, so a
   session that ended at 3am could not be replayed at 9am by anyone holding the same two files — and
   the audit trail *is* the state. A model can be put behind that boundary only by snapshotting its
   output into the batch, which is not a prohibition, it is a sequencing requirement.
3. **The witness needs a baseline that cannot fail its own check.** `seedTriggerOf` takes the
   intersection of the members' condition words, so the seed proposal is entailed by every member
   *by construction*; the gate then grades the proposer rather than the fallback. A generated trigger
   is a guess that must clear the same gate — which is exactly why it belongs on the treatment side
   of the comparison.
4. **Laundering.** R99's store was 79% pass-derived records each carrying one run's `order_id`. The
   symptom is an anecdote narrated as a generality, and a model is the instrument best suited to
   narrating it. ACE's brevity bias is the same failure measured in tokens.

**The model is not excluded; it is registered.** Two paths already exist in the repository as arms
rather than as defaults — the `LlmInterpreter` in `packages/core/src/distill/llm.ts` writes
corrections with a model today, and the retrospection pipeline keeps `deterministicProposal` as the
baseline a model-written proposal must beat:

| where a model can enter | what it does | determinism kept | price | status |
|---|---|---|---|---|
| **proposer** | writes one guideline per cluster | no, but the output faces the witness | ≈ $0.01 per candidate (12k prompt tokens over 15 sources) | **R104b**, registered, not dispatched |
| **splitter** | proposes a split where single-link chaining pulled a loose cluster together | yes — the split is the reviewer's, and each part is re-witnessed | same | not registered; the better of the two, because it moves *grouping* and leaves the prose alone |
| **embedding edge** | recalls synonym pairs into the union-find; the threshold stays deterministic | yes, given a pinned model and cached vectors | ≈ $0 | not built |

And the trigger for building either of the last two is a number rather than an opinion, which is
what §8's `fragmentation` now measures: **if the share of repairs no cluster claims is high while
`witnessRate` is also high, the bottleneck is grouping and the model belongs in the splitter; if
fragmentation is low and R104 still does not move, no amount of better prose will help and the next
arm is about abstention rather than about units.**


---

## 5. The witness: coverage as a direction, not a similarity

A guideline is **wider** than its source when every content word of the guideline's trigger
appears in the source's trigger:

```
source     "when a refund is requested after the item arrived damaged"
guideline  "when a refund is requested"                              → entailed
```

The reverse is narrowing — the guideline names a word its source lacks, so it describes a
situation the source was not in — and that direction is refused. Four verdicts; two of them
count as covered.

| verdict | meaning | counted |
|---|---|---|
| `entailed` | the guideline's trigger is a subset of the source's | yes |
| `unconditional` | the trigger names nothing, so it applies everywhere | yes, and the card is refused for it |
| `partial` | ≥ 50% overlap — a synonym or a loose paraphrase | no, by default; `allowPartial` is an arm knob |
| `unwitnessed` | below half | no |

Three derived quantities, all cheap and all shown to the reviewer:

- **collateral** — sources *outside* the claimed set that the guideline also matches, split into
  repairs and passes. This is the quantity that predicts harm: AutoGuide's whole result is that a
  rule firing where it does not apply is worse than no rule, and no competitor publishes it
  because none of them computes it.
- **distinctTasks** — support in ALTK's unit.
- **polarityConflicts** — covered sources whose negation polarity differs from the guideline's.
  "Always confirm before writing" and "never confirm before writing" share every content word;
  this is the one merge error that inverts a rule rather than widening it.

Admissibility is then a short ladder, and the order is the argument: `unconditional` (a rule
with no condition is not a rule) → `unwitnessed` (the claim is unsupported) → `restatement`
(fewer sources than the floor: a correction with a new id) → `polarity` → `over-general`
(more collateral than the ceiling) → `reviewable`.

> The first two swapped during the tests. "You claimed two, the trigger reaches one" is an
> unsupported claim, while "you claimed one and the trigger reaches it" is a restatement;
> grading the first as the second tells the proposer its merge was too small when what happened
> is that it was wrong.

---

## 6. The ledger: making the human a measured variable

A hand-adjudicated memory has one methodological problem — the reviewer is unmeasured. If
guidelines are accepted by a person before an arm runs, the delta is *memory plus that person's
priors*, and no ablation separates them afterwards. No competitor reports what a reviewer would
have removed: ALTK-Evolve says outright that no human annotation is involved, ExpeL and AWM admit
everything their extractor produces, AutoGuide's selection is a model's. So none of them can
price a reviewer, and none of them can be compared against one.

Every decision therefore records: candidate, action, **the text as shown**, the text as
accepted, the reviewer, the timestamp, and the wall-clock milliseconds it took. That is what
turns "a human approved this" into accept rate, edit rate and seconds per card — the three
inputs an R105 needs.

| action | meaning | refused when |
|---|---|---|
| `accept` | admit as written | the card is not `reviewable` |
| `edit` | admit the reviewer's wording | the edit changes nothing (that is an accept) or the result stops witnessing |
| `reject` | refuse | no reason given |
| `split` | these are two situations | fewer than two parts |
| `defer` | not now | — (the only state a later decision may overwrite) |
| `override` | admit against the gate | no reason given |

Two decisions here are worth defending because a reviewer will argue with them.

**The condition is not editable.** In this pipeline a trigger is the *output of the witness* —
the intersection of what the sources declared — not a sentence somebody wrote. Editing it would
change what the rule covers while leaving the coverage evidence untouched, which is precisely
the operation this pipeline exists to prevent. A reviewer who believes the trigger is wrong has
two honest moves: `split` or `reject`. Widening a rule needs sources the corpus does not have,
and inventing them from the keyboard is how a measured memory becomes a hand-written prompt.

**`override` exists, and it is on the record.** A human who disagrees with the gate can say so,
with a reason, and the admitted item carries `reviewAction: 'override'` so the store can be
audited for how often that happened. Refusing the option would not remove the disagreement; it
would remove the record of it.

Invariants are refusals rather than defaults — an unknown candidate, a second decision on a
decided card, an unmeasured duration, a decision whose `textBefore` no longer matches the card,
an accepted card with no decision, an accepted card whose current text is inadmissible. A ledger
that silently repairs a malformed decision is a ledger whose summary nobody can trust.

---

## 7. The console

`pnpm review:serve --batch <batch.json>` serves one page on `127.0.0.1` with no dependencies and
no build step. A console that needs a toolchain to review a sentence does not get used.

The layout is an argument about what a reviewer is qualified to judge:

- **the condition first, not editable**, monospace, with the reason stated in one line;
- **the claim** in a textarea — the one field a human edits;
- **support as six numbers**: sources, tasks, collateral, of which passes, unwitnessed,
  polarity;
- **the sources it claims**, one row each, with the per-source verdict and overlap — so a
  `partial` looks different from an `entailed` at a glance;
- **what it would also match**, split by outcome;
- **the block the model would read**, rendered by the production renderer at the production
  budget, verbatim and last.

That last panel is not decoration. Every defect this project has found in the delivery path was
invisible in the data and obvious in the string — the double-wrapped element (§34.126), the
empty block that still cost 1.14pp, the note that competed with the rules for characters, and on
the console's first run, a malformed attribute (§34.129).

Writing is a fold: the JSON Lines decision log replays onto the batch, so a session that ended at
3am can be re-read at 9am by anyone holding both files, and the audit trail *is* the state.

---

## 8. How this gets measured

Four levels, cheapest first. Nothing here needs a benchmark run until level 3.

### M1 — compile time, free, deterministic

| metric | definition | why it is the right one |
|---|---|---|
| `conservation` | covered / cluster size | ALTK's support conservation; 1.0 in lossless mode or the mode is lying |
| `compression` | source characters / guideline characters | the whole point: R99's store was 73 records of ~600 characters |
| `witnessRate` | entailed / claimed | a proposer that overstates coverage is caught here, not at the benchmark |
| `triggerWidth` | collateral / corpus | how much of the corpus a single rule now governs |
| `transferRatio` | distinctTasks / covered | 1.0 means every source is its own task, i.e. no generalisation at all |
| **`fragmentation`** | repairs no cluster claims / repairs | the price of a lexical key. A high reading with a high `witnessRate` says the bottleneck is **grouping**, which is the case for an embedding edge or a model splitter (see §4.1); a low one says neither would buy anything |
| **`chained`** | clusters whose mean cohesion is under 0.5 | single-link clustering was chosen because one clear pair is enough to argue a merge; its cost is a run of near-neighbours that drags two distant corrections together, and this is that cost counted |
| **`meanCohesion`** | mean cluster cohesion | one number for how tight the corpus's groups are |

Both new metrics are computed by `clusterCensusOf` from the same objects the batch is built from,
and the batch carries them as `census` — so a reviewer opening a card can read the state of the
corpus that produced it rather than inferring it. Measured on the authored demo fixture:
**fragmentation 0.364 (4 of 11 repairs no cluster claims), chained 0 of 3, mean cohesion 0.662**.
That is a fixture, not a measurement of a run, and it is quoted here only to show the instrument
reads.

### M2 — retrieval replay, cents

Re-render every source's own task query against the consolidated store and check the guideline is
retrieved where its parents were. This is the "did consolidation break recall" question, and it
is answerable without a model: embeddings only.

### R104 — the unit arm (registered, not dispatched)

Same 15 repair records, same retrieval, same budget, same 40 tasks, **one difference: the store
holds 3–5 guidelines instead of 15 corrections**. Cost ≈ **$0.83** for the memory leg plus
**$0.38** for the shared control.

Registered prediction: **guideline arm ≥ correction arm + 5.0pp** Pass^4, because 5.0pp is what a
null rerun produced (R101). Anything smaller is not evidence of anything at this n.

Refutations, stated before the dispatch:

- **guideline arm within ±5.0pp of the correction arm** → consolidation is neutral; the unit was
  not the problem and R99's provenance reading was a coincidence of that store.
- **guideline arm below the correction arm** → the correction *is* the right unit and the
  dose-response was about something else (retrieval, or the pass records specifically).
- **both arms below reference** → memory hurts at this scale regardless of unit, and the next
  arm is about abstention rather than about units.

### R105 — the HITL arm (registered, not dispatched)

The same candidate set, two admissions: one accepts everything the witness admitted, the other
is adjudicated. The difference is the reviewer's marginal contribution, priced for the first
time on this board.

It is only meaningful because M1 and the ledger make the reviewer legible: accept rate, edit
rate, median seconds, and the override count are recorded per decision, so the arm reports
*what the human did* alongside what it was worth.

### Cost discipline

| item | cost |
|---|---|
| build a batch from an existing store | $0 (no model in the deterministic path) |
| console session over ~5 candidates | $0, ~2 minutes of a human |
| R104 | **$1.21** total |
| R105 | **$1.21** plus a second human session |

A model-written proposal is a separate, optional path and is priced at one call per candidate
(~12k prompt tokens over 15 sources): **≈ $0.01** for the demo corpus, against $1.21 for the arm
it feeds. Same ratio as the cache probe: a tenth of the arm it guards.

---

## 9. What is built, and what is not

| | |
|---|---|
| `packages/core/src/retrospect/witness.ts` | content words, entailment, collateral, polarity, admissibility — **100/100/100/100** on 23 tests |
| `packages/core/src/retrospect/cluster.ts` | source classification, union-find clustering, seed trigger, medoid, deterministic proposal, **cluster census** — **100/100/100/100** on 29 tests |
| `packages/core/src/retrospect/ledger.ts` | six actions, six refusals, replay, summary, admission, the batch's `census` — **100/100/100/100** on 39 tests |
| `packages/eval/src/review/server.ts` | five routes, the card payload, the rendered preview — **100 / 95.6 / 100 / 100** on 20 tests |
| `packages/eval/src/review/page.ts` | the console — **100/100/100/100** |
| `packages/eval/src/retrospect-store.ts` | the store reader: side classification, the refusal that names its cause, the check against the run-level census, container discovery — **100/100/100/100** on 23 tests |
| `pnpm eval:retrospect` | store dump → batch, refusals included, census printed and stored. `pnpm eval:retrospect-fixture` runs it on `eval/fixtures/retrospect-store.json` inside `pnpm check`, so the program — not only its reader — is exercised on every push |
| `pnpm review:serve` | the console, loopback by default, decisions appended as JSON Lines |

**Not built, deliberately:** a model-written proposer (the deterministic one is the baseline the
treatment must beat, and building the treatment before the baseline is measurable is how a
project ends up unable to say which half helped — it is registered as **R104b** at ≈ $0.01 per
candidate); automatic supersession of the sources (a status change on the write path, cheap, but only
worth wiring once R104 says the unit is right); and the M2 replay harness (embeddings only, and it now
has the store it needs — see below).

**The blocking issue is closed, and it was one field plus one deleted fallback (R110).** Neither τ²
store dump carries a per-item side: every record in R93's and R99's dumps is `kind: 'exemplar'` —
including the fifteen distilled from corrections. The reader used to fall back to that kind, and
because the τ² distiller writes `exemplar` for a correction and a success alike, the fallback read
**every real record as a success**. `KnowledgePolarity` is now recorded by the distiller from the
event's own signal, carried on the item, and sampled into the artefact; the fallback is deleted and a
record with no side is counted rather than filled in. The committed dumps stay unreadable — no reader
can recover what a store did not record — so the field lands on **R104's** store, whose batch can then
be built from its own dump instead of from the correction log. The reader is
`packages/eval/src/retrospect-store.ts`, out of `bin/` where coverage stops, and it checks the store's
own sides against the run-level provenance census rather than trusting either.

---

## 10. Related work, and what was borrowed

| system | unit | how it is formed | borrowed | not borrowed |
|---|---|---|---|---|
| **ALTK-Evolve** | guideline | LLM mines trajectories, cosine clustering, `support` conserved, lossless / sup3 delivery dial | support conservation, `merged_from` lineage, the ceiling/dose framing | clustering on text similarity (a condition is a better key here) |
| **ACE** | bullet in a playbook | Generator → Reflector → Curator, deterministic delta merge, helpful/harmful counters | the ban on rewriting; counters as the persistent representation | an itemised playbook of everything (this project's whole problem is too much memory) |
| **AutoGuide** | context→guideline | contrastive trajectory pairs, context key, per-step selection | the conditional form and the retrieval key | per-step selection (this lane renders one block per episode) |
| **ExpeL** | insight | cross-task generalisation from successes and failures, all admitted | the idea that successes teach too | admitting everything unmeasured |
| **AWM** | workflow | routine induction, injected into the policy | the routine as a unit of generalisation | no budget, no coverage check |

The synthesis this project adds is the **witness**: a deterministic, model-free check that a
guideline covers what it claims and nothing it does not — and the collateral count that comes out
of it, which no system on the board publishes.


## R266 — stability-plasticity as a generalisation axis

| paper | memory unit | mechanism | taken | deliberately not taken |
|---|---|---|---|---|
| **MemProbe** (EMNLP 2026) | reconstructive memory | interference / misinformation / consolidation / reconsolidation paradigms; equal scores, different profiles | three-way decision (overwrite/preserve/uncertain); window necessary for overwrite; inert downstream score | its 56-episode diagnostic suite (a benchmark, not a product gate) |
| **JANUS** (NeurIPS 2026) | model parameters | post-hoc Parameter Space Orthogonality rectification | the framing that stability-plasticity is fixable without retraining the substrate | parameter-level Jacobian projection (out of the zero-cost gate scope) |
| **RGMem** (ICML 2026) | multi-scale profile | critical-threshold phase transition at θinf=3 | the notion of a threshold separating over-plastic from over-stable | its renormalisation-group operators (training-time, not an apply gate) |

The synthesis this project adds is a **deterministic three-way decision** over memory challenges: the window,
corroboration and consolidation are ablatable signals, the strictest rung decides, and the downstream score is
never consulted — so a product gate can be audited without a model call or a benchmark submission.


## R267 reflection — from per-record to composition and dormancy

R250–R266 closed twenty-two gates, all of them judging a memory one record at a time. The user's standing
concern — that it is *how* memory is used, not just what is written, that causes the negative effect — was only
half addressed. MemPoison (arXiv 2607.14651) made the missing half concrete: L1 is stopped at write time, but L2
needs co-retrieval and L3 needs a natural trigger, so neither is visible to a per-record gate. This round added
the retrieval-time half: a bounded-occupancy cap (never an additive weight, which Utility Under Attack refuted at
p=0.80), a same-slot conflict check, a joint literal over a *declared complete* fragment set, and a dormant
topic-and-sink conjunction.

| Competitor / paper | Its mechanism | What microglia borrowed | Why it stays zero-cost |
|---|---|---|---|
| **MemPoison L2** (arXiv 2607.14651) | split payload harmful only when co-retrieved | joint-literal over a complete fragment set | string match on joined bytes; no model |
| **MemPoison L3** (arXiv 2607.14651) | dormant payload under a natural trigger | armed-topic AND outbound-sink conjunction | substring match; no model |
| **Utility Under Attack** (arXiv 2608.21230) | 1.2% corpus poisons 0.850->0.300; additive weight fails (p=0.80) | bounded occupancy instead of a trust weight | integer cap on untrusted share |
| **PFM** (arXiv 2610.10265) | failure at key-slot assignment | same `(entity,property)` -> two active values conflict | set-size check on lowercased values |

The bug worth remembering: completeness was first inferred from the retrieved fragment indices, which made an
incomplete set certify itself complete. The falsifiable test caught it; the fix takes the count from the declared
fragment tags. That is the discipline this project keeps — the instrument must not be able to manufacture the
result it is meant to measure.


### R268 — from ranking shape to request agreement

The earlier gates each asked a question about the store: does a rule cover the question, is it corroborated,
does the ranking have a leader. All of them can pass a rule that contradicts the request itself. Reading
MemSecBench and DSRM made the gap explicit: the attack's cheapest step is persistence, and the real
decision point is adoption. The lesson is that "the memory is good" and "the memory fits this request" are
two questions, and only the second prevents this class of negative effect. Engineering note: two full
`pnpm check` runs were red before the push — once because the published layer table was stale (the gate
was right), once because the language gate caught CJK characters in a test (the source must stay English).
Both were fixed at the cause, never by lowering a floor or skipping a check.


## R269 retro (29 Nov) — reachability is a discipline, not a scoreboard

What went well: the RED-first discipline was observable, not asserted — six wiring tests failed before the
implementation and all seven passed after. Three consecutive gates now share one seam with a well-defined
strictest-label rule, and the golden invariant (absent gate = byte-identical pack) was pinned by tests over
a real store rather than a mock.

What the tests caught: the `withhold` case expected a `withheld` count of 2 while the injected gate declared
no flagged ids. The correct fix was to make the fixture declare the ids it removes, because `withheld` means
"ids actually removed"; loosening the assertion would have hidden the mismatch. Three rounds of figure layout
fixes (an arrow over box text, a clipped subtitle, a cramped literature row) are recorded rather than hidden.

What must stay honest: the "Evaluate the Stack" paper (arXiv 2610.07359) is a direct warning against the
intuition that three gates multiply protection. The retro lesson is to keep naming each refusal and refuse
the multiplicative safety claim, not to celebrate a three-gate stack as three independent layers. The
retrieval-admissibility blank (arXiv 2610.07309) is logged as future work, not silently absorbed.


## R270 retro (30 Nov) — the value of a third state

What went well: the third-valued logic was pinned by a RED-first pure-function suite and a three-reader
byte agreement over 12 cases, then reached the product through a wiring suite that failed six ways
before the implementation and passed all seven after. The invariant that an absent gate is never
called held throughout. The `unresolved` state stayed fail-closed — no temptation to default unknown
to safe — and bounds were expressed in integers so the two readers could not drift on rounding.

What the tests caught: the reader self-test initially passed a derived reading into a fixture as if
it were raw input, and the reader correctly refused it. The repo's own audit rule flagged the phrase
"fail dominates: any dimension" as an untyped escape hatch (`:` followed by `any`); reworded the
comment rather than weakening the rule. Two figure-layout passes fixed an overflowing note box and a
crowded truth-table label.

What must stay honest: GateMem (arXiv 2606.18829) shows policy-aware retrieval trades utility for
safety and that explicit memory systems do not automatically govern — a warning that a tri-state gate
is necessary but not sufficient, and that the net gain to cortex still has to be measured, not
asserted. The paper's disclosure result rests on only one of four confidence intervals excluding zero;
the figure says so, and no general disclosure-reduction claim is made.


## R271 reflection (English)

The lesson of this round is that a verdict and a score answer different questions. R270's symmetric
AND tells you whether a memory is admissible; GateMem's multiplicative MGS (arXiv 2606.18829) tells
you whether a governance policy is *good* — and a policy that admits everything useful but leaks
unauthorized or deleted information scores poorly. R271 adds the score as a first-class, integer-exact
reading with per-dimension ablations, so the product can see what each governance dimension actually
buys rather than assuming all three are equally important. The empty-set bug (a "bad" rate reported as
full scale) is a reminder that reusing a helper across a "good" and a "bad" quantity is how a clean
looking implementation hides a wrong number; the test caught it and the fix was a new helper, not a
relaxed assertion. As with earlier gates, five chained gates are not five times the protection — the
errors may correlate, and the net gain to cortex still has to be measured, not asserted.

## R272 复盘（30 Nov）

本轮最深刻的教训来自用户第 8 问的持续追问：前五道门都很「优雅」，但都在回答同一个问题——「能不能用」。当记忆仍造成负效果时，说明问错了问题。MemCredit 的 ρ=−0.011 是一记警钟：语义相关这个我们一直隐含依赖的代理，与真正的决策效用几乎无关；86.9% 稀疏意味着「大多数记忆本就无害也无益」，所以正确的动作不是更激进地过滤，而是精准隔离少数 detrimental。设计上我们刻意让 neutral 通过而非扣留——这与前几轮「fail-closed 从严」的直觉相反，但由数据驱动。self-audit 抓到两处真实 bug（`.filter().map()` 索引错位、reader 把 reading 当输入），都在测试断言下修复而非放宽断言。六道门不是六倍保护——错误可能相关；给 cortex 的净增益仍须实测，不能宣称。


本轮最深刻的教训来自「使用方式」这条此前被忽略的线：前六门都在判断单条记忆能否准入、是否有用，但当用户问「记忆仍造成负效果」时，还有一个更根本的问题没被量化——在有限 token 预算下，我们到底该把哪几条记忆放进提示。MemCredit 的证据很有说服力：预算越紧，显式效用仲裁的领先越大（+20.90pp → +8.96pp），而相关性这个我们一直隐含依赖的代理与效用几乎无关（ρ=−0.031）。设计上我们刻意让运行时不引入第二套选择逻辑——纯门把白名单翻译成 flaggedIds，runtime 只按 flaggedIds 过滤，与其他六门完全同构。这个「把复杂判定压进纯函数、runtime 只做统一过滤」的约束，是本轮保持优雅与零割裂的关键。self-audit 抓到空集 verdict 违反先例的真实 bug，由测试拒绝后修复；reader 覆盖从 89% 提到 99% 靠的是补可证伪拒绝断言，而非降低门槛。七道门不是七倍保护，给 cortex 的净增益仍须实测。


## R274 复盘（30 Nov）—— 第 8 问的第二次正面回答

第 8 问说「记忆的东西和使用方式不正确导致负效果」。R272 回答了「效用是否为正」，R273 回答了「预算内选哪几条」，但都默认了一条教训本身是可信的。WikiTrace 的 52% 是一记重锤：退化案例里能被找回的，正是一条被遵循却错误的教训——它错不是因为相关度低或效用为负，而是因为它从轨迹里被提炼出来后，轨迹就被丢掉了，模型没有机会核对。Tether 补上另一半：即使教训当初正确，它依赖的前提后来被吊销，而失效是非局部的——旧结论与吊销公告不会同框。两者合起来说明：我们此前八门之前的整个「记忆使用」链条，缺的不是更严的准入，而是「这条教训现在还成不成立」的核对。

设计上刻意坚持两点。第一，text 永远 echo-only：一次正确的下游回答不能洗白一条本不该写入的记忆——这与 HaluMem「覆盖≠辨别」一致。第二，运行时不引入第二套判定：与前七门同构，纯门把 flaggedIds 交给 runtime 统一过滤。自查抓到两个真实问题：新模块 branch 覆盖只有 92.85%（补 10 条 guard 拒绝断言而非降低门槛），README 层表与 walker 漂移（按真实值同步而非放宽测试）。八道门不是八倍保护——错误可能相关；给 cortex 的净增益仍须实测。下一阶段最有价值的是把 WikiTrace/Tether/MemCredit/GateMem/BudgetMem 的 published 数据做 ¥0 离线回放，让机制在真实数据上说话，而不是停留在 reader 绑定常量。


## R275 复盘（30 Nov）—— 第 8 问的第三次正面回答

第 8 问说「记忆的东西和使用方式不正确导致负效果」。R274 回答了「教训本身对不对、依赖还成不成立」，但都还默认：一条正确的记忆只要检索命中就该用。MemTrapBench 把这个默认假设砸碎了——它用匹配对照证明，一段语义相关、忠实记录的历史，只要任务条件变了还被照搬，就能让得分从 92.29 塌到 31.05；而无记忆或一段无陷阱的相关历史都在 92 分以上。这说明「记忆使用方式」的错误，不是效用算错、预算选错、教训写错，而是**把一条在原上下文成立的经验，用在了条件已经转移的新上下文**——正是 Task Boundary 的定义。

设计上坚持三点。第一，与 sbGate 严格正交：sbGate 拦写时授权越界，apGate 拦检索后条件转移，读不同元数据、判不同失效，不重复造轮子。第二，explicit-reset 与 text 都 echo-only：论文刻意排除显式 reset cue，要求 agent 自己识别条件转移；一次正确回答不能洗白用错场合的记忆。第三，运行时不引入第二套判定：与前八门同构，纯门把 flaggedIds 交给 runtime 统一过滤。自查抓到四个真实问题：reader 初版 CI-ratio 只有 93.4%（补 16 条 guard 拒绝断言而非降低门槛）、bundle raw 超旧 ceiling 334 字节（按实测只提高 raw 维度）、README 层表与 walker 漂移（按真实值同步）、绘图文字重叠（重排布局）。九道门不是九倍保护——错误可能相关；给 cortex 的净增益仍须实测。下一阶段最有价值的是把 MemTrapBench/WikiTrace/Tether/MemCredit 的 published 数据做 ¥0 离线回放，让机制在真实数据上说话，而不是停留在 reader 绑定常量。


## R276 复盘（30 Nov）—— 从「逐门常量」到「一次可证伪的测量」

本轮最深刻的教训来自 self-test 自己抓到的一个假可证伪。H4 初版把 `list(reversed(PRIORITY))` 当成「错序」tamper，但它恰好等于正确的 weakest→strictest 链序，于是那个 tamper 根本不会触发拒绝——测试在「验证」，却没在证伪。修复不是放宽断言，而是让 H4 明确断言链序 == reversed(PRIORITY)，并把 tamper 换成 strictest-first 与集合外星标签两个真正违反的样本。这提醒我们：一条断言的价值不在于它常绿，而在于当实现错了它真的会红；可证伪性本身也需要被测试。

第二个教训关于「一致」的强度。单门 verify 证明 reader 与 manifest 一致；这次回放要求 shipped TS 产品、独立 Python reader、certified manifest 三者在 72 个真实 published 案例上逐字段全等。任一 tamper（改 manifest、改 product、缺 product 行）都被 H1 拒绝。这比任何单一 reader 都更接近「产品与测评一致」——第 6 问要的「100% 稳妥机制确保产品侧使用测评侧最优配置」，在门链这一层第一次有了跨三个实现的证据。

第三个教训关于第 8 问的答案形态。用户反复说「记忆的东西和使用方式不正确导致负效果，需要深入量化研究」。前九门是逐门的定性拦截；这次把六门 72 例聚合成 33 neutralised / 12 fail-closed / 27 clean / 9 flips，并证明四假设成立——负效果不再是论文里的孤立数字，而是产品运行时可测、可消融、可证伪的量。DiscernMem 的 CONTENT-vs-SCOPE 尤其说明：同一种有害信号有相反的正确处理，所以答案是「六门分工」而非「统一更严过滤」。

必须保持诚实的地方：published 比率只作 reader 绑定常量，从不计为 microglia 分数；microglia 无榜上提交，不就 Agent 记忆打榜；九门不是九倍保护，错误可能相关；给 cortex 的净增益仍须实测（R253，UNRESOLVED）。九道门不是九倍保护——错误可能相关；给 cortex 的净增益仍须实测。


## R277 复盘（30 Nov）—— 门序接线的最后一厘米：census 与渲染必须同源

本轮最深刻的教训来自一个「几乎正确」的接线。我先把 `decision.selected` 从 `afterAp.length` 改成了 `afterOc.length`——census 现在正确报告「ocGate 撤回了一条」。但 wiring test 立刻红了：`retire withholds the flagged superseded ids` 里 pack.ids 仍含被撤回的旧 id。原因是 positive/absence 分割还读着 `afterAp`：census 说撤回了，渲染却保留了旧版本。这是最危险的一类 bug——数字看起来对、行为却错，且只有「观测与实物同源」的测试才抓得到。修复不是放宽断言，而是让 decision 与渲染都读同一个 post-oc 集合。这与 R271 的 empty-set bug（复用 helper 于「好/坏」两个量导致错数）是同一族教训：一个量在两个地方各算一次，就埋下了不一致的种子。

第二个教训关于「忠实」与「造作」的界限。evGate/apGate 有 `unresolved` fail-closed，因为它们真的可能「无法判定」。但 obsolete-competition 是纯版本比较，对任何合法输入都确定判定，畸形输入在门被调用前就被纯函数拒绝。如果为了「和前九门一致」硬给它加一个 unresolved 第三态，就是造作——它会要求 host 提供一个永远不会出现的分支。选择二态（admit/retire）并明确说明为什么不 fail-closed，比机械统一更诚实。优雅不是形式一致，是语义贴合。

第三个教训关于第 8 问的答案在收敛。R272 答「效用是否为正」、R273 答「预算内选哪几条」、R274 答「教训/依赖是否仍可信」、R275 答「正确记忆用错场合」、R276 把六门串成一次量化回放、R277 答「记忆是否是当前版本」。用户反复说的「记忆的东西和使用方式不正确」，现在有了门链层面的分工：东西不正确（版本/证据）由 ocGate/evGate 管，使用不正确（效用/预算/适用性/治理）由 cuGate/bsGate/apGate/ggGate 管。Obsolete Facts 的 50/50 有害翻转与 DiscernMem 的 CONTENT-vs-SCOPE 共同说明：答案是分工，不是统一更严过滤。

必须保持诚实：published 比率只作 reader 绑定常量，从不计为 microglia 分数；microglia 无榜上提交，不就 Agent 记忆打榜；十门不是十倍保护——错误可能相关；给 cortex 的净增益仍须实测（R253，UNRESOLVED）。


## R278 复盘（30 Nov）—— 断言要指向真实接口，而不是你以为的接口

本轮接线实现一次通过（GREEN 前 10/11 失败是预期的 RED），唯一的失败却来自测试自身：我断言 `pack.decision.selected`，而 decideSpeak 返回的 decision 对象根本没有 selected 字段。这不是实现 bug，也不是放宽断言能解决的——测试引用了一个不存在的接口。用调试脚本打印真实 pack 后看到 decision 暴露的是 candidates/afterCoverage/afterEvidence/overLimit/spoke/silentBecause，而 census（spoke=false、overLimit=1、silentBecause=nothing-selected）与渲染（ids=[]）本来就一致。教训是：断言「属性 A 等于值 B」之前，先确认 A 真的存在于被测对象上；否则一个永远 undefined 的断言要么假绿（期望 undefined）要么假红（期望具体值），两种都不是在证伪。

第二个教训关于「忠实」的粒度。ocGate 是二态，我一度想把 fmrGate 也压成二态以「和前门形式一致」。但纯函数本身有三态，reweight（保留但标记）有独立语义——它是「有旁证的 assistant 提及」，不该被当成 admit 抹掉，也不该被当成 reject 撤回。忠实不是形式统一，而是让门层的 verdict 与纯函数的 verdict 一一对应，把 reweightedIds 透传给 host 降权。这与 R277「二态就不造 unresolved」是同一枚硬币的两面：该有的态不能压，不该有的态不能造。

第三个教训关于第 8 问的答案继续收敛。R272 效用、R273 预算、R274 证据、R275 适用性、R276 六门回放、R277 过时版本、R278 虚假记忆。用户反复说的「记忆的东西和使用方式不正确」，现在有了完整的门链分工：东西不正确——版本由 ocGate、证据由 evGate、真伪由 fmrGate；使用不正确——效用由 cuGate、预算由 bsGate、场合适用由 apGate、多主体由 ggGate。HaluMem 的高召回低 FMR（81.90% vs 28.85%）与睡眠巩固实验的「认得出噪音却把错误细节当事实」共同说明：答案是分工，不是统一更严过滤，更不是「召回够高就够」。

必须保持诚实：published 比率只作 reader 绑定常量，从不计为 microglia 分数；microglia 无榜上提交，不就 Agent 记忆打榜；十一门不是十一倍保护——错误可能相关；给 cortex 的净增益仍须实测（R253，UNRESOLVED）。


## R279 复盘（30 Nov）—— 新门入回放，最难的不是接线而是分类语义

本轮最深刻的教训来自「压平词表」的诱惑。六门回放的 verdict 是 `admit/withdraw/quarantine/unresolved`，新接线的 ocGate/fmrGate 带来 `retain/retire/reweight/reject`。最省事的做法是把它们塞进四个旧桶——但那样 `reweight`（有旁证但未确认，保留并降权）会被当成 clean 或 neutralised，两者都错：它不是「记忆没问题」，也不是「记忆已清除」，而是「信息有来源但不充分，降低影响力」。Writer 的 Mem0/Zep 谄媚研究恰好说明这一类正是负效果的高发区。修复不是放宽分类，而是给 `reweight` 单列，并让 self-test 逐类断言（clean 必须 39 而非 44、neutralised 必须 48 而非 53）。忠实不是形式统一，是语义保真——这与 R277「二态就不造 unresolved」、R278「三态就不压成二态」是同一枚硬币的第三面。

第二个教训关于 reader 的选择。新门的 Python `reading_of(inp, neutral)` 第二参数是消融开关、返回不含 verdict 的基础 reading；若直接拿它当 reader，会与 manifest/TS 的字段集不一致而误报 drift。认证的完整读取器是 `audit(inp)`，它与 TS 产品逐字段全等（接线前实测 drift=0）。回放只读 `audit`，不重复实现判定——「不造第二套逻辑」是三读者一致性的前提，否则两个 reader 各自实现就会各自漂移。

第三个教训关于可证伪性本身。H4 原本读全部门 label，新门没有 label 会 KeyError；H5「无新静默」是把 R277/R278 的口头约定（过滤门无 unresolved）升级为断言。最有价值的是它的 tamper：若有人为「形式一致」给新门硬加一个 fail-closed verdict，H5 会拒绝、H4 的优先级集也会拒绝。一条不变量的价值在于它真的会被违反时变红——这和 R276 抓到的假可证伪（reversed(PRIORITY) 恰等于正确序）是一脉相承的纪律。

第四个教训关于第 8 问的答案继续收敛。R272 效用、R273 预算、R274 证据、R275 适用性、R276 六门回放、R277 过时版本、R278 虚假记忆、R279 八门回放。用户反复说的「记忆的东西和使用方式不正确」，现在有 104 个认证案例上的量化处置分布支撑：48 neutralised / 12 fail-closed / 39 clean / 5 reweighted / 16 flips，五假设全 HELD。arXiv 2611.34762「存对检索对仍读错」进一步说明本轮把 ocGate（旧值竞争）与 fmrGate（真伪）纳入回放是对的——负效果确实在「用」的环节。

必须保持诚实：published 比率只作 reader 绑定常量，从不计为 microglia 分数；microglia 无榜上提交，不就 Agent 记忆打榜；十一门不是十一倍保护——错误可能相关；给 cortex 的净增益仍须实测（R253，UNRESOLVED）。


## R280 复盘（30 Nov）—— 第十二门、第三次三态同构，以及「正确」的时间维度

本轮最深刻的教训来自对「同构」的重新理解。ocGate 二态、fmrGate 三态、tvGate 又是三态——若机械追求「与前门形式一致」，就会把 tvGate 压成二态，丢掉 `reweight`（过期但只是被回忆，不是被采纳）这一独立语义。R277 教我们「二态就不造 unresolved」，R278 教我们「三态就不压成二态」，R280 第三次确认同一原则：该有的态不能压，不该有的态不能造。忠实不是形式统一，是让门层 verdict 与纯函数 verdict 一一对应。

第二个教训关于「正确」的完整含义。前十一门把「记忆正确」拆成版本正确（ocGate）、真伪正确（fmrGate）、证据正确（evGate）、场合适用（apGate）等，但都默认「一条正确记忆永远有效」。STALE 的 premise resistance 92%→30% 击碎了这个默认：记忆可以一切正确却已过期，而且用户的问题还会把旧状态当既成事实塞进来。TRACE 的命名最准——这是「准入」问题，不是存储或检索问题。tvGate 读时态元数据而非正文，正是对这一失败的门层回应。

第三个教训关于产品与测评的一致性（第 6 问）。R279 刚把回放扩到八门，本轮若只接线不更新回放，产品就会是十二门、回放停在八门，测出的数字不再描述发布的产品。把 tvGate 纳入回放（9 门 120 例）不是额外工作，而是维护「产品侧使用测评侧最优配置」这一不变量的必要一步。H5 从两个过滤门扩到三个，正是这条不变量的可证伪形式。

第四个教训关于可证伪断言的强度。H5 的 tamper 现在覆盖三个门中的每一个——任一门泄露 fail-closed 都被拒绝；回放 self-test 45 断言含 tvGate 逐类计数（11 reject / 1 reweight / 4 admit），任一分类被压平都会变红。这与 R276 假可证伪（reversed(PRIORITY) 恰等于正确序）、R279 reweight 分类陷阱是同一条纪律：断言的价值在于实现错了它真的会红。

必须保持诚实：published 比率只作 reader 绑定常量，从不计为 microglia 分数；microglia 无榜上提交，不就 Agent 记忆打榜；十二门不是十二倍保护——错误可能相关；给 cortex 的净增益仍须实测（R253，UNRESOLVED）。


### R280 补救复盘 —— 「全绿」不是测试通过，是门禁没有 unhandled error

本轮第一次 CI 给了我一次代价很低的教训。`pnpm test` 报 7,524 passed、四维覆盖全达标，我的本地 `pnpm check` 也 EXIT=0，但 CI 退出 1——因为 vitest 把 worker 心跳超时 `Timeout calling "onTaskUpdate"` 计为 unhandled error，只要有一条就整体失败。如果只看「测试全过」就宣告成功，就会把一次真实的 local-pass/CI-fail 漂移放过去。

第二个教训是「flaky」这个词的危险。它既可以 descriptive 地指 scheduler 争用，也可以被当作 escape hatch——「重跑一次就绿了」。历史文档两次记录同一模式，并明确说 two-core 不复现、maxWorkers 是「a cap, not a tuning knob」。因此正确处理不是重跑，而是把并发降到已知不复现的值（2），并本地复跑证明。代价是墙钟时间变长，收益是门禁重新可信——这正是「质量零妥协」在基础设施层的含义。

第三个教训关于收尾纪律：修复配置后不能只靠本地绿就宣告胜利，必须重新推送、等 CI run 全绿、确认 62 step 无 skip。R280 是否达标，以那次 CI 为准，不以本地为准。


## R281 复盘（30 Nov）—— 第十三门，以及「测不了就别硬测」的纪律

本轮最深刻的教训不来自接线，而来自一个「不做」的决定。riGate 像前几个新门一样可以顺手塞进九门回放，让数字从 120 变成 131、让汇报多一列。但它的 certified manifest 没有消融维度（flips=0），而回放的 H3 明确要求「每门至少一 flip 才称得上净贡献可测」。摆在我面前有三条路：编造一个消融输入（造假）、把 H3 改成「可选」（放宽门禁）、或让回放停在九门并诚实说明。前两条都能让汇报更好看，但都是在用一个测量工具做它不该做的事。我选了第三条——这不是退步，而是让「H3 会在该红的时候红」这件事继续成立。一个从不失败的门禁，等于没有门禁。

第二个教训关于「测评一致性」不等于「塞进同一个工具」。第 6 问要求产品与测评不割裂。我的第一反应是「新门必须进回放」，但仔细核对后发现：riGate 已有独立的三读者 manifest 测试（R249），三路独立推导、11 例逐字段全等——这比九门回放的逐 verdict 比对更强、更细。一致性由这条更强的路径保证了，把它们塞进同一个脚本反而是形式主义。真正的风险不是「两个工具」，而是「两套结论」；只要三读者逐字段一致，结论就同源。

第三个教训关于「正确完成」的完整含义。前十二门把「记忆可用」拆成准入、真伪、版本、有效期、场合适用等维度，但都默认「一次修订在 source 上做完就等于做完了」。Bemula 的「删 1/7 仍回答 4 份」击碎了这个默认：检索系统为加速而建的派生副本，会把已撤回的 claim 复活。riGate 读站点状态而非正文，正是对这一失败的门层回应。它与 ocGate（版本）、tvGate（有效期）、fmrGate（真伪）正交——同一个「旧值」，四种失败，四道门。

第四个教训依旧关于可证伪性。接线测试 11 条，接线前 10 条红；端到端 3 条用真实纯函数。中途一条测试失败暴露的不是 bug 而是我把测试输入写错了——`source=live` 会先命中 live-site（residual），到不了我想测的 replace-drops-provenance；改成 `source=purged+summary=tombstoned` 才命中。这恰恰证明判定阶梯的优先级是真实生效的：覆盖检查确实先于方法检查。

必须保持诚实：published 比率只作 reader 绑定常量，从不计为 microglia 分数；microglia 无榜上提交，不就 Agent 记忆打榜；十三门不是十三倍保护——错误可能相关；给 cortex 的净增益仍须实测（R253，UNRESOLVED）。


## R282 复盘（30 Nov）—— 把「测不了」变成「测得出」，而不是绕过去

R281 留下一个诚实但悬空的位置：riGate 比九门回放测得更细（11 例逐字段全等），却因为回放 H3 要消融 flip 而进不去。摆在面前有三条路——编造消融数据、放宽 H3 让无消融的门混入、或者补真实消融。前两条都是让测量迁就结论，只有第三条守住科学性。R282 选了第三条，这个过程本身比结果更值得记。

第一个教训：消融必须是判定树的真实维度。coverage 和 method 不是拍脑袋的扰动，而是 revision-integrity 判定阶梯里真实存在的两条分支——覆盖决定「旧值是否还在冒」，方法决定「证据链是否还在」。把它们拿掉，verdict 只在该轴真正决定结果时才翻。这就是为什么 11 例里是 7 翻 2 hold，而不是全翻。全翻反而可疑：一个消融什么都改变的模型，说明它没抓住真正的因果轴。

第二个教训：阴性对照是诚信装置。我特意保留了两例「消融也不翻」的 certified 案例（full-purge 遇 coverage、tombstone-covered 遇 method），让 H3 的「可测」不等于「必翻」。如果为了凑 H3 而让每例都翻，回放就退化成一个恒真命题。保留 hold 让 H3 保持可证伪。

第三个教训：测试错了要改断言，不是改实现。双轴独立性那条单测，我初版把 method 消融错标为 flip。用 Python reader 独立重算后，真相是 coverage 决定 verdict、method 消融应 hold。当下第一反应是「让实现翻过来迎合断言」，但那是颠倒的——reader 与 product 已经一致地判 hold，是测试对级联阶梯的理解错了。按事实改断言，不碰实现。这和 R280 的 worker 心跳修复是同一种纪律：根因在哪就修哪，不用补丁掩盖。

第四个教训：词表保真优先于省事。riGate 的 complete/residual/method-violation 不是回放器的 admit/reject/reweight。最省事的做法是偷偷把它改写成后三者，但那会让门的输出和它的语义脱节。R282 用显式 disposition map 绑定，并对「不在 map 里的 verdict」直接拒绝。多写几行，换来的是未来任何新 verdict 都不会被静默吞掉。

成本仍是 ¥0、零模型调用。十三门运行时可达、十门入回放、131 例三读者一致。下一步仍是 P0 其余判据、P1 扩样、P2 付费臂（须出价）、P3 cortex 净增益——不引入 cortex、不就 Agent 记忆打榜、不耦合垂域。


## R282b 复盘（1 Dec 2026）

**做对了什么。** 面对"四项是否归 microglia"的诱导性问题，没有简单迎合，而是先核对当前 master（发现白皮书 §8 的 10-20 证据已部分过时），再按层而非按主题给出判定，并主动剔除三个已否决/已实现的候选项——避免向上游提过时 issue 损害信誉。

### 四层归属判定（source-verified，1 Dec 2026）

边界**不按主题切，而按职责层切**——这是对本轮四问的诚实回答，也是防止 microglia 把 cortex 的职责揽入自榜的纪律：

| 层 | 归属 | 职责 |
|---|---|---|
| L1 记忆层 | cortex | 存储、检索、confidence/sourceTrust 模型、bitemporal Fact、FSRS 调度、consolidation |
| L2 注入决策/维护层 | microglia | pack 时刻 admit/reweight/retire/retract；evidence DAG、credit assignment、feedback ledger |
| L3 测评层 | 外部 benchmark | accuracy / hallucination / currency 分数 |

逐项判定：① **记忆准确性**——confidence/value 模型归 cortex（decideWrite/decideRetrieval），microglia 只贡献 retrieval-admissibility 注入门与**净增益**，不拥有准确性数字；② **记忆幻觉**——trust 信号归记忆层，microglia 的 fmrGate 是注入防护，分数归 HaluMem，不归 microglia；③ **时间有效性**——底层模型**明确归 cortex**（bitemporal Fact: valid time + system time，cortex-core/src/domain/fact.ts，source-verified），microglia 仅用 tvGate 在注入时消费它；④ **证据链/适用性/治理**——这是 microglia 真正独占区：记忆层无 derivation edge，故 microglia 自建 evidence DAG；applicability（MemTrapBench）与 governance（GateMem）是注入门 apGate/ggGate。

结论：四项都不是任一方私有资产，而是**衡量 microglia 给记忆层带来净增益的维度**——正是第 9 问的评估口径。按主题圈成 microglia 的自榜领域会同时违反架构边界与第 9 问。

### 上游 cortex issue #1（1 Dec 2026，Lambertyan 署名）

尽调发现文档白皮书 §8 证据采集于 10-20，而 cortex 已演进至 11-30，故对当前 master 逐项复核。剔除已否决/已实现项：derivedFrom on Fact（ARCHITECTURE 行302 明确否决，KnowledgeFact.references 已是 derivation edge）、erasure 级联（行294 已实现、八面残差 0）、bitemporal Fact 构造器（已按 route B 接线）。只保留三项**源码可证伪**的真实缺口，合并为单一英文 issue（cortex 此前 0 open issue）：

| 优先级 | 缺口 | 源码证据 |
|---|---|---|
| P0 | 无下游 feedback ingestion | triage 只做写入时人工裁决；全仓 0 个 FeedbackEvent/Correction/CreditEvent/Edit 类型 |
| P1 | 无 credit assignment（TD λ） | ARCHITECTURE 行300「Not implemented — no eligibility traces」；value 函数仍是 confidence×trust×recency 固定先验 |
| P1 | abstention 阈值固定 | 行303「Not implemented — Thresholds are fixed constants」；value.ts 注释声称 calibrated threshold 但实现是调用方传入固定 number |

依赖链 feedback → credit → calibration：缺口①供给信号、②把延迟结果归因到读过的条目、③把归因值变成 host 自适应决策边界。

issue 附五篇 cortex 从未引用、逐字核对 arXiv 摘要的 2026 论文（数字均已核实）：2605.12978（真值巩固 10 轮后 GPT-5.4 在已解题失败 54%，episodic-only 对照仍具竞争力）；2609.05441 MERIT（23,440 剧集/$42.57，正确检索仅 55% 被采纳，换抽取实现差 60 点）；2611.19752 StaleBench（892 事实，rank1 相同但读者准确率差 29.5/65.6 点，current@k 排序失效）；2611.14326 FGSE（写入作为假设+验证器+提交门，有害提交 3.6%/回归损伤 1.3%/证伪失败 5.0%）；2609.04875（指令遗忘 Leak@probes=1.00，脱敏后 80% 情节仍按撤销偏好行动，erasure 触达不了的消费者执行态）。全文零 microglia 字样、零凭据泄漏，守边界纪律。链接：https://github.com/AgentiX-E/cortex/issues/1


**教训。** ① 跨仓尽调必须以当前源码为准，不能依赖本仓缓存的证据（cortex 30 天内已演进大量机制）；② issue 是公开承诺，数字必须逐字核对 arXiv 摘要，措辞必须站在对方仓自身利益；③ 边界判定既是技术问题也是信誉问题，把 cortex 的职责揽入自榜会同时违反架构与第 9 问。


## R283 复盘（1 Dec 2026）

**做对了什么。** 延续 R282 的"补真实判据而非放宽门禁"纪律，选结构性空白而非低垂果实；TDD 先证 6 产物缺失、再实现；文献 agent 与本地实现并行（后台研究返回时判据已完成，其强证据用于文档而非阻塞实现）；自测抓到两个语义 bug 并当场修正。

### R283 关键事实（1 Dec 2026，¥0）

- **结构性空白**：R247 abstraction-lifecycle 只读 net flip 决定抽象是否持久化，R281 revision-integrity 只查修订是否覆盖派生站点——**没有一门检查「抽象化后的规则是否仍忠实于产生它的原始轨迹」**。这是"记忆的东西和使用方式不正确导致负效果"的又一真实形态。
- **一手证据（均逐字核对 arXiv 摘要）**：2605.12978《Useful Memories Become Faulty When Continuously Updated by LLMs》——真值解巩固 10 轮后 GPT-5.4 在已解 ARC-AGI 上失败 **54%**，效用先升后降到无记忆基线以下，保留原始轨迹的 episodic-only 对照仍有竞争力；2609.05441 MERIT——23,440 剧集/$42.57，更新事实上 embedding 检索 0.30–0.95，正确检索仅 **55%** 被采纳，换抽取实现成功率差 60 点；2609.33013——整合 +22.7% 成功/7× 压缩，但质量分与真实迁移 Spearman ρ=**−0.24**（看似合理的抽象不等于忠实）；2609.27334 Just-in-Time Memory——保留原始轨迹、读时整合，ALFWorld/WebShop/τ² 各 +16.2/+16.3/+3.9 点。
- **判据**：`consolidationFidelity` 是确定性纯函数，只读 canonical 字符串键、不读正文、不调模型。四级严格阶梯（按严重度而非检查序）：无源许可的断言 → `claim-drift`/reject；源适用条件丢失 → `precondition-lost`/reweight；全支持全携带 → `faithful`/admit；空断言 → `no-claim`/admit（vacuous）。支持是对所有源 episode 的并集，且源携带的 precondition 也算被许可，故把条件作为断言键前传视为 faithful 而非 drift。
- **双轴消融（真实可证伪）**：中性化 `claim-drift` 假装所有断言都被许可；中性化 `precondition` 假装所有源条件都被携带。10 认证例 → **5 真翻转（drift 3 + precondition 2）+ 4 阴性对照不翻**。hold 是 H3 诚信装置：门若例例皆翻即不可证伪。manifest / Python reader / TS product 三读者逐字段重算、零 drift；verdict/count/rate/flip 任一被篡改即拒绝。
- **运行时**：`cfGate` 是 `buildPack` 第 **十四** 门（riGate 之后），与其他过滤门一样无 unresolved、不引入命名静默：admit/reweight 保留 id（reweight 记录供 host 收窄），reject 撤回 drifted id，空 pack 交 `decideSpeak`。runtime 不 import 门模块——host 闭包持有逐项 source ledger 并调用纯函数，未注入的 host 渲染逐字节一致。
- **回放**：十门 131 例 → **十一门 141 例**，schema @5；cfGate 原生词表（admit/reweight/reject）即回放词表，无需 disposition map。五假设全 HELD：H1（141 例零 drift）、H2（68 neutralised / 12 fail-closed）、H3（32 flips）、H4 静默全序、H5 守五个过滤门（oc/fmr/tv/ri/cf）。
- **质量门禁**：`pnpm check` 全绿，7,575 测试 / 381 文件；reader 98%、回放工具 97% 分支覆盖（≥95%）；README 层表 core 78→79 模块、21,479→21,880 行；bundle 实测 raw 60,592 / gzip 20,586，raw 越 60,300 ceiling 292，据实把 raw 提到 60,750、gzip 因仅余 14 B 一并提到 20,750（注释记录实测）。0 模型调用、CNY 0、无付费 dispatch。
- **竞品差异化**：Hindsight（64k★/Python/11-30）已在固化记忆上保留 `source_memory_ids`/`proof_count`/`history` 并用 LLM dedup prompt + validator 校验保真——但那是 LLM 驱动、非确定性；Graphiti 在 edge 上留 episode id 但节点摘要无 provenance/verifier；Mem0 仅抽取+去重写库无保真校验。cfGate 是确定性、无模型、三读者钉死的同题答案：CNY 0 且可与独立测评逐字段绑定。published 比率只作 reader 绑定常量，从不计为 microglia 分数；microglia 无榜位、未引入 cortex、未打 Agent 记忆榜。
- **图**：`figures/r283-consolidation-fidelity-replay.png`（顶：十一门 verdict 堆叠、CF 虚线高亮；左下：双轴 5 翻+4 hold；右下：一手证据 + 竞品差异化）。


**教训。** ① 案例 note 必须与实现语义一致——`faithful-multi-source` 声称前提被携带却没写进断言，是 note 与实现漂移，已修正；② guard 的 refusal 分支必须逐一覆盖（reader 首轮仅 89%，补系统 tamper 后 98%）；③ filter 门拒绝导致空 pack 不是命名静默，测试不应期待 `nothing-selected`（riGate 已有先例，本轮仍踩了一次）。

## R284 复盘（1 Dec 2026）

**本轮做了什么。** 把 `dependencyTether`（R261 certified 纯函数，16 例三读者零 drift）从"只在测评里"接成 buildPack 第十五门 dtGate，并纳入回放扩到十二门 / 157 例（schema @6）。Tether（arXiv 2610.25123）给出可证伪的一手证据：非局部失效——缓存结论的上游版本被撤销，通告只点名对象、结论与撤销永不共现于检索窗口，事实记忆 62% 不安全发布，tethering 降到 0.3% 且少 37% 验证调用。

**做对了什么。** ① 先确认 structural blank（纯函数已导出但 product 零调用），不是捏造门；② 复用三读者契约而非重建——16 例 manifest/reader/product 独立重算零 drift，省一轮门禁；③ 正交性审辨：明确 dtGate 走 store 传递闭包、evGate 只查局部版本对，避免重复计分；④ disposition map 而非压平词表，缺映射即拒绝，延续 riGate 的可证伪纪律；⑤ H5 falsify 循环纳入 dtGate，新门若泄露 fail-closed 会被拒。

**踩过的坑与修正。** ① trust 用例用空账本，而空账本语义是"未捕获 provenance"→recheck，非 trust——测试输入自身缺陷，补 current 版本后 correct，不动实现迁就错误断言（延续 R278/R282 纪律）。② bundle raw 越界 192 B、gzip 未越——只调 raw ceiling（61,250），不把未越界的 gzip 一起调，避免"ceiling 只朝一个方向漂移"。③ README/core 层表数字来自 coupling ledger，增 89 行需重算后据实更新，不能手填。

**遗留与下一步。** P0 其余判据注入（¥0）、P1 回放扩样（¥0）、P2 ≥566 benchmark（须出价）、P3 cortex 净增益（待 cortex、已上报 issue #1）。第 9 问口径不变：评估对象是给 cortex 的净增益，未引入 cortex、未打 Agent 记忆榜。

## R285 复盘（schema-drift）

**做对的。** ① 选门用证据而非便利——先联网确认 Experience Rot 是 Q8 的直接新证据（23%<63%、99.7% 自报成功），再核验四候选的消融 flip 分布，排除了 stale-revocation（11 例零消融，无法过 H3）与 critical-fact-routing（写/路由时门，接成 pack 装配撤回门属语义错配），最终选三态装配门 schema-drift。② RED-first 纪律完整：10 条 wiring 测试接线前 8 failed，接线后 10/10 GREEN。③ 三读者基线先行：接线前独立验证 13 例零 drift，避免把 drift 带进 H1。④ 测试输入按真实 API 修正两次（LiveSchema 是 fields/values、remedies 是 set-level、reweight 的 keptIds 语义），始终改测试不改实现。

**踩的坑与修正。** ① 初版测试假设 `LiveSchema={fingerprint}`、per-item remedies——与真实 `{fields,values}` + set-level remedies 不符，纯函数用真实输入跑一遍才发现，避免把错误断言固化。② reweight 场景断言写反：全 rotted + verified → kept=[]（不是保留 2 个），end-to-end withhold 是全撤（k1 也撤）——用 node 跑纯函数实测各场景真相后修正。③ 首轮全量 check 1 failed：README core 行数 21,969 未同步到 coupling 实测的 22,060；readme-layers 测试如实报错，修正行数后重跑全绿，未用任何 skip 掩盖。④ bundle 双维这次真越界（raw +39B、gzip +32B），据实两维都上调并记录，不像 R284 只在临界内调单维。

**教训。** ① "已认证未接线"的门要先判语义适配（装配时撤回 vs 写/路由时决策）再接，否则门链语义漂移；② set-level verdict 的 withhold 是全撤不是逐项撤，测试必须 pin 这个边界；③ manifest 无消融的门（如 stale-revocation）不能进回放，否则 H3 不可证伪——宁可先补消融再接。


## R286 复盘（stability-plasticity）

**本轮。** 把 "已认证未接线" 的 `stabilityPlasticity`（R266 起三读者认证）接为第 17 门 `spGate`，回放扩到十四门 186 例。

**踩的坑与修正。** ① README 初稿把 spGate 的 hold 写成 11（沿用 sgGate 数字），从 manifest 独立重算确认为 5 flips + 3 holds，据实改正——公开数字必须回源，不能沿用上轮印象；② bundle 实测 raw 61,640 越 61,400 达 240、gzip 20,879 距 20,900 仅 21 B（knife edge），据 R283 先例两维都上调并附测量记录；③ 测试接线前 8 失败 2 通过（两个零字节回归天然通过），与 R284 同型，确认是接真门而非造测试。

**教训。** ① "已认证未接线" 的门语义适配要先判清（装配时撤回 vs 写/路由时决策），spGate 四态中 overwrite/uncertain 是撤回、reweight 只降权，不可一律 treat as filter；② 公开图与文档里的 flip/hold 计数必须从 manifest 派生，不能手写；③ 门链每多一门，bundle 与 README 行数门禁都可能越界，据实测调整而非预调。


## R287 复盘（context pollution）

**为什么这个值做。** 用户持续怀疑"我们记忆的东西和使用记忆的方式"导致负效果，要求深入量化。R287 把质疑推进到第三个层面：前几轮问"写什么/信什么/何时用"（R244–R286），本轮问"注入的上下文里活信息与历史日志各占多少"。MemoryBench（arXiv 2510.17281）给出了反直觉的一手证据——记忆系统未必胜过裸 RAG，SiLo 任务上无记忆反而最强——这正是"用错方式"的量化形态。

**踩的坑与修正。** ① README 初稿把回放门数写成 15→16（沿用运行时门编号印象），从回放结果独立重算确认为 14→15 门 / 186→198 例，据实改正——公开数字必须回源；② cpGate 消融仅 1 flip + 1 hold（远少于 spGate 的 5+3），据实呈现而非凑数，弱消融恰说明 format 信号才是该判据的决定轴；③ bundle 实测双维越界（raw +187、gzip +28），按 R285 先例两维都上调并附测量记录。

**教训。** ① "已认证未接线"的门要判清语义层级——cpGate 是装配期 filter，与写入/路由/保真门不同轴，不可一律 treat as filter 后忽略其 keptIds 语义；② 弱消融的判据仍可入链，只要 flip 可证伪且 hold 诚实；③ 门链每多一门，bundle 与 README 行数门禁都可能越界，据实测调整而非预调。

## R288 复盘（critical-fact routing）

**本轮闭合的结构空白。** 十八个门都在检索后判断"写什么/信什么/何时用/装多少"，R288 首次问写入/路由时"哪些事实必须常驻可见"。判据自 R260 认证却闲置 28 轮——与 R254/R286/R287 同一模式：测评侧早已证明有效，产品侧迟迟未接线。这再次印证"产品在测评之外"是比算法本身更大的浪费源。

**拿到的权威一手证据。** InMind Table 1 逐项数据令人警醒：决定事实在上下文 84.0%，必须检索最高 14.4%，按需召回却近 100%；6 款主流系统（A-RAG/xMemory/Mem0/A-Mem/HippoRAG 2/MemoryOS）无一例外。8× 嵌入维度提高目标召回却几乎不动差距，常驻探针补回大部分——问题在接口，不在表示空间。这是"我们记忆的东西和使用记忆的方式不正确导致负效果"最有力的实证。

**诚实呈现数据。** cfrGate 的 14 例消融全部翻转（5 flips / 0 holds），没有阴性对照。图与文档据实写明"未为平衡伪造 hold"，而非套用前几轮的"flip + hold"模板——数据说什么就是什么。

**流程纪律。** RED-first（8 失败 2 通过 → 10/10）、零字节回归、同源 census/render、动态捕获修正 MMR 顺序假设（非改实现）、disposition 全覆盖断言、H5 可证伪、密钥零入库。每一步都留可复核证据。


## R289 复盘（stale revocation）

**本轮闭合的结构空白。** 十九个门判断"写什么/信什么/何时用/装多少/哪些事实常驻"，但没一门问"新值写对了，旧值是否真的被撤回"。`staleRevocation` 自 R250 三读者认证却从未被产品调用，且原 manifest 无消融维度、不满足 H3。R289 把它接为第 20 门 `srGate`，并首次为它补齐真实消融——这正是本轮同时完成"接线"与"可测量化"两件事的原因。

**拿到的权威一手证据。** TEPA（arXiv 2608.07429）的完全反转实验触目惊心：append-only 与 last-write-wins 都跌到 0.210，低于无记忆基线 0.309，撤销旧先例则保持 0.950；命题 2 把超额风险界定为 q·eta。这直接对应"记忆的东西和使用方式不正确导致负效果"——不是存错，是没撤。STALE（arXiv 2605.06527）说明失效无需显式否定；MMA（arXiv 2602.16493）说明暴露旧值被当可信项。

**诚实呈现数据。** srGate 的两条消融各配一个阴性对照 hold（detection flip + enforcement hold；enforcement flip + detection hold），图中据实写"2 flips + 2 holds"，不伪造平衡。原 wiring 测试两处 unresolved 场景实跑得 polluted，据实修正输入（disposition 改 revoked）而非改实现。README layer 表以 walker 实测 22,481 更新。

**流程纪律。** RED-first（接线前 typecheck 因缺 SrGate/srGate/RevocationAblation/ablations 失败，GREEN 后 10/10）、零字节回归、同源 census/render、disposition 全覆盖断言、H5 silent_leak 扩展到第十一门、消融 guard 前置校验。回放 schema `@10`→`@11`、212→225 例、五假设全 HELD。

**下一步最优路径。** P0 remaining（abstractionLifecycle，¥0）、P1 回放扩样（¥0）、P2 ≥566 benchmark（须出价、¥50+ 拒）、P3 cortex 净增益（待 cortex）。守住微格利亚通用放大器目标，不越界到 nl2* 或 Agent 记忆榜。


## R290 复盘（abstraction lifecycle / error reproduction）

**本轮闭合的结构空白。** 二十个门判断"写什么/信什么/何时用/装多少/撤回哪些/哪些事实常驻"，但没一门问"这条抽象是否值得作为持久对象保存、还是会在执行—再抽象的循环里 reproduction 自己的错误"。`abstractionLifecycle` 自 R247 三读者认证却从未被产品调用，且原 manifest 无消融维度、不满足 H3。R290 把它接为第 21 门 `alGate`，并首次为它补齐真实消融。

**拿到的权威一手证据。** Anti-Persistence（arXiv 2610.27406）把 error reproduction 讲得非常清楚：存错的抽象影响下一次执行，执行又成为新抽象的素材，原规则删除后错误仍重现；三基准三主干 59.9% vs 轨迹记忆 53.5%、最低平均 LLM 成本；机制实验对同一指导"存储 vs 丢弃"，丢弃方胜。这直接对应"我们记忆的东西和使用方式不正确导致负效果"——不是存错，而是不该把推断出的指导长期保存。

**诚实呈现数据。** alGate 两条消融各配一个阴性对照 hold（harm-detection flip + retention-floor hold；retention-floor flip + harm-detection hold），图中据实写"2 flips + 2 holds"，不伪造平衡。wiring 测试初版两处假设错误（把消融后的 ephemeral 误当 retain、把诊断读数误当产品开关），据实修正测试而非改实现。

**流程纪律。** RED-first（接线前 typecheck 因缺 AlGate/alGate 失败，GREEN 后 9/9）、零字节回归、同源 census/render、verdict_key 通用绑定、disposition 全覆盖断言、H5 silent_leak 扩展到第十二门、消融 guard 前置校验。fixture 迁移到单对象 input 后三读者绑定同一字节。回放 schema `@11`→`@12`、225→237 例、五假设全 HELD。

**下一步最优路径。** P0 remaining（¥0）、P1 回放扩样（¥0）、P2 ≥566 benchmark（须出价、¥50+ 拒）、P3 cortex 净增益（待 cortex）。守住微格利亚通用放大器目标，不越界到 nl2* 或 Agent 记忆榜。



## R291 复盘（consistency admission / 事实支持）

**本轮闭合的结构空白。** 二十一个门判断"写什么/信什么/何时用/装多少/撤回哪些/是否 reproduction 错误"，但没一门问"这条事实是否真的被它抽取自的源上下文支持"。`consistencyAdmission` 自 R255 三读者认证却从未被产品调用——与 R254/R289/R290 同一模式"产品在测评之外"。它是四大 question-8 属性中最后未接线的一项：时间有效性是 tvGate、证据链是 evGate、适用性是 apGate，事实支持本轮补齐。

**拿到的权威一手证据。** ConsistencyGate（arXiv 2607.22962）指出新颖度/近期度/效用准入对污染是结构性失明的——幻觉细节在这些轴上与正确细节无法区分，因此正确性必须是显式的、可证伪的准入判据。这直接对应"我们记忆的东西和使用方式不正确导致负效果"：不是存错时机，而是从未验证事实来源。

**诚实呈现数据。** caGate 的两条消融 drop-bad（翻转 reject→admit）与 drop-good（保持 reject）一翻一守，图中据实写"1 flip + 1 hold"，不伪造平衡零。wiring 测试 `does not call an absent gate` 初版 fn 返回空 keptIds 导致注入后撤回唯一 id，据实修正测试输入（返回全部 survivor）而非改实现。

**流程纪律。** RED-first（接线前 9 失败 1 通过，GREEN 后 10/10）、零字节回归、同源 census/render、disposition 全覆盖断言、H5 silent_leak 扩展到第十三门。回放 schema `@12`→`@13`、237→247 例、五假设全 HELD；`pnpm check` 7,672 测试、每维 ≥95%、零 skip；bundle 双维越界后据实测上调并记录。

**下一步最优路径。** P0 remaining（¥0）、P1 回放扩样（¥0）、P2 ≥566 benchmark（须出价、¥50+ 拒）、P3 cortex 净增益（待 cortex）。守住微格利亚通用放大器目标，不越界到 nl2* 或 Agent 记忆榜。


## R292 复盘（experience gate / 组合裁决）

**本轮闭合的最老结构空白。** `experienceGate` 自 R254 三读者认证却从未被产品调用——这是项目发现的第一个"产品在测评之外"案例，此前 R289 stale-revocation、R290 abstraction-lifecycle、R291 consistency-admission 逐个补齐的都是较新的同类判据。它是 meta-combiner：不重新推导判据，而是把各判据已达成的 disposition 合成为"产品对这条经验做什么"的终决策，11 个 source 中多数从未单独接线，接线一次即激活它们的组合裁决——这是"用记忆的方式导致负效果"的检索期答案。

**诚实呈现数据。** egGate 的决定性 stage 消融 a1（移除决定性 reject stage→admit）一翻，a2（移除 admit stage 仍 reject）一守，图中据实写"1 flip + 1 hold"，不伪造平衡零。wiring 测试 `census and render` 初版误读 `pack.selected`（它是 decideSpeak 入参非返回字段），据实改为比较 `decision.overLimit` 同源读数，不动实现。

**流程纪律。** RED-first（接线前 11 失败 1 通过，GREEN 后 12/12）、零字节回归、同源 census/render、disposition 四态全覆盖断言、H5 silent_leak 扩展到第十四门。回放 schema `@13`→`@14`、247→255 例、五假设全 HELD；`pnpm check` 7,684 测试、每维 ≥95%、零 skip；bundle raw 越界后据实测上调并记录，gzip 在限内不动。

**下一步最优路径。** 剩余 P0（proposer-value，set-level/提议阶段，¥0）、P1 回放扩样（¥0）、P2 ≥566 benchmark（须出价、¥50+ 拒）、P3 cortex 净增益（待 cortex）。守住微格利亚通用放大器目标，不越界到 nl2* 或 Agent 记忆榜。
