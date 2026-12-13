# Microglia — Product Whitepaper

**A headless feedback flywheel for agentic workflows**

Version 1.0 · 2026-10-20 · Author: Lambertyan · Status: decision document, pending approval

> **Scope note (R248, 28 Nov).** This whitepaper uses `nl2charts` as the reference host, consistent with the
> standing scope: microglia is a **generic memory capability amplifier** that a host embeds; it competes only in
> *memory-augmented task success* (LongMemEval / LoCoMo / BEAM / MemoryAgentBench and memory-on/off ablations).
> NL2SQL / text2charts / data2charts are `AgentiX-E/nl2charts`' competitive field — microglia owns no core vertical
> function there and is decoupled from them. Benchmarks in this document that are NL2SQL (BIRD, Spider) are read as
> *host task scores*, never as microglia targets; their value to this project is as a hostile test bed for a memory
> pack and as same-unit ablation controls. `classifyCompetitionDomain` (R248) enforces this reading in code.

---

## 0. Document contract

This document answers four questions.

1. Is "turn HITL feedback into reusable agent knowledge" a valuable direction? — §3, §4
2. Who leads the field, academically and commercially, and what do they measure? — §5
3. Is a headless npm library the right product shape, with nl2charts as the reference host? — §6, §7
4. What is the path to state of the art, and how would we know we got there? — §10

It does **not** claim a benchmark result. Every performance number in this document is either
(a) quoted from a cited source, (b) produced by the POC in `packages/`, or (c) explicitly labelled
as a target. The POC is a **controlled mechanism study**, not a leaderboard entry;
`TECH-DESIGN.md` §12.6 states its limitations in the same font as its results.

**Evidence standard.** A claim without a citation or a reproducible command is marked
`[ASSUMPTION]`. There are two such marks in this document, both forecasts rather than findings (§4,
§10.4). Every other number is cited or produced by the POC.

---

## 1. Summary

**The direction holds; the unit does not.** Feedback-to-knowledge is a real lever, and the evidence for
it is industrial as well as academic. But eleven measured arms on a public benchmark say the same thing
from eleven angles: **a lesson distilled from one correction carries information about that correction
and about nothing else.** The product that survives that finding is not a memory middleware that
prepends lessons, and section 3 is the measurement that says so rather than the argument.

### 1.1 What is established, with the number

| Finding | Evidence | Size |
|---|---|---|
| Generic chart knowledge needs no memory layer | DeepSeek without a pack already answers 90.48% | a pack moved it −2.38pp to 0.00pp |
| Organisational convention is where the value is | gold disagrees with the model's prior, no pack 0.00% | **+75.0 to +89.3pp** with a pack |
| The pipeline can learn from a correction at all | synthetic POC, 560 train / 280 held out, 4 schemas, 6 systematic defect classes | 31.79% → 100.00%, McNemar p < 0.0001 |
| Scope widening is what makes it generalise | held-out `ops` domain that never gave feedback | **100.00% with widening, 32.86% without** |
| The trust ceiling is load-bearing | poisoned arm with the ceiling removed | 100.00% → 85.71% |
| Cost is not the obstacle | 1k / 5k / 10k knowledge items, CPU | p95 **1.9–4.4ms**, heap **+14MB**, no GPU, no server |

Those five rows are why the project exists, and none of them has been retracted.

### 1.2 What R2–R6 overturned

On BIRD Mini-Dev, under a pre-registered protocol with a noise-floor control on every dispatch, every
arm that changes what the prompt contains came back at or below zero:

| Arm | Position | Δ vs no memory |
|---|---|---|
| lexical schema linking (pruned DDL) | input | −8.00pp |
| rule pack (`full`), pooled over two dispatches | input | −2.29pp (p = 0.052) |
| `full-verified` — only rules that reproduce their own correction | input | +0.71pp (p = 0.42) |
| value samples in the DDL | input | +0.29pp |
| model selection over five draws | output | −2.43pp |
| execution selection over five draws | output | −1.14pp |
| **oracle over five draws** | **ceiling** | **+3.52pp** |

The one positive number is a ceiling, and it sits on the output side. The gap between the ceiling and
the best real selector — 4.66pp — is the entire opportunity this project has measured, and it is a
verifier problem.

### 1.2.1 The same question on ALFWorld, and the block that decided it

BIRD measures a SQL prompt. ALFWorld measures a household agent, and there the memory object is an ExpeL-style rule
bank: four sentences distilled from 140 training games, rendered on every episode. Three blocks, each paired against
its own control inside its own dispatch, 134 held-out games, temperature 0:

| block | delta | 95% interval | what it isolates |
|---|---|---|---|
| four entries about servicing a typewriter | **−6.72pp** | [−14.93, +1.49] | the existence of a block |
| four distilled ALFWorld rules | **+14.18pp** | [+4.48, +23.88] | the block being *about the task* |
| the same four rules, word order permuted | **+17.91pp** | [+8.96, +26.87] | the *order* of those words |
| two distilled rules + two typewriter entries, same length | **−7.46pp**, by stratum only | [−15.67, +1.49] | how *much* of the block is about the task |

The fourth row is the dose point, and its control landed at 90/134 — above the ceiling its registration had named in
advance — so only the strata are quoted: **+29.55pp on the 44 games the control lost, −25.56pp on the 90 it won**.
Half a block about the task scored what a block with nothing about the task scored, and the half that was dropped is
the half that names the operation this corpus fails.

A sixth block — the two placement sentences with nothing around them, 802 characters — scored **109/134 (81.34%)**,
which is above the four-rule block (99) and above the same two sentences padded to the registered length (100), by
**+6.72 pp [+0.75, +12.69], p 0.034** and **+7.46 pp, p 0.045** in comparisons that contain no control arm at all.
Every extra sentence costs **3.4 to 3.7 points**, whether it is about the task or not, which is the same sign and the
same order as the SQL lane's −1.7 pp per injected rule. The product implication is the smallest one: **a pack is worth
its specificity and pays for its length**, so the pack to ship is the shortest one that names the failing step.

The fifth row is the other half of that block — the two sentences about placing an object — at the same length and in
the same positions. It scored **100/134** against the four-rule block's 99, and **+14.93pp [+5.97, +23.88], p 0.002**
against the half it replaced, with no control arm in that comparison at all. So the block's worth is not how much of
it is about the task: half of it, chosen for the step the games fail at, is worth all of it, and half of it chosen for
the task in general is worth nothing.

The largest contrast the programme has measured is **vocabulary against no vocabulary: +24.6pp**. The contrast the
field's ablations usually report — retrieval, selection, tiers — moves a layer that is worth −3.7pp with overlapping
intervals.

Three consequences, and the third is the product one:

1. **A preamble is not knowledge.** A block of the same shape that talks about a different task buys nothing, which
   is the first direct measurement of the confound under every published rule-bank number on this corpus: those
   prompts are domain-primed whether or not their knowledge transfers.
2. **Ordering is inert.** Permuting the rules' word order does not cost anything measurable, so distillation quality —
   the thing the field optimises — is not where the 14 points come from.
3. **Content is not dead; it is untested.** The rules themselves are procedures a competent model already knows,
   which is why destroying their order costs nothing. The one block that could still beat +18 is a pack of *facts the
   model cannot infer* — where objects live in these house families — and that is now the only open memory question
   in this lane.

### 1.2.2 Four blocks, one corpus, and a control that will not sit still

Every block above was scored on the same 134 games by the same model through the same harness, so the blocks can be
compared to each other even when their controls cannot. In absolute wins:

| block | entries about the task | wins / 134 |
|---|---|---|
| four distilled rules | 4 of 4 | **99** (73.9%) |
| the same four, order permuted | 4 of 4 | **105** (78.4%) |
| four typewriter entries | 0 of 4 | **80** (59.7%) |
| two distilled rules + two typewriter entries | 2 of 4 | **80** (59.7%) |
| `none` | — | 80, 81, 89, 90 (59.7–67.2%) |

**The blocks repeat; the control does not.** Two dispatches of a block without the task in it produced exactly 80
wins, and two dispatches of blocks with the task in them produced 99 and 105. The arm with no block produced four
readings spanning ten wins. Whatever produces that spread is a property of the arm that carries no block, so a delta
quoted against any single control inherits a floor of about seven points — larger than most effects this programme has
tried to measure. Two treatments paired against each other do not inherit it, and that pairing is now a command
(`aggregate.py --relabel`) rather than a spreadsheet.

The four blocks also give the paper the one column no published row on this corpus has: a block whose words are the
task's words, a block of the same shape whose words are not, and a block whose words are the right ones in the wrong
order — all at the same length, all against their own controls, two of them scored twice.

### 1.2.3 One sentence is the pack, and the selection signal is the task rather than the room

The four blocks above were scored at 1,312 rendered characters because that is the competitor's length. The next
three readings shortened the block and held everything else fixed, and the ladder is monotone in one direction:

| block | rendered | statements | wins / 134 |
|---|---|---|---|
| four distilled rules | 1,312 | 4 | 99 |
| the placement half, padded to 1,312 | 1,312 | 2 | 100 |
| the bare pair | 802 | 2 | 109 |
| **one sentence** | **489** | **1** | **112** |

**One sentence — the `put`→`move` workaround alone — is the best arm this programme has, at 37% of the block's
length**: 112/134 (83.6%) against its own control's 88, +17.9 pp [+9.0, +26.9], p < 0.001. It converts 35 of the 46
games the skeleton cannot solve unaided, and it is charged for that on 11 of the 88 it can. Five of the six task
kinds improve on it; `examine` does not, and `examine` is the one kind whose task line never names the verb the
sentence is about.

Three consequences, and the second is the one that changes the design.

1. **A second sentence about the same failing step is worth nothing measurable.** 112 against 109 is three wins
   inside an interval thirteen wide. The product statement is one sentence per failing step, not "as few as
   possible".
2. **The cost of a pack is paid by carrying, not by storing.** Everything the ladder measures is a change in what
   the prompt contains. What it cannot see is a store that holds six sentences and shows one, which is the only
   form a memory can scale in — and that is now the open measurement (ROADMAP R175).
3. **Length is not the only variable and it is the one the field tunes.** Two extra sentences cost 6.7–7.5 pp
   whether they are about the task or about a typewriter; two *fewer* sentences, one of which is about the failing
   step, gain 13. A pack's value is its specificity minus the tax its length charges, and the tax has now been
   measured in two corpora and two prompt shapes (−3.4 to −3.7 pp per sentence here, −1.7 pp per rule on BIRD).

**The read-time gate the literature recommends does not work on this corpus, and the reason is structural.** A floor
on the share of the observation's own content words a rule must account for — the repair `arXiv:2610.07311` names —
carried **zero entries in 134 of 134 games**, because a first observation is 22 content words of furniture and the
rules are about operations: the largest overlap available is one word, and the floor asks for five. There is no
threshold between 0 and 1 that would have worked; the signal is absent rather than weak. **An observation names the
room, and the failing step lives in the action.**

What replaces it is the task kind, read from the gamefile before the first call and free: a bank that tags its
sentences is filtered to the game's own kind, so a store can be as wide as the corpus and a prompt as narrow as one
line. That is R175, and it is registered with its own ablation — the same six sentences with the gate and without it.

**R175 has since been read, and the store does not scale.** The same six-sentence bank, one sentence per published
task kind, scored **100/134 ungated** and **69/134 gated by kind** against a control of 91 and the one-sentence arm's
112. Every contrast is same-dispatch or treatment-against-treatment, so the three sentences those numbers support are
not hedged by this corpus's wide control band:

| arm | rendered pack | won / 134 | per win |
|---|---|---|---|
| nothing | 0 | 91 | $0.0025 |
| **one sentence** | **489 ch** | **112** | **$0.00134** |
| six sentences, ungated | 1,280 ch | 100 | $0.0019 |
| six sentences, gated by task kind | 378 ch mean | 69 | $0.0036 |

1. **Selection did not make a wide store behave like a narrow pack; it made it behave worse than an empty one.**
   The gate ties on exactly one kind — `put`, whose tagged sentence *is* the winning arm verbatim — and loses one to
   nine games on the other five, at −23.1 pp against the same sentences ungated and −16.4 pp against nothing.
2. **The five new sentences are not diluted, they are redundant.** The `heat` sentence says to close the microwave
   before heating; a `heat` game already has a microwave and an observation that mentions it. The `put` sentence says
   the failing action has a second phrasing — which no observation says, and which is why it transfers into the five
   kinds it was not written for. **A memory pays when it names a repair the world does not name.**
3. **The per-sentence tax is real but second-order.** Five task-relevant additions cost 8.96 pp, −1.79 pp each: the
   same sign as the −3.4 to −3.7 pp the block ladder measured, at half the rate, and far smaller than being wrong.

**The abstraction claim was finally testable, and it fails on a matched length.** The winning sentence is itself an
abstraction: 489 characters distilled from one trajectory. `arXiv:2605.12978` holds that abstraction is where a memory
loses its value, so the trajectory was bought verbatim at **505 rendered characters** — same evidence, same corpus,
same model, 16 characters apart — against a control in its own dispatch:

| arm | pack | won / 134 | vs its control |
|---|---|---|---|
| the verbatim trajectory | 505 ch | 108 | **+11.19 pp [+3.73, +18.66], p = 0.0038** |
| the distilled sentence | 489 ch | 112 | +17.91 pp [+8.96, +26.87], p < 0.001 |
| sentence − trajectory | — | +4 games | **+2.99 pp [−3.73, +9.70], p = 0.445** |

At matched length the two forms are worth the same, and the mean prefixes differ by exactly 505.0 characters, so the
match is arithmetic rather than approximate. What the tie hides is the trade, and it is per kind: the trajectory is
the best arm this lane has on `clean` (30/31), `heat` (23/23), `examine` (18/18) and `puttwo` (17/17), and its worst
on `put` — **1/24 against a control of 5/24**, the only arm measured here that is worse than nothing on the games its
evidence came from. On those games it used 49.5 of its 50 steps and 33.6 thoughts with *fewer* invalid actions than
either other arm: it had the syntax, and it pursued a plan about a toiletpaper that was not in the room.

**The sentence replicates on a second corpus section, and the two sections cannot be told apart.** R177 bought
140 `valid_seen` games with their own control and joined them to the held-out pair:

| reading | games | delta | 95% CI | p | mde |
|---|---|---|---|---|---|
| seen section | 140 | **+25.71 pp** (111 vs 75) | [+17.86, +34.29] | < 0.001 | 13.28 pp |
| held-out section | 134 | +17.91 pp (112 vs 88) | [+8.96, +26.87] | < 0.001 | 14.18 pp |
| **pooled** | **274** | **+21.90 pp** (223 vs 163) | [+15.69, +28.10] | < 0.001 | **9.70 pp** |
| seen − held out | — | +7.80 pp | [−4.63, +20.27] | 0.226 | — |

The programme's most valuable negative result — *the effect is a property of the held-out section* — was
pre-registered, tested and **excluded**: the seen section's gain is the larger of the two. What the two sections
cannot do is be distinguished from each other at this size, and that is reported as such rather than resolved by
choosing the friendlier number. The seen section's control reads nine points lower (53.6% against 65.7%) for a
compositional reason — `put` is 25% of its games against 18%, and `put` is the kind nothing wins without the
sentence — which is also why the reading is graded by section rather than pooled into a single rate.

**And one kind is negative on both sections.** `examine` reads 27/31 against a control that wins **all 31**:
−12.9 pp, in two dispatches, with the same sign. It is the only kind with no placement step, and the sentence
names a `put`→`move` repair. Three independent designs now say one thing: **an entry pays where its referent is
the failing step, costs its length everywhere else, and costs more than its length where it cannot be that step.**

**The provenance half of the field's finding does not transfer, and the length half is free.** `WikiTrace`
(Nov 2026) reports that linking each lesson to the run it came from lifts an average score from 79.5 to 90.2, and that
52% of memory-induced failures trace to one entry. The link costs 62 characters here, so the round bought **two arms of
exactly equal rendered length** — the same 292-character sentence, one appended 62-character clause — and read them
against each other and against the sentence they extend:

| arm | pack | won / 274 | vs the sentence |
|---|---|---|---|
| the sentence | 489 ch | 223 (81.39%) | — |
| + a neutral clause of 62 characters | **551 ch** | 222 (81.02%) | **−0.36 pp [−4.74, +4.01]**, p = 0.92 |
| + a citation of a run in which it won | **551 ch** | 212 (77.37%) | **−4.01 pp [−9.12, +0.73]**, p = 0.13 |
| citation − neutral clause | — | −10 games | **−3.65 pp [−8.39, +1.09]**, p = 0.15, mde 6.63 pp |

Three things follow. **The length half is free**: +62 characters inside one entry cost nothing, which retires the
reading that this lane's tax is per character — it is per entry, and a padded block pays it because it adds entries.
**Provenance is not a gain**: the registered band for "does not transfer" was −9 to +9 pp and the reading is −3.65, with
the point estimate negative in each section separately (−4.29 seen, −2.99 held out). **And the clause is read**: a
62-character suffix moved the action trajectory on **152/274 = 55.5%** of games, hurting 26 of them against 16 helped.
The failure is therefore not delivery — a frozen model responds to a citation and the response is net negative, which
is the strongest form the negative result could take.

**A citation whose run does not exist is worth a citation whose run does.** The obvious objection to that reading is
that the clause may be inert text rather than a claim being weighed, and it costs one arm to answer: the same 62
characters citing a run no artefact carries. It reads **218/274**, against 212 for the true citation and 222 for the
neutral clause:

| pairing | delta | 95% CI | p | mde |
| --- | --- | --- | --- | --- |
| fabricated − true | **+2.19 pp** | [−1.82, +6.20] | 0.363 | 5.96 pp |
| fabricated − neutral | −1.46 pp | [−5.84, +2.92] | 0.566 | 6.14 pp |
| true − neutral | −3.65 pp | [−8.39, +1.09] | 0.151 | 6.63 pp |

Both citations sit below the neutral clause and the two cannot be told apart, so the effect is **form and not truth**:
a bracketed claim about a run costs a little, and whether the run exists does not survive the trip into a prompt. The
kind the entry names is identical across the two (`put`, 16/59 and 16/59). WikiTrace's link therefore lives entirely in
the half this harness cannot buy — **the descent** — which is a statement about where their mechanism is rather than
about how strong it is.

**The floor moved, and it moved for ¥2.4 rather than ¥10–50.** Pairing two *treatments* instead of a treatment and a
control halved the discordant game count (90 → 42) and took the minimum detectable effect from **9.70 pp to 6.63 pp at
the same 274 games**. The reason is the one this programme has documented since its first paired reading: the control
arm has read 80, 81, 88, 89, 90 and 91 wins on the same 134 games, while treatments repeat — so a delta against a
control is a band, and a delta between two treatments is a comparison. A training-section subset had been registered at
¥10–50 to buy the same resolution. It is retired.

**So the product sentence changes from "store the repair" to "store the step".** A trace is a legitimate memory at no
measurable cost and the best format teacher in the lane (2.5 invalid actions per game against 3.4 for the sentence and
5.6 for the control); a sentence is the better teacher of repair, because it can name a step without naming an object.
Which one to store is a question about the user's failures — format failures want a trace, blocked steps want a
sentence — and not a question about which form is more valuable, because at equal length they are. It does not
change again for a citation: an entry that names the run it won in was measured at **−3.65 pp**, so the evidence link
belongs in the artefact the lane reads, not in the prompt the model reads.

**And a wrong pack is the most expensive thing in the lane.** The gated arm's prompt was 902 characters shorter on
average and its bill was 34% higher, because a lost game is billed for all fifty steps: 4,923 calls against 3,758.
Cost is not a function of length once the arm can lose; it is a function of calls, and being wrong is what makes
calls.

**Five renderings of one sentence, and the answer was underneath them.** The repair sentence states two operations:
swap `put` for `move`, then try another receptacle of the same type and open it if it is a container. The ablation
that removes the second — 135 characters, more than a third of the sentence — and pads to the same 551 rendered
characters reads **220/274 (80.29%)** against the anchor's 222, **−0.73 pp [−4.74, +3.28]**, p = 0.80. Operation (2)
is decoration. Set beside the provenance arms, all five renderings of that one sentence are one number:

| arm | rendered | pooled, 274 | vs the anchor |
|---|---|---|---|
| the sentence alone | 489 ch | 223 (81.39%) | +0.36 pp |
| the anchor: + a neutral clause | **551 ch** | 222 (81.02%) | — |
| operation (1) only | **551 ch** | 220 (80.29%) | −0.73 pp |
| + a citation of an invented run | **551 ch** | 218 (79.56%) | −1.46 pp |
| + a citation of a real run | **551 ch** | 212 (77.37%) | −3.65 pp |

Eleven games separate the best from the worst and every interval covers zero, so the family is one number and the
three mechanisms it was built to separate — provenance, verifiability, the second operation — are all inside the
band. Every one of the four variants also moves wins from the 222 games the anchor wins to the 52 it loses (+26.9 to
+36.5 pp up, −7.2 to −11.7 pp down, netting −1 to +1 games), which is what a reshuffle of a frozen model's trajectory
looks like rather than what four mechanisms look like.

**The reason is a defect in the harness, and the transcripts had it all along.** The driver's parser is the
competitor's, transliterated, and it anchors at the first line: `> think: …\n> put …` is a thought and the put never
reaches the world — while the competitor's own few-shot examples write think-then-act in one turn, so the prompt
teaches the format the parser drops. What the driver then answered was `OK.`, the examples' token for a thought that
was *only* a thought. The model read its own `> put …` followed by `OK.`, believed it had acted, and repeated "The
task is complete" until the budget ran out. In the 245 training games on disk: **1,070 commands dropped, in 72 of 72
`put` games** (14.9 per game) and 30 of the other 173, with a mean trailing run of **9.7** victory claims — and `put`
is the only kind destroyed because it is the only kind where the model hedges before acting and the only kind that
runs near the fifty-turn cap (wins 31.7–35.9 turns, losses 50).

Three things changed, none of them the parser: a turn whose command was refused is answered with the corpus's own
`Nothing happens.` instead of `OK.`; `refused_actions` and up to three `refused_samples` enter the episode record; and
the join prints `dropped <arm> n (x per call)`, or `not counted` for a file written before the field existed. **The
lesson is about instruments, not about memory**: a failure mode the record has no column for cannot be falsified, and
four rounds of matched-length, single-clause, registered-band design were aimed at a treatment effect while a
delivery defect of fifteen events per game sat in the same files.

**The repair did not repair the behaviour, and that is the sharper result.** R181 was registered on the mechanism the
defect implied — the model believed a dropped `put` had executed — with `put` predicted up 6 to 22 points. It read
**−1.69 pp** (20/59 against 21/59), and the anchor bank across the repair read **+1.82 pp [−2.55, +6.20]**, a null at
mde 6.22. What the round did establish is that the counter measures the defect: **11.64 refused commands per `put`
game** against 0.00–0.07 on the other five kinds, exactly the rate the training transcripts implied. So the defect is
still there at the predicted rate and the behaviour did not move, which means the belief was never the binding
constraint.

The turn arithmetic says what is. A winning `put` game costs **26.6 turns** with 7.2 thoughts and 2.2 refusals; a
losing one costs all 50, of which **32.0 are thoughts** and **16.5 are refused commands**. A loss is thirty turns of
*thought, refused command, `Nothing happens.`* in the same shape every turn — the model writes a thought and a command
in one reply every time, which the competitor's own few-shot examples teach, and no answer it receives changes that.
**The format is the constraint, and a format taught by the examples is not something a content entry has been shown
to reach.**

**A second intervention, a smaller move, and the same lesson.** R182 put the format operation into the 197-character
slot R180 proved dead, at identical length and entry count. It read `put` **24/59 (+11.86 pp)** and a pooled
**+3.65 pp [−1.09, +8.39]** — and `refused_actions` **9.90** where the registration said below 5. So the entry cut
refusals by 15% and left the format standing: a 197-character instruction inside a 551-character block has about one
turn in seven of leverage over a behaviour the few-shot examples teach. The lane's best reading is now **230/274
(83.94%)**, **115/134 = 85.82%** held out, and seven renderings of the one sentence span 212 to 230 — eighteen games,
no adjacent pair resolved. **The entry is worth about +29 pp over no entry and about nothing over itself.**

**A third intervention that is not a sentence at all, and the question it can finally ask.** Eleven renderings of one
operation span **212 to 230** games with no adjacent pair resolved, and `put` is still **24 of 59** against 91 to 100
per cent on the other five kinds. The remaining lever is not text: the command under a thought **is in the reply**, the
reference parser finds it and drops it, and 618 of them were counted in one 274-game pass. R183 therefore executes it —
and because that changes the harness under both arms, it is registered as a **channel** rather than an arm: both arms
are re-bought on the second reader, `refused_actions` and `recovered_actions` count the same event on opposite sides of
the parser, and the join refuses to pool the two channels until it is told it is comparing them. The question it can
ask is the one eleven prompt rounds could not: **is the entry worth +29.20 pp because of what it says, or because it
teaches the model to write around a reader that drops its command?** The registered band on the second channel is
**+10 to +25 pp**, and a reading at the top of it refutes the workaround reading in the same stroke.

**And then the reader itself was changed, and it was worth more than every sentence put together.** R183 bought both
arms on a second parser channel that executes the command the first-line rule refuses, and re-bought the control to do
it: **+9.85 pp** on the bank arm (230 → **257/274, 93.80%**) and **+17.15 pp** on the control (150 → **197/274, 71.90%**),
both at p < 0.001. `put` went **24/59 → 50/59** on the bank arm and **4/59 → 35/59** on the control — so the deficit
that four rounds of prompt text could not move, and that has been on this record since R180 as the one row no published
memory paper reports, was to two thirds of its size a property of the **harness** rather than of the task or of memory.
The memory effect on this channel is **+21.90 pp**, against **+29.20 pp** on the reference one: a quarter of what a
551-character entry was worth was a workaround for a reader that dropped its command, and three quarters was not. Nine
`put` games still lose fifty turns each, with 17.7 thoughts and 15.0 recovered commands per game against 13.1 turns and
1.4 thoughts for a win — the floor that is left is **exploration**, not syntax.

**The turn budget was the next candidate, and it is pure budget.** R184 cut the cap from fifty to thirty on both arms
of the same channel: `always-in` **257 → 240** and `none` **197 → 156**, against frozen-behaviour predictions of 242 and
157 computed from the arms' own episode records. Both landed within two games, so the cap changed the budget and nothing
else — and the memory effect read **+30.66 pp against a predicted +31.02 pp**, which means the entire widening from
+21.90 pp is the cap's arithmetic (it costs the slow arm 40 games and the fast one 15) rather than memory. The one
reading that did move is the one that matters for the mechanism: on the nine games that still lose, thoughts per turn
fell from **0.3533 to 0.2667** while `put` stayed at 50 of 59. **The cap suppressed narration and narration was not the
cost.** The nine split cleanly — five issue commands the world rejects (3 to 11 invalid actions, ending on `Nothing
happens.`) and four run out of turns mid-progress — so the residual floor is a **precondition** the model does not hold,
and that is the entry R185 buys.

**The next entry was written for one kind and read by six, and that is the finding.** R185 replaced the pack's last 197
characters — the format instruction — with a precondition (open a closed container before taking from it), holding the
length at 551, the reader, the cap and the label. `put` went **50 to 56 of 59** (+10.2 pp) and `clean` went **58 to 45 of
58** (−22.4 pp), with `heat` −7.7 and `examine` −6.5 behind it: net **−12 games**. The damaged kind does not act less, it
**thinks 4.4 → 10.8 thoughts a game and takes eight more turns**, with three times the invalid actions, and every loss
ends at step 50 on `Nothing happens.` A memory entry is a treatment on every task that reads it, so **the harm in a memory
is not in what it says being false but in its scope being wider than its subject** — and the repair is not a better
sentence but a narrower one: two entries tagged to disjoint kinds, one per game, still 551 characters (R186).

**And the level moved where nothing predicted it would.** The post-repair matched pair reads **227/274 (82.85%)**
against **150/274 (54.74%)**, **+28.10 pp [+22.26, +33.58]**, with **114/134 = 85.07%** on the held-out section — the
best readings this programme has produced. They are +5 games on the same bank at mde 6.22, and the control drew 81 of
a band that runs 80 to 93 across eleven readings, so the memory effect is quoted as **+14 to +28 pp** rather than at
its point estimate. The per-kind law survives intact: `put` +27.12 pp against `examine` −3.23 pp, the entry paying
where its referent is the failing step and nowhere else.

**The instrument's own noise, measured on identical bytes.** The six-bank's `put` entry was required to be the
winning sentence verbatim, so the gated arm reproduced the one-sentence arm's prompt byte for byte in all 24 `put`
games — verified in the artefacts, not assumed — and those 24 identical prompts scored 10 and 9. One game in
twenty-four, 4.2 pp, is this lane's sampling floor: the one-versus-six gap is twice it and clears it at p = 0.014,
while the control's six readings span eleven wins.

**And the reading would have been wrong.** The gated arm reported engagement 88%, a paired delta, six by-kind rows
and a bill, while carrying an empty prompt in every game: an empty prompt also changes the trajectory, so a
divergence counter cannot tell "the rules were read" from "the prompt was different". The lane's voiding conditions
were all outcome-shaped; the one that caught it — *was the treatment in the prompt* — is now a counter printed above
every delta, and a pack arm that carried nothing in every game is refused rather than reported.

### 1.3 The measurement that ends the ambiguity

R6 pointed every admitted rule at four foreign questions and recorded both what it repaired and what it
broke. A rule repairs **22.6%** of the questions a bare retry could not fix — on its own question — and
**29 repaired against 29 broken** on questions it was not distilled from. Net marginal effect:
**+0.00pp** on 892 trials, against **+20.53pp** on 638 own-case trials.

A rule and its case are one object. Moving that object from the prompt prefix to a scorer changes where
a zero sits, not what it is worth. Section 3.6.1 states this with the full 2×2.

### 1.4 Product constraint, restated

- **CPU or browser WebGPU only.** No GPU training, no local fine-tuning, no served inference.
- **A library, not a platform.** Integration is a handful of lines; there is no UI, no service, no
  tenancy.
- **The store holds execution-grounded evidence**, not prose lessons: `(schema, execution signature,
  outcome)` is the object that survives being read by a question it was not built from.

### 1.5 What is next, and what would stop it

R7 is ordered so the pool is described before any scorer is built: instrument the candidates (R7.0,
done), widen the pool with heterogeneous generators and measure whether the ceiling moves (R7.1), price
each execution signal alone (R7.2a), then build the deterministic verifier (R7.2b). If the ceiling does
not move at least 2pp in R7.1, candidate diversity is not the constraint and R7.2 becomes the whole
stage with a 3.52pp ceiling as its maximum prize. If the verifier's yield is at the floor, the stage
ends and the programme reports two closed axes rather than a third mechanism.

The kill criteria are in `ROADMAP.md` §R7, written before the dispatches they govern.

---


## 2. The problem: a loop that is captured but not closed

Every agentic product generates feedback. Almost none of it becomes capability.

| Signal | Where it is produced | Where it usually ends |
|---|---|---|
| Thumbs up/down + reason | Chat or result panel | Analytics dashboard |
| User edit of the output | Inline editor | Overwritten in the host's database |
| Execution failure (SQL error, invalid chart) | Runtime | Logs, retried once, forgotten |
| Clarifying question and answer | Conversation | Transcript, never indexed |
| Abandonment / re-prompt | UI telemetry | Funnel metric |

Four failures follow, and they are independent:

1. **Capture is lossy.** The post-edit value is stored; the pre-edit value, the prompt version, the retrieved context, and the model are not. Without the pair there is no comparison, and without provenance the comparison cannot be attributed.
2. **Feedback has no semantics.** A JSON diff says `mark: "bar" → "line"`. The reusable lesson is "for a trend question, prefer line". Only a domain pack can tell the difference.
3. **Memory has no governance.** A vector store will happily return a rule derived from one angry click, forever, to every user. It has no notion of evidence weight, contradiction, expiry, or poisoning.
4. **Measurement is detached.** Eval platforms can tell you the quality dropped last Tuesday. They cannot change the answer the user is about to see.

The academic response has been to build a bespoke loop per paper. The industrial response has been to build a platform per company. Neither produces a component a host can embed.

### 2.1 The evidence that closing the loop pays

| Study | What was fed back | Measured effect |
|---|---|---|
| Agent-in-the-Loop, Airbnb ([Zhao et al., EMNLP 2025 Industry](https://aclanthology.org/2025.emnlp-industry.135/)) | Pairwise preference, adoption + rationale, knowledge relevance, missing knowledge | recall@75 **+11.7%**, precision@8 **+14.8%**, helpfulness **+8.4%**, adoption **+4.5%** |
| Adaptive Data Flywheel, NVIDIA ([Shukla et al., EACL 2026 Industry](https://aclanthology.org/2026.eacl-industry.33)) | 495 negative samples over 3 months | Routing **96%** with an 8B model (10× smaller, −70% latency); query rephrasal **+3.7%** |
| ACE ([Zhang et al., ICLR 2026](https://arxiv.org/abs/2510.04618)) | Execution feedback, no labels | **+10.6%** agents, **+8.6%** finance; adaptation latency **−86.9%** |
| ReasoningBank ([Ouyang et al., ICLR 2026](https://arxiv.org/abs/2509.25140)) | Self-judged success and failure trajectories | WebArena **+8.3%** success; **+34.2%** relative with MaTTS (k=5); SWE-Bench-Verified 30.8→34.6 |
| ExpeL ([Zhao et al., AAAI 2024](https://arxiv.org/abs/2308.10144)) | Cross-task successes and failures | HotpotQA **28%→39%**, ALFWorld **40%→59%**, cross-domain transfer 63%→70% |
| Agent Workflow Memory ([Wang et al., 2024](https://arxiv.org/abs/2409.07429)) | Successful trajectories → reusable workflows | WebArena **+51.1%** relative, Mind2Web **+24.6%** |

These are different tasks, models, and harnesses. The **common mechanism** is the claim worth
productising: a compact, retrievable representation of past corrections improves future task success
without touching weights. The differences are exactly why a reusable component is needed instead of
another bespoke pipeline.

### 2.2 The counter-evidence, which is just as important

- **Naive rewriting destroys knowledge.** ACE documents a context that held ~18k tokens at 66.7%
  accuracy being "summarised" to 122 tokens and dropping to 57.1% — worse than no adaptation. Any
  product that lets an LLM rewrite its own memory will eventually do this.
- **Memory benchmarks are contested.** LoCoMo headline numbers are self-reported and disputed:
  Mem0 claims 92.5 while an independent harness reports 66.9; Zep corrected its own 84% to 58.44%
  before restating ~75.14 ([vendor summary of the dispute](https://mem0.ai/blog/ai-memory-benchmarks-in-2026),
  [independent reproduction](https://genalphai.com/is-agent-memory-the-wrong-abstraction-the-2026-evidence)).
  A full-context baseline at ~73% can beat a memory system on a 16–26k-token conversation
  ([audit](https://dreaming.press/posts/how-to-read-an-agent-memory-benchmark)).
- **Text-to-SQL benchmarks contain pervasive annotation errors.** A VLDB 2026 study reports 52.8%
  error rate on BIRD Mini-Dev and 62.8% on Spider 2.0-Snow, with re-evaluation moving 16 agents by
  −7% to +31% relative and reordering the leaderboard by up to 9 places
  ([Jin et al., 2026](https://arxiv.org/abs/2601.08778)).
- **Judges are biased and only ~70–80% human-agreeing.** Position, verbosity, style, and
  self-preference effects are systematic; order-swapped double scoring plus length control is the
  minimum defensible protocol ([cross-benchmark synthesis](http://spectrumofresearch.com/index.php/sr/article/view/53)).

A product in this space that does not encode these lessons will produce confident, wrong uplift.

---

## 3. Is the direction valuable? — the verdict

**Yes for the four mechanisms below, and no for the form this project spent eleven iterations building.**

Read 3.1 with 3.5 in hand: the mechanisms are where the value is, and the *prompt prefix* is not a
delivery route for any of them on a one-shot benchmark — every arm that put knowledge in front of the
question measured at or below zero, and §3.6.1 shows why. The direction survives; the substrate did not.

### 3.1 Where the value comes from (four distinct mechanisms)

| Mechanism | Input | Output | Who captures it | Time to value |
|---|---|---|---|---|
| **M1 Constraint learning** | Structured edit | Declarative rule, scoped | Prompt-time retrieval | Same session |
| **M2 Exemplar learning** | Edit or accepted pair | Input→output example | Few-shot block | Same session |
| **M3 Preference data** | Rating / edit pair | SFT / DPO / KTO rows | Post-training | Weeks |
| **M4 Evaluation set** | Any feedback | Regression cases | CI gate | Days |

M1 and M2 need no training, no GPU, and no data volume. M3 needs volume and a training path. M4 is
the cheapest and most under-used: every correction is a test the system did not have. A product that
only promises M3 will look slow; one that ships M1/M2/M4 first delivers value on day one.

### 3.2 Why now

1. **Interaction is the new bottleneck.** BIRD-Interact reports GPT-5 solving 8.67% of
   c-Interact and 17.00% of a-Interact tasks on the full suite, with the best systems around 24%/18%
   on Lite ([benchmark site](http://bird-interact.github.io/), [ICLR 2026](https://mlanthology.org/iclr/2026/huo2026iclr-birdinteract)).
   Single-shot accuracy is no longer where the headroom is; clarification and correction are.
2. **Architecture beats model size.** Holding the reader fixed, the spread across memory systems on
   LongMemEval is ~37pp; swapping readers is worth ~7.8pp
   ([cortex's own correction](https://github.com/AgentiX-E/cortex/blob/master/SOTA-BASELINE.md)).
   Structure is the lever a library can sell.
3. **The platform route is being absorbed.** Humanloop's team joined Anthropic in August 2025 and
   the standalone platform shut down on 8 September 2025; the reported structure was an acqui-hire
   that excluded the platform IP ([announcement](https://humanloop.com),
   [deal summary](https://seedtable.com/exits/humanloop)). A library that lives inside the host is
   not exposed to that consolidation.

### 3.3 Where the value does *not* come from

- **Not from volume alone.** 10,000 thumbs-down without reasons produce one usable signal: "something
  is wrong". The POC's unguarded arm shows that unvetted edits can *reduce* accuracy by 14.3pp.
- **Not from a better embedding model.** Retrieval quality matters, but scope correctness matters
  more: in the POC, the same knowledge scored 32.86% or 100.00% depending only on whether the scope
  generalised.
- **Not from personalisation at large.** One global store cannot satisfy contradictory per-user
  preferences; that requires per-user namespaces, which multiplies the cold-start problem.

### 3.4 Kill criteria (declared before the work)

The project stops, rather than pivots, if any of these holds after S1 (§10):

| # | Condition | Measurement |
|---|---|---|
| K1 | Correction reuse lift < 3pp on two independent tasks | Paired McNemar on held-out questions, p<0.05 |
| K2 | Fewer than 2% of production runs receive any correction | Host telemetry over 30 days |
| K3 | Any untrusted knowledge becomes active in red-team | Poison arm gate = 0 |
| K4 | p95 added latency > 50ms or > 400 tokens per call | Production histogram |
| K5 | Judges cannot reach κ ≥ 0.7 against 200 human labels | Calibration study |

---

### 3.5 The lever is not on the input side

Nine arms have now been measured on BIRD Mini-Dev under one protocol — same model, same folds, same
scorer, paired bootstrap over 10,000 resamples, and a `none-replica` control that measures the noise
floor of an identical prompt. Five of them act on the **input** (what the prompt contains). Four act
on the **output** (which of several answers is kept).

| Iteration | Arm | Acts on | Δ vs no memory | n | gained / lost |
|---|---|---|---|---|---|
| 94 | lexical schema linking (pruned DDL) | input | **−8.00pp** | 350 | 31 / 59 |
| 96 | rule pack (`full`) | input | −2.86pp | 350 | 11 / 21 |
| 96 | `full-shuffled` (same size, wrong donors) | input | −1.71pp | 350 | 14 / 20 |
| 96 | `full-verified` (only rules that replay their own case) | input | −0.57pp | 350 | 5 / 7 |
| 95 | value samples in the DDL | input | +0.29pp | 350 | 12 / 11 |
| 93 | model selection over five draws | output | −2.43pp | 350 | — |
| 93 | first draw (control for resampling) | output | −2.28pp | 350 | — |
| 93 | agreement selection | output | −1.43pp | 350 | — |
| 94 | execution selection | output | −1.14pp | 350 | 13 / 10 |
| 93 | **oracle over five draws** | **ceiling** | **+3.52pp** | 350 | — |

Two readings, and only one of them is a complaint about implementation.

**Every input-side arm is at or below zero, including the one whose content was verified good.**
`full-verified` injects only rules that demonstrably reproduce the correction they were derived from
— 1.11 such rules per question, 139 questions — and gains zero questions while losing two. That is
not a null about a treatment; it is a null about the *content* of the treatment, measured on the
subset where the content was known to be good.

**The only positive number in the table is a ceiling, and it lives on the output side.** Oracle
selection over five homogeneous draws is worth +3.52pp: on 350 questions, the best of five draws is
3.5pp better than one draw. The best *real* selector captures −1.14pp of it. The gap between the
ceiling and the selector — 4.66pp — is the entire opportunity this project has measured, and it is a
verifier problem, not a memory problem.

### 3.6 Which flywheel can actually turn here

Three loops are called "data flywheels" in the industry, and they turn on different things. Naming
which one a product is building is the difference between a roadmap and a metaphor.

| Flywheel | What turns | Signal it needs | Available in this setting | Verdict |
|---|---|---|---|---|
| **Parameter** (RLHF, DPO, o-series RL) | model weights | dense, trustworthy outcome signal | No: the generator is a closed API. Available only as LoRA on open weights, with a training path and volume | Out of scope until M3 has volume |
| **Verifier / reranker** (Cursor's accept-rate loop, CHASE-SQL's selection agent) | the scorer, not the generator | two outcomes that can be compared | **Yes.** SQL is executable: the environment scores candidates for free | **The only flywheel that can turn here** |
| **Context** (Mem0, Zep, MemGPT, ACE, ReasoningBank) | retrieved text | repeated tasks + information not derivable from the environment | Partial: needs repetition. One-shot benchmarks and novel schemas have none | Does not turn on this workload |

The distinction that matters: a **parameter** flywheel compounds because the artefact of each turn is
a better model. A **context** flywheel does not compound, because the artefact is text that the same
fixed model must re-read every time — and re-reading costs attention. That is why the input-side
column above is negative rather than merely flat: the cost is structural and paid on every call,
while the benefit is a probability that a rule written for another question applies to this one.
Measured, that probability is 22.9% even for the rule's *own* case (149 of 652 probed questions),
and R6 is measuring it for foreign cases.

**Why the residuals are not knowledge-shaped.** Of 350 questions the model gets 53.7% right from the
schema alone. In the 162 wrong answers analysed in iteration 95, masking every string literal on both
sides leaves the two queries different in **162 of 162** cases: the join, the aggregation or the
filter is also wrong. What remains is question-specific semantics — which column this workspace calls
revenue, whether this join needs a distinct, what this table's grain is — and that information does
not exist in a rule distilled from a different question. It exists in *this* schema, *this* data and
*this* question, which is exactly what a verifier can see and a prompt prefix cannot.

**What that makes the product.** Not a memory middleware that prepends lessons, but an
**execution-grounded verifier memory**: it stores the candidate queries a run produced together with
what executing them returned, and it acts after generation and before commit — re-ranking, refusing,
or asking. Its promise is falsifiable in one line:

```
pass@1 gain  =  selection yield  ×  oracle ceiling
```

where the ceiling is measured on the same candidate set and the yield is the share of it the verifier
captures. Today, on five homogeneous draws: ceiling +3.52pp, yield negative. CHASE-SQL reports the
comparable pair at 68.84% → 73.01% (+4.17pp) with **heterogeneous** candidates, which is the first
thing our candidate set lacks: five samples from one prompt are five versions of the same mistake.

### 3.6.1 The measurement that settles what the unit of memory is

The paragraph above was an inference from the shape of the residual errors. It is now a measurement, and
the measurement is sharper than the inference.

R6 pointed every rule that reproduced its own correction at four foreign questions from the same
database, judged each attempt against a bare retry on the same target, and recorded both halves of the
2×2 — what the rule repaired, and what it broke.

| | A bare retry fixed it | A bare retry did not | Marginal |
|---|---|---|---|
| **Rule shown a foreign question** | 39 kept / **29 broken** | **29 repaired** / 795 unchanged | **(29 − 29) / 892 = +0.00pp** |
| **Rule shown its own question** | 61 kept / 13 broken | 144 repaired / 420 unchanged | **(144 − 13) / 638 = +20.53pp** |

> A rule distilled from a corrected case carries **20.5 points of information about that case and 0.0
> about any other**. It is not weak knowledge. It is a case record whose content is the case.

Read with the break column, the two negative arm results stop being surprising and stop being about
implementation. `full` injects 1.86 of these per question and loses 2.29pp pooled over two dispatches;
each one is a coin flip on correctness that costs attention on every call. `full-verified` — the same
run, keeping only rules that demonstrably reproduce their own correction — recovers **+3.00pp against
`full`** (pooled, n = 700, p = 0.0075) and still lands at **+0.71pp against no memory at all**
(p = 0.42). The gate removes the harm and produces nothing, which is exactly what a good filter does
to a substrate with no signal in it.

This is where the project's own question — *are we remembering the wrong thing, or using it wrongly?* —
gets its answer, and the answer is neither of the two options it offered. **The unit is wrong, and no
position repairs a unit whose content is its own index.** A lesson and its case are one object; the
only thing that survives being moved to another question is a property of the *answer* rather than of
the question, which is what an execution signature is and what R7.2 measures.

### 3.6.2 What the store actually contained

Section 3.6.1 measures what a rule does when it is moved. This one measures what the store *is*, from
every attribution run the project has recorded, and the two agree while answering different questions.

Each arm's attribution artefact classifies every rule that reached a prompt by the sign of its net
effect — did it repair more answers than it broke, or the reverse — and carries one instance-weighted
number, the share of injections belonging to a net-harmful rule. `pnpm eval:store` adds the runs up
over the results directory including the archive: eight runs, 2026-10-23 to 10-26, each a 60-to-350
question cross-fitted slice of BIRD Mini-Dev.

| Quantity | Count | Share |
|---|---|---|
| Rules the distiller kept | 9,062 | — |
| Rules that reached a prompt at least once | 2,817 | **31.1%** of the store |
| … of those, net-repaired more than they broke | 110 | 3.90% of injected rules |
| … net-broke more than they repaired | 229 | 8.13% of injected rules |
| … flips cancelled exactly (a wash) | 2,478 | **87.97%** of injected rules |
| Net | **−119 rules** | exact sign test p = 9.5e-11 |

| Run | Rules | Reached a prompt | Repaired | Broke | A wash | Injections in a harmful rule |
|---|---|---|---|---|---|---|
| 10-23 11:27 (pilot, 60 q) | 124 | 74 | 5 | 11 | 58 | 16.7% |
| 10-23 16:26 | 1,296 | 439 | 25 | 40 | 374 | 10.7% |
| 10-23 17:18 | 1,280 | 442 | 17 | 42 | 383 | 11.4% |
| 10-23 23:15 | 1,295 | 423 | 13 | 38 | 372 | 12.3% |
| 10-24 01:45 (value oracle) | 1,149 | 233 | 8 | 0 | 225 | 0.0% |
| 10-24 15:12 | 1,312 | 396 | 16 | 27 | 353 | 8.7% |
| 10-25 02:19 | 1,319 | 407 | 12 | 31 | 364 | 8.9% |
| 10-26 07:42 | 1,287 | 403 | 14 | 40 | 349 | 12.8% |

Three facts, and each one constrains the fix:

1. **Most of what reaches a prompt does nothing.** 88% of injected rules have a net effect of exactly
   zero: the flips they caused cancelled, or — for a rule shown once — there were none. That is not a
   neutral outcome for a prefix. The tokens are paid on every call, and section 3.5 measured what the
   payment buys. A pack that is nine parts inert is a context tax with a 12% chance of a consequence,
   and the consequence is twice as likely to be bad.
2. **Harm is not noise, it is a ratio.** 110 net-helpful rules against 229 net-harmful ones, the same
   direction in seven of eight runs. The eighth is the S2b value-oracle pack — the convention-transfer
   stage, whose rules were conditioned on a measured value rather than on a reading of a question —
   which broke nothing while repairing 8. Two caveats keep that from being a conclusion: it is the
   smallest run here (n = 145 questions), and eight repairs with zero breaks in 233 injections is
   consistent with a break rate as high as 1.3% per injection. It is a lead, not a result.
3. **Retrieval is the other half of the problem, and it is untouched.** Only 31% of stored rules ever
   reached a prompt. Whatever the distiller knows, the injector shows a third of it, and nothing here
   can say whether the third it chose was the right third — that question needs a rule-level
   counterfactual this project has not run.

**Unit, stated because it was got wrong.** The classes above count *rules*, not injection instances:
`helpful + harmful + neutral` equals the injected-rule count exactly. The first version of this report
read them as instances and published "3.90% of injected instances repaired the answer". The digits were
right and the unit was wrong, and the same digits support a much weaker claim — which is why the field
names now carry the unit (`helpfulRules`, `injectedRules`) and a test asserts the names. The one
instance-weighted number available is the last column, and it is reported per run rather than averaged,
because the artefact does not carry the instance totals needed to weight the runs against each other.

The numbers above predate the R6 gate. They describe the store the gate was applied to, not the
current implementation.

### 3.6.3 What replaced the prefix: a verifier over the pool

Sections 3.6.1 and 3.6.2 close the prefix as a position for memory. A rule shown to a foreign question
nets +0.00pp and breaks 42.6% of the targets a bare retry had already fixed; the store it comes from is
88% inert and 2:1 harmful when it is not. Neither finding says memory is worthless — both say that *text
distilled from a case carries nothing about another case*, and that a mechanism which must help has to
act on something the case and the question share.

The thing they share is not text. It is the shape of the answer. Three systems converged on that
independently: XiYan-SQL groups candidates by execution result before ranking them, R³-SQL groups and
resamples, GradeSQL trains an outcome reward model on execution labels and beats execution-based
Best-of-N by up to +4.33 on BIRD. This project's own attempt at the *fourth* thing — asking a model to
compare two result sets — measured −1.14pp, and the difference is not the idea of using execution; it is
that a model comparing result sets has no ground to stand on while a shape comparison does.

So the mechanism was rebuilt as six deterministic signals over an execution signature, each measured
alone before any of them was allowed to rank anything. The order is the design: eleven earlier
iterations shipped a composite and measured the composite, and when it came out negative nothing in the
result said which part was wrong.

**The gate.** A signal enters the composite only if `AUC − 0.5 > 2 SE` after Holm correction, with the
bootstrap standard error floored at `sqrt(0.25/min(n₁,n₂))` because a pool whose pairs are all
concordant returns zero variance and a zero variance read as certainty would pass a signal measured on
four candidates. On 350 BIRD Mini-Dev questions and five draws, 122 of them offered any choice at all,
and five of six signals cleared it:

| Signal | AUC | SE | z | Holm | Verdict |
|---|---|---|---|---|---|
| `value-type` | 0.608 | 0.017 | 6.25 | <0.001 | **kept** |
| `column-shape` | 0.579 | 0.017 | 4.57 | <0.001 | **kept** |
| `empty` | 0.572 | 0.017 | 4.17 | <0.001 | **kept** |
| `row-shape` | 0.563 | 0.019 | 3.38 | 0.0011 | **kept** |
| `duplicate-share` | 0.542 | 0.017 | 2.46 | 0.0137 | **kept** |
| `null-share` | 0.521 | 0.017 | 1.23 | 0.109 | removed |

The AUCs in that table are reconstructed, not the run's own: the artefact did not carry the evidence
BIRD ships with each question, so a re-analysis reads every question against an empty evidence string
while the run read both. The run's own readings are `value-type` 0.6015, `column-shape` 0.5998,
`row-shape` 0.5749, `empty` 0.5653, `duplicate-share` 0.5418, `null-share` 0.5213 — the same five kept
and the same one removed. The field is now required, so the next artefact cannot repeat the omission.

**What the gate is worth.** The composite of the five, scored as an arm inside the cross-fitted run
rather than simulated on a recorded pool: **+1.14pp** over the first draw on the same five draws,
54.57% against 53.43%, 7 gained and 3 lost, exact McNemar p = 0.344, 95% CI **[−0.57, +2.86]**. In
sample, on the 117 questions where a draw choice existed, it is +3.42pp — and 3.42 × 117/350 is 1.14,
so the two agree exactly.

That interval is the whole result. The point estimate is smaller than the **±1.4pp** an identical
prompt moves when it is run twice on these questions, and it is a quarter of the width of its own
interval. An earlier reading of +7.38pp was the same composite fed a question shape computed without
BIRD's evidence; with the evidence the effect is a third as large. The mechanism is real in direction —
positive in three folds, zero in two, negative in none — and unresolvable at this sample size on this
pool. It is not the discovery it once looked like.

**What it is worth decomposing.** The same pool says the sum is carried by one member. `value-type`
alone reaches 39.3% of the composite's 40.2% and never breaks a question the first draw had right; the
other four add one question between them and `row-shape` costs one. On 122 questions, one or two
questions is inside the binomial spread, so the honest statement is that the remaining four are
unproven rather than worthless — and the reason they look like four opinions when they are closer to one
is that every signal penalises an empty result, not only the one called `empty`.

**What the store is doing while all this happens.** The per-rule ledger, read from three runs of the
same configuration, splits the injected store into a large silence and a small harmful tail: 17%–23% of
rules ever move an answer at all, and of those two thirds move it the wrong way. The −3.14pp is the sum
of that tail and that silence — the store is not (only) slightly harmful, it is **mostly inert**, and a
better ranker over an inert store has nothing to sort. A filter that could tell the two apart would have
to be fitted on the 45 discriminating rules a run produces, which is under half the evidence one
pre-registered split needs, so the constraint is observations per rule rather than model capacity. That
is what a workload with repeated rules would buy and what a 350-question benchmark cannot.

**And the pool is why none of it can pay.** The ceiling this composite could ever have captured is 25
questions of 350 — the draws disagree on 1.46 answers per question, and 235 of 350 questions collapse to
a single answer. Yield is 4 net questions of 25, **0.16** against the 0.33 the stage required. Three
different generation procedures do not widen it: four procedures over the same questions produce **1.56**
distinct answers and two of the three arms are *worse* than the direct prompt (`gen-plan` −5.43pp,
p = 0.004; `gen-decompose` −3.14pp). The ceiling rises to 8.57pp and a chooser still retrieves nothing
from it.

That is the trade this section is making, stated plainly: a mechanism that can only *reject* what it
recognises has a ceiling, and the composite has found it. `scoreOf` returns no positive number by
construction. The next signal has to be one that can prefer a shape, and the stored object that would
give it that ability — a `(schema, execution signature, outcome)` triple rather than a sentence about a
question — is the rewritten form of R7.3, folded into the verifier as a prior rather than shown to a
prompt as text.

### 3.6.4 Memory has four positions, and three of them are measured

Every arm in this project puts memory in one of four places. Three now have numbers, and the fourth has
a price:

| Position | What memory does there | Measured | Cost |
|---|---|---|---|
| **Prompt prefix** | states rules before the question | **−3.14pp** [−6.29, −0.29], p = 0.071, +10 / −21 | 1 call |
| **Retry injection** | states them only after a first answer fails | **+0.29pp** over a retry with an empty pack — nothing | 1 call |
| **Verifier feature** | ranks candidates by what it recalls | never measured: no selector here reads a rule | 0 calls |
| **Verifier prior** | *is* the ranker: on this shape, were we right before | **+0.57pp** [−0.86, +2.29], p = 0.73 — inside the replica's interval | 0 calls |

The first two are the same object in two positions, and moving it changed nothing: what looked like
memory's effect on retry was the retry. That is the measurement that says the problem is the object and
not its timing — a rule distilled from one question carries nothing about another, so a better moment
to show it cannot help.

The fourth is the only position where the object itself changes. `memory-prior.ts` prices it at its
strongest, assuming extraction and retrieval are already solved: no rule text, no relevance filter, no
embedding, only *on this shape, how often were we right* answered from the other folds. On the 79
questions where five draws produced more than one shape — the questions the model was guessing on, first
draw right 20.3%, best of five 40.5% — the shape key takes 3 net questions of a 16-question ceiling and
the database key takes 1. Keying on the database fragments the memory: 208 keys leave 38 questions with
any support, while 118 leave 53. **A memory that insists on the schema is a memory that has usually
never seen this schema**, which is the same failure the rule store has, one level down.

The run that decided it came back green: 350 questions, nine calls each, 0 failures, every gate passing.
`sample-5-prior-shape` scored **+0.57pp [−0.86, +2.29], p = 0.73** against the first draw, and the run's
own `none-replica` scored −0.57pp — the two intervals contain each other. The in-sample table on the same
pick agreed to the decimal: +2.78pp on 72 choice-bearing questions is two net flips, which is 0.57pp over
350. Criterion met? No. The stage is cancelled by the rule written down before the dispatch.

So the honest summary of the flywheel at this point in the programme: **memory has now been measured in
all four positions it can occupy, and none of them is worth anything on this benchmark.** As a prefix it
costs 4.57pp with p = 0.007 and 24 lost questions against 8 gained. On retry it is worth nothing once the
retry is controlled. As a selection feature its content never enters. As a prior over result shapes it is
inside the noise floor. What is left is not another position: it is a workload where a rule is exercised
more than a quarter of a time, which is a different experiment and was opened as R9 with its refutation
condition stated first. §3.6.5 runs it, and the answer is that most of what looked like the store being
silent was the store never being asked.

### 3.6.5 The store was not silent; it had never been asked

Every measurement up to here gave each rule about three chances. R9.1 builds a workload that gives each
rule twenty: fold 0's store, at most eight rules per database chosen by content hash, **one rule per
prompt** so a flip has exactly one candidate cause, and a panel of twenty questions from the rule's own
database shared by every rule in it. The control is the `none` arm's answer to the same question — same
prompt, empty pack, temperature 0 — so nothing is re-bought to obtain it and no sampling noise has to be
subtracted. Eighty rules over ten databases, 1,600 injections, and one foreign rule per panel as the
floor.

| Stratum | rules | injections | discriminating | flips | accuracy | Δ vs no memory |
|---|---|---|---|---|---|---|
| overall | 80 | 1,600 | **68.8%** | 7.1% | 52.0% → 50.2% | −1.81pp [−4.38, +0.69] |
| relevant | 53 | 679 | 50.9% | 7.4% | 49.9% → 47.0% | −2.95pp [−6.15, 0.00] |
| irrelevant | 70 | 921 | 52.9% | 6.8% | 53.5% → 52.6% | −0.98pp [−3.73, +1.73] |
| cued | 54 | 475 | 44.4% | 8.2% | 49.5% → 47.2% | −2.32pp [−6.24, +1.31] |
| **floor** (foreign rule) | 10 | 200 | 80.0% | **7.5%** | 52.0% → 50.5% | −1.50pp [−5.50, +2.50] |

**First: the inertness was the workload.** At three shows per rule, 23% of injected rules moved an answer
in one direction more than the other; at twenty, **68.8%** do. Eighteen of the 80 (22.5%) never move
anything at all and seven more move it both ways, so the inert share is **31.3%** against 77% before. The
roadmap's bar of 60% passes, and the prediction recorded before the dispatch — 35–55%, "R9.2 fails" — is
refuted. "Four fifths of the store never changes an answer" was a fact about how often the store was
asked, not about what it contains, and every filter designed against that number was designed against an
artefact.

**Second: the floor takes it back.** A rule from a *different* database, shown on the same twenty
questions — vocabulary the workspace does not have, about tables that are not there — flips **7.5%** of
its injections, discriminates on 8 of its 10 rules, and costs 1.50pp. The store flips 7.1%,
discriminates on 55 of its 80, and costs 1.81pp. So *movement* is a property of text arriving in the
pack block, at about one injection in fourteen, and a rule's presence perturbs the generator whether or
not the rule is about the question. The discriminating share is therefore not evidence of content
either: a family of rules that cannot apply reaches the same share within noise.

**Third: applicability is not merely uninformative, it is inverted.** On the 679 injections where the
rule's vocabulary is in the query that answers the question, the store is **−2.95pp** with an interval
that touches zero; where it is not, **−0.98pp**. The two overlap, and the strata share targets, so the
defensible statement is that they are indistinguishable — at minus three points. A rule that has
something to say about the question is not better than one that does not, and the instrument says why:
**49.1%** of the rules shown a question they can answer never moved it, against **31.3%** overall, so the
only filter that reads the corpus selects the *more* inert rules. That is the sharpest form the suspicion
that opened R9 has taken.

**Fourth: the effect is real, per-rule, and too small to find.** Four policies, all scored on the second
half of the panel, which no fit ever saw:

| Policy | shown | accuracy | Δ vs no memory | 95% CI | +/− |
|---|---|---|---|---|---|
| `always` — carry every rule | 800/800 | 49.38% | −3.62pp | [−7.88, +0.25] | +17 / −46 |
| `cued` — show when the question names its vocabulary | 224/800 | 50.88% | **−2.13pp** | [−4.25, −0.38] | +4 / −21 |
| `fitted` — show when the first half said it helped | 170/800 | 53.63% | +0.63pp | [−0.50, +2.25] | +8 / −3 |
| `oracle` — show when the second half says it helped | 130/800 | 54.75% | **+1.75pp** | [+0.38, +3.75] | +14 / −0 |

The ceiling is outside the noise floor: some rules repair answers and never break one, and the rules the
second half liked produced 14 repairs and no breakage. What does not exist is a *decision*. The only
policy a deployment can compute from the question alone is **significantly worse than showing nothing**
— the vocabulary cue selects rules that hurt. The per-rule fit does beat it, and it beats it because the
sign of a rule's effect is a stable property: of the 20 rules that had a sign on both halves of the
panel, **16 kept it (80%, p = 0.012)**; of the 17 rules the first half judged positive, 7 were positive
on the second half against 1 of the 19 it judged negative. The same test run backwards agrees: fitted on
the second half and scored on the first, the selected rules gain 12 and lose 4.

One caveat belongs with that number rather than after it. The first half of the panel recorded 25 repairs
and 25 breaks; the second half recorded 17 and 46. The per-rule sign survives that drift at p = 0.012,
the aggregate does not, so a single split cannot be treated as an unbiased estimate of a rule's effect —
which is why the next step is a repeated split rather than a larger fit.

So the whole of R9 is this: the store is worth about **+1.75pp** if the rules are chosen with hindsight,
**+0.63pp** if they are chosen by a fit on the same panel (interval through zero), and **−2.13pp** if
they are chosen by the only cue available before answering. A rule's effect is small — 42 repairs and 71
breaks across 80 rules and 1,600 injections — stable enough to predict with ten observations, and worth
less than the cost of predicting it. That is a different finding from "memory does not work": it says
memory works at a magnitude the selection problem eats. §3.6.6 prices that selection problem with a repeated
split and a control that cannot be passed by a schedule.

### 3.6.6 The fit is worth about a point, and the number of questions is what limits it

§3.6.5 priced the per-rule policy on one split of the panel, and the reason not to trust one split was in
the same artefact: the fit halves carried 25 repairs and 25 breaks, the scoring halves 17 and 46. The
cross-fit replaces that split — each rule's panel cut into five folds, the rule's sign fitted on the four
folds it is not being scored on, the whole cut repeated ten times — and the foreign rules are fitted by the
same machinery, which is the control a schedule cannot pass.

| Reading | shows | accuracy | Δ | 95% CI | +/− |
|---|---|---|---|---|---|
| cross-fit, the store | 4,884 / 16,000 | 51.5% → 52.83% | **+1.33pp** | **[−0.06, +2.83]** | +339 / −126 |
| cross-fit, foreign rules | 512 / 2,000 | 51.5% → 51.55% | +0.05pp | [−1.75, +1.85] | +21 / −20 |
| single split, as measured in §3.6.5 | 220 / 800 | 52.0% → 52.5% | +0.50pp | [−1.38, +2.25] | +11 / −7 |
| `cued`, the only cue a deployment has | 243 / 800 | 52.0% → 51.0% | −1.00pp | [−3.25, +1.12] | +11 / −19 |
| `oracle`, the ceiling | 180 / 800 | 52.0% → 55.3% | +3.25pp | [+1.00, +6.25] | +26 / −0 |

**The bar is missed by 0.0625pp, and that is the result.** The criterion written down before the run was an
interval excluding zero; the interval excludes zero by nothing on the wrong side. What the run does
establish is the thing the previous section could not: the foreign rules, fitted by exactly the same
procedure, earn **+0.05pp**. The schedule is worth nothing. The store is worth **1.28pp more than the
schedule**, and that difference is content.

**It does not depend on how the cut was made.** Recomputed from the trials the artefact now carries, at
twenty repeats, for no calls:

| Folds | store Δ | 95% CI | foreign Δ |
|---|---|---|---|
| 2 | +0.04pp | [−0.79, +0.79] | 0.00pp |
| 4 | +0.95pp | [−0.27, +2.17] | +0.27pp |
| 5 | +1.33pp | [−0.06, +2.83] | +0.15pp |
| 10 | +1.30pp | [−0.16, +2.85] | +0.65pp |
| 20 (leave-one-out) | +1.38pp | [−0.19, +3.00] | +0.50pp |

Every schedule that leaves a rule at least fifteen observations to be fitted on lands between +0.95 and
+1.38pp. Only two folds — ten observations per rule — collapses to nothing, which is the wall §3.6.5 opened
on: below a certain number of chances a rule cannot be classified at all. The floor never exceeds +0.65pp on
any of them. Two runs in a row now put the ceiling outside the
noise floor, the second with 26 repairs and no breaks.

**Why the interval stays wide is the more useful finding.** The cross-fit scores 16,000 injections, but they
are ten cuts of the same 1,600 trials drawn from 200 questions, and the bootstrap resamples questions.
Doubling the number of cuts moved the interval from [−0.06, +2.83] to [−0.06, +2.83]: the same two decimals.
**More repeats do not buy precision; more questions do.** Halving the interval takes four times the
clusters — 800 questions, not another pass over the same 350. So the bar in §3.6.5 is not one this family
can clear at the size BIRD Mini-Dev allows, which is a fact about the benchmark and not about the policy.

**What a rule's sign is worth.** 17 of 24 rules kept their sign across halves in this run (70.8%,
p = 0.064); §3.6.5 measured 16 of 20 (80.0%, p = 0.012). Pooled, 33 of 44 — **75.0%, p = 0.0013**. A rule's
direction is learnable, at a lower rate than any single run suggests, and the pooled number is the one to
quote.

The honest summary of the position: a rule the store carries is worth about **+1.3pp** on the questions of
its own database when it is chosen out of fold, its direction is stable three times in four, and the
programme's instrument cannot resolve that effect at 95% because 200 questions is not enough clusters. That
is not the earlier finding that memory does not work, and it is not yet the finding that it does. Two things
were left open and §3.6.7 closes both: whether the effect survives a second store (it does not — +1.33,
+0.41, +0.33), and whether it survives leaving the database (it does not — −2.27pp).

### 3.6.7 A rule is a lookup, and the schema is the edge of the page

R9.3 measured what a rule is worth in the database it came from and reported the reason to doubt it:
one split, two halves that were not exchangeable. R9.4 asked the question that decides whether any of
this is knowledge. Every one of the eighty rules was put on ten questions drawn from *other*
databases — 800 injections over eleven schemas, round-robin so no rule saw one foreign database
twice before it had seen them all — and the reading is stratified by the sign the rule had at home.

| Stratum, by home sign | rules | foreign Δ | 95% CI | repair | break |
|---|---|---|---|---|---|
| positive (it worked at home) | 22 | **−2.27pp** | [−7.86, +2.68] | 7/105 = 6.7% | 12/115 = 10.4% |
| zero | 23 | −1.74pp | [−5.98, +2.86] | 6/104 = 5.8% | 10/126 = 7.9% |
| negative (it hurt at home) | 35 | −2.29pp | [−5.49, +0.90] | 6/155 = 3.9% | 14/195 = 7.2% |
| **all** | 80 | **−2.12pp** | [−5.16, +1.02] | 19/364 = 5.2% | 36/436 = 8.3% |

**The rules that worked at home did not work away.** The twenty-two rules with a positive net on their
own twenty questions earn −2.27pp on foreign ones, and the interval is wide enough to contain a small
positive effect but its point estimate is on the wrong side of zero. Their home figure is +7.05pp and
it is not a fair comparison — the stratum was defined by that same measurement, so a rule selected for
having a positive net cannot have a negative one. The fair in-domain number is the cross-fit's
+0.33pp (§3.6.6's reading, three stores later), and the foreign number is −2.27pp. Both say the same
thing: nothing survives the boundary.

**The units do not transfer, and the way they fail is not damage.** R6 pointed a rule at a foreign
case *in its own database* and found 3.52% repairs against a 42.6% break rate — a unit that repairs
rarely and destroys easy questions often. Across schemas the same rules repair 6.7% of the questions
the control failed and break 10.4% of the ones it passed: the ratio inverts toward inertness. A rule
about `financial` shown a `formula_1` question is not a wrong instruction, it is a sentence about
tables that are not there, and the model ignores it. The negative stratum makes this explicit: rules
that cost 8.71pp at home cost 2.29pp abroad, because abroad they stop acting at all. **A global store
is not dangerous. It is pointless.**

**Giving a rule more chances does not make it a lesson.** R9.5 capped what the fit may look at — the
first 4, 6, 8, 10, 12, 16 and 20 observations of each rule — and scored the whole panel every time, so
the rows are paired over the same 16,000 injections:

| fit sees | Δ | 95% CI | shown |
|---|---|---|---|
| 4 | +0.00pp | [−0.29, +0.29] | 1,360 |
| 8 | +0.36pp | [−0.12, +0.87] | 2,108 |
| 12 | +0.22pp | [−0.47, +0.96] | 2,780 |
| 20 | +0.33pp | [−0.49, +1.18] | 3,804 |

There is no knee. Four observations and twenty are worth the same, and both are worth nothing. The
prediction recorded before the dispatch — four observations at or below zero, within 0.3pp of the full
panel by twelve, flat after — is confirmed in every clause, and the confirmation is the refutation of
the reason the family was built: the problem was never that rules were under-exercised.

**The +1.33pp of §3.6.6 was a high draw.** Three stores, same code, same panel size: **+1.33, +0.41,
+0.33** — mean **+0.69pp**, standard deviation **0.56**. The store is distilled from five samples at
temperature 0.7, so every run is a new draw of the rules, and the run-to-run spread is as large as the
effect. What is stable across the three is the ceiling: `oracle` earned +3.25pp [+1.00, +6.25] and
+2.25pp [+0.63, +4.38], both excluding zero, both with **zero breaks**. The rules that help are
findable and the measure of their worth is real; what does not exist is any way to identify them from
the question, and R9.4 now adds: or from another database.

**The refutation condition, which was written before any of this.** R9's stage section says: *if
R9.3's fitted policy beats the floor but R9.4's transfer does not, the finding is that memory is a
lookup and not a lesson — which is consistent with everything measured since R4 and would be the
honest end of the flywheel claim.* The fitted policy beat its content-free floor in both runs
(+1.33 vs +0.05, +0.33 vs −0.25) and the transfer is −2.27pp. The condition is triggered, on the
condition's own terms, with the numbers it asked for.

What that closes is not the project but a hypothesis. The unit the store holds is a **case**: it
repairs the question that produced it (own-case net, +20.53pp in R6), it is worth a fraction of a
point on its own database once selected by exercise, and it is worth nothing on any other database.
Four memory forms have now been measured in four positions, at three densities, with a content-free
control each time, and the answer has not moved: the flywheel does not turn because the thing it
stores cannot be carried.

### 3.6.8 The protocol is the deliverable, and it caught a comparison

Every number above was produced by a harness that only its authors could run. R8 makes the harness the
product, and writing down four rules turned up an error in this document's own comparison table.

**A generator somebody else wrote runs without editing our code.** `plugin.ts` defines one request
(question, evidence, schema) and one reply (SQL), loads the module by path, and refuses one that
resolves inside `packages/eval` — provenance is checked, not asserted. The acceptance case is a
2019-vintage keyword router, outside the package, that scores **2 of 6** on a six-question fixture
because it drops filters and over-projects; the number was written into
`prereg/R8.1-offline-fixture.md` before the run and matched exactly.

**A report cannot drift from its artefact.** `schema/run-artifact.schema.json` publishes the shape, and
`artifact-schema.ts` validates the arithmetic as well as the shape — `accuracy` must be `correct / n`,
the per-database rows must sum to the totals. The report beside the artefact is rendered *from* it, and
`pnpm eval:protocol` compares the committed prose against the rendered text byte for byte. A sentence
that needed knowledge from outside the JSON would fail the build on the next run.

**A prediction exists before the run.** `prereg/<id>.md` carries a machine-readable header (arms,
sample, gates) and two prose sections that must exist: Prediction and Refutation. `pnpm eval:prereg`
refuses a placeholder, a missing section, or an id that disagrees with the filename, and the benchmark
workflow refuses a dispatch that names no file — before the first model call, because a gate that
fires at the end has already spent the budget.

**And the comparison was wrong.** §3.7 opens with our 53.43% against XiYan's 53.52% and calls them
"the same cell". They are not: theirs is BIRD **dev** (n = 1,534), ours is **Mini-Dev** (n = 350). The
gap is 0.03 of the smaller estimate's standard error — indistinguishable from nothing, which is what
agreement looks like and also what two coarse numbers look like. The published cell's own standard
error is **±1.27pp**, seven times the difference the prose was reading as a near-match.

`reproduction.ts` now holds the rule that would have caught it: a comparison may be called `reproduced`
only on the same split, and is otherwise `indicative`, with the difference judged against 1.96 standard
errors of each estimate added — **7.72pp** here. The verdict for our 53.71% against their 53.52% is
`indicative` at **+0.19pp**, it is archived in `eval/results/poc-cell-comparison.json`, and gate V31
re-derives it from the artefact so `indicative` cannot be edited into `reproduced`.

What survives is weaker and still worth having: our no-memory baseline is consistent with the published
baseline for the same model and schema form, so the distance to a 73–75% system is not plausibly an
artefact of a badly built harness. A genuine reproduction needs the dev split (1,534 questions); §3.6.9
records what happened when that sentence was tested instead of repeated.

### 3.6.9 The protocol tested its own claim, and the claim failed

§3.6.8 ends with a sentence that is worth reading as evidence rather than as a caveat: *"a genuine
reproduction needs the dev split (1,534 questions), which this environment cannot download"*. It is
false. The dataset is not on the host that was probed, and the probe's failure was generalised into a
property of the environment — which is precisely the error the protocol exists to prevent, committed
about a URL instead of about an accuracy.

**What the probe found in four requests.**

| Request | Answer |
|---|---|
| `curl -sI https://bird-bench.oss-cn-beijing.aliyuncs.com/dev.zip` | **200**, 346,207,293 bytes, last modified 2024-06-29 |
| `unzip` and count | `dev_20240627/dev.json`: **1,534** questions, 11 databases, 925 `simple` / 464 `moderate` / 145 `challenging` |
| `sha256sum` | `cdd6d19f…a60cf5a630` — pinned in `eval/manifests/bird-dev.json` |
| load through the lane | `data ok` for all eleven databases, counted before the first model call |

Hugging Face is unreachable from the build environment; the vendor's CDN is not, and the manifest had
named the CDN all along. One host was tested, the class was reported.

**Why that is the same failure the protocol names.** §3.6.8's own rule is that a comparison may be
called a reproduction only when it was measured on the same split as the published number, because a
difference between estimates on different samples is sampling error. The reachability claim is that
rule one level up: a probe of one object, reported as a property of the class, with no interval and no
second observation. It survived four weeks because it made a stage look closed instead of open.

**What changed, and why the change is small.** A split became a parameter rather than a constant.
The manifest answers which question file the archive carries (`questions`), so a second split is a
second manifest and not a second branch in the loader. `poolOf(rows, split)` owns the one genuinely
split-dependent decision: dropping `simple` questions is a measurement choice on the 350-question
transfer slice and a protocol violation on dev, where it would leave 609 and stop being the cell. A
`dev` run writes `poc-sota-bird-dev.json`, and the cell table gains a second row rather than
overwriting the first — because a row is only honest while the artefact behind it is in the
repository to be recomputed.

**What it will say when it lands.** `none` on 1,534 questions, an interval near ±2.5pp instead of
±5.2pp, and a verdict of `reproduced` if the difference from 53.52 falls inside 1.96 standard errors
of each estimate added. The prediction and its refutation are in `prereg/R8.3b-dev-split.md`,
written before the dispatch. If the number falls outside the band, the honest consequence is not a
weaker claim but a withdrawal: our harness would not be measuring what the published cell measures,
and every cross-paper comparison in this document goes with it.

### 3.6.10 The rule was not wrong; it was unaddressed

§3.6.7 read R9.4 as "a rule is a lookup and the schema is the edge of the page". The reading is
right about the numbers and wrong about the diagnosis, and the difference decides whether this
project has a memory layer or a per-database prompt.

**What the foreign arm actually saw.** On the rules that had worked at home, shown a question from a
database they were not learned in: **repair 6.7%, break 10.4%**. On the same rules shown a foreign
case from their **own** database: repair 3.52%, **break 42.6%**. A rule that is obeyed and wrong
leaves one fingerprint; a rule that is ignored leaves another. The second column is obedience — the
rule was read, applied, and moved a right answer to a wrong one on 42.6% of the cases it could have
harmed. The first column is not a weak effect, it is **no effect**: the sentence arrived, and there
was nothing in the target database for it to be about. "`price` is stored as text, cast before
comparing" is not advice in a schema that calls the column `unit_price`; it is a string.

That distinction has a consequence the earlier reading did not: if the rule is ignored rather than
harmful, then the memory's **content** may be sound and its **use** may be wrong — and the two
hypotheses make different predictions about the same store.

**The construction.** Two published systems isolate the part of a demonstration that crosses a domain
boundary. ODIS (arXiv 2310.06302) finds it is the **SQL distribution** and not the question
distribution (+1.1 and +11.8 on two cross-domain benchmarks). SQL-Exchange (arXiv 2508.07087, PVLDB
2026) maps a query into a target schema by keeping its **structure** and substituting only its
domain-specific elements, and its mapped demonstrations beat raw source-schema ones across model
families. R10 does the same to a rule: it is read as a template whose slots are its identifiers that
the **home** schema has, and before it is shown the slots are filled from the schema it is about to
meet.

```
stored     Cast price to real when price is text
template   Cast {price} to real when {price} is text
shown      Cast unit_price to real when unit_price is text
```

Binding is a name operation, not a semantic one: the score is the Jaccard overlap of the two names'
`snake_case` parts, identity scores 1, `price` → `unit_price` scores 0.5, nothing below 0.5 is
accepted, ties go to the shorter name, and one candidate never fills two slots. No stemming and no
edit distance, because both would raise the binding rate by inventing referents — `price` → `prize`
is a rule about prize money. A template with a slot that cannot bind is **withheld**: it makes no
call, contributes no trial, and is counted.

**Why the derivation happens at use time.** Changing what the distiller emits would move every
artefact in this project at once and leave the two arms incomparable on anything but the template.
Reading the stored statement structurally when it is shown makes the arms differ in one field of one
rendered line — the id, kind, confidence, scope and budget of the item are untouched — which is the
only form in which "does the form matter" is a question with one answer.

**What it will be read against.** The pre-registration is `prereg/R10-template-transfer.md`, written
before the dispatch, and it is falsifiable in three ways rather than one: repair above 6.7%, break
below 10.4%, and a repair-minus-break pair that improves even when the accuracy delta stays inside
its interval. If the break rate does not fall under 8%, the structural hypothesis is wrong for this
class of rule, the memory layer is documented as an **in-database prompt**, and no transfer claim
appears anywhere in this project again. That sentence is the point of running it: a construction
whose failure mode is written down in advance is a construction, not a preference.

**It was read against a cheaper number first, and it did not survive.** The same file fixes a kill
condition: *if more than 60% of the family is withheld as unbindable, the measurement is about the
binder and no verdict is issued.* Withholding is a property of schemas, and schemas are on disk, so
the condition was measured for zero model calls — `pnpm eval:template` over the committed artefact's
store and the eleven BIRD databases:

| Reading | Value |
|---|---|
| rules in the store | 289 (1,288 entries; the five folds repeat a rule once each) |
| with a home database / homeless | 259 / 30 |
| bound in at least one foreign database | **10 — 3.9%** |
| slotless: no schema identifier to bind | 76 — 29.3% |
| withheld | **173 — 66.8%** |

The blockers are the diagnosis: table `posts` (103 attempts), `cards` (91), `drivers` (86), column
`lap` (80), `patient` (70), `player` (57). Those are **domain elements** — the words that make a rule
about one database — and SQL-Exchange substitutes them by mapping to the *target query*, which name
comparison cannot do. Arm B was therefore not dispatched. The hypothesis that a rule travels as
structure is **untested**; what is now measured is that name identity is not the substitution that
carries it, and the successor construction must bind a slot to the target's own schema links rather
than to a similarly spelled name.

### 3.6.11 The instrument was the bottleneck, and it was hiding

The dev split's fourth dispatch finished three of five folds and was killed at its step timeout. Its
log separates two facts that had been one:

| Fold | Evaluation (614 replies) | Learning + distillation |
|---|---|---|
| 1 | 2m07s | 3m47s |
| 2 | 1m45s | **43m02s** |
| 3 | 2m00s | nothing for 107 minutes, then killed |

The evaluation half is the control. Same endpoint, same hour, short replies, 614 of them in under two
minutes at width eight. The learning half asks a different question of the same endpoint — a 2,000-token
distillation — and the client waited **a constant sixty seconds per attempt** whatever the reply was
allowed to contain, four times.

So the dispatch was not slow and not hung. The client was aborting requests that were about to arrive,
retrying them, aborting them again, and then recording the prompt as one the model could not answer.
24 corrections × ~2.5 attempts × 60 s is 43 minutes: the second row of the table is the policy,
computed.

**Why it took four dispatches to see.** The artefact could not tell "the model had nothing to say"
from "the client hung up" — a failed generation was cached as an empty string, and a failed
distillation incremented a counter whose only appearance was in a fold summary that said a number.
There was also no progress line in the learning half, so 107 minutes of retrying was indistinguishable
from a wedged process. Both are the same defect this project keeps finding in different clothes: a
quantity that is *observed* was not being *counted*, so a run could fail without saying how.

**Three repairs, and one new gate.**

- The attempt timeout is now a function of the reply allowance (`25s + 140ms/token`, capped at 300s),
  and a timeout is retried once rather than three times: repeating a request the client itself killed
  buys the same slowness and no evidence. `timeouts` and `retries` are counted separately, because a
  high retry count with no timeouts is a provider throttling you and the reverse is a client asking
  for too much.
- The run holds its own deadline (`MG_E_DEADLINE`, checked before every attempt) below the runner's
  step timeout, and writes the folds it finished when it reaches it. A step timeout is not a deadline:
  it kills the process and takes three measured folds with it.
- Distillation pays its batch concurrently and applies it in order. A prompt depends only on its own
  event; a claim's effect depends on what is already in the store. Splitting those two facts is what
  makes a fold's learning half a few minutes instead of tens.
- `V32-fold-learning-intact` fails a run in which more than 10% of the learning questions went
  unanswered or more than 10% of the corrections failed to distil. It was declared before the dispatch,
  because a gate written after a result is a preference.

**The general lesson, which is about memory rather than about timeouts.** A store distilled from part
of its corrections is a *different treatment*, not a noisier one — and until this iteration nothing in
the artefact distinguished the two. The same was true of the binding census in §3.6.10 and of the
replayed cell in §3.6.9: each time, the measurement was sound and the *bookkeeping about the
measurement* was missing, so the number looked like a finding about the mechanism.

### 3.6.12 The successor was refused too, and the wall was the column

The construction §3.6.10 named — bind a slot to the tables the target **question** links, not to a
similar spelling — was built and measured against the same offline census: 289 rules, 350 scored
questions, 82,137 binding attempts, zero model calls.

| Reading | Bind by name (R10) | Bind by question (R11) |
|---|---|---|
| rules bound in at least one foreign place | 10 — 3.9% | **57 — 22.0%** |
| rules withheld | 173 — 66.8% | **126 — 48.6%** |
| attempts withheld | 1,796 / 2,590 — 69.3% | **51,159 / 82,137 — 62.3%** |

The link is worth four and a half times as many bound rules and takes the rule-level withhold from two
thirds to under a half. It does not clear the bar its own file fixed (60% of attempts, with the
prediction under 20%), so no arm was dispatched and no verdict was issued — the second construction
refused for the price of a directory listing rather than 2,600 calls.

**What the reasons say, which is the finding.** Every refusal now records which test it failed:

| Reason | Attempts | Share of the withheld |
|---|---|---|
| the target has no column by that name, in the table the rule reached | 30,692 | **60.0%** |
| the question named no table the slot could take | 12,114 | 23.7% |
| two anchors of equal length; withheld rather than guessed | 7,541 | 14.7% |
| the name is there and the column holds another kind of thing | 812 | **1.6%** |

Type agreement — the check that a rule about a TEXT `price` does not apply to a REAL one — is not what
refuses this: it stops 1.6% of the withheld. **The wall is vocabulary.** Three in five refusals are a
column the target database does not have at all, and no reading of a question invents one, because a
question names tables and a rule is *about* a column.

That is why two unrelated constructions fail the same way, and it is the sharpest statement this
project has of its own mechanism's boundary: **a rule's value is bounded by its own database.** R9
measured it as +1.33pp at home and −2.27pp across a boundary; R10 as 66.8% no referent; R11 as 62.3%,
of which 60.0% is a missing column. The transfer question is closed, and the product statement is the
one the user guide now carries: the pack is an **in-database prompt**.

### 3.6.13 The store was asked to prove itself, and two thirds could not

Every measurement in §3.6 asks the same question — does a pack made from other questions improve this
question — and every one of them assumes the stored rules are worth injecting. §3.6.13 reports the
first measurement of that assumption. Each *corrected* learning question is re-asked twice: once with
a blank retry (the failure statement, no rules) and once with the rules that correction produced. The
two answers give one of four verdicts, and only one of them shows the extraction doing work.

| | retry alone right | retry alone wrong |
|---|---|---|
| **with the rules right** | `redundant` — a second attempt was enough | `supplied` — the rules did the work |
| **with the rules wrong** | `broke` — the rules destroyed a case that needed no help | `useless` — neither attempt reached the correction |

One dispatch, BIRD Mini-Dev, cross-fitted at k=5, 350 scored questions, **1,445 model calls** — of
which 312 bought the probe itself:

| Reading | Value |
|---|---|
| corrected cases probed | 156, all measured, none unanswered |
| `supplied` | **19 — 12.2%** |
| `redundant` | 31 — 19.9% |
| `broke` | **3 — 1.9%** |
| `useless` | **103 — 66.0%** |
| blank-retry repair rate (the free ceiling) | 21.8% |
| rules admitted by the gate | **38 of 296 — 12.8%**, with 6 excluded for breaking their own case |

**Two of the four predictions written before the run failed, and that is the result.** We predicted
`supplied` ≥ 20% and `kept` ≥ 25%; we measured 12.2% and 12.8%. We predicted `broke` ≤ 15% and a
blank-retry rate between 20% and 60% — 1.9% and 21.8% both held. The extraction is *not* the
catastrophe the failed predictions might suggest — it does produce, in one case in eight, a rule that
carries enough to repair the very case it came from — but two corrections in three cannot be reached
even when the model is shown its own failure **and** the rules distilled from it.

**The admitted store is inert, which is the second half of the finding.** With only the 38 survivors,
the pack still changed 342 of 350 prompts and moved execution accuracy from 54.00% to **54.00%** —
`0.00pp`, p = 1.00, at 0.39 rules per question. The 130 questions that actually received a rule scored
56 against the baseline's 57 (−0.77pp, n = 130); the 220 that received none differed by one question
in the other direction, on **identical prompts**, which is the sampling noise a temperature-0.7 client
buys when it pairs arms by question rather than by seed.

So the mechanism's deficit is not retrieval, not injection timing, not budget, and not the
cross-database question that §3.6.10–3.6.12 closed. It is the **extraction**: a single correction,
read by a model into a sentence, is usually not enough to reproduce itself, and what does survive is
too weak to move a different question. The next stage is not another variant of the arms; it is the
one measurement this design makes possible and has not yet taken — whether an admitted rule repairs a
*different* question in the *same* database, which is the only form of transfer this project still
claims.

### 3.6.14 The rule travels, and it breaks as often as it repairs

The last claim the design still made and had never measured: does a rule that reproduced its own case
repair a **different** question in the **same** database? §3.6.13 established that a correction read
into a sentence usually cannot reproduce itself. This measures whether what does reproduce is
knowledge or a lookup table with one row.

Each admitted rule is pointed at up to eight other *corrected* questions from its own database — a
target that was never wrong has nothing to repair — and each pair costs one call, because whether a
bare retry repairs the target is a property of the target, measured once and reused by every rule
pointed at it. 523 pairs over 98 rules, inside a 2,679-call dispatch on the same 350-question split.

| Reading | Value |
|---|---|
| admitted rules pointed at foreign cases | 98 of 118 (20 had no home database) |
| trials | 523 — 0 unmeasured, 0 control holes |
| informative (a bare retry could not fix the target) | 467 — 89.3% |
| repaired | **34 — 7.3% of informative** |
| targets that needed nothing | 56 |
| broken by the rule | **28 — 50.0%** |
| net marginal effect over all trials | **+1.15pp — six trials of 523** |
| rules with at least one repair | 30 of 576 |
| what survives both gates | **10 items over 350 questions — 0.03 per question** |
| the `full-transferred` arm | 53.71% against 53.71% — **0.00pp**, p = 1.00 |

**The two numbers are the finding, and they have to be read together.** Among the questions that
genuinely needed help, a rule repaired one in fourteen. The rules are therefore *not* empty, which is
what the pessimistic reading of §3.6.13 predicted they would be. But among the questions that needed
nothing, the same rules destroyed half. The ratio that flatters — 7.3% — excludes by construction
every trial where a rule can do damage; the marginal net effect, which does not, is six trials out of
523 and is not resolvable. This is the asymmetry §3.6.8 measured in the aggregate (3.52% conditional
repair beside 42.6% breakage of targets that were already right), now measured at the level of one
rule and one question, and it is the mechanism of the negative memory effect this project set out to
explain: **a plausible rule about the neighbouring question is followed, and it is wrong.**

**One prediction failed in the informative direction.** We pre-registered "at most four admitted
rules repair anything"; thirty did. Whatever else is true, a rule distilled from one correction
generalises — rarely, and at a price. The other failed prediction was the rate itself: ≤6% predicted,
7.3% measured. Both failures point the same way, and neither is large enough to license a reward.

**The product consequence is arithmetic, and it is not encouraging.** At 0.42 admitted rules per
question and 5.34 trials per rule, the measured net is +0.0115 trials per trial, which works out at
≈ 0.026 questions per question — nine of 350. The arm that actually injects 0.42 rules per question
measured **+1.14pp** (four questions) against the same baseline in the same run: half the arithmetic
estimate, the same sign, and inside its own interval. A three-point cell would need two to four times
this store, and it would bring two to four times the break side with it — which is the argument for
changing the substrate rather than growing it, and it is now an argument from three measured numbers
instead of a preference.

**What the store proves, exactly.** The intersection of the two gates keeps thirty rules, and those
thirty put ten items into 350 prompts. Ten items is 0.03 rules per question: the arm is the baseline
under another name, and it scored the baseline's number to the digit. A filter that leaves nothing is
not a filter, and no claim in this document rests on `full-transferred`.

**One thing that moved without being asked to.** The own-case probe measured **19.9% `supplied`** on
296 corrected cases here, against 12.2% on 156 in §3.6.13 — the dispatch doubled `learn_sample` from
64 to 128 to give the transfer draw a pool worth sampling, so the correction population and the store
both changed at once. The change is recorded as a question, not as a finding: whether a denser store
really reproduces more of its own corrections is testable in one dispatch that holds the population
fixed, and until then 12–20% is the honest bracket for "a correction can reproduce itself".

**Where this leaves the memory thesis.** Four iterations closed retrieval, budget, injection point and
schema boundary; §3.6.13 located the deficit in the extraction; §3.6.14 shows what survives extraction
travels weakly and damages easily. Per-correction prose is therefore not the substrate the product
needs, and the next construction is not another arm on top of it: it renders the **pair** — question,
failed query, corrected query, and the failure that separated them — instead of a sentence about the
pair, and submits itself to the same probe. The instrument that produced this reading is the one that
will judge the successor, which is what makes it an iteration rather than a search.

### 3.6.15 The sentence loses the pair, and the pair does not fix the product

§3.6.14 ended with a claim about a *substrate*: a distilled sentence about a correction loses the query
pair that made the correction mechanical. That claim was an interpretation of one column. The
alternative — the `repair` distiller, which renders the question, the attempt, the correction and the
observed failure into three sentences — had been measured three times as a whole pack (−5.14pp,
−4.86pp, −5.71pp) and never as a store asked to reproduce its own corrections. A reproduction rate and
an accuracy delta are not commensurable, so the project had no way to say whether the form was wrong
or the delivery was.

R14 gives the pair the same instrument. Both stores are built from the same 303 corrected cases, probed
with the same 1,200-character pack budget, and compared on the *same* source questions with one shared
control each — the blank retry prompt does not depend on the store, and 16.4% of questions come back
with a different query under the same prompt, so paying for a second control would put that noise
inside the difference the pairing exists to isolate.

| | rule | repair |
|---|---|---|
| reproduced its own correction | **30.69%** | **53.80%** |
| `supplied` | 19.5% | 42.2% |
| broke its own case | 11 | 10 |
| admitted by the gate | 20.0% | 42.2% |
| items without a home database | 16.3% | 10.6% |

Paired McNemar over the 303 shared cases: **+23.10pp, p = 1.05e-14**, 80 discordant pairs to the repair
and 10 to the rule, and five folds out of five positive (+23.08, +22.95, +22.03, +28.81, +18.64pp, each
p < 0.01 on its own).

**So the substrate claim was right and it does not matter.** `full-repair-verified` — the repair store
under the same admission rule that produced §3.6.13's 12–20% — answered **52.86% against 53.14%**
(−0.29pp, one question of 350) while carrying 0.31 items per question. A store that reproduces half of
what it was learned from moves the product by nothing, and the gap between those two facts is the
finding: **reproduction is a property of the extraction, and an accuracy cell is a property of what the
extraction is worth on questions the store was not written from.**

It also removes an explanation rather than adding one. Three iterations have now varied the thing the
store *says*: a sentence (§3.6.13), a procedure with the case removed (measured as an arm and
never probed), and now the pair itself. The sentence has been probed three times and reproduces its own
corrections at 12.2%, 19.9% and 30.7% depending on the learn sample and on whether the cases a retry
already fixed are counted; the pair reaches 53.8%. Every arm built from any of them is inert within
±3pp. The extraction is not what limits this design.

**One number that bounds every transfer measurement.** 16.3% of the rule store's items and 10.6% of the
repair store's carry no `scope.domain`, so they cannot be pointed at a foreign question at all — R13
lost 20 of 118 admitted rules to a field the host knows and the model merely echoes. It is reported
rather than repaired here, because filling it changes which rules `full` injects and would make every
earlier cell incomparable.

### 3.6.16 The pair keeps what it was shown and loses what it was not shown

§3.6.15 left one measurement unspent, and it was the one the product rests on. A store that reproduces
half of its own corrections is either knowledge or a lookup table with more rows than the sentence
had; the instrument that separates the two is R13's — point each admitted item at a **different**
corrected question from the same database and see whether it repairs it. R13 ran it on the sentence and
got 7.28% repair against 50% damage. It had never been run on the pair.

R15 runs it on both, in one dispatch, with the same foreign targets and one shared blank control per
source question.

| | sentence | pair |
|---|---|---|
| reproduced its own corrections | 29.73% | **47.97%** |
| items pointed at a foreign question | 78 | 78 |
| trials / informative | 416 / 366 | 416 / 354 |
| repaired | 23 (**6.28%**) | 22 (**6.21%**) |
| broke a target that already worked | 30 | 32 |
| `break_rate` | 0.600 | 0.516 |
| net marginal effect | **−1.68pp** | **−2.40pp** |
| items left after both gates | 10 of 622 | 19 of 350 |
| arm built from them | +0.00pp | +0.00pp |

The substrate comparison, re-measured in the same run as a by-product, repeated §3.6.15 at 296 paired
cases: **+18.24pp, p = 1.8e-11**, five folds out of five positive.

**A 0.07pp difference on 720 informative trials is not a difference.** Whatever the account keeps that
the sentence loses — and it keeps 18pp more of it — it does not keep it *across* questions. This is the
same separation §3.6.15 named, now measured on the axis that decides deployment: **reproduction is a
property of the extraction, and transfer is a property of the product, and the first does not imply the
second.**

Two things survive the tie, and both are worth keeping precise.

**The pair damages less.** Its break rate is lower in both dispatches that measured it — 0.516 against
0.600 here, 0.304 against 0.509 before — and a lower break rate at the same repair rate is a better
net: −2.40pp against −1.68pp is the opposite ordering, because the two runs disagree on the sign of a
six-trial difference and 416 trials cannot resolve it. Two dispatches of the same measurement disagree
on `net_pp`'s sign (+0.41 and +1.20pp in the first, −1.68 and −2.40pp in the second), and that
disagreement is the honest size of the noise.

**The store's most general claims cannot be asked.** 22 sentence rules and 24 accounts carried no
`scope.domain` and were skipped; `full` still injects them. The instrument's denominator is chosen by a
field the host knows and the model only echoes, and the widening path that legitimately clears it
(`generalize.ts`, three endorsing tasks) produces the same shape. A transfer rate over the domain-bound
subset is a rate over the claims that travelled *least*.

**Two instrument defects, found by the run that could not pass them.** The first dispatch measured every
fold and refused its own artefact: V17 compared the two-decimal publication of `net_pp` against an
exact recomputation to 1e-9, which only ratios that terminate at two decimals can satisfy, and V14/V38
reported "0 of 350" for a probe that ran and an arm that was not named — the one reading the
pre-registration says would invalidate the run. Both were fixed before the second dispatch and the
facts that exposed them are recorded in `prereg/R15-repair-transfer.md`, because a gate that fails
correctly is worth less than a gate that fails for the right reason.

**Consequence.** Four content forms — sentence, procedure, pair, and the pair under its own gates — are
now inert within ±3pp, and the two that were probed reproduce 12–30% and 48% of their own corrections.
The extraction axis is closed. What remains is quantity and placement: the store is injected at 1.78
items per question, `full` is negative in both dispatches that measured it (−2.00pp, p = 0.31;
−3.71pp, p = 0.02), and every arm that injects fewer items sits above it. R16 measures the dose
directly, in both directions, and is pre-registered before its dispatch.

### 3.6.17 The harm is at the first item, and no budget can fix it

§3.6.16 closed the content axis with a tie and left one variable standing. The store is injected at
1.78–1.83 items per question, `full` is negative in every dispatch that measured it, and every arm that
injects *fewer* items sits above it — but those cells differ in content as well as in quantity, so they
cannot be read as a dose response. R16 holds content fixed: same store, same retrieval order, same
question, and one number changed, the character budget the pack layer enforces.

The old arms could only look down, and down was degenerate. The pack layer adds whole items in rank
order and returns an empty pack when none fits, so the unit the budget controls is the item: on this
store an item renders to 500–824 characters, 150 and 300 admit nothing at all, and 600 admits one item
on a quarter of questions. Two new arms, 1,800 and 2,400, make the axis 0/1/2/3/4 items.

| Arm | Items | Characters | ACC | Δ vs no memory | 95% CI | gained / lost | p |
|---|---|---|---|---|---|---|---|
| `chars-600` | 0.29 | 168 | 54.00% | **+0.00pp** | [−1.43, +1.71] | 4 / 4 | 1.0000 |
| `full` (1,200) | 1.83 | 1,080 | 51.43% | −2.57pp | [−5.43, +0.29] | 8 / 17 | 0.1078 |
| `chars-1800` | 2.97 | 1,649 | 50.00% | **−4.00pp** | [−6.86, −1.14] | 6 / 20 | 0.0094 |
| `chars-2400` | 4.16 | 2,212 | 51.14% | −2.86pp | [−6.00, +0.29] | 11 / 21 | 0.1102 |
| `none-replica` | 0 | 0 | 52.57% | −1.43pp | [−2.86, +0.00] | 1 / 6 | 0.1250 |

No point on the curve is above no memory, and the whole spread of the curve — 4.00pp — is this sample's
own minimum detectable effect. One cell clears its bar; four do not.

**The registered instrument prediction failed, and the failure is the reading.** `chars-600` was meant to
be a one-item cell and it is one on 100 of 350 questions; the pack layer takes rank order and stops, so
the top-ranked item renders to more than 600 characters on the other 250. The cell is 71.4% control by
construction, and at that dilution a per-item cost of −5.0pp and a per-item gain of +6.0pp both sit
inside its interval. The product sentence this stage was written to license — *the store is not harmful,
the default budget is* — cannot be licensed from a cell that is seven parts control.

**The cell it needed already exists, three iterations back.** Iteration 86 ran the same four low budgets
against the same rules-with-the-case store, and its `chars-900` reached exactly 1.00 item per question at
718 characters for **−3.14pp**, on a run whose `full` cell was −3.14pp at 1.87 items — within 0.6pp of
this one's 1.83-item cell. Read together, the curve is a step rather than a slope:

| items per question | 0.27 | 0.29 | **1.00** | 1.83 | 1.87 | 2.97 | 4.16 |
|---|---|---|---|---|---|---|---|
| Δ vs no memory | +0.57 | +0.00 | **−3.14** | −2.57 | −3.14 | −4.00 | −2.86 |

Every point above one item sits within 1.43pp of every other across a fourfold range of injected text.
**The loss is complete at the first item**, which is the refutation clause arriving by a door the file
did not name: quantity is not the variable above one item, and the next measurement is not another
budget.

**A budget cannot be the fix**, because the smallest budget that injects anything already costs what the
default costs. That is a stronger conclusion than this stage was designed to reach, and it moves the work
from the count to the item: which one is retrieved, and how it is said. `prereg/R17-framing.md` registers
the second — one sentence granting the model standing to ignore a note whose condition does not hold, its
own control with the sentence and no pack, and an arm that classifies the same facts as recorded errors,
which is the trauma mechanism the memory literature reports run forward instead of mitigated.

**The floor moved, and it moved against this run.** Iteration 86's replica was 3 gained and 3 lost; this
one is 1 gained and 6 lost — seven discordant questions, the first clearly negative replica on record.
Everything at or below seven flips is noise here, which includes the 600 cell's eight. And because no
memory is the luckier of two identical prompts, every delta in the table overstates the harm by up to
1.43pp: the sign does not depend on it, the size does.

### 3.6.18 Permission is not the missing ingredient, and words are not free

Six axes have now been varied one at a time with a matched store, matched characters and matched
questions: what the block contains, how much of it arrives, whether it sits before or after the
question, which item it holds, and — in R17 — how the prompt frames it. Every one of them left the
sign alone. `full` is negative again — −4.00pp in the run that closed the framing axis, the third time
the cell is significant on its own, and the five draws that measured it at the shipped budget read
−3.71, −3.14, −2.00, −2.57 and −4.00pp.

R17 tested the last lever in the literature with a published ablation: MemTrapBench's finding that a
memory framework's damage is partly the model failing to question its own recall, and its mitigation —
an inference-time instruction restoring the reader's standing to disagree. Three cells, one store, one
budget, one difference each:

| Arm | What changed | ACC | Δ vs `none` | Δ vs `full` | 95% CI (vs `full`) |
|---|---|---|---|---|---|
| `none-advisory` | the sentence, no block | 52.86% | −2.00pp | +2.00pp | [−1.14, +5.14] |
| `full` | the block, unchanged | 50.86% | −4.00pp | — | — |
| `full-advisory` | the block plus the sentence | 50.29% | −4.57pp | **−0.57pp** | [−3.14, +2.00] |
| `full-prohibitive` | the block, classified as error records | 49.71% | −5.14pp | −1.14pp | [−4.00, +1.71] |

**Two results, and the second one is the useful one.**

The first is a refutation. Permission does not recover the block's cost: the paired difference is
−0.57pp and its interval's upper bound is +2.00pp, under the +2.5pp bar the pre-registration set before
the dispatch. This is the first time in this record that the *refuting interval* was itself
pre-registered, which is what makes "framing is not the channel" a finding rather than an absence.

The second is that **the sentence has a price, and the price is the size of the effect it was meant to
buy.** The sentence with no block to act on still costs 2.00pp. Against a block whose measured cost is
−2.86pp on four dispatches, a paragraph of instruction that was supposed to recover two thirds of it
came back at −2.00pp on its own. The two costs do not add — the block-plus-sentence cell is −4.57pp
where additivity would predict −6.00pp, so the interaction is +1.43pp — but a 1.43pp interaction is
inside this lane's resolution, and the reading that survives is the simpler one: **in this prompt, words
cost about what the note costs.** Every mitigation that works by adding text has to clear a bar as high
as the harm it repairs, and so far none has.

R17 also ran MemTrapBench's trauma mechanism *forward* rather than as a mitigation: the same items,
classified as records of mistakes rather than as facts about the workspace. If a memory that records an
error makes a model over-cautious past the case that produced it, saying so should hurt more. It did —
1.14pp more than the reference heading — and inside the interval. What the block says about itself is
not what makes it expensive.

**What this leaves.** Not a longer prompt, not a smaller one, not a better-worded one. The remaining
candidates all change *when* knowledge arrives or *whether* it arrives at all, and the record already
contains the only one with a positive sign: the note as an objection to a draft the model has already
written, +2.86pp against plain injection pooled over 700 questions at p = 0.0205. That cell was never
measured against a second pass with no pack, and the project's own retry experiment shows why the
omission matters: once `retry-blank` existed, the note's contribution at retry was exactly zero. R18 is
that control.

### 3.6.19 The second pass is not free, and the note is worth the permission it carries

The control R18 ran is one line of prompt design and it moved the project's only positive number twice.
`anchor-blank` shows the model its own draft, asks it to revise, and adds nothing; `full-anchored` does
the same and puts the note in. Both write twice, both score the second call, and the two differ in one
block of text.

| Arm | Items | ACC | Δ vs `none` | 95% CI | gained / lost | p |
|---|---|---|---|---|---|---|
| `anchor-blank` | 0.00 | 50.00% | **−4.00pp** | [−7.43, −0.57] | 12 / 26 | 0.0336 |
| `full-anchored` | 1.85 | 54.00% | **+0.00pp** | [−1.71, +1.71] | 4 / 4 | 1.0000 |
| `full` | 1.85 | 53.43% | −0.57pp | [−3.14, +2.00] | 10 / 12 | 0.8318 |

**A revision request is not a free look at the question.** The pre-registered prediction was that
`anchor-blank` would sit 1 to 3pp *above* no memory, because a second pass is worth something — at retry
it had been worth about a point. It came back **4.00pp below**, with one sign in all five folds. The
folds do not disagree, and the effect is the size of the note's own cost. What the retry experiments
measured was a second attempt at a *failed* query; what this cell asks for is a second attempt at a
complete answer, with nothing to move it and no statement that it may stand.

**The anchored cell is a repair and not a gain.** `full-anchored` sits at exactly no memory — 54.00% on
both arms, eight discordant pairs — while the blind revision sits 4.00pp under it. The paired
difference between them, over the questions both answered, is **+4.00pp (27 gained, 13 lost, 40
discordant, p = 0.0385)**: the note, in the one position where it does no harm, buys back precisely what
being asked to revise took away. Read against `full` in the same run it is +0.57pp, not the +2.86pp that
two earlier dispatches pooled — those priced it against a `full` that was itself costing −4.00pp in one
of them — so most of the published gap was the harm injection does rather than a benefit anchoring
confers. Both numbers are true; only the second is about the note.

**What is left is a two-way ambiguity, and it is now an experiment rather than an interpretation.**
`anchor-blank` lacks two things: the block, and the block's closing clause, *if none applies, return the
first attempt unchanged*. The clause is the only text in the anchored prompt that speaks about the draft
rather than about the note, and it is the most plausible carrier of the 4.00pp. R20 completes the square
over (block) × (clause), with `full-anchored-hold` and `anchor-hold` as the permissive row, so that the
permission and the block get main effects instead of an attribution. The instrument is one predicate in
`anchorPromptFor`: the permissive sentence is addressed to the draft and therefore renders when the pack
is empty, which is what turns "the permission with nothing to permit" into a cell rather than an
absence.

**The result is not new to the field, and the sizes agree.** Huang et al. (*Large Language Models Cannot
Self-Correct Reasoning Yet*, ICLR 2024) measured intrinsic self-correction — no external feedback, the
model critiques and revises its own answer — and found accuracy does not improve and sometimes degrades,
with GPT-3.5 on GSM8K falling from 75.9% to 74.7% over two rounds. R18's −4.00pp is the SQL instance of
that result, with a worse ratio (2.2 broken per repaired) on a task where the gold is checked by
execution. What this record adds is the decomposition: the cost is not the second pass, because the
anchored cell writes one and lands at no memory, but the *request*, because one paragraph closes the gap.
It also adds a warning about the literature the field does publish — an apparent gain from a new delivery
order can be mostly the harm of the arm it was compared against, and no blank-revision control is standard.

**Two numbers from the run that were not asked for.** `full` broke a five-draw streak at −0.57pp
(p = 0.8318), the first of six draws at the shipped budget not distinguishable from zero — the sign held
and the size did not, and nothing in the iteration touched its prompt. And `V44-domain-accounted`, the
gate built to tell "the interpreter declined to scope" from "generalisation widened", reported
`184 item(s) with no domain, 184 arrived unscoped, 0 widened`: **not one domain-free item in this store
became domain-free by widening.** The 14.6% is a prompt defect, not a policy defect, which is a decision
the single count could not support four iterations ago and the four numbers settle.

### 3.6.20 The licence and the note are substitutes, and the note is worth about a point

R18's control was worse than its mechanism, but it left two variables moving together: the block, and the
clause that tells the model the draft may stand. R20 closes the square by adding a sentence addressed to
the draft rather than to items — *change the first attempt only if it is wrong … if it already answers the
question, return it unchanged* — so that all four cells can be run in one dispatch.

| | conservative clause | permissive clause |
|---|---|---|
| **block** | `full-anchored` 53.43% (−1.14pp) | `full-anchored-hold` 52.86% (−1.71pp) |
| **no block** | `anchor-blank` 50.57% (−4.00pp) | `anchor-hold` 52.57% (−2.00pp) |

`none` is 54.57%; `full` is 50.29% (−4.29pp, p = 0.0107). The edges, paired: the clause is worth
**+2.00pp** with no block (15 gained, 8 lost, p = 0.2100) and **−0.57pp** with one (7 gained, 9 lost,
p = 0.8036).

**The interaction is the result and it has the wrong sign.** The clause was expected to matter more when
there was a block in front of it; it matters only when there is none, so the interaction is −2.57pp. That
is not a failure of the permission — it is **substitution**. `full-anchored`'s conservative instruction
already ends with "if none applies, return the first attempt unchanged", which *is* a licence to stop, so
replacing it with an explicit one changes nothing measurable. Where there is no block, no licence exists
in the prompt at all and the permissive sentence recovers half of the blind revision's cost. Adding a
second sentence to a prompt that already contains the first is not a second improvement — the same wall
the word tax put in front of R17, met from the other side.

**The registered product decision fired.** `full-anchored-hold` − `full-anchored` = −0.57pp, inside the
±2pp band the pre-registration named before the run as the criterion for dropping the sentence. So the
shipped anchored prompt keeps the clause it already had and gains 143 characters of nothing.

**The blind revision reproduced to the question.** `anchor-blank` is −4.00pp again: 12 gained, 26 lost, 38
discordant, p = 0.0336 — the same four numbers as R18, on a store whose fold learn produced 640
corrections against 648 and 168 domain-free items against 184. Both accuracies moved by two questions and
the paired counts did not move at all. Over both dispatches the block is worth **+3.43pp against a blind
revision** (53 gained, 29 lost, 700 question-pairs, p = 0.0106): real, and 0.57pp smaller than the first
reading.

**What the square says about the note's content is not flattering.** The two arms that differ in content
but not in licence differ by +0.86pp, which is the knowledge half of the anchored effect, and it is inside
nothing this lane can resolve. The permission half is about two points. Seven axes have now been varied on
one store with matched characters and matched questions — content, substrate, quantity, position, framing,
and the delivery order twice — and the only movement this record has ever produced in a positive direction
is a sentence telling the model it may leave its answer alone.

**`full` returned to −4.29pp** (p = 0.0107), the fifth significant draw of seven at the shipped budget
(−3.71, −3.14, −2.00, −2.57, −4.00, −0.57, −4.29; mean −2.90pp). R18's −0.57 was the outlier, and the
sentence the product has to survive is unchanged.

### 3.6.21 The store cannot be filtered, because it cannot be measured

The obvious repair after §3.6.20 is to keep only the notes that work. That is what the literature
prescribes — deletion by observed utility (Xiong et al., arXiv 2505.16067), clearance by leave-one-out and
Shapley attribution (MeClear, arXiv 2609.09115) — and this record had only ever built the retirement half
of it, under a threshold loose enough that it removed a third of the store and moved accuracy by −0.57pp.
So the last selection experiment was run properly: score every rule by counterfactual on the rows the fold
learned from, remove the rules whose record shows more harms than helps, keep every rule with no record,
and compare against a control that removes the same number from the same pack at random.

**It came back at exactly nothing: +0.00pp, 6 gained and 6 lost, p = 1.0000.** The artefact explains why,
and the explanation is the result. On **311 of 350 questions the two arms rendered the same pack**. A pack
carries 1.83 items; when the clearance removes the one item a single-item pack holds it leaves nothing, and
a control that must drop the same count has only that item to drop — so the two cells coincide precisely
where the treatment was supposed to bite. It differed on 39 questions and split 6–6 there.

Underneath that lies the number worth keeping. The counterfactual pass asked 1,400 learn questions twice
and only **104 of them were decisive** — 7.4% — because a question tells you something about a note only
when the answer *changes* depending on whether the note is there, and most questions are right both ways
or wrong both ways. Those 104 questions credited **143 of 628 rules**, so **77% of the store has no
counterfactual record at all**, and the ones that do average 1.2 comparisons. A perfect clearance could
have filtered at most 22.8% of this store.

That is a statement about the object rather than about the filter. A store of one-observation items cannot
be scored per item, because the score needs the item to have been tried on enough questions for its record
to mean anything — and the whole design stores one correction per item. Retiring a rule for safety, as the
previous iteration did, is possible at that sparsity; *selecting* for utility is not.

The consequence is the one the pre-registration committed to in advance: **change what is stored rather
than how it is filtered.** Every arm in this record injects an interpretation — a rule, a repair, a
procedure — and the field's current answer is that the interpretation is the loss. Raw-RAG
(arXiv 2610.30755) ranks naive retrieval over raw history first in six of seven benchmark-model settings
and reports that even *complete* access to a transformed store leaves a gap against the raw evidence. The
next iteration injects the correction event itself — the question asked, the query that came back wrong,
the query that fixed it, verbatim — against the same store's recall and a foreign-event control of the
same size, with a gate that fails the run if a single payload line was rewritten.

### 3.6.22 The event is not the lesson either, and the task is now the suspect

If the interpretation is the loss, then removing the interpretation should pay. The last arm this record
could build tests exactly that: the correction event itself, whole and unedited — the question that was
asked, the query that came back wrong, the query that fixed it — retrieved by the same recall, rendered
under the same 1,200-character budget, in the same position, with a control that carries the same form
filled with other questions' SQL from the same database.

**It does not pay.** `full-raw` is **−0.86pp** against the distilled note (20 gained, 23 lost, exact
p = 0.7608, 95% CI [−4.57, +2.86]) and **−3.43pp** against no memory. The control is the sharper reading:
`full-raw` sits **1.43pp below the arm that shows other questions' corrections**, so the subject of the
correction does not matter — what the arm measures is form, length and SQL vocabulary, not knowledge about
the question in front of it.

Two sentences have to be said together about the confirmatory claim, because the registration binds this
record to both. The registered effect was +1pp and it is −0.86pp, so the claim is **not confirmed**. The
clause written in advance for a null required the interval to *exclude* +1pp, and this interval contains
it, so the registration does not license the sentence "the substrate is not the loss" either. What it
licenses is the arithmetic that should have been done before the run: at 350 questions the paired interval
is **±3.7pp** wide, so a 1pp claim was below the lane's resolution when it was written. This is the second
time in three iterations that this record has written a claim smaller than its own instrument.

What survives is the shape of the negative result, and it is now consistent across every form this record
can render. Ordering the three text arms by characters — 763, 864, 1,083 — does not order them by accuracy
(52.00%, 50.57%, 51.43%), the largest pairwise difference is 1.43pp with every p > 0.54, and each sits
2.0–3.4pp under no memory. Pooled over the three arms and 1,050 arm-question cells, **showing any text
costs −2.67pp at exact p = 0.0091** — reported as exploratory, because pooling arms inside a question is
not independent and because the registration spent its resolution elsewhere.

**What has not been tested, and should have been first.** Every arm in this record — including the control
— ships the question's BIRD `evidence` in the prompt: about **142 characters of curated, per-question,
human-written knowledge**, which the benchmark itself vouches for. It is the one piece of text on this
task whose usefulness is not in question, and it has never been ablated. Until it is, this record cannot
distinguish three readings that its twenty-two iterations have treated as one: that *text* cannot help on
a task whose question already carries its schema, that *retrieved* text cannot help because it is written
for a different question, or that our text cannot help because we write it badly. The first would close
the memory line as a mechanism that improves accuracy; the second would say the loss is in retrieval and
not in storage; the third is not a claim about memory at all.

The instrument that measured the raw arm cost a dispatch, and the diagnosis came from the artefact rather
than from the log: the gate reported 1,103 of 1,632 payload lines byte-identical, and that ratio is exactly
the 1,088 question and correction lines plus the 15 single-line attempts — every multi-line SQL query read
as a rewritten one, because the check split the payload on newlines. The unit is now the block, which is
strictly stronger than what was registered: a payload whose three lines each appear somewhere but in the
wrong order fails, and so does one whose blocks sit under another question's heading. A verbatim arm is
only as good as the check that certifies it, and this is the third time the record has caught a failure in
its own instrument rather than in its treatment.

### 3.6.23 The deficit was a competition, and the competitor was the benchmark

Twenty-two iterations reported that a retrieved note does not help. Not one of them had ever checked that
the instrument could detect help, because the only manipulations it had run were its own. R23 ran one whose
answer the field already knows.

BIRD attaches a curated, human-written `evidence` sentence to every question — on this panel **350 of 350**,
25 to 468 characters, mean 142. The shipped prompt has always carried it, so **every number this project has
published was measured on top of it**. Three independent records price its removal: BIRD's own GPT-4
ablation at −20.01pp, Companion Agents at −12.7 to −18.4 across three systems, SEED at −8.4 to −20.9. Seven
cells, four systems, one direction, mean −15.2pp.

**The control passes.** `none` 54.57%, `none-noevidence` 29.71%: **+24.86pp**, 96 questions gained against 9
lost, exact p below 1e-4, interval [19.71, 30.00]. The registration asked for ≥8pp. The panel did not merely
detect the effect; it found one three times larger than the bar it was set — so the twenty-two nulls above it
are nulls about memory, not about sensitivity, and that question is now closed rather than assumed.

**The prediction the run refuted is the finding.** The registration said the pack would still cost points
without the hint, "because its 2–4 point cost is not something a smaller prompt removes". It does not. With
the sentence present the pack is **−4.86pp and significant** (p = 0.0076); with the sentence removed the same
pack is **+1.14pp** and indistinguishable from zero — the first cell in this record that is not negative. The
interaction is **−6.00pp [−10.57, −1.71]**, excluding zero: a retrieved note absorbs **24.1%** of the
sentence's value and loses the competition for the remaining 75.9%.

Read backwards, that reattributes eight iterations of negatives. The note was never too irrelevant, too
poorly scoped, too long, too raw, too badly framed, too badly ordered or too badly selected — each of those
was varied and each came back null. It was **competing for a job that was already being done, by text the
benchmark supplies for free**, and when the competitor is taken away the note becomes mildly useful.

**Two consequences for the product, and one for the research plan.** The deployment rule stops being a
policy and becomes a switch: abstain where the incoming question carries curated per-question knowledge,
inject where it does not, and the condition is observable at runtime. The memory line also acquires its first
measurable ceiling — **4.6% of one curated sentence** — which is low, honest, and the number any future store
has to beat. And the 24.86pp itself becomes the target rather than the backdrop, because it is mostly *not*
memory's job: this lane's prompt has no worked examples, no schema linking and no value index, while the two
systems that lose 12.7 and 14.4 points to the same ablation recover the difference from the database itself.
**What looked like a memory deficit is, in the largest part, a schema-linking and value-indexing deficit**, and
that is a question a database can answer without any memory at all.

**One instrument reading worth carrying forward.** The anchors moved between dispatches on identical
questions — `none` 54.00 → 54.57, `full` 51.43 → 49.71 — because the store is rebuilt by a live distillation
pass each time (632 corrections here, 640 before). Cross-dispatch comparisons on this lane carry one to two
points of store variance, which is larger than several deltas this record has published. Every claim in this
section is within a single run.

### 3.6.24 The difference was the population, not the measurement

R23 left the record holding a number it could not compare. 24.86pp was measured on 350 questions from which
the easiest third had been removed; every published ablation it invites comparison with — 20.01 for BIRD's own
GPT-4, 12.71 for RSL-SQL, 14.36 for CHESS, 18.37 for DAIL-SQL — was measured on the full 1,534. The
registration for R24 named the risk explicitly: a dev interval that excludes 24.86 would mean *minidev
inflates the effect*, and dev would become the headline.

**It excludes it, and the explanation is wrong.** Both were registered, and both failed together. On 1,534
questions the hint is worth **+17.60pp [15.38, 19.82]**, 315 gained against 45 lost, p < 1e-4 — an interval
2.14pp wide, half of what minidev could produce, and it does not contain 24.86. The registration's reading of
that fact is refuted by the same dispatch: **restricted to the mixture minidev actually keeps — moderate and
challenging, n = 609 — the effect is +22.99pp [19.21, 26.77], which does contain 24.86.** A larger sample did
not shrink the effect; it *re-weighted* it. Dev is 60% `simple` questions, where the sentence is worth
**14.05pp**, and minidev has none of those. **24.86 was never inflated. It was a different population.**

That makes the two numbers a decomposition rather than a contradiction, and it settles which one is quotable.
**22.99 is the number for moderate-and-challenging questions and only for them; 17.60 is the whole-split
number, and it is the one a cross-system comparison must use**, because every system it would be compared
with reports on the whole split. Against that instrument — 20.01, 12.71–18.37, 8.35–20.86 — 17.60 is the top
of the published range and not an outlier, which is a stronger position than 24.86 ever was, since 24.86 was
being compared to quantities it had no right to be compared to.

**The gradient underneath the gap is monotone, and it was measured for the first time.** `simple` n=925
**+14.05pp** [11.24, 16.86], `moderate` n=464 **+22.63pp** [18.32, 27.16], `challenging` n=145 **+24.14pp**
[15.86, 32.41]. The simple-to-moderate step is **+8.58pp ± 5.24** and resolved. The moderate-to-challenging
step is **+1.51pp ± 9.38** and not: at 145 questions the hardest third cannot separate from the middle, so the
gradient's top end is an open question rather than a finding. What the gradient does say is that the hint's
value is roughly *knowledge the model lacked* — the same 142 characters buy less as the question gets easier,
which is what a substitution story predicts and what no memory experiment in this record ever produced.

**And the pack is null — in both conditions, on the split that matters.** With the hint, showing a pack is
**+0.59pp [−0.91, +2.09]**; without it, the same pack is **−0.72pp [−2.15, 0.72]**. Both intervals contain
zero and neither reaches the 2.14pp the design can detect. R23's +1.14pp cell — the only cell in this record
that was ever not negative, and the one that reversed its conclusion — **does not replicate on 4.4× the
sample**. Twenty-three iterations have varied the pack along eight axes: substrate, dose, framing, ordering,
scoping, selection, clearance, and now presence or absence of a competitor. The correct statement, after all
of them, is that **the pack is zero**. Not that it pays a little. Zero.

**Three consequences, and the first is a withdrawn mechanism.** The interaction is **−1.30pp [−3.06, +0.46]**,
against −6.00pp on minidev, same four cells, same split the competitors use. R24's own refutation clause said
an interval containing zero demotes the competition reading from a *mechanism* to a *single-run observation*.
It has fired, and the honest record now carries R23's substitution story as one dispatch's observation rather
than as an account of why memory has failed for twenty-two iterations. **Second, the research line turns.**
The reason to ask whether a value index could replace the hint was that the pack was losing a competition, and
at 1,534 questions it is not in one; the next question is therefore about selecting better notes, not about
replacing them with a database. **Third, the product's deployment switch survives but loses its sharpest
claim.** Abstain where the question carries curated per-question knowledge, inject where it does not — that is
still right, and it is now justified by "the pack is inert where the hint is present" rather than by "the pack
is negative there". A null still is not a cost. It is also no longer a gain.

**One methodological note worth generalising.** The ±1.7pp store variance this record has flagged since
AUDIT 17.6 shows up here as per-fold spreads of **14.98 to 21.50pp** for the evidence effect and **−2.28 to
+3.26pp** for the pack, across five stores rebuilt from identical corrections. That band is wider than several
deltas the project has published, and it is why a −6.00pp and a −1.30pp cannot be reconciled by subtracting
them: they are not measured on the same object. Every claim in this section is within one dispatch.

### 3.6.25 The dose was a selection, and the instrument ran out before the pack did

R24 closed seven of the eight axes the pack has been varied along and left exactly one live reading: the
store was not being *used differentially*. The evidence for that was a dose effect the lane had been
reporting for two iterations — questions that received two items scored 4.13pp above questions that received
one, and 3.12pp in R24's rebuilt store. If that gap were causal, then showing more notes to the questions
that can hold them would be worth engineering, and the failure of every content, framing and ordering
variant would be a failure of *allocation* rather than of the note.

**It is not causal, and one arm settles it.** R25 added a control the record had never had: `full-one`, the
store's own order truncated to its first item, measured against `full` on the same 1,534 questions in the
same dispatch. **`full-one` − `full` is −0.33pp [−1.56, +0.85]** — truncating every question to one note
costs nothing. The dose gap was **selection**: the store gave its second item to the questions it had more
to say about, and those were the questions where a note of either length was worth more. The observational
decomposition shows the shape and the error together — dose-1 n=401 **+2.24pp**, dose-2 n=1,133 **−0.88pp**
— a sign split that only looks like a dose when you do not control what went where. Two of the run's six
registered predictions were staked on the opposite and both are refuted.

**The admission rule is the best point estimate this record has ever produced for a pack arm, and it is
still not a result.** `full-accepted` shows one item, and only on questions whose query coverage clears a
threshold fitted per fold on that fold's own learning rows: **+0.85pp [−0.13, +1.83] against `full-one`,
35 gained against 22 lost, p = 0.1112**. It admits 66.9% of questions (1,027 of 1,534) at **0.67 rules per
question** against `full`'s 1.74, so it is a real allocation decision and not a renaming — the floor landed
between 0.111 and 0.200 across five folds while keeping 51–84% of each fold's decisive-bearing rows, and the
gate that verifies the decision was taken (`V50`) passed on all five. The interval's lower bound excludes
any harm larger than 0.13pp, which no previous pack arm could say. **It does not exclude zero**, and that is
the registered prediction, not a disappointment discovered afterwards.

**The run also measured its own noise floor for free, and this is the methodological contribution.** Of the
507 questions the admission rule refused, all 507 received a prompt **byte-identical** to `none`. They moved
**4 gained and 3 lost** — 1.4% of 507 — which is the endpoint's test–retest floor, measured inside the
dispatch rather than assumed from R17's `none-replica` band. Two consequences follow. The +0.85pp above sits
on top of a floor that produces 1.4% of a population for nothing, so its gross movement is 3.4pp against a
1.4% floor. And **any** future claim on this lane can be checked against a number the lane produces about
itself, which is what makes the next section arithmetic rather than opinion.

**The registered clause fired, and the pack line is closed.** The registration said: *"If `full-one − full`
and `full-one − none` both have intervals containing zero, the pack line is closed at every budget … the
honest record is that the mechanism is inert rather than mis-sized."* Both do, with 0.85pp and 0.91pp of
headroom. The product statement that follows is not a smaller pack: it is **no pack before the question**,
which is what iteration 90 already shipped on weaker evidence and what R25 now puts a dev-scale interval
around.

**Why no further pack experiment can be run here.** `V5-resolution` reads a **2.01pp** minimum detectable
effect on 1,534 questions. Two oracles computed on the same artefact with the answer key in hand — drop every
net-harmful item; keep the pack exactly where it helped — price the *entire* remaining upside at **+2.35pp**
and **+4.17pp**. Every arm in R25 landed inside ±1pp. **An upside a perfect oracle prices at 2.35pp cannot be
resolved by an instrument that requires 2.01pp to see anything**, and there are no more dev questions to buy
resolution with. This is a limit of the instrument rather than of the mechanism, and it is the single most
consequential fact for what this programme can claim next: the successor design cannot be another pack arm on
BIRD dev, and if the mechanism is to be seen at all it has to be seen on a benchmark with more headroom in
its population, or on a question about the store that BIRD's own hint does not already answer.

### 3.6.26 Pruning the schema costs nine points, and the value index closes on its largest sample

Every arm this record has measured for twenty-five iterations changed what the model was told about its own
past mistakes. R26 measured the two arms that change what the model *knows*, on the split that can see them,
for the first time: the schema annotated with the values each column holds (`values`), and the schema pruned
to the tables the question names (`linked`). Both had been measured once, on 350 questions, with 12/11 and
7/33 discordant pairs — one reading that could not have resolved anything below the panel's 4.87pp floor, and
one harm that had never been replicated.

| arm | accuracy | delta vs `none` | 95% CI | discordant | p |
|---|---|---|---|---|---|
| `none` | 57.43% | — | — | — | — |
| `full` (anchor) | 57.76% | +0.33 | [−1.11, +1.76] | 67/62 | 0.72 |
| `values` | **58.60%** | **+1.17** | [−0.13, +2.48] | 64/46 | 0.10 |
| `linked` | **48.17%** | **−9.26** | [−10.95, −7.63] | 24/166 | <1e-4 |

**Schema pruning is not a feature we are missing; it is an action worth −9.26pp.** That is 4.5 times the
split's 2.07pp floor and the largest single-arm effect anywhere in this record. The earlier −7.43pp was not a
store artefact and understated the harm; the interval now excludes zero by 7.6pp. The mechanism is legible in
the difficulty decomposition — `simple` −10.2pp, `moderate` −8.4pp, `challenging` −5.5pp — because a linker
that keeps only the named tables deletes the table the evidence sentence points at, and the easiest questions
are exactly the ones whose schema the hint names.

**And the value annotation is closed while carrying the record's largest positive prompt-side estimate.** At
**+1.17pp** (64 gained against 46 lost, p = 0.10) it is the only prompt intervention in this record that has
pointed up by more than a point, and the pre-registered clause still fires, because the clause was written on
the interval rather than the point: an interval containing zero with a half-width of at most 1.6pp closes the
channel as a prompt annotation, and this one is [−0.13, +2.48] with a half-width of 1.31pp. **The distinction
between "we found nothing" and "we bounded it" is the whole point of registering the rule before the run.**

**Together those two readings remove the last local explanation for this project's own gap.** The 24.86pp by
which this lane trails XiYan-SQL and CHASE-SQL on the unablated prompt has usually been attributed to the
schema-and-value channel: those systems read a pruned schema annotated with column values, their ablations
price the two at 12.71pp and 14.36pp, and the arithmetic was attractive. **Neither half survives a dev-scale
test.** Pruning is nine points down and annotating is bounded at a point up, so **the gap is not being lost in
the prompt at all** — it lives in candidate generation, selection or the generator's own training, which are
the three positions this record has measured least and which the next iteration has to attack.

**One methodological note, because it decided the run's reading.** A channel arm can only report a delta about
the channel if it rewrote the prompt, and this record had never checked: an annotator that annotated nothing
is the control wearing the channel's name, and its clean null is a fact about a string. `V51-channel-applied`
is the gate that refuses that, with a different floor per kind — 95% for an unconditional annotation, 1% for a
pruner that binds only when the question names tables — and it passed on its first run at 100.0% and 36.4%.
**Had the pruner fired on no question, its −9.26pp would have been published as `full`'s +0.33pp and read as
"pruning is inert".**

### 3.6.27 The pack does not put the name there, and that retires the fix everyone would ship

§3.6.26 closed the schema-and-value channel. This one closes the explanation that replaced it. The most recent
iteration had found, on all 1,534 dev questions, that the pack's damage concentrates on the 155 whose generated
query names something the question never mentioned — −9.68pp there against +1.45pp elsewhere, with the repair rate
flat and the destruction rate 7.8× the rest of the corpus. The obvious product feature followed: a rule may not
put a name into the query that the request does not contain, and a filter at distillation time could refuse such
rules for free.

**The record already held the test, in a field nobody had read for this purpose.** Every rule's rendered text is
stored per question, so a name in the query is either in that text or it is not. It is in it for **60 of the 155**
(38.7%; 79 of 285 names, 27.7%), and the other 94 — the ones where the pack said nothing resembling the name and
the query still executed, so the name is a real column — are **not more damaged. They are, if anything, more
damaged.**

| where the imported name came from | questions | Δ vs no memory | already-correct queries destroyed |
|---|---|---|---|
| the pack's text names it | 60 (38.7%) | −8.33pp | 36.36% |
| the pack does not, and the query executed | 94 (60.6%) | −9.57pp | 34.04% |

The difference is **1.24pp against a 14.74pp half-width**, which is not a difference. **The harm is not a rule
naming a column, and a filter on rules cannot reach most of it.** What it is, in the only reading consistent with
everything this record has measured, is the pack changing what the model *writes*: the query reaches for a real
column the question did not ask about, and the imported name is the symptom rather than the cause. That is
consistent with the experience-following account in the literature (Xiong et al., arXiv 2505.16067) and it is a
sharper statement than the one it replaces, because it says which object the defect lives in.

**The filter that does survive is the one on the query.** Discarding a generated statement that names something
neither the question nor the pack mentions would have been worth **+0.98pp** on this split, and the estimate is
not fragile: removing any one of the eleven databases leaves it between **+0.77 and +1.25pp**, both halves of a
balanced database split gain (**+0.76** on 794 questions and **+1.22** on 740), and the gate's placement beats a
permutation null of random discards of the same size at **p = 0.0002**. It is still not shipped, and the reason is
unchanged: it was chosen on the corpus it improves, and its gated delta of +1.30pp misses that corpus's own
80%-power bar of 1.77pp.

**Two of those three readings are about the corpus rather than about the world, and the document says which.**
The split-half is a stability check; both halves were in the corpus the hypothesis came from. The permutation
test says the gate finds damaged questions rather than paying the variance of dropping ten percent. **Neither is
an out-of-sample test, and the out-of-sample number remains the only measurement this line still owes.**

**What the round costs and what it buys.** Two readings over a committed artefact, no model calls, no database:
`pnpm eval:mediation` and `pnpm eval:stability`, both recomputed byte for byte in CI with 34 assertions on the
numbers above. What it buys is the withdrawal of a feature that would have shipped as a regression, and the
narrowest true statement this project has been able to make about its own mechanism: **the pack damages a query by
changing its shape, not by dictating its names.**

### 3.6.28 The number §3.6.27 owed arrived, and it retired the product

§3.6.27 ended on a debt: every reading behind it was measured on the 1,534 questions the hypothesis was
formed on, and the out-of-sample number was the only measurement the line still owed. It was paid.

**BIRD train, 7,000 questions over 58 databases none of which dev contains, five cross-fitted folds,
14,479 model calls.** Memory costs **−0.71pp [−1.27, −0.18]** with the interval resampled over databases,
five of five folds negative, exact McNemar p = 0.0172. The read-time gate recovers **+0.51pp** of it,
leaving −0.20pp, which cannot be told from zero. The magnitude sits under the 0.82pp this sample was
sized to resolve, so the run is filed as *within 95% but under 80% power* — the same category this
project gives every other artefact, and not upgraded for being the one that mattered.

**The single delta was hiding two directions of nearly the same size.** Of the 2,925 questions the bare
attempt got wrong the pack repairs **6.39%**; of the 4,075 it got right it breaks **5.82%**. Per
question, help is the likelier outcome; per corpus, harm wins, because there are 40% more right answers
to break than wrong ones to repair — **0.79 repairs per break**. On dev the same two rates are 10.26% and
7.04%, an exchange rate of 1.08. Both directions run at the same order on both corpora: what crossed
one is the ratio, not the mechanism.

**Which turned the gate into the only quantity that decided anything, and priced it.** A filter that
could see every break would be worth **3.39pp**. This one discards 548 questions, catches a third of the
breaks, gives up a fifth of the repairs, spends **15.2 questions per net error prevented**, and realises
**15.2%** of the ceiling. In sample it was no better — 10.3 questions per net error, 24.2% of the
ceiling — so the limit is the signal.

**And the signal turned out to be a difference rather than a property of a query.** Point the same
grounding rule at one statement, with the question alone as context and no bare attempt to subtract, and
it flags **94.8%** of everything: a correct query names tables and columns no question spells out. Its
Youden index — the statistic that removes the base rate — is **0.0257**, against **0.1068** for the
anchored filter; loosening the rule for inflected identifiers lifts it only to 0.0700. What the check
*can* do is detect the pack, and it does so under a second, independent rule: on the 1,693 questions the
bare query passes, the pack's query imports a name on 99 of them (**5.8%**), against 24 of 395 on dev
(**6.1%**).

**The product statement, in full, is therefore a negative with three parts.**

> Memory costs 0.71pp of execution accuracy on a corpus that is not yours. A query-level check recovers
> half of that and can never add a repair, so the pair is bounded above by no-memory accuracy. And the
> check is differential by construction: it needs a control statement to compare against, so a deployment
> that wants it must generate twice. **Nothing here ships as a memory product.** What survives is the
> measurement: the failure mode, its size, its location, the exchange rate between its two directions,
> and the ceiling on any filter that tries to see it.

**Why the record keeps the negatives.** Each of these was a product claim that would have shipped. The
rule-naming filter (§3.6.27), the schema pruner (§3.6.26), the value index, the dose (§3.6.25), the
population (§3.6.24) — every one of them was measured against a corpus it was chosen on and then against
one it was not. The only claim that survived both is the one that costs the least to state: **a lesson
and its case are one object**, and a corpus that repeats itself is the only place a memory of this kind
can pay.

**What it cost and what it bought.** 14,479 model calls once, and every reading since then recomputes
from the committed `per_case` with no further calls: `pnpm eval:out-of-sample`, `eval:validity`,
`eval:power`, and 36 + 22 + 17 assertions in CI that hold the numbers above against their artefacts. What
it bought is a product answer that did not require shipping to obtain.

### 3.6.29 The exchange rate was being compared to the wrong zero, and the population cannot be reselected

§3.6.28 reported the two directions as 6.39% repaired against 5.82% broken, called it "0.79 repairs per
break", and said "per question, help is the likelier outcome". **The last clause is wrong, and the
correction is arithmetic rather than a re-measurement.** A repair can only happen on a question the bare
model got wrong — 2,925 of them — and a break only on one it got right — 4,075. Equal *rates* on unequal
*bases* is a loss, so the rate at which memory breaks even is not 1.0 but the **odds of the bare model
being right**: 4,075 / 2,925 = **1.393**.

| quantity | value |
|---|---|
| exchange rate | **0.789** |
| break-even exchange rate (the hurdle) | **1.393** |
| clearance | **0.566** — a **43%** shortfall |
| repairs needed at fixed breaks | **8.10%** (+1.71pp) |
| breaks needed at fixed repairs | **4.59%** (−1.23pp) |

Every sentence in this record that called the memory "close to a wash" was measuring against parity. It is
not close to a wash; it is 43% short of the bar, and the two routes to the bar are now numbers a design can
be held to.

**The asymmetry lives in the population, and that is where the last untested shape was.** A question the
bare model already answered cannot be repaired; one it got wrong cannot be broken. Show the pack only to the
second kind and the break rate is **zero by construction**, so the entire repair rate arrives as gain —
**+2.67pp**, the largest figure in this record, and the mirror of the 3.39pp ceiling §3.6.28 priced. The
gate does not have to be good, only better than random: it needs **47.6%** of its admitted questions to be
future failures, against a 41.8% base rate.

**A gate built on the published mechanism reached 62.4% precision and returned −0.05pp.** The signal is
SKR's kNN, in lexical form — the share of a question's ten nearest neighbours in the same database that the
bare model got wrong, leave-one-out. Five gates, thirty registered points, a 29/29 database split, and
thresholds chosen on one half and evaluated on the other:

| gate | coverage | precision (needs 47.6%) | gain | interval |
|---|---|---|---|---|
| self-knowledge | 35.6% | **62.4%** | −0.05pp | [−0.50, +0.45] |
| coverage of the question, high | 25.6% | 44.9% | −0.11pp | [−0.55, +0.35] |
| coverage, low | 23.2% | 28.3% | −0.19pp | [−0.55, +0.16] |
| pack ≥ 2 items | 93.6% | 39.7% | −0.69pp | [−1.33, −0.08] |
| conjunction | 18.4% | 54.0% | +0.08pp | [−0.30, +0.50] |
| *best of all thirty* | *14.8%* | *58.5%* | ***+0.11pp*** | *[−0.19, +0.44]* |

**The bar moved with the gate, and that is the finding.** The precision a gate must reach is `b / (r + b)`
measured on **the set it admits**, not on the corpus; admitting questions changes their rates. Across the
sweep precision climbs 20.6pp while the bar climbs 16.8pp to meet it, because the break rate *inside* the
admitted questions goes from 5.50% to **9.68%** while the repair rate stays flat. A question whose
neighbours failed is not one the pack can repair — it is one the model is **unstable** on, and an unstable
answer breaks as easily as it is fixed. **The gate selects variance, and variance is symmetric**, which is
the same property that made the memory a wash without any gate.

**What this adds to the product statement.** §3.6.28 said nothing ships because the rules do not pay and
the filter cannot add a repair. It now says more, and more usefully:

> Four routes have been measured and closed — the item's content, its quantity, a read-time filter, and
> the population that receives it. The memory is 43% short of break-even, and no signal computable before
> generation selects the questions where it would help, because the signal that predicts failure also
> predicts instability. **What is left is the store**: not how many rules, not how they are shown, but
> what they say.

**And the target is now a number.** Any future design has to move repairs from 6.39% to **8.10%** at fixed
breaks, or breaks from 5.82% to **4.59%** at fixed repairs. Nothing this programme has built has come within
a percentage point of either, and the next claim will be measured against that arithmetic rather than
against a wash.

### 3.6.30 The store's items have a value, and it is not a value that travels

§3.6.29 closed the population and left the store. The store has exactly one operational form: **prune**
the rules that break and keep the ones that repair. Pruning presupposes that a rule has a net value which
travels from the questions where it was measured to the questions where it will be shown, and that had
never been tested. It is false — and testing it produced the first real structure this project has found
in its own store, which is worth stating because the structure turns out to be worthless.

**The unit first.** Attribution is not exclusive: a flip is credited to every rule in the prompt, so 7,000
questions are **13,578 injections** — 349 naming a repaired question, 462 a broken one, against 424 flips.
Everything below is per injection.

**The rules genuinely differ.** A χ² over per-rule counts, against a null that permutes *outcomes across
questions* while every rule keeps exactly the questions it was shown on, comes out at **293.3** against a
null mean of **209.6** and a 99th percentile of **280.4** — p = **0.0047**. The null matters: packs of two
make rules move together, and a binomial null would have reported the pack structure as heterogeneity.

**And none of it transfers.** Measuring each rule twice on disjoint sets of databases:

| | value |
|---|---|
| rules compared (≥ 5 showings in each half) | 135 |
| correlation of the two measurements | **−0.134** [−0.296, +0.036] |
| sign agreement over the 53 rules that moved twice | **49.1%** |
| Spearman–Brown, full length | **−0.309** |

A negative reliability is not the absence of a signal; it is a signal whose second measurement would be
better inverted. **The store's heterogeneity is an interaction between a rule and a database** — 203 rules
against 58 schemas, 11,774 cells over 424 flips — not a property of the rule.

**The deployable version fails on its own terms.** A flag a system could actually run — negative net over
at least ten showings — selects 58 rules covering 2,545 of the 3,770 confirmation questions, and those
returned **−0.55pp** against **−0.49pp** for the rest. A 0.06pp difference on [−1.97, +1.56] is not a noisy
ledger; it is no ledger.

**What does move is how many rules the prompt carries.**

| pack | questions | repair | break | net |
|---|---|---|---|---|
| one rule | 423 | 12.50% | 5.38% | **+3.07pp** |
| two rules | 6,576 | 5.94% | 5.84% | −0.96pp |

**+4.03pp [+0.76, +6.62]**, clustered by database. It is reported as a lead rather than a result because
retrieval assigns pack size — the single-rule questions are harder, 47.3% unanswerable by the bare model
against 41.4% — and because the same contrast recomputed on every committed artefact is positive on all
five with more than a thousand questions and negative on all twelve 350-question pilots.

**What this does to the product statement.** It removes the last place a maintenance engineer could look.
The five negatives now form a closed set:

> The item's content does not decide the sign (§3.6.28), its quantity does not (§3.6.25), the read-time
> filter realises a sixth of its own ceiling and does not pay (§3.6.28), the population cannot be
> reselected because the signal that predicts failure predicts instability (§3.6.29), and **the store's
> items have no per-item value that transfers** (§3.6.30). A store cannot be improved by editing its
> items one at a time.

Two levers remain, and both are design decisions rather than tuning: **the grain at which memory is
written**, and **the number of items a prompt carries**. The second one has a number (+4.03pp), a
condition (it reverses on small corpora), and an experiment that costs less than the run it replaces.

### 3.7 The gap has a scale, and it is not the one we assumed

Our baseline on the split the published cell was measured on is **57.63%** execution accuracy on
BIRD dev (DeepSeek, DDL, evidence supplied, no memory; n = 1,534), Wilson [55.14, 60.08]. XiYan-SQL
publishes **53.52%** [51.02, 56.02] for the same model and the same schema on the same 1,534
questions. The difference is **+4.11pp**, inside the 4.97pp tolerance that two samples of these sizes
require, and the cell's verdict is therefore **`reproduced`** rather than `indicative`.

That is the sentence this project spent four iterations trying to be allowed to say. A reproduction is
not agreement of point estimates — 53.71 on 350 questions agreed to within 0.19pp and proved nothing,
because the split was different. It is agreement inside the sampling error of two estimates on the
same sample. Two independently built harnesses now agree on the same 1,534 questions, which is the
best available evidence that our protocol measures the quantity the published cell measures, and that
the model is not what separates us from a 73–75% system.

The mini-dev row stays in the table beside it (`indicative` at +0.19pp), because the two rows answer
different questions: one says the harness is consistent with a claim, the other says it reproduces it.

What separates us is the **candidate pool**, and two published numbers make the comparison exact:

| | Generators | Candidates | Ceiling over one draw | Best selector | Captured |
|---|---|---|---|---|---|
| CHASE-SQL | 3 different procedures | 21 | **+13.95pp** (68.84 → 82.79) | 73.01 | 29.9% |
| microglia, one prompt | 1 procedure, 5 draws | 5 | **+7.14pp** (53.43 → 60.57) | 54.57 | 16.0% |
| microglia, four procedures | 4 procedures, 1 call each | 4 | **+8.57pp** (54.57 → 63.14) | 54.57 | 0% |

The three rows are the whole argument, and the third one is the correction this project needed to
measure. Four generation procedures do widen the pool: the union over them is worth +8.57pp, more than
five draws of one prompt. But a chooser among them captures **nothing** — the best arm is the control
itself, and two of the three generators are worse than it. The ceiling is not the constraint on its own;
the constraint is that our candidates differ in *wording* and agree in *answer*, so a wider pool of them
is a wider pool of the same answer.

CHASE-SQL's 29.9% capture from a 21-candidate pool is only possible because their procedures answer
differently. Ours do not: 1.46 distinct answers from five draws, 1.56 from four procedures. All four rows
above are run 40880218444's own numbers, so the columns are comparable within a row and the two microglia
rows are comparable with each other.

A selector cannot capture headroom the generator never produced. Every selection arm this project has
run — agreement, model, execution — was measured against a pool a quarter the width of the one the
competitor's selector was trained on, and the negative results are as much a measurement of the pool as
of the selector. This is the correction that the last eleven iterations were missing, and it is not a
correction about memory: it is a correction about **where test-time compute is spent**.

XiYan's own leave-one-out ablation puts the sizes on the components we can and cannot buy (BIRD dev):

| Component | Δ EX | Available without weights or a GPU |
|---|---|---|
| fine-tuned generator | −2.91 when removed | no |
| selection model | −2.74 when removed | yes, in a deterministic form |
| **M-Schema instead of DDL** | **+1.63** on this exact model | **yes** |
| ICL generator (skeleton-selected examples) | −1.31 when removed | yes |
| refiner on execution feedback | −0.55 when removed | yes |
| schema linking (as multi-schema sampling, not pruning) | +2.15 | yes |

The available column sums to 8.4pp and does not reach the 18pp gap, because leave-one-out deltas do not
add and the remaining mass is candidate diversity plus weights. That is why the target this project
sets for itself is **53.43 → 62–65**, not 80: a claim we can verify, against components we can build.

### 3.8 Order of work, and what each step can refute

| Step | Question | Cost | Refuted if |
|---|---|---|---|
| **R7.0** instrument the pool | how many distinct answers do five draws actually contain? | 0 calls | ran: **1.46 per question**, 235 of 350 collapsed |
| **R7.1** heterogeneous candidates | does the ceiling move? | 3 generators × 2 draws | ran: ceiling **+8.57pp**, disagreement **0.229**, distinct **1.56** — **refuted**, two arms worse than the control |
| **R7.2a** measure each execution signal alone | does any signature discriminate? | 0 calls | ran: five of six clear `AUC − 0.5 > 2 SE` |
| **R7.2b** deterministic verifier | what share of the ceiling is captured? | 0 calls | ran: **+1.14pp [−0.57, +2.86]**, yield **0.16** — criterion not met, stage closed |
| **R7.3** memory as a verifier feature | does position beat content? | 1 fold-aligned run | cancelled if R6 transfer ≈ 0 |

Every row but the last has now run, and the two that could have refuted the direction did. The sequence
did what it was built to do: R7.0 and R7.2a cost nothing and priced the prize at seven points, R7.1 spent
three arms and found no wider pool, and R7.2b spent nothing further to show that a chooser among 1.46
answers retrieves one point of it. The last row is the only one left, and it is the only one where memory
appears.

The order is the argument. R7.0 and R7.2a spend nothing and decide whether the expensive steps are
worth running; R7.3 — the only step where memory appears — is last and is cancelled rather than
reworked if the transfer measurement says the store cannot repair a question it was not built from.

### 3.9 Where this can be better than the systems ahead of it

Not on BIRD execution accuracy, and saying so is part of the design. Every system above 80% uses a
fine-tuned generator; this project runs on a closed API. Four things are nonetheless ours:

1. **Zero training, zero weights, zero GPU.** Every competitor's selection gain comes from a fine-tuned
   scorer (Qwen2.5-Coder-7B listwise, Gemma 2 9B LoRA, task-specific ORMs). A deterministic verifier
   that captures a third of the ceiling is a different product with zero marginal cost.
2. **A protocol nobody else publishes.** Paired bootstrap over 10,000 resamples, a `none-replica` noise
   floor on every run, a minimum detectable difference computed per run, and blocking gates that refuse
   a claim when instrument validity fails. XiYan, CHASE-SQL and R³-SQL publish point estimates;
   GradeSQL's own reviewer flagged its missing significance tests. A number with an interval is
   auditable in a way a number without one is not.
3. **Cross-run accumulation.** R³-SQL's resampling judge is single-question. A store of
   `(schema, signature, outcome)` triples accumulates across runs — the one form of memory that
   survives the AgentSM finding, because it is a prior over shapes rather than a lesson in a prompt.
4. **The negative results, published.** Twelve arms with one sign is a map of where not to spend. No
   competitor publishes theirs, which is why the field keeps rediscovering that prompt-injected lessons
   do not pay.

---

## 4. What "valuable" means in numbers: the unit economics

A single correction has four possible consumers. Assume a host with 1,000 runs/day and a 3%
correction rate — 30 corrections/day, 900/month.

| Consumer | Reuse assumption | Monthly artefact count | Marginal cost |
|---|---|---|---|
| Constraints (M1) | 60% of corrections yield a reusable rule | ~540 evidence events, ~40 distinct rules | $0 (no model call) |
| Exemplars (M2) | 90% of edits are valid pairs | ~810 pairs | $0 |
| Preference data (M3) | 810 pairs/month | 9.7k pairs/year — below most DPO thresholds | $0 to store, GPU to train |
| Eval cases (M4) | 100% | ~900/month | $0 |

The important number is not the data volume; it is that **M1/M2/M4 are free at the margin** and
effective in the same session. M3 is a downstream option, not the product.

`[ASSUMPTION]` The 3% correction rate is a planning figure, not a measured one. It is the first
instrumentation task in S1, because K2 depends on it.

---

## 5. Landscape

### 5.1 Research leaders, by layer

| Layer | Representative work | Core idea | What it does not solve |
|---|---|---|---|
| Preference optimisation | RLHF ([Christiano 2017](https://arxiv.org/abs/1706.03741)), InstructGPT ([Ouyang 2022](https://arxiv.org/abs/2203.02155)), DPO ([Rafailov 2023](https://arxiv.org/abs/2305.18290)), KTO ([Ethayarajh 2024](https://arxiv.org/abs/2402.01306)), GRPO ([DeepSeekMath 2024](https://arxiv.org/abs/2402.03300)) | Turn comparisons into policy updates | Needs volume, GPU, and a training cycle; not a request-path mechanism |
| Context adaptation | ACE ([2025](https://arxiv.org/abs/2510.04618)), Dynamic Cheatsheet, ExpeL ([2023](https://arxiv.org/abs/2308.10144)), ReasoningBank ([2025](https://arxiv.org/abs/2509.25140)) | Distil experience into a retrievable playbook | Each ships its own loop; no typing, provenance, or governance contract |
| Procedural memory | Agent Workflow Memory ([2024](https://arxiv.org/abs/2409.07429)) | Induce reusable workflows from trajectories | Workflow-level only; no notion of a single-field correction |
| Conversational memory | MemGPT ([2023](https://arxiv.org/abs/2310.08560)), A-MEM ([2025](https://arxiv.org/abs/2502.12110)), Zep/Graphiti, Mem0, Hindsight ([2025](https://arxiv.org/abs/2512.12818)) | Store, retrieve, update, consolidate | Storage-centric; corrections are just more text |
| Memory evaluation | LongMemEval ([2024](https://arxiv.org/abs/2410.10813)), MemoryAgentBench ([ICLR 2026](https://arxiv.org/abs/2507.05257)), MemBench ([ACL 2025](https://m0rtzz.github.io/paper-notes/ACL2025/llm_nlp/membench_towards_more_comprehensive_evaluation_on_the_memory_of_llm-based_agents)) | Five abilities; four competencies incl. selective forgetting | No benchmark measures "did a correction generalise" |
| Preference evaluation | RewardBench 2, PPE, JudgeBench, MT-Bench ([Zheng 2023](https://arxiv.org/abs/2306.05685)), MMRB2 ([2025](https://arxiv.org/abs/2512.16899)) | Measure whether a judge or reward model agrees with humans | Agreement is ~70–80% for frontier judges; humans >90% |

**The research gap is not an algorithm.** It is a contract: what a correction *is*, what may be
learned from it, how it expires, and how it is attributed. Every paper re-invents that contract;
none publishes it as a library.

### 5.2 Commercial landscape

| Product | Category | Runtime | What it does well | Where it stops | Licence / status |
|---|---|---|---|---|---|
| **Langfuse** | Observability + evals | Server + ClickHouse/Postgres/Redis | MIT core, self-host, traces, scores API, annotation queues, **`CORRECTION` score type** | A correction is a score on a trace: not distilled, not scoped, not retrieved, not credited | MIT (core) |
| **LangSmith** | Observability + evals | SaaS | Deepest LangChain integration, dataset experiments | Closed source; feedback is a label; no in-request knowledge | Commercial |
| **Braintrust** | Evals in CI | SaaS | Deployment-blocking regression gates, statistical significance | Evaluation, not learning | Commercial |
| **Arize Phoenix / W&B Weave / Opik** | Observability | Server/SaaS | Agent trace depth, OTel | Same boundary as above | Mixed |
| **Argilla + Distilabel** | Data curation | Server + Elasticsearch | Apache-2.0 annotation, HF-native, preference dataset pipelines | Human annotation, not runtime correction | Apache-2.0 |
| **Mem0** | Agent memory | Vector DB + LLM | LLM fact extraction, ADD/UPDATE/DELETE events, entity boosts | No correction input, no trust, no scope generalisation, no prompt pack | Apache-2.0 |
| **Zep / Graphiti** | Temporal memory | Neo4j/Kuzu/FalkorDB + LLM | Bi-temporal edges (`valid_at`/`invalid_at`/`created_at`/`expired_at`), BM25+cosine+BFS | Episode ingestion, not corrections; graph DB required | Apache-2.0 |
| **Letta** | Agent runtime | Postgres + pgvector, server | Core/archival/recall memory, block checkpoints, self-editing | Agent edits its own memory; no evidence-weighted admission | Apache-2.0 |
| **Supermemory** | Memory API | SaaS | Fast personal recall, connectors | Closed; no correction semantics | Commercial |
| **Humanloop** | LLMOps | — | Pioneered evals-as-discipline | Shut down 2025-09-08 after acqui-hire | Discontinued |

Two structural observations:

1. **The observability category owns the capture surface and stops at the dataset.** Its unit is a
   trace; ours is a *correction with provenance and a lifecycle*.
2. **The memory category owns storage and stops at retrieval.** Its unit is a memory; ours is a
   *claim with evidence, scope, and an outcome*.

### 5.3 Benchmarks that matter, and how much to trust them

| Benchmark | Measures | n | Reference point | Caveat |
|---|---|---|---|---|
| BIRD Mini-Dev | Text-to-SQL execution accuracy | 500 | nl2charts E1: 46.6% → **49.6%** (+3.00pp) | 52.8% annotation error rate reported ([Jin 2026](https://arxiv.org/abs/2601.08778)) |
| Spider2-Lite (SQLite subset) | Cross-file SQL | 260 | nl2charts E6: **20.0%** | Gold result sets, not SQL; db availability varies |
| BIRD-Interact Lite | Interactive SQL, clarification | 300 | SOTA ≈24% (c-Interact); GPT-5 8.67% full | User simulator is the authors' protocol, not a neutral oracle |
| nvBench 2.0 | Ambiguous text-to-visualisation | 7,878 queries / 24,076 charts | Step-Text2Vis F1@3 **81.50**, F1@5 **80.88**, P@1 99.20 | One-to-many gold; top-1 understates valid answers |
| Text2Vis | Answer + chart type | 1,985 | nl2charts E3: chart **44.94%**, answer 29.09%, joint 13.81% | Own grader; answer match is the bottleneck |
| LongMemEval-S | Five memory abilities | 500 | Cortex 83.55% (snapshot `a52628f`); Hindsight 91.4% | Reader/harness sensitive; commercial claims disputed |
| MemoryAgentBench | Retrieval, test-time learning, long-range, forgetting | 2,071 | All methods **<60%** average; none demonstrates selective forgetting | New; few independent replications |
| LoCoMo | Long conversational memory | ~1.5k | Vendor claims 92.5; independent 66.9 | Judge accepts ~63% of deliberately wrong answers ([audit](https://afx-team.github.io/hebb-mind/zh/benchmarks/locomo/vs-mem0.html)) |
| RewardBench 2 / MMRB2 | Judge/reward agreement | 1k+ per task | Frontier judges mid-70s; humans >90% | Measures the judge, not the product |

### 5.4 What the source says

Closed-source products were compared from public documentation only. Five open-source leaders were
read at the file level (`TECH-DESIGN.md` §8.4 has the full table):

| Project | File | Finding that matters |
|---|---|---|
| Mem0 | `mem0/memory/main.py`, `mem0/configs/prompts.py` | Phased add (context → top-10 recall → one extraction), `ADD/UPDATE/DELETE`, v3 `ADDITIVE_EXTRACTION_PROMPT` with `linked_memory_ids`; no correction event, no trust |
| Graphiti | `graphiti_core/edges.py`, `search/search_config.py` | Four timestamps per edge (world + system time), BM25 + cosine + BFS with RRF; strong temporality, episode-based ingestion |
| Letta | `letta/services/block_manager.py` | Block checkpoints/undo/redo, core/archival/recall memory; the agent edits itself, not the user's correction |
| Langfuse | `packages/shared/src/domain/scores.ts` | `ScoreDataType.CORRECTION`, `CORRECTION_NAME="output"`, sources API/EVAL/ANNOTATION; correction is a label on a trace |
| Argilla | `argilla-server/.../records.py`, `responses.py` | Records + responses + suggestions + vectors; annotation platform, no runtime |

**The closest competitor is Langfuse's `CORRECTION` score** — and it stops exactly where microglia
begins: turning that correction into a typed, scoped, evidence-weighted rule with a lifecycle and a
prompt budget. Graphiti is ahead on graph temporality; we say so rather than pretend otherwise.

**Consequence for our evaluation design.** We will not report a single unpaired number. Every claim
uses (a) the same questions in both arms, (b) an exact paired test, (c) a corrected or audited
subset where annotation errors are documented, and (d) a judge calibrated to κ ≥ 0.7 on human labels.

---

## 6. Product definition

### 6.1 Name and thesis

**microglia** are the resident immune cells of the brain. They prune unused synapses, strengthen the
ones that fire together, and clear debris — the maintenance layer that makes learning in the cortex
possible. The name is not decoration: this product prunes wrong rules, strengthens evidence that
works, and quarantines what is toxic. It is the maintenance layer for `@agentix-e/cortex`, not a
second brain.

> **Thesis.** A host application should be able to improve from its own corrections without
> becoming a data platform, without sending data anywhere, and without adopting a UI. Five lines of
> integration, one local journal, and a measurable delta on the next thousand runs.

**Positioning verdict.** The shape is viable **because** it is a library: the host already owns the
HITL surface (nl2charts has an editor, a chart picker, and SQL errors), the data never leaves the
process, and the value appears in the same session. A platform would have to earn a procurement
decision before producing a single rule; a library produces one on the first edit.

**Positioning, measured against a competitor shape.** The whitepaper's central distinction — a label
on a trace is not knowledge, and a memory of sentences is not governance — was tested by implementing
the competitor shape and running it on the same corrections. A similarity fact store (extract, dedupe,
retrieve the closest sentence, apply it) reaches **56.07%** against no-memory's 31.79%, so memory does
help. The governed loop reaches **100.00%**, a **+43.93pp** gap that comes from scope, admission, and
the guard rather than from retrieval. Under the same poison the fact store falls to **19.64%** —
**below** no-memory — while quarantine holds at 100%.

> A store that remembers everything is worse than a store that remembers nothing: it is confidently
> wrong exactly where it was supposed to help.

**Positioning correction from the live POC.** Sell **house conventions**, not chart knowledge. In
POC-2, a pack of generic chart rules left DeepSeek at 90.48% (one run) or moved it to 88.10% (the
other), while a pack of organisational conventions moved the same model from 0% to **75.00–89.29%**.
The product's promise is "your rules, applied consistently", not "the model learns charts".

### 6.2 Principles

| # | Principle | Consequence in the API |
|---|---|---|
| P1 | **No UI, no server, no tenancy** | The host owns the pixels; the library owns the semantics |
| P2 | **Feedback is evidence, not truth** | Admission is thresholded by weighted evidence, never by one click |
| P3 | **Knowledge is scoped, versioned, expirable** | Every item carries a scope, bitemporal validity, and a status |
| P4 | **Retrieval is structured first** | Scope is an index, not a post-filter; text ranks inside it |
| P5 | **Never rewrite; append and merge** | Delta distillation with deterministic dedupe and generalisation |
| P6 | **Rendered knowledge is data, never instructions** | JSON Lines inside a named element, `<` escaped |
| P7 | **Every claim is attributable and reversible** | Evidence ids, pack hash on the run, `retire`/`reinstate` |
| P8 | **Deterministic by default** | Clock, RNG, and store are injected |
| P9 | **Fail closed on trust** | Unknown-origin edits quarantine; they never reach a prompt |
| P10 | **Measure, do not assert** | Every release runs the gate suite; artifacts are committed |
| P11 | **CPU or WebGPU only** | No CUDA, no local GPU runtime, no fine-tuning; on-device encoders are optional |

### 6.3 Scope: what microglia is and is not

| In scope | Out of scope (by design) |
|---|---|
| A TypeScript SDK that captures, distils, retrieves, and attributes corrections | A hosted service or control plane |
| Embedded stores (JSONL, in-memory) and a Cortex projection | A vector database |
| Domain packs for nl2charts (chart, SQL, lexicon) | A charting library or a SQL engine |
| Dataset export (SFT/DPO/KTO/eval JSONL) | A training pipeline |
| Evaluation harness with paired statistics and gates | A leaderboard or a public benchmark submission |
| Poisoning defenses, redaction, namespace isolation | Multi-tenant identity, billing, RBAC |
| Diagnostics (`doctor`) and provenance inspection | Dashboards, annotation queues, reviewer UI |

### 6.4 The loop, in six steps

```mermaid
sequenceDiagram
  participant U as User
  participant H as Host (nl2charts)
  participant M as microglia
  participant S as Journal
  U->>H: question
  H->>M: recall({task, text, scope})
  M->>S: scope + lexical query
  S-->>M: active knowledge
  M-->>H: pack (rendered + ids + hash)
  H->>H: generate with pack
  H->>M: begin({input, pack}) → complete(output)
  M->>S: RunRecord (provenance incl. knowledgeIds)
  U->>H: edit / thumbs / execution error
  H->>M: run.edit(after) / rate() / outcome()
  M->>S: FeedbackEvent + credit to applied items
  Note over M: offline, idempotent
  H->>M: distill()
  M->>S: create / merge / generalise / quarantine
```

Two properties are architectural, not incidental:

- **Capture and learning are separate calls.** A host can capture on every request and distill on a
  cron. Learning never blocks a response.
- **Crediting happens at feedback time, not at distillation time.** The run knows which items were
  in its prompt; a later batch job does not.

### 6.5 Personas and jobs to be done

| Persona | Job | What they touch |
|---|---|---|
| **Host developer** (owner of nl2charts) | "Make my product improve without building a data platform" | `openMicroglia`, `recall`, `begin`, `distill` |
| **Domain expert / analyst** | "When I fix a chart, stop asking me again" | The host's existing editor; no new UI |
| **Platform engineer** | "Prove it works and prove it is safe" | `doctor`, exports, gates, artifacts |

### 6.6 Why a library rather than a platform

| Dimension | Library (chosen) | Platform (rejected) |
|---|---|---|
| Integration | `npm i` + 5 calls | SDK + account + data processing agreement |
| Data residency | Stays in the host process | Leaves the building |
| Time to first value | One session | Procurement |
| Failure mode | Host keeps working without it | Host loses a dependency |
| Moat | Semantics + evaluation rigor | Integrations + seats |
| Precedent | Sentry SDK, OpenTelemetry, PostHog | Humanloop (absorbed) |

The build/buy line — which npm packages to adopt, which capabilities must be ours, and why — is
specified in `TECH-DESIGN.md` §3.3. The short version: adopt storage engines, test runners, and
model runtimes; build everything that decides what a correction means, what may reach a prompt, and
how a claim is measured.

The platform route also collides with model vendors: Anthropic absorbed Humanloop's team into its
console, and LangSmith's gravity is the LangChain ecosystem. A library that any host can embed is
the complement, not the competitor.

---

## 7. Reference host: nl2charts

The `AgentiX-E/nl2charts-docs` repository is not a mock host. It contains an evaluation plan
(v5.28) with machine-readable gates, 83 POC directories, and measured results on public data:

| ID | Benchmark | n | Result | Gate |
|---|---|---|---|---|
| E1 | BIRD Mini-Dev | 500 | 46.6% → **49.6%** (+3.00pp, same model) | BIRD1 (≥45.5%) |
| E2 | nvBench 2.0 (chart type) | 750 | **91.73%** rule arm; 90.67% LLM; unnamed subset 74.35% | LEVER1 |
| E3 | Text2Vis | 1,985 | chart **44.94%** (rule 33.65%), answer 29.09%, joint 13.81% | CHART1 |
| E6 | Spider2-Lite (SQLite) | 260 | **20.0%** | EV8 |
| E7 | Cross-engine gold consistency | 492 | 98.2% self-consistency; 97.68% verdict agreement | EV9 |
| E8 | Connector contract (PostgreSQL) | 12 | 12/12 | XCONN1 |
| E4 | BIRD-Interact Lite | 300 | reference only (gold withheld by design) | — |

Three properties make it the ideal first host:

1. **The HITL surfaces already exist.** Users pick a chart, edit a spec, or correct a SQL result.
   Nothing new needs to be designed.
2. **The ground truth is executable.** A SQL correction is verified by running it; a chart choice is
   verified against a gold mark. Feedback quality is therefore measurable, not assumed.
3. **The gates are already strict.** `BIRD2` forbids reporting a delta without a p-value; `CONF1`
   forbids accuracy without coverage and a 95% CI. Microglia inherits an evaluation culture instead
   of importing one.

### 7.1 What microglia changes for nl2charts

| Surface | Today | With microglia | Expected mechanism |
|---|---|---|---|
| Chart type | 91.73% rule / 90.67% LLM; 74–75% on unnamed charts | Learn "intent → mark" per domain; teach the unnamed subset from edits | M1 constraint |
| Text-to-SQL | 49.6% BIRD; failures are execution + schema errors | Learn lexicon ("revenue = SUM(net_amount)"), join paths, and error fixes | M1 + M3 lexicon |
| Clarification | BIRD-Interact reference only | Every answer becomes a lexicon entry scoped to the schema | M1 lexicon |
| Evaluation | Gates exist; cases are curated | Every correction becomes a regression case automatically | M4 |

The economic case is narrow and testable: **reduce the second correction of the same kind**. A user
who fixes "pie for 9 categories" once should not have to fix it again in the same domain. That is
the product promise, not "the model gets smarter".

---

## 8. Memory substrate: what Cortex can and cannot be

Cortex is a value-driven cognitive memory layer by the same organisation. It is a strong substrate
and a weak feedback ledger. The distinction matters for the architecture.

### 8.1 What Cortex provides (verified in source)

| Capability | Where | Usable by microglia |
|---|---|---|
| `Storage` KV contract (SQLite/Postgres) | `cortex-core/src/interfaces/storage.ts` | Yes, as a projection target |
| `MemoryValue` with `value`, `confidence`, `sourceTrust`, tags, FSRS state | `cortex-core/src/domain/memory.ts` | Yes, field-for-field |
| Bitemporal `Fact` (valid time + system time) | `cortex-core/src/domain/fact.ts` | Yes, for correction validity |
| `decideWrite` / `decideRetrieval` value gates | `cortex-core/src/value/value.ts` | Yes, as a second admission opinion |
| `consolidate` (Hebbian + FSRS) | `cortex-core/src/consolidation/consolidate.ts` | Partially; needs a caller |
| `MemorySystem` composition + conformance suite | `cortex-memory/` | Yes, for LongMemEval-style QA |

### 8.2 What Cortex does not provide (and microglia must)

| Gap | Evidence | Consequence |
|---|---|---|
| **No derivation edge** | `AUDIT-CODE-VS-DOCS.md` and `DECISION-PROVENANCE-NODE.md`: `Fact` has origin/trust/time but not *which facts produced it*; a speculative `ProvenanceNode` was deleted | A correction cannot cite *which prior knowledge* it supersedes; microglia keeps its own evidence DAG |
| **No credit assignment** | `ARCHITECTURE.md`: "TD(λ) credit assignment — **Not implemented**" | Cortex cannot learn that a rule helped or hurt; microglia credits at feedback time |
| **No calibration** | "Abstention confidence calibration (Platt/temperature) — **Not implemented**; thresholds are fixed constants" | A fixed threshold cannot adapt to a host's base rate; microglia uses Wilson-smoothed empirical rates |
| **No feedback ingestion** | There is no `FeedbackEvent`, `Correction`, or `Edit` type anywhere in the repo | Cortex cannot tell a thumbs-down from a conversation turn |
| **Benchmark scope** | 83.55% LongMemEval-S at `a52628f`, **55 commits behind** master; no LoCoMo; the eval harness is not the product | Do not inherit the number as a product claim |
| **Not on npm** | Every `@agentix-e/cortex-*` `npm view` returns 404 (verified 2026-10-20) | A hard dependency is impossible today |

### 8.3 Verdict

> **Cortex is viable as a projection and cognitive-maintenance layer; it is not viable, as it stands,
> as the feedback store or the flywheel engine.**

The adapter in `packages/cortex-adapter` proves the projection is implementable: `KnowledgeItem →
MemoryValue` preserves confidence, trust, type, and scope tags; `Fact` preserves both time axes; and
the projection is inspectable and removable. What the adapter deliberately does **not** do is make
Cortex the source of truth — because a feedback ledger needs append-only events, evidence weights,
and a derivation graph that Cortex does not model.

The integration path is therefore:

1. **Now:** microglia owns the journal; `CortexProjection` mirrors knowledge into Cortex so its value
   gates and FSRS scheduling can run over the same items.
2. **After cortex publishes:** replace the structural types with `import type`, add a conformance test
   against the real `Storage`, and pin a version range.
3. **Upstream:** contribute `derivedFrom?: string[]` on `Fact` (the remedy Cortex's own audit names)
   and a calibration module. Both are small, both unblock a real integration.

---

## 9. Success metrics

A flywheel product that reports only accuracy will be gamed by a single benchmark. The metric set is
therefore layered: one north star, three value metrics, five guardrails.

| Layer | Metric | Definition | Target (S2) |
|---|---|---|---|
| **North star** | **Correction reuse rate** | Share of held-out questions that are wrong without memory and right with it, in the same scope | ≥ 25% of previously-failing cases |
| Value | Edit effort | Mean normalised edit distance per run | −30% vs baseline |
| Value | Negative feedback rate | Negative signals per 100 runs | −25% vs baseline |
| Value | First-pass acceptance | Share of runs with no correction | +10pp |
| Value | **House-convention adherence** | Share of house-rule cases where the output follows the convention | ≥85% |
| Guardrail | Poison activation | Active items whose source trust is below quarantine | **0** |
| Guardrail | Namespace leakage | Items retrieved across a namespace boundary | **0** |
| Guardrail | Knowledge precision | Active constraints correct on a probe grid | ≥ 85% |
| Guardrail | Added latency | p95 of `recall` + render | ≤ 50ms |
| Guardrail | Added tokens | Mean pack size | ≤ 300 tokens |

The POC measures all but the production telemetry ones; §11 of the tech design reports them.

---

## 10. The path to state of the art

"SOTA" here means *the best published result on a named benchmark under a stated protocol*, not a
feeling. The path has four stages, each with a stop rule.

**The CPU constraint shapes the strategy.** No fine-tuning, no local GPU, no inference server. Every
gain must come from context: better correction capture, better retrieval, better injection, more
interaction. That rules out the "fine-tune a 7B on BIRD" route and makes the memory layer the only
lever — which is also why every target is stated **against the same backbone**, never as an absolute
leaderboard number.

### 10.1 S0 — Mechanism (done, in this repository)

| Gate | Criterion | Measured |
|---|---|---|
| G1 | ≥ +20pp over baseline on held-out questions | **+68.21pp** |
| G2 | Exact McNemar p < 0.001 | **p < 0.0001** |
| G3 | 20% label noise still ≥ +15pp | **+68.21pp** |
| G4 | No untrusted knowledge active | **0** |
| G5 | Poisoned traffic within 3pp of clean | **0.00pp** |
| G6 | Unseen domain: generalisation beats per-domain scoping by ≥40pp | **100.00% vs 32.86%** |
| G7 | Namespace leakage | **0** |
| G8 | Active knowledge precision ≥80% | **100%** |
| G9 | No-memory arm does not drift | **flat** |
| G10 | Quarantine actually exercised | **2 items** |
| G11 | Removing the trust ceiling harms accuracy | **−14.28pp** |

Live POCs (this round, real APIs):

| POC | Result | What it proves |
|---|---|---|
| LLM distillation | 91.7–95.8% mark, 95.8–100% intent, 0 active injections | Free text becomes typed knowledge |
| LLM reader, generic | 90.48% → 90.48–88.10% | Generic rules are not the product |
| LLM reader, house | 0.00% → 75.00–89.29% | Organisational convention is the product |
| Poison control | 0 to −8.33pp | Model-dependent; quarantine is the defence |
| Embedding retrieval | heavy paraphrase +8.3pp recall@1 | Optional channel, not a default |
| CPU scale (10k) | 2.6–3.1 ms p95, 14 MB (1.9–4.4 ms across sizes/runs) | No GPU, no server |

S0 proves the mechanism on a controlled workload. It proves nothing about public benchmarks.

### 10.2 S1 — Shadow mode on the host (weeks 1–4)

- **Data:** nl2charts private adjudicated set (E5, n=1300, two annotators, κ ≥ 0.7).
- **Design:** shadow mode — memory influences a *shadow* prediction, not the served one. No user risk.
- **Metric:** paired delta on chart top-1 and SQL execution match; correction reuse rate.
- **Gate:** +3pp on chart top-1, no regression >1pp on SQL, precision ≥85%.
- **Stop:** K1.

### 10.3 S2 — Public benchmarks (weeks 5–12)

The suite is chosen to cover five axes, so a gain cannot hide in one modality:

| Axis | Benchmarks | Why it is in the suite |
|---|---|---|
| Executable SQL | BIRD Mini-Dev, Spider2-Lite, BIRD-Interact | The correction is verifiable by execution |
| Visualisation | nvBench 2.0, Text2Vis | The correction is a structured spec |
| Memory abilities | LongMemEval-S, MemoryAgentBench | The substrate must not regress |
| Preference quality | RewardBench 2, MMRB2 | The judge must be calibrated |
| Host reality | nl2charts E5 (n=1300, κ≥0.7) | The only set drawn from the actual product |


| Benchmark | Arm | n | Primary metric | Target | Why this target |
|---|---|---|---|---|---|
| BIRD-Interact (c-Interact) | same backbone, memory on/off | 600 (Full); 300 (Lite) as reference | task success | **+5pp** over same-backbone zero-shot | 300 tasks only detect ~8pp at 80% power; the full set is used for +5pp |
| BIRD Mini-Dev | same backbone | 500 | execution match | **no regression >1pp**; stretch +3pp | Annotation-error-corrected subset reported alongside |
| nvBench 2.0 | same backbone | 750 | chart top-1 | **+3pp**, and **+5pp on the unnamed subset** | The ambiguous subset is where interaction should help |
| Text2Vis | same backbone | 1,985 | answer match | **29.09% → 33%** | Answer, not chart, is the bottleneck (E3) |
| MemoryAgentBench | memory arm | 2,071 | four-competency average | **≥60%** | Every reported method is below 60% |

All targets are paired and preregistered. A target that is missed is reported as missed.

### 10.4 S3 — SOTA chase (months 4–9)

| Claim | Benchmark | Current published | Our target | Risk |
|---|---|---|---|---|
| Interactive SQL with a correction memory | BIRD-Interact Lite | ~24% (c-Interact) | **≥30%** | The benchmark's user simulator is an authored protocol; gains may not transfer |
| Ambiguous text-to-vis | nvBench 2.0 | F1@5 80.88 (Step-Text2Vis) | **≥85** | Requires a stronger reader than the POC's rule |
| Agent memory with selective forgetting | MemoryAgentBench | <60% average | **≥65%** | No system demonstrates selective forgetting; this is research, not engineering |
| Judge agreement | RewardBench 2 / PPE | Frontier mid-70s | **κ ≥ 0.7** vs 200 labels | Judge bias is systematic; calibration is the work |

`[ASSUMPTION]` These are forecasts. They are falsifiable, preregistered, and will be withdrawn if the
S2 effect does not replicate.

### 10.5 Statistical protocol (non-negotiable)

1. **Paired design.** Same questions, both arms, one unit per question.
2. **Exact McNemar** for binary outcomes; **bootstrap 10k** for the delta CI.
3. **Power first.** For a +5pp effect with discordance ~0.2, n≈780 is required; n=300 only detects
   ~8pp. We size the set to the claim, not to the budget.
4. **Preregistration.** Hypothesis, endpoint, n, and stop rule written before the run.
5. **Interleaved runs.** When the model is stochastic, 4 runs per arm, interleaved, pooled by
   question (never by sample).
6. **Judge calibration.** Order-swapped double scoring, length control, κ vs 200 human labels.
7. **Corrected subsets.** For BIRD/Spider2, report the ARCwise-Plat corrected numbers alongside.
8. **No single-number claims.** A delta without a CI and a p-value is not reported.

### 10.6 What would falsify the thesis

- A rule learned in one domain does not transfer to another (G6 fails on a second held-out domain).
- Corrections are idiosyncratic: the same user contradicts themselves more often than they repeat.
- The host's own model already uses the pack and ignores it (measured by an A/B on pack presence).
- Retrieval precision collapses at 10k items (the POC's store is O(n) and small).

---

## 11. Risks

| # | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R1 | **Memory poisoning** — an attacker plants a rule | High | Critical | Trust ceiling + quarantine + declarative-only rendering + namespace isolation; G4/G11 gates | Core |
| R2 | **Benchmark overfitting** — the pack encodes the test set | Medium | High | Held-out domains, preregistration, corrected subsets, no training on eval | Eval |
| R3 | **Noise dominates** — users correct inconsistently | High | Medium | Evidence thresholds, contradiction resolution, retirement; measured in the noise arm | Core |
| R4 | **Cold start** — no feedback, no value | Certain | Medium | Ship with zero-knowledge behaviour identical to baseline; value starts at correction 1 | Product |
| R5 | **Scope explosion** — one rule per field | Medium | Medium | Generalise the domain dimension only; measured by G6 | Core |
| R6 | **Privacy** — feedback contains secrets | High | High | Redaction before persistence, not at export; `redactions` counter | Core |
| R7 | **Judge bias** — the eval flatters the product | High | High | κ calibration, order swap, length control, human spot checks | Eval |
| R8 | **Cortex drift** — the substrate changes underneath | Medium | Medium | Pin a commit; adapter conformance test; projection is one-way | Integration |
| R9 | **Host ignores the pack** — tokens spent, nothing changes | Medium | High | Pack hash on the run; A/B on pack presence; token budget | Product |
| R10 | **Legal** — dataset licences (BIRD CC BY-SA, Spider2 terms) | Medium | High | No redistribution; cite and link; export stays in the host | Legal |
| R11 | **Complexity** — the host cannot debug a wrong rule | Medium | Medium | `doctor`, provenance ids, `renderConstraint`, a one-command replay | DX |
| R12 | **Negative transfer from generic rules** — the pack makes a strong model worse | Measured −2.38pp | High | Ship house conventions only; measure with/without on the host's own set before enabling | Product |
| R13 | **Hybrid retrieval dilutes** — a noisy lexical list outranks the semantic one | Measured (heavy: fusion MRR < dense) | Medium | Confidence-gated fusion, not unconditional RRF | Retrieval |
| R14 | **GPU creep** — an encoder or reranker quietly requires CUDA | Medium | High | N11: CI is CPU-only; WebGPU is opt-in; no torch dependency in the lockfile | Eng |

---

## 12. Roadmap

| Phase | Duration | Deliverable | Exit criterion |
|---|---|---|---|
| **P0 Mechanism** | done | 8 packages, 370 tests, 9 arms, 15 gates, 3 micro-ablations | `pnpm check` green in `AgentiX-E/microglia` |
| **P0.5 Live POC** | done | DeepSeek distillation, LLM reader (generic/house/poison), embedding retrieval, CPU scale | Artifacts in `eval/results/`; CI `poc-live` green |
| **P1 Host shadow** | 4 weeks | nl2charts integration behind a flag; correction telemetry | S1 gate met, K2 measured |
| **P2 Public eval** | 8 weeks | BIRD-Interact / nvBench / Text2Vis harnesses; preregistered reports | S2 gates met or honestly missed |
| **P3 Hardening** | 6 weeks | SQLite store, Cortex adapter v1, red-team suite, docs | No P0 gap in the register |
| **P4 SOTA push** | 12 weeks | S3 claims, one paper-quality report | Claim accepted or withdrawn |

Resourcing: one engineer for P0–P1 (done/funded), one engineer + one evaluator for P2–P4.

---

## 13. Licensing and sustainability

- **SDK:** MIT, consistent with Cortex and the rest of `AgentiX-E`.
- **No hosted service.** This is a product decision, not a limitation: the moment there is a control
  plane, the data-residency argument that makes the library attractive disappears.
- **Sustainability:** support contracts for integration and evaluation, not seat licences. The
  reference host (nl2charts) is the first paid integration and the first case study.
- **Contribution policy:** domain packs are separate packages so a host can publish its own without
  forking the core.

---

## 14. References

**Feedback flywheels and HITL**

1. Zhao et al. *Agent-in-the-Loop: A Data Flywheel for Continuous Improvement in LLM-based Customer Support.* EMNLP 2025 Industry. https://aclanthology.org/2025.emnlp-industry.135/
2. Shukla et al. *Adaptive Data Flywheel: Applying MAPE Control Loops to AI Agent Improvement.* EACL 2026 Industry. https://aclanthology.org/2026.eacl-industry.33
3. Zhang et al. *Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models.* ICLR 2026. https://arxiv.org/abs/2510.04618
4. Ouyang et al. *ReasoningBank: Scaling Agent Self-Evolving with Reasoning Memory.* ICLR 2026. https://arxiv.org/abs/2509.25140
5. Zhao et al. *ExpeL: LLM Agents Are Experiential Learners.* AAAI 2024. https://arxiv.org/abs/2308.10144
6. Wang et al. *Agent Workflow Memory.* 2024. https://arxiv.org/abs/2409.07429

**Preference optimisation**

7. Christiano et al. *Deep Reinforcement Learning from Human Preferences.* 2017. https://arxiv.org/abs/1706.03741
8. Ouyang et al. *Training Language Models to Follow Instructions with Human Feedback.* 2022. https://arxiv.org/abs/2203.02155
9. Rafailov et al. *Direct Preference Optimization.* 2023. https://arxiv.org/abs/2305.18290
10. Ethayarajh et al. *KTO: Model Alignment as Prospect Theoretic Optimization.* 2024. https://arxiv.org/abs/2402.01306
11. DeepSeekMath. *GRPO.* 2024. https://arxiv.org/abs/2402.03300

**Memory**

12. Packer et al. *MemGPT.* 2023. https://arxiv.org/abs/2310.08560
13. Xu et al. *A-MEM: Agentic Memory.* 2025. https://arxiv.org/abs/2502.12110
14. Wu et al. *LongMemEval.* 2024. https://arxiv.org/abs/2410.10813
15. Hu et al. *MemoryAgentBench.* ICLR 2026. https://arxiv.org/abs/2507.05257
16. Latimer et al. *Hindsight.* 2025. https://arxiv.org/abs/2512.12818
17. *Mem0 benchmark report and the LoCoMo dispute.* https://mem0.ai/blog/ai-memory-benchmarks-in-2026
18. *Independent reproduction of agent-memory claims.* https://genalphai.com/is-agent-memory-the-wrong-abstraction-the-2026-evidence
19. *LoCoMo audit.* https://afx-team.github.io/hebb-mind/zh/benchmarks/locomo/vs-mem0.html
20. *How to read an agent-memory benchmark.* https://dreaming.press/posts/how-to-read-an-agent-memory-benchmark

**Benchmarks and evaluation**

21. Li et al. *BIRD.* 2023. https://arxiv.org/abs/2305.03111
22. Huo et al. *BIRD-Interact.* ICLR 2026. https://arxiv.org/abs/2510.05318 · https://mlanthology.org/iclr/2026/huo2026iclr-birdinteract
23. *BIRD-Interact project page.* http://bird-interact.github.io/
24. *nvBench 2.0.* 2025. https://arxiv.org/abs/2503.12880 · http://nvbench2.github.io
25. Jin et al. *Pervasive Annotation Errors Break Text-to-SQL Benchmarks and Leaderboards.* VLDB 2026. https://arxiv.org/abs/2601.08778
26. Zheng et al. *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena.* 2023. https://arxiv.org/abs/2306.05685
27. *Position and verbosity bias: cross-benchmark synthesis.* 2026. http://spectrumofresearch.com/index.php/sr/article/view/53
28. *MMRB2: Multimodal RewardBench 2.* 2025. https://arxiv.org/abs/2512.16899

**Competitor source (audited 2026-10-20)**

36. Mem0 — https://github.com/mem0ai/mem0 (Apache-2.0)
37. Graphiti — https://github.com/getzep/graphiti (Apache-2.0)
38. Letta — https://github.com/letta-ai/letta (Apache-2.0)
39. Langfuse — https://github.com/langfuse/langfuse (MIT core)
40. Argilla — https://github.com/argilla-io/argilla (Apache-2.0)

**Security**

29. Torres et al. *When Agents Remember Too Much: Memory Poisoning Attacks on LLM Agents.* 2026. https://arxiv.org/abs/2607.06595
30. *Hidden prompts can plant false memories in AI agents.* TechXplore, 2026. https://techxplore.com/news/2026-07-hidden-prompts-false-memories-ai.html
31. *Agent memory poisoning (OWASP ASI06 overview).* https://tessary.ai/answers/agent-memory/what-is-agent-memory-poisoning

**Competitors**

32. Langfuse — https://langfuse.com/ · annotation queues: https://get.langfuse.com/docs/evaluation/evaluation-methods/annotation-queues
33. LangSmith / Braintrust / Phoenix comparison — https://dev.to/gabrielanhaia/langfuse-vs-langsmith-vs-phoenix-vs-braintrust-the-honest-2026-comparison-253p
34. Argilla — https://argilla.io · Distilabel — https://distilabel.argilla.io/
35. Humanloop acquisition and shutdown — https://humanloop.com · https://seedtable.com/exits/humanloop

---

*Next: `TECH-DESIGN.md` for the package layout, API, algorithms, security model, evaluation protocol,
POC results, and the gap register.*

### 3.6.31 The pack size was the questions, and removing an item is not a subtraction

The previous section left one number standing above zero: questions whose pack held a single rule outscored
questions whose pack held two by **+4.03pp [+0.76, +6.62]**, recorded as a lead because retrieval assigns
pack size and the singleton questions are harder. Settling it needed an arm that assigns pack size. The arm
existed — R25 had built `full-one` as a dose control, the same retrieval cut to its first item on every
question — so the test cost nothing but a reading.

**It reverses.** On the same 1,534 dev questions, `full-one` against `full` is **−0.33pp [−1.65, +1.25]**
clustered by database, 42 gained against 47 lost. The +3.13pp on that split was a difference between two
populations that a threshold created, and the difference is entirely in the break rate:

| pack | questions | repaired of repairable | broken of breakable |
|---|---|---|---|
| one rule | 401 | 18 of 189 (9.5%) | **9 of 212 (4.2%)** |
| two rules | 1,133 | 42 of 468 (9.0%) | **52 of 665 (7.8%)** |

A question the store has one relevant thing to say about is a question where a note of either length is
worth the same and costs less. Handing the pair population the singleton population's pack size does not
hand it the singleton population's break rate.

**The finding that outlives the sign is that the pack is not additive.** The arms differ by one rule, so the
contrast decomposes into four cells, and two of them point the other way:

| the question was… | pair right | pair wrong | |
|---|---|---|---|
| one the bare model missed | 23 | 15 | the second rule repairs 23, and prevents 15 the single rule would have repaired |
| one the bare model answered | 24 | 27 | it prevents 24 breaks, and causes 27 |

The second rule's own record is 23 repairs against 27 breaks — **0.85 per break**, a net harm, which is
precisely what the observational contrast appeared to license removing. It also prevents 15 repairs and 24
breaks, because the first rule answers differently when it is alone. The four cells sum to the measured −5
questions, and that identity is a unit test rather than a claim. **An item's effect is a function of the
items beside it**, so no budget, top-k or density threshold can be tuned by asking how many items fit — and
the exchange rate agrees from its own side: the pair clears **0.737** of the bare model's 1.335 hurdle, the
single rule clears **0.672**.

**The same cells on a second store, and the fold that looked decided.** The decomposition was re-measured on
a fresh store draw of the same split — **−0.07pp [−1.34, +1.20]**, 38 gained against 39 lost — and every
qualitative fact repeats: the second item is a net harm again (20 repairs against 23 breaks, 0.87 against
0.85), and one rule again clears less of the hurdle than the pair (0.708 against 0.721). The split is seeded,
so fold *k* holds the same questions in both draws, which makes the per-fold table a paired measurement:

| fold | questions | first draw | second draw | intervals span zero |
|---|---|---|---|---|
| 0 | 307 | 0 | −2 | both |
| 1 | 307 | −4 | −1 | both |
| 2 | 307 | +4 | +5 | both |
| 3 | 307 | **−5** [−2.55, −0.66] | −1 [−2.93, +2.06] | first **no**, second yes |
| 4 | 306 | 0 | −2 | both |

Three of five folds keep their sign. **The one row that looked decided — the only interval in either draw
that excludes zero — covers zero on the second store**, and the fold that is positive twice spans zero both
times. So no fold in either draw produces an effect distinguishable from noise, and a quantity with no
decidable fold has nothing to calibrate against. That is the form of the argument the count lever needed: not
"the folds disagree", but "none of them decides".

**What this does to the product claim.** Both levers R35 left open were designs. The item count is now
measured and it does not pay. The grain at which memory is written is the only one left, and this section is
the argument for taking it seriously: if removing an item changes what the remaining item does, then what
matters is what an item *is*, not how many of them a prompt can hold.

### 3.6.32 The grain is a term with a referent, and the corpus decides whether it can be used

The previous section ends on the only lever it left standing: if removing an item changes what the remaining
item does, then what matters is what an item **is**. R37 changes exactly that and nothing else. The store holds
`{term, statement}` pairs instead of sentences of advice, built from the same corrections by the same client
under a fourth distillation form, rendered at the same budget in the same position.

**Why the object should matter, in a number the record already had.** BIRD attaches a curated definition to most
dev questions — 142 characters, mean — and removing it costs **17.01pp** on the dev split, paired, clustered
(§3.6.7). Our rule pack on the same split is worth **−0.59pp**. The same slot, the same questions, two objects
worth thirty times different amounts, and the gap cannot be authorship: the pack was written by a model that had
seen the very corrections the definition would summarise.

The difference is that a definition has a **referent**. Advice about how to build a query is applied wherever it
is read, because a reader has no way to check it against the question in front of them; a definition names a
thing, so it can only be shown where that name occurs. R37 encodes that as two predicates rather than as a style
instruction: `admitLexicon` refuses a learned entry whose term does not occur in the question that taught it, and
`lexiconPackOf` renders an entry only on a held-out question containing its term, matched on word boundaries with
an optional plural and never as a substring — `rate` cannot be licensed by `separate`.

**The arm is licensed and almost never renderable.**

| | value |
|---|---|
| corrections distilled, entries written | 547, **179** (0.33 per correction) |
| distinct terms among the 179 | **13** |
| held-out questions the block rendered on | **132 of 1,534 (8.6%)** |
| those reached by the two commonest terms (`cards`, `drivers`) | 107 of 132 |
| rendered lines whose term was re-found in their own question | **132 of 132**, 0 unlicensed |
| `full-lexicon` − `full`, clustered | **−0.59pp [−2.09, +0.91]**, 65 / 74 |
| `full-lexicon` − `none`, clustered | **+0.13pp [−0.59, +0.85]**, 17 / 15 |
| exchange rate across the split / on the 132 reached | 0.854 / **1.176** (5 repairs, 4 breaks) |

**The registered outcome is that this is not a test of the grain.** The file fixed a 25% reach in advance and
said that failing it makes the round inconclusive *by feasibility* rather than a refutation, so that a distiller
that produced nothing retrievable could not later be read as evidence about the object. It failed by two thirds
of the split, and the cause is arithmetic about the corpus rather than about the mechanism: a definition is
reusable only where the corpus reuses a phrase. 179 entries met 13 repeated terms, and **127 of the 132 covered
questions already carried a curated definition from the benchmark itself** — so where the arm could act at all,
it was a second copy of a hint the model already had. Its own record on those 132 questions is 5 repairs and 4
breaks, which resolves nothing.

**What it closes, and what it leaves.** Every earlier round varied what a memory *says*; this one varies what it
**is**, and the answer is that the object cannot be exercised on this corpus. The product statement becomes
narrower and more useful than "distilled memory does not pay": **a distilled memory pays only where the same
words come back.** Two quantities bound any further attempt, and only one of them is ours to move — the
distiller's yield of 0.33 entries per correction could rise by learning from every correction instead of 280
sampled questions, while the corpus's phrase reuse of 13 terms per 179 entries cannot move at all, because
independently written questions share no terms by design.

**A note on how the reading is published, because it is part of the result.** One arm has two legitimate
denominators: the split, which is comparable to the hurdle R21 fixed and to the rates R36 measured on two rule
arms, and the 132 questions the block reached, which is the only place a *rate* is about the grain rather than
about coverage. Both are committed in `poc-lexicon.json` and recomputed by `pnpm eval:lexicon` with no model
call. The first version of that reading carried the split's numbers under the name `onCovered`, which is the
defect `AUDIT` §34.9 opens with: a correct computation about the wrong population, invisible to anyone reading
the arithmetic and obvious to anyone reading the name.

### 3.6.33 The ceiling is in the corpus's vocabulary, and it is measurable without a model

§3.6.32 ended on a reach of 8.6% and an explanation that was a claim about corpora in general. R38 turns
that claim into a measurement, and the measurement corrects it.

**The counterfactual was already in the data.** BIRD ships an `evidence` block on 90.35% of its dev
questions, and the block is not a note — it is a mapping from a phrase the question uses to the database
vocabulary that phrase denotes:

```
  Eligible free rate for K-12 = `Free Meal Count (K-12)` / `Enrollment (K-12)`
  driver reference name refers to driverRef
```

Those are the definitions a definitional memory would have to learn, written down by the corpus's authors.
Read as key–value pairs (three shapes cover 91.3% of the blocks), they give 1,559 distinct keys, and
ranking them by the questions they reach answers the question a single reach number cannot: **was the arm's
8.6% the corpus's ceiling, or was it how the store was built?**

**Ranked raw, the frontier is reached in two keys, and both are English.** `list` and `name` each cross a
quarter of the split; each is annotated exactly once in 1,534 questions; each occurs in hundreds. A store
built from such keys measures the frequency of the language, not the reach of a definition. The separator
is the corpus's own judgement — how often a key is annotated, over how often its questions mention it — and
applying it produces the round's finding:

| keys by the number of questions that mention them | mean density |
|---|---|
| three or fewer | **0.967** |
| fifty or more | **0.077** |

**A phrase the corpus mentions once is annotated almost every time; a phrase it mentions fifty times is
annotated one time in thirteen.** The corpus defines what it says once and leaves undefined what it says
often, which is the exact inverse of the shape a definitional memory needs — and it explains every negative
in this programme without appealing to wording, ordering, filtering, or distillation.

**Both halves of §3.6.32's conclusion now have numbers, and one of them changes.** The ceiling is real:
holding every key the corpus treats as vocabulary leaves **34.1%** of the split unreached at density 0.5 and
**47.7%** at density 1.0, so no store of definable terms can render on half of this corpus. But the arm is
exonerated: at its own 13 terms the frontier is **241 questions** against its licensed **132** — a factor of
1.83, inside the band three thresholds produce (241 / 148 / 78). The store was not built badly; the frontier
is simply low.

**What a reader should take from the round is the instrument rather than the verdict.** Three things cost no
model call and transfer to any store with keys: a reach curve as a function of store size, so a single reach
number can be attributed rather than merely reported; a density separator computed from the corpus's own
annotations, which distinguishes a term from a word without a stopword list; and a two-column agreement check
between what a store licenses and what a renderer serves, which caught two scope errors in this reading
before either became a paragraph.


### 3.6.34 The disagreement was a sample size, and the arithmetic is public

For its whole history this project has quoted a memory effect that ranged from **+8pp to −9.26pp** across
runs of the same comparison, and it has treated that range as a fact about the mechanism — sometimes as
instability, sometimes as a corpus dependence. R39 checks the other explanation, which nobody had checked:
that the numbers disagree because none of the designs could see the effect they were looking for.

**The unit was wrong, and the unit was the whole obstacle.** The project's power audit read one row per
artefact. But a claim in this record is almost never an artefact — it is an **arm** inside one: `values` at
+1.17pp, `linked` at −9.26pp, `full-one` at −0.20pp, `full-lexicon` at −0.59pp. The item had been carried
since R30 as a schema question, *is an arm an artefact?*, and the answer is that an arm is a column of a run:
it inherits every validity gate and contributes only the number of questions that changed hands. **98 arm
rows** over 20 artefacts, three columns of arithmetic, no model call.

| reading | what it says |
|---|---|
| rows decided by their own sample | **18 of 98** |
| smallest decided row | **4.57pp** |
| median floor, 350 questions | **4.38pp** over 75 rows |
| median floor, 1,534 questions | **2.07pp** over 22 rows |
| median floor, 7,000 questions | **0.82pp** |
| `full − none` | **20 runs: 18 negative, 2 positive, 1 decided, 6 inside a 95% interval** |
| its median magnitude | **2.86pp** at 350 → **0.33pp** at 1,534 |

**Two conclusions, and the second is the one that changes how the product should be described.** First: no
effect smaller than 4.5pp has ever been decided in this record, and the effects the product cares about are
between 0.1 and 0.7pp. Second: the memory contrast's magnitude **falls by a factor of nine when the sample
grows 4.4×** — the signature of a pilot that exaggerated, not of a mechanism whose sign wanders. The one
contrast that grows with the sample is `linked`, schema pruning, **7.71pp → 9.26pp**, decided at both sizes;
a real effect survives a larger sample and this instrument can see one when it exists.

**The price list is the practical artefact.** Every undecided row is priced — the questions it would take to
settle an effect of the size it found — and the numbers run from **352** to **1,457,294**. That converts
"underpowered" from an adjective into a decision: an effect of 0.07pp on 1,534 questions is not something
this project can decide, and re-running it is not a plan.

**What a reader should take, and what they should not.** They should take the instrument: `√(z²·d/n)` beside
every delta, the two baselines a channel can have (+1.17pp against no memory and +0.85pp against the full
pack are both true), and a replication count that refuses to call one decided run a replication. They should
not take this as evidence that memory is worthless — **80 undecided rows are 80 questions this record cannot
answer, not 80 answers of zero.** The correct statement is narrower and more useful: on this corpus, at these
sizes, the mechanism's effect is below what the instrument resolves, and the only reading that is both
well-powered and inside a 95% interval is **−0.71pp on 7,000 out-of-sample questions**.

### 3.6.35 The generality claim, metered: 1,766 lines of scenario, and zero in the library

Every iteration of this project has asserted that its measurement apparatus is scenario-agnostic — that
the gates, the paired statistics and the artefact schema know nothing about SQL, that `core` is clean, and
that the text-to-SQL surface is a bounded set of modules. The assertion was made in a paragraph, measured
once by hand, and never recomputed. R40 makes it a number that a build enforces.

**The split.** Six modules and one function became `@agentix-e/microglia-sql`: execution, the statement
guard, the query differ, schema linking, M-Schema rendering and value sampling, plus the canonical row
form that decides what "the same rows" means. The cut is one question — *does a signature mention a
database?* — and three modules that answer yes stayed, each with the dependency that keeps them out:
the corpus loader reads the artefact schema, the rule binder needs a knowledge representation, and the
execution signature is a measurement signal.

| layer | production modules | lines | coupled |
|---|---|---|---|
| `core` | 37 | 6,821 | **0** |
| `protocol` | 2 | 1,215 | **0** |
| `sql` | 7 | 1,766 | 5 |
| `eval` | 76 | 24,799 | 12, each with a reason |
| `browser` | 2 | 280 | 0 |
| `node` | 6 | 1,282 | 0 |

**Why this is a product statement rather than a refactor.** The library's pitch is that a host can embed
it without inheriting one benchmark. That pitch is falsifiable, and it was falsified once already in the
other direction: `AUDIT` §136 found the second scenario had written three gates beside the protocol instead
of using its thirty-nine. The remedy was structural, and structure only counts when it is enforced. Three
gates now are: a module that names a database and is neither in the adapter nor in the deferral table
fails the build; an import that points up the layer graph fails the build; and `core` naming a scenario
fails the build. **A thirteenth coupled module cannot arrive silently**, which is the property a claim
needs if it is to survive its own repository.

**The measurement discipline that made it possible.** Counting scenario words in a module requires knowing
what is code and what is prose, and the first attempt got it wrong in the direction that flatters a false
positive: a regular expression containing quote characters opened a string the scanner never closed, so a
general module was reported as coupled. The second failure was not in the scanner at all — under load, the
statement guard's deadline expired while its child process was still loading SQLite, so an answer was
recorded as a timeout. Neither defect touched a published number, and both were found because the round
did not accept "the tests still pass" as evidence that a move was correct.

### 3.6.36 A second scenario graded the apparatus, and then reported an arm with no memory in it

**The claim this section tests is the one §3.6.35 measured but did not exercise.** A clean layer graph says
the apparatus carries no SQL; it does not say the apparatus *works* on anything else. The transfer family
is the part a sceptic would name — four gates that ask whether a rule that repaired its own case repairs
another — and every one of them had only ever run on text-to-SQL. R41 ran the arm that makes them fire on a
second benchmark: learn from τ²-retail, answer τ²-airline, score the same episodes with no store.

**Three of the four ported, and the fourth failed the way it was predicted to fail.**

| gate | reading | verdict |
|---|---|---|
| `V15-transfer-reconciles` | 200 episodes: 72 informative, 128 already repaired by the retry, 0 unmeasured | pass |
| `V33-transfer-ledger` | 200 of 200 pairs carried, one row per episode | pass |
| `V17-transfer-net-reported` | −5.00pp net from its own counts (12 repaired, 22 broken) | pass |
| `V16-transfer-resolvable` | 72 informative episodes against a floor of a hundred | **fail, as registered** |

That is the apparatus claim, and it now rests on a scenario it was not written for. The paired comparison
that came with it fails at −10.00pp (p = 0.1797, n = 50), and the resolution gate says why in one line: fifty
tasks resolve 16.81pp, so the pair cannot separate a ten-point effect from zero. None of that is a result
about the memory, and the artefact says so rather than letting a reader infer it from a missing bar — there
is no published `pass^4` for τ²-airline, so the leaderboard gate is omitted and the comparison it supports
is the paired one.

**And then the run reported its own emptiness.** `V1-pack-not-empty` read **0.00 rules per question**: the
store held no knowledge, every recall returned nothing, and the arm labelled memory was the control arm
with an HTTP façade in front of it. The cause was one string. τ²'s Python half is a litellm caller and
names its model `deepseek/deepseek-chat`; the TypeScript client that distils the corrections read the same
variable and posted that name to an endpoint that serves `deepseek-chat`, which refuses the prefixed form
thirty-two times. The client did not count those refusals as failed prompts, because its counter moved only
after four retries had been spent — so it reported *thirty-two prompts, zero failures* while storing
nothing.

**The instructive part is not the bug; it is which gates stayed quiet.** Two gates read exactly the numbers
that would have explained the empty store — the distiller's failure count and the client's call tally — and
both were **absent** from the artefact, because the driver computed them and wrote neither. A third,
`V44-domain-accounted`, is a blocking gate that reconciles the store's ledger, and it **passed**, because
its inequality is satisfied when there is nothing to reconcile. A reader of that pair saw eleven gates, one
failure, and a story about a memory that did not help; the truth was a memory that was never there.

**What changed as a result, and it is a product change rather than a benchmark one.** A model name is a
boundary and is now translated where the endpoint is known, with both strings recorded. A prompt that was
sent and refused is a failed prompt. A composition that was documented as a fallback now has one — the
host's, conditional on the failure being this event's rather than the run's — and a run-ending failure stops
the run at distillation instead of emptying a store quietly. The driver keeps the report it used to
discard, so `V32` and `V8` fire. And the ledger gate requires a population, because an aggregate check over
nothing is the one failure mode a gate cannot report about itself.

#### 3.6.37 What a benchmark cannot be asked, stated as a number

**A bar and a population.** The τ² lane's registered bar for the paired comparison is 5pp. Two numbers
decide whether that bar is reachable, and until now the record published only one of them: how many
paired tasks a 5pp difference requires, and how many tasks the scenario actually has. The first was in
every artefact (`tasksForFivePp`); the second was in nobody's, because the run is scored on a *split*
and a split of fifty looks the same whether it was drawn from fifty tasks or a thousand.

**They do not meet.** At the discordance the τ² pairs have observed — about a fifth of tasks — a 5pp
interval takes **277** paired tasks and a 5pp *detectable difference* at 80% power takes **566**. τ²-retail's
file carries **114** tasks and τ²-airline's **50** (§17.83 counts them; this table's first printing said 115,
which is upstream's advertised size for the retail split rather than the number of tasks in it). At every task
each scenario holds, the floor is:

| scenario | tasks | smallest 95% interval | smallest 80%-power difference |
|---|---|---|---|
| τ²-airline | 50 | 11.76pp | 16.81pp |
| τ²-retail | 114 | 7.79pp | 11.13pp |

So no dispatch of this lane, on either scenario, can decide a 5pp effect — not because the sample was
drawn badly, but because the population it is drawn from is smaller than the question. "R41 was
underpowered" invites another dispatch; "no split of τ²-retail can separate 11pp from zero" does not.

**What the lane does about it.** It publishes the ceiling beside the requirement: the arms record how
many tasks each scenario holds, and the pair reports the smallest difference the whole scenario could
decide, with both the interval and the power-graded statistic, because they differ by a factor of 1.43
and a lane that quotes one while grading the other reports a 12pp half-width against a 17pp bar. What
it does *not* do is move the bar quietly. A bar chosen after seeing the supply is a bar chosen to be
met; the honest sequence is to state the reachable bar in the next registration, before the next
measurement, and to say that the τ² transfer claim is a direction rather than a verdict at any sample
this benchmark affords.

**The general form.** A benchmark's size is part of the content of any claim made on it. Where the
population is fixed by the corpus rather than by the dispatch, "underpowered" describes the *claim*, not
the run — and a record that cannot tell those two apart will keep paying for dispatches that cannot
answer the question they were bought for.

#### 3.6.38 Delivery and effect are two different claims

**A number that cannot be read alone.** The τ² arm published `pass^4` 0.44 against the reference's 0.40 —
a four-point lead. It also published `0.00 rules/question`: the agent received no memory on any of its two
hundred requests, because a store of fourteen items had been built under a domain key the recall path never
asks in and the learner had been able to read only the seven failures of thirty-two that named their tool
calls. The lead is real and means nothing: two arms that both received nothing differ by luck.

That is the distinction this project's gates were built for and had not yet enforced at the top: **delivery
is a claim about the prompt, and effect is a claim about the reward.** A reader who sees only the reward
cannot tell a mechanism that does not transfer from a mechanism that never arrived, and the second is the
more likely explanation in any system whose plumbing is new.

**Three zeros, one sentence.** `0.00 rules per question` is produced by four different defects in four
different layers:

| what happened | where the defect is | the sentence that says so |
|---|---|---|
| the agent never called recall | the agent or its configuration | "…and the agent made no recall request" |
| the store held nothing active | the distiller's confidence or a contradiction | "…from a store of 14 (0 active, 0 in scope)" |
| the items are stored under a key nobody asks in | the scope written at distillation | "…from a store of 14 (14 active, 0 in scope)" |
| the façade dropped what the store offered | the recall endpoint | "0 of 200 request(s) carried an item…" |

The arm now records the census behind the rate and the gate prints it, because a gate that fires with a
rate alone sends its reader to the wrong layer — which is precisely what happened for two rounds.

**Both rubrics, or two thirds of the lessons are lost.** τ²'s domains disagree about how to state a success
criterion: one names the calls, the other states what must be true at the end. A learner that reads only
the first discards 78% of its failures, and the gate that would notice is graded against a population the
learner itself defines — so the loss looks like a property of the corpus. The correction now carries either
form, and the count of failures that taught nothing is a separate number in the record.

**What this costs the SOTA claim.** Two rounds have gone into the instrument, and the mechanism has still
not been measured with a pack in the prompt. The honest summary is that the τ² lane's number is a *delivery
reading* until R43 lands: 0.44 vs 0.40 on 50 paired tasks, p = 0.6875, minimum detectable 13.73pp. A
four-point difference at that resolution is not evidence for or against the memory, and publishing it as a
ranking would be the same mistake as publishing a rate without its population.

#### 3.6.39 What the corpus grades, counted: every τ² number in this paper sits on it

**The claim this section defends is narrow, and it is about everybody's numbers rather than ours.** A
benchmark delta is a difference in a *product of chosen components*, and the corpus says which components
those are. For τ² at the pinned ref the answer is exact: no task in `retail` or `airline` declares
`reward_basis`, the default is `[DB, COMMUNICATE]`, and the reward is the product of exactly the components
named in the basis. So an episode is graded on a DB hash — compared against a target built by *replaying*
the reference trajectory onto a fresh environment — times a substring match on the facts the agent had to
say. Nothing else. The reference trajectory itself is not graded as a trajectory, because `ACTION` is not
in the basis, and the prose rubric is not graded at all, because `NL_ASSERTION` is not either.

**Counted, per scenario, at v0.2.0** (`§17.83`; the step runs before either arm in every L4 dispatch):

| corpus | tasks | names calls | states prose | both | states neither | graded on the path | graded on the prose |
|---|---|---|---|---|---|---|---|
| τ²-retail | 114 | 112 (98.2%) | 8 (7.0%) | 8 | 2 (1.8%) | 0 | 0 |
| τ²-airline | 50 | 43 (86.0%) | 50 (100%) | 43 | 0 | 0 | 0 |

**Three things follow, and the third is the one this paper needed.**

*First, a memory's effect on τ² is an effect on end states.* That is not a limitation of the memory; it is
what the benchmark asks. It does constrain what a delta can be attributed to: no memory can gain a point on
these two scenarios by making an agent *talk* better, unless the fact it improved was in `communicate_info`
— which 38 of 114 retail tasks and 6 of 50 airline tasks state.

*Second, the prose is commentary.* Fifty-eight tasks carry a natural-language rubric that no default grade
reads. A system that distils lessons from that prose is learning from a description of a graded outcome by
someone who was not the grader — admissible, because the store's job is to make the next episode go better,
but never evidence that the memory learned the reward. We do exactly this for 7 of 164 tasks — the airline
tasks that state prose and name no calls — and saying so is cheaper than having it inferred.

*Third, the corpus bounds our own excuses.* The one number in this lane's history that looked like a corpus
problem — 25 of 32 training failures teaching nothing — is an order of magnitude beyond what the corpus can
supply (2 of 114 tasks state neither form). It was an arithmetic defect in the driver (§34.17). Publishing
the census is what makes that distinction checkable: with the table above in the same evidence bundle as the
delta, a claim that the labels were the obstacle is contradicted by the artefact next to it.

**Which is the same discipline Appendix J applies to power, applied to labels.** There, the column no system
publishes is what its own sample could resolve; here, it is what its own labels can grade. Both are cheap to
compute, both are unflattering in the general case, and both are the difference between a number a reader can
audit and a number a reader has to trust. Every τ² number in this paper sits on top of the two rows above,
and until this round this record had not counted them.

#### 3.6.40 A memory that learned every failure and delivered nothing: three layers of one null

**The reading, stated first.** R43's memory arm scored **0.38** against the reference arm's **0.42** on
τ²-airline `pass^4` (−4.00pp, 95% interval [−18, +10], p = 0.7905 over 50 paired tasks, 8 lost and 6
gained), while its store held 24 items, none of them active, against **1,518 recall requests and zero
served**. The instrument it improved is the only reason those two sentences can be written together.

**What the round did fix is real and is measurable.** `learning.unanswered` went **25 → 0** and
`V32-fold-learning-intact` passed for the first time in this lane: every failed training task produced a
correction, and the distiller answered all twelve events without a failure. That closes the reader defect
§3.6.36 recorded and it closes the arithmetic defect §34.17 records — the "25 of 32 taught nothing" figure
was the driver counting *passes* as gaps, not a corpus with nothing to say, and the corpus census (§17.83)
bounds any such claim at 2 of 114 tasks.

**The delivery defect did not close; it moved one layer in.** R41 had no store. R42 had a store keyed by the
model's spelling. R43 has a store keyed by the host's, filled with 24 items distilled from every failure it
could read, and **nothing in it is `active`** — so the recall path can see nothing, the façade correctly
returns nothing, and the arm called memory is the control arm with an HTTP façade in front of it for the
third round running.

**Which is the finding this paper should carry, and it is uncomfortable.** A system reporting +4.00pp from a
memory that never delivered a single rule is indistinguishable on a leaderboard from one reporting +4.00pp
from a memory that did — and this record has now published the first kind twice, once at +4.00pp (R42) and
once at −4.00pp (R43), both with an empty pack. The instruments that separate them are cheap and nobody
publishes them: `V1`'s population, the store's statuses, the recall tally. They are in the artefact because
a null with a cause is a result and a null without one is an anecdote.

**What the round refuses to do is pick the repair before the reason.** `candidate` is what three decisions in
`decideStatus` write — `needs-corroboration` for prose without a second task, `insufficient-evidence` for
confidence, `insufficient-evidence` again for support — so the round's deliverable is a histogram of
`statusReason` and its registration says so in advance (`prereg/R44-admission.md`). One candidate mechanism,
that the driver's manufactured completion reads as a trivial edit to the capture layer, was excluded by a
three-condition measurement before the dispatch and the test is committed so it cannot be re-asserted.

**The methodological point, which is the paper's actual product.** R43's registration contained a refutation
branch — *"if the store is 32+ items but `store.active` is 0, the defect is confidence and contradiction, not
the key"* — and that branch is the one that fired. A round that can be refuted in advance is a round whose
reading can be trusted; a round that cannot is a narrative. The pre-registered branch, not the delta, is what
moved this project from "the memory does not help" to "the memory has not arrived, and here is the layer".

#### 3.6.41 The reason had one name and two causes, and the corpus settled it for free

R44 delivered what it was registered to deliver: the store could name the decision that held every
item. `store.reasons` was `insufficient-evidence=19` on 19 stored items, with zero corroboration holds
and zero contradiction holds, beside `0 active`, `0 servable` and `1,427` recall requests of which `0`
were served. `V1` printed its population at last, `V32` stayed at 0/32, `V5` failed at 19.41pp, and
the bar did not move. Five of six predictions held. The sixth — that the learning half is unchanged —
held in shape but not in count: 10 corrections rather than 12, because a live model passed twenty-two
of thirty-two training tasks this time.

**The number this paper will not quote as a result.** `l4-paired` read +12.00pp (p = 0.1460, n = 50),
and the memory arm's `pass^4` read 0.52 against the reference arm's 0.40. R43 read −4.00pp and 0.38 /
0.42. Both rounds served **zero** items. Two samples of the same untreated condition therefore moved
the "effect" by 16pp and the memory arm's score by 14pp, against a minimum detectable difference of
19.41pp. A field that publishes a score and nothing about whether its treatment arrived cannot
distinguish these two rounds; a record that prints `recall.served` can. This is the whole argument for
the delivery column, stated as an arithmetic fact rather than a methodological preference.

**The reason had two causes, and the cheaper one was found without a dispatch.** `insufficient-evidence`
is written when `confidence < 0.6` **or** `support < 0.8`; the histogram cannot tell which. The
decision was reproduced offline against the real τ² retail corpus — the same 328,166 bytes the label
census fingerprinted — through the real `diffJson` → `trustFor` → `scoreKnowledge` → `decideStatus`
chain, with no model call. The driver states a failed episode as reference call *names* and the
correction as those names *with their arguments*; `editDistance` divides the number of changes by the
leaves on **both** sides, so a tool with more arguments produces a *smaller* trust. Over the 32-task
learn split: `trust` 0.50–0.90, `confidence` 0.27–0.62, and **31 of 32 items held as candidates**.
The R43 guard that excluded this hypothesis used one action with empty arguments; it measured a shape
the corpus does not contain. The user's standing suspicion — that what is remembered and how it is
used, not how much of it exists, produces the negative effect — is now a measured mechanism: the
memory was not wrong, its evidence was priced by a tool's arity.

**Why it is confidence and not support.** `createLlmInterpreter` writes `trust` into both the item's
`trust` and its `evidence.weight`, and `scoreKnowledge` adds `weight × logit(trust)`; the same number
enters twice, so the penalty is quadratic. `support` clears 0.8 at `trust = 0.8`, but `confidence`
there is 0.4806; activation needs `trust = 0.89`. A five-condition ablation on the same 32 tasks
settles the repair: lowering `activationThreshold` to 0.45 admits 17 of 32 (weakening the gate),
lowering `minSupport` to 0.5 admits 1 of 32 (no change), raising `singleObservationTrust` admits 1 of
32 (no change), and treating a gold-verified correction as a full replacement admits 32 of 32 with no
threshold touched. The pre-registered refutation branch pointed at `scoreKnowledge`'s weights; the
measurement moves the repair one layer upstream to its **input**.

**What the field says, and why it agrees.** Xiong et al. ([arXiv:2505.16067](https://arxiv.org/abs/2505.16067),
ACL 2026) name `experience-following` and its two failure modes — error propagation and misaligned
experience replay — and measure a ~10pp absolute gain from selective addition and deletion over naive
memory growth. IBM's own ALTK-Evolve report supplies the competitor's version of the same fact: on
τ²-airline, 101 lossless guidelines score **40.0%** Pass^4 while the 14-rule `sup3` core scores
**45.0%** — more memory, less reliability. Yu et al. ([arXiv:2608.10502](https://arxiv.org/abs/2608.10502))
measure 85.3% recovery with dependency-guided selective repair against 77.3% for an LLM-judge. Three
independent programmes converge on the same design rule: **admission quality, not memory volume**.
R45 wires that rule through the architecture's existing `editSemantics` hook, TDD-first, with an
item-level admission census, and reverts on the reading if a served pack costs accuracy.

**What remains a claim about method, not rank.** The SOTA is still IBM's unverified 82.0 on airline;
microglia is fifth of six named entries, and all four of its published arm scores come from a
condition in which nothing was served. The honest standing claim after R44 is narrower than after R43
and better founded: the lane can learn from every failure it can read, it can now say *why* it admits
nothing, and it can reproduce that reason offline before paying for a dispatch. That is not a
leaderboard position. It is the only column in which the ordering is not in dispute.

#### 3.6.42 The negative effect has two levers, and three competitors now agree on the first

**The standing suspicion, restated.** The user has held from the beginning that
what is remembered and *how it is used*, rather than how much of it exists,
produces the negative effect. R44 made the first half measurable: the memory was
not wrong, its evidence was priced by a tool's arity. Two 2026 papers read while
R45 ran make the second half explicit and give the first an independent
corroboration. MemAdapter
([arXiv:2610.05162](https://arxiv.org/abs/2610.05162)) states that objective and
correct memories can still induce sycophancy, and that the same memory warrants
different influence in different contexts; filtering "bad" memories at pipeline
stages therefore cannot repair the harm. Its implementation answers with three
use-time stages — counterfactual induction, context-aware reflection,
evidence-based generation — and retains exactly two ablations on frozen inputs.
That is a *use policy*, not an admission rule.

**A third vote for the admission rule.** MemGuard
([arXiv:2608.21867](https://arxiv.org/abs/2608.21867)) names the same two
failure modes this project keeps finding — unreliable admission and memory drift
— and its distinguishing move is to treat the verifier's output as persistent
lifecycle metadata reused at retrieval, conflict resolution, summarisation and
archival. Its `governance.py:205` permits a cluster to be collapsed into a
reusable summary only when it spans at least two distinct source tasks.
Together with ALTK-Evolve's `support` (distinct source tasks, `core_support = 3`)
and IBM's own 14-rule `sup3` core at 45.0% against 101 lossless rules at 40.0%,
**three independent implementations** now make corroboration across distinct
source tasks the variable that decides what survives. R45 changed the *input* to
admission; the *rule* is still a per-item confidence/support pair. Keeping those
two levers separate in the record is what lets R46 ablate one without the other.

**What this round deliberately did not do.** It did not open R46, change a
threshold, add an arm, split a package, migrate a test runner, or dispatch a
second workflow while the first treated round was measuring. Every one of those
would move a number the dispatch is about to report, or create two
indistinguishable explanations of its readback. The scientific claim is deferred
to the artefact: `recall.served`, `meanPackIds` and `l4-paired` on run
`42131391874`, read before any new design is acted on.

#### 3.6.43 Delivered is not the same as used well

A competitor published the number everyone wants to copy: 82.0 Pass^4 on
τ²-bench airline, from learned guidelines, no fine-tuning, no human annotation.
The same report contains a less quotable number: on airline, 101 lossless rules
score 40.0 while 14 high-support rules score 45.0. **More memory made the agent
less reliable.** The gap between those two numbers is the product.

The first is not a replicable object. It comes from two unverified leaderboard
pull requests that disclose modified prompts, a different agent model, a train
split that the base split includes, and 20 airline tasks on which a single task
moves Pass^4 by five points. Its held-out counterpart is 70.0, not 82.0. No
ablation separates the learned rules from the prompt edits and the model change,
so reproducing it would tell us nothing about memory. We do not treat that as a
target; `COMPETITIVE` L.8 carries the argument in full.

The second number travels, because it is a mechanism. Four independent 2026
results now agree on where the harm lives. AECG calls one half `scope collapse`:
a procedure that was effective inside one coordination scope is reused at an
incompatible decision level, and removing scope preservation costs up to 16.89
points. Tether shows that a memory can be true when written and unsafe when
used. MemPABench reports that Mem0, MemOS and a simple RAG baseline do not beat
**no memory at all**. AMV-Guard shows that whether a memory is safe to act on
depends on the action about to be taken, not on the entry's apparent
reliability. The field has stopped asking how to store more and started asking
when a stored thing should be allowed to influence a decision.

Our own corpus says the same thing from the inside, and it says it before the
measurement is bought. The core already has the right rule: an item stamped with
a domain serves only that domain; only a *widened* item — one whose domain has
been generalised away — may travel. The τ² lane stamps every item with the learn
domain, which makes widening unreachable, and then points the recall filter at
the store's domain so that a cross-domain arm can deliver anything at all. On
the pinned 32-item retail set, all 32 items pass that filter, the default
relevance floor is zero, and three quarters of the (airline question, retail
rule) pairs share no content term with the question. That is not a claim that
memory is harmful; it is a measurement of **how it is being used**, taken on real
corpus bytes with the real kernel, before an 80-minute dispatch is spent.

Delivered was the hard part for four rounds. Used well is the harder one. R45's
artefact decides whether the first gap closed; the use-side arms registered in
`TECH-DESIGN` §17.89 decide the second. Until both are read, the standing claim
is about method: this lane can say whether a treatment arrived, can say how much
of what arrived was relevant to the question, and can count the population
before it pays for a result. That is not a leaderboard position. IBM's 82.0 is
still the SOTA, and microglia is still fifth of six named entries.

#### 3.6.44 The first pack arrived, and it taught us what we had not measured

**Delivered is now a fact.** Run `42131391874` (2026-11-06) was the first
dispatch in which the memory arm actually received a treatment. For four rounds
the symptom was the same — nothing was served — and the causes were different:
no store, then the wrong retrieval keys, then nothing active, then a store that
could name its own refusal but not explain it. The last of those was a
measurement defect, not a property of memory: a gold-verified correction was
priced by how many arguments the tool takes, and that price was written twice
into the evidence, so a confidence score multiplied it into a quadratic
penalty. Correcting the price, without touching a single threshold, admitted
all 21 items. The live artefact agrees with the offline reproduction to four
decimals: `0.9000 / 0.9000 / 0.6165`, `supportOnly 0`, `candidate 0`,
`1480 of 1480` requests served, `1.84 rules per question`. Six of six
registered predictions held. That is what a repair looks like when it is
measured before it is shipped.

**Delivered is not the same as used well.** The scenario learns in retail and
answers in airline. Twenty-one retail rules were injected into airline
questions on every request; none was widened, none was unscoped, and the default
relevance floor excludes nothing. An offline census on this project's own
corpus found that 75.88% of those cross-domain (question, rule) pairs share no
content term at all, against 20.77% within the domain. That is a structural
measurement, not an accuracy result — the real rules are written by a model and
are not available offline — but it is exactly the shape of the concern that
motivated this work: that what we remember, and how we use it, may be the source
of the harm.

**And the run still could not answer it.** `+6.00pp` on `[-6, +20]` at
`p=0.5488`, with a minimum detectable difference of 18.59pp, is a number this
lane cannot resolve. More importantly, the arm record counted *how many* rules
were served and the rewards that followed, but never *which* rules, or whether
any of them was about the question in front of the model. A passing `V1` and a
pack of unrelated rules are indistinguishable in that record. So this round
does not claim that memory helps or that memory hurts. It claims that we can
now say, from an artefact, whether the treatment arrived — and that we have
found the next field we failed to measure.

**The response is an instrument, not a lever.** `tau2-use-census.ts` records,
for each request, what was actually put in front of the agent and how much of it
is lexically reachable from the question, using the same coverage function the
pack builder already uses. It changes no scope, no threshold, no pack content,
and no gate. It is written test-first against the pinned corpus, with no mocks
and no model call; a hand-written assertion about word coverage was corrected
against the real kernel before the implementation was written. Every older
artefact simply reports "not measured" instead of a reassuring zero.

This is the discipline the whole project rests on: when a number is ambiguous,
first add the measurement that would disambiguate it, not the parameter that
would make it look better. The use-side arms — a domain-faithful calibration, a
widening-enabled store, a coverage-floored pack — stay closed until a dispatch
reports a census of the real distilled statements. A floor chosen from a proxy,
or chosen after seeing the effect, would be the same mistake in a new costume.

**Where we stand.** IBM's 82.0 is still the SOTA; microglia is still fifth of
six named entries, and its `+6.00pp` is not a ranking claim. The column we lead
— whether the treatment was delivered — reads `1480 served` for the first time.
That is progress in the ability to be honest, which is the only kind of
progress a benchmark cannot fake.

### 3.6.45 The measurement is written down before the measurement exists

There is a particular temptation that arrives with an ambiguous number. R45
delivered a real treatment and returned `+6.00pp` with an interval spanning
both sides of zero. One can explain that number in at least two ways: the lane
is too small to resolve the effect, or the pack that arrived was about a
different domain than the question it was served to. Both explanations fit the
artefact, because the artefact counted the size of each pack and never a single
statement inside it. The temptation is to pick the explanation that suggests
the most flattering next parameter — a coverage floor, a new threshold, a
wider scope — and then tune until the number moves.

The project's answer is to add the measurement that would disambiguate the two
explanations, and to write down what that measurement is allowed to say before
it is taken. R46's first dispatch therefore changes nothing about what the
agent is shown. It carries an observer: for every recall request, the driver
records the question and the rendered statements of the pack it served, and a
pure function reduces them to seven numbers. The dispatch inputs are R45's
verbatim, so the only difference between the two runs is the presence of a
reader.

What is registered in advance is precise enough to be wrong. The memory arm
must carry a census and the reference arm must not; the served population must
reconcile with R45's; the number of injected pairs must equal the sum of the
pack sizes; the share of zero-coverage pairs must exceed one half, the
direction an offline proxy measured on structural stand-ins; no widened item
may appear; and every validity gate R45 passed must pass again. The sign,
magnitude and significance of the paired accuracy delta are deliberately not
predicted. A run that reports a red conclusion on resolution is a run that did
its job — the lane is still too small at fifty paired tasks, and saying so is
cheaper than manufacturing a result.

Most importantly, the round refuses to choose the floor that the next arm will
use. That floor belongs to U3 and will be computed from the committed census of
real statements, then registered before its own dispatch. A threshold chosen
after seeing the effect is not a hypothesis; it is a curve fitted to one point.
The use-side arms stay closed until the census exists, and the older artefacts
report "not measured" rather than a reassuring zero.

**Where we stand.** IBM's 82.0 is still the SOTA; microglia is still fifth of
six named entries. The watcher on R45 has now returned its final line, and it
agrees with the record: three blocking gates, no effect certified, evidence
uploaded. The next run is an observation, not a claim. That is the discipline
that makes a later claim worth reading.

### 3.6.46 Not what we remembered, but how we used it

The suspicion that opened this line of work was that the trouble lay in what
was remembered and in how it was used. For several rounds the project could
only measure the first half. It counted active items, servable items, served
packs, and the mean number of rules per question. Then R45 finally delivered a
treatment — 1,480 of 1,480 recall requests carried an item — and the score
still refused to say anything decisive. The pack arrived; the benefit did not
resolve. That is the shape of a problem whose other half has not been measured.

While the observation run measures it, five independent 2026 sources make the
same distinction from outside. MemCalib grades each memory atom by the
influence it should have on an answer — ignore it, let it support locally, let
it control the conclusion — and finds that even the strongest frontier model
over-uses memory on more than half of all atoms. The Memory Curse experiments
hold the length of a prompt fixed and swap only its content, and cooperation
recovers: it is not how much memory is present, it is what that memory says.
CAMEL traces how a spurious association, once written, is retrieved again and
again and eventually generates the very evidence that reinforces it. The PFM
pathology finds the bottleneck before retrieval, in which key a fact was filed
under, and shows that a model reproduces a prompt's errors rather than washing
them clean. Controlled Memory Interference finds that lexical and dense
retrieval disrupt downstream use through different paths.

None of these is a leaderboard entry, and none is imported as a number this
project measured. What they supply is a vocabulary. The failure is not that a
store held a bad rule; it is that a rule about one thing was allowed to shape
an answer about another, with more influence than its evidence warranted. That
is a statement about the *use* of a memory, and it is measurable at the point
where the memory is put in front of the model — which is exactly where R46's
census sits. It records the question and the statements actually served, and
asks how many of those pairs share even one content term.

The discipline does not change with the new vocabulary. A coverage floor is a
content filter, and it will be computed from the census of real statements
after the run, then registered before the run that uses it. A rubric that can
grade influence per statement exists now in the literature, but adopting it
would put a model call and a labelled judgement inside the lane that is trying
to measure without them. So the rubric waits for the transcript work, and the
current round stays a pure, model-free observation. When a number is ambiguous,
first build the instrument that can disambiguate it; only then decide what to
change.

**Where we stand.** IBM's 82.0 is still the SOTA; microglia is still fifth of
six named entries. The census run is measuring on a head that this reading did
not touch. No accuracy claim is made from it. The question has narrowed from
"does memory help" to "which memory reached which question, and with what right
to speak" — a question an artefact can now answer.

### 3.6.47 The reading came back, and the instrument that produced it was too coarse to answer the next question

The as-is observation run has finished, and the number it was built to produce
is now in the artefact. Of 1,512 recall requests, all 1,512 carried a pack;
those packs placed 3,016 (question, statement) pairs in front of the model, and
1,175 of them — **0.3896** of the population — shared no content term with the
question they were meant to help answer. This is the first hard measurement, on
real distilled statements rather than on a structural proxy, of the use-side
half of the hypothesis that opened 3.6.46.

Six predictions were written down before the run. Five held. The one that did
not is worth more than the five that did: the registration predicted a
zero-coverage share above 0.5, extrapolated from an offline proxy that measured
0.7588 across domains and 0.2077 within one. The real statements read 0.3896.
A proxy is not the distilled statement, and a threshold carried over from a
proxy is a defect — the second time this project has measured that fact. The
direction survives and is now quantified: over a third of what the model was
shown was lexically unrelated to what it was asked. No refutation condition
fired, and the paired delta (`0.00pp`, `[-10, +10]`, `p = 1.0000`) does not
trigger the revert rule inherited from R45.

The same configuration had already produced a different answer. R45 measured
`+6.00pp` with 21 active items and 1,480 served requests; R46 measured
`0.00pp` with 14 active items and 1,512 served, and both of its arms scored
`pass^4 0.46`. Both deltas are non-significant, both have a minimum detectable
effect above 13 points, and the distiller is a model call, so the learning half
is not deterministic and the store population drifts between two identical
dispatches. Two runs of one configuration returning +6 and 0 are a reading of
the noise floor, not an accuracy claim about either.

| reading | R45 | R46 |
|---|---|---|
| active items | 21 | 14 |
| served requests | 1,480 | 1,512 |
| paired delta | `+6.00pp` | `0.00pp` |
| interval | `[-6, +20]` | `[-10, +10]` |
| p | 0.5488 | 1.0000 |
| MDE | 18.59pp | 13.73pp |

**The defect the reading exposed is about granularity, not accuracy.** The
design registered a *committed histogram* as the prerequisite for the coverage
floor that U3 will eventually apply. The run committed no histogram. The
instrument reduced the raw observations to seven scalars and discarded the
pairs, leaving a single coverage number, `zeroCoveragePairs`, in the artefact.
One scalar cannot determine what a non-zero `minCoverage` floor would do,
because the same scalar is compatible with many different pack-level
distributions. A real-kernel offline probe on the fingerprinted 32-task fixture
found two populations with the identical registered scalar whose retained pair
fractions at `minCoverage = 0.05` differ by 12.44 points (17.63% against
5.19%), and a post-floor served population spread over a 33.24-point interval.
The non-zero coverage mass sits in the left tail (p10 0.04, p50 0.069, p90
0.143), so a floor chosen by intuition would empty an unpredictable number of
packs and could fail the delivery gate by construction. This is the use-side
twin of the earlier defect: a threshold about to be applied to a population
nobody counted.

**The repair is additive and deliberately unglamorous.** `coverageHistogram`
now reduces the same facade observations to a committed population: a fixed,
finite, ascending ladder of coverage floors that includes zero; at each rung the
retained pairs, the packs that keep at least one statement and the packs a floor
would empty; the quantiles of the non-zero coverage values; and a separate count
of content-free questions, whose coverage is undefined rather than zero. It is
computed where the census is computed and projected to the gate layer by the
same path. The seven-field census is unchanged verbatim, and the new field is
optional, so R45, R46 and every older artefact read as *not measured* instead
of being silently assigned a zero population. No gate reads the histogram;
`packages/core`, the workflow, the driver and the pairing logic are untouched.
Seven failing tests were written before the implementation, including a
real-kernel regression proving that two populations with identical registered
fields commit different histograms. The full check exits 0 with 2,944 tests in
140 files and coverage 99.98 / 99.69 / 100 / 99.98.

The discipline is unchanged by having a better instrument. **No floor is
chosen here.** A floor is computed from a histogram committed by a real
dispatch and registered before the dispatch that uses it — never from a proxy,
never from an accuracy number, and never from `l4-paired`. The histogram must
first be read from a run that carries this instrument; that reading is the next
observation, not this one. U1, U2, U3 and the admission-rule arms stay closed.

**Where we stand.** IBM's 82.0 is still the SOTA; microglia is still fifth of
six named entries. A falsified prediction and a census repair move no
leaderboard row, and no accuracy claim is made from an observation round. The
question has narrowed once more — not only *which memory reached which
question*, but *with what coverage, and how many packs a given content filter
would leave standing*. That is now a question an artefact can answer, once a
run has committed one.

### 3.6.48 Measure the ladder before choosing a rung

The repair is shipped. A fixed, finite ladder of coverage floors now reduces
the same facade observations into a committed population: at each rung, how
many pairs survive, how many packs keep at least one statement, and how many
packs that rung would empty. It is additive and optional, so the seven-field
census is unchanged and every older artefact reads *not measured* instead of
being assigned a population nobody counted. Both repositories are green: 2,944
tests, coverage 99.98 / 99.69 / 100 / 99.98, and a continuous-integration run
with all forty steps passing.

The temptation now is to pick a rung. We have not. A floor is a treatment, and
a treatment chosen from the same numbers that describe it is a decision with no
measurement behind it. So the next run is registered as an observation: the
verbatim configuration of the last two rounds, with only the pre-registration
renamed, reading the ladder from a real dispatch and changing nothing else.

What is written down before that run is not a guess about the answer. Eight
predictions are structural: that the histogram appears on one arm and not the
other, that its grid has ten rungs with zero first, that its pairs reconcile
with the injected population and its packs with the served population at every
rung, that the zero rung is the identity, that retention can only fall as the
floor rises, that the quantiles are ordered, and that no validity gate
regresses. One clause carries the real risk: at least one positive rung must
empty a served pack. If none does, the ladder has no resolving power over this
corpus and the whole idea of a content filter cannot be tested with it. That is
a claim the run can falsify, and falsifying it would be a finding, not a
failure.

There is deliberately no predicted share of unrelated statements. The last
round predicted one from an offline proxy and was wrong — 0.3896 against a
prediction above 0.5 — because a proxy is not the distilled statement. Writing
another magnitude borrowed from a proxy would repeat the mistake. Identities
that must hold whatever the population looks like are the honest pre-commitment
when the population is precisely what is being measured. The paired accuracy
difference is not predicted either, and no floor is chosen from it.

**Where we stand.** IBM's 82.0 is still the SOTA; microglia is still fifth of
six named entries. A registered observation moves no leaderboard row. The
order has not changed: read the ladder from a run that carries the instrument,
register U3's floor before the run that applies it, and only then ask whether
filtering what the model was shown changes what it does.

### 3.6.49 The problem is not what was retrieved. It is what was allowed to speak

A memory system can be judged by how much it remembers. That is the wrong
question. The useful question is whether each thing it hands to the model
deserved to influence that particular answer, and by how much. Independent
research groups have now measured the gap, and the results are remarkably
consistent.

**Retrieval succeeds and the answer still goes wrong.** MemSyco-Bench separated
errors into four cases by crossing retrieval success with answer correctness,
and found that across Mem0, A-Mem and LightMem, 61 to 62 percent of all errors
occur after the relevant memory has already been retrieved. The fact was
available; it was given the wrong weight, or a less relevant one was allowed to
win. OP-Bench attached six memory methods to six models and scored every one
below a memory-free baseline, with drops from 26.2 to 61.1 percent. MemCalib
asked a finer question: for each atomic proposition in the supplied memory,
should it be ignored, used as bounded local support, or allowed to control the
conclusion? The best frontier model it tested scored 46.25 out of 100 on
calibrated use and used every atom at exactly the right level in only 28.40
percent of responses. Almost every model over-used memory more than it
under-used it. Adding more memory is not obviously the fix.

**Even the current leaderboard leader says so.** IBM's ALTK-Evolve tops the
tau-squared-bench airline leaderboard at 82.0 percent Pass^4. Its own held-out
ablation shows that on `gpt-4.1`, a compact core of 14 guidelines reaches
Pass^4 45.0 percent while the full set of 101 reaches only 40.0 percent —
although the larger set scores higher on average accuracy. More guidance raised
capability and lowered reliability at the same time. The authors describe
delivery as a dial to tune per domain, not a constant to maximise. A retail
ablation in the same report goes the other way, which is precisely why the dose
must be measured on the population it will act on rather than assumed.

**What microglia has measured about itself.** On R46, 1,512 of 1,512 recall
requests were served and 3,016 statement-question pairs were injected; 1,175 of
those pairs shared no content term with the question. That 0.3896 share is not
proof those memories were useless, but it is proof that delivery and relevance
are different things — and the current gate only checks that a pack is
non-empty. A single scalar cannot say what a relevance floor would remove, which
is why R47 commits a ten-rung retention curve instead.

**The discipline that follows.** Two tempting shortcuts are closed. A floor
cannot be read off an accuracy number: R46's paired difference was 0.00 points
with a confidence interval of plus or minus 10 points and a minimum detectable
effect of 13.73 points, so no candidate floor is distinguishable from noise.
And a floor cannot be read off an offline proxy: the proxy overstates the real
zero-overlap share by 36.92 points because it injects every statement into
every question, while the real system delivers a mean of two scoped items. A
relevance floor must be computed from a committed curve, with a declared
asymmetric cost and a tie-break rule registered before the run that applies it.
That is slower than picking a threshold. It is also the only way the resulting
number means something.

**Where we stand.** IBM's 82.0 is still the SOTA; microglia is still fifth of
six named entries. This section reports measurements and a method, not a gain.
No accuracy claim is made, no floor is chosen, and the run that will supply the
curve is measuring on a head this reading did not touch.

### 3.6.50 Less memory can beat more memory, and a failed run is not a result

The thesis of section 3.6.49 -- that the problem is not what was retrieved but
what was allowed to speak -- gained five independent readings this iteration.
A driving-agent audit found that a consolidated rulebook's advantage
disappeared on fresh warmup pools and once caution was priced in, and that a
single **15-token caution instruction matched the best merge**. IBM's own
held-out airline ablation has a 14-guideline core beating a 101-rule set on
Pass^4. A human-inspired architecture reports that deduplicating beats
summarizing, with its aggressive configurations collapsing from a baseline
interval of `[74.8, 82.0]` to 57.0 and 48.4, while five moderate settings
stay non-destructive. A memory funnel refuses to crystallise a fact until
at least three independent sources corroborate it. A dual-trace encoder
stores only about 55 percent of sessions after an evidence gate, and when it
finds nothing it says "I don't know" instead of guessing. Independently, that
architecture derives every threshold from synthetic sessions and keeps
evaluation data out of calibration entirely. The convergence is the point:
across corpora, models and metrics, **dose, corroboration and abstention**,
not retrieval volume, decide whether memory helps.

The first run of the arm that applies this lesson produced no result. DeepSeek
returned a persistent 500 during both arms' learning and evaluation phases,
the evidence package contained the repository's baseline files and no arm
readings, and the lane said so. We did not report a delta, did not grade the
eight predictions and did not let the non-result revise the registered floor.
The retry measures on the same head and the same preregistration, with no
outcome observed in between. This is not a formality. A system that turns a
provider outage into a fabricated accuracy number would invalidate every
measurement in this document; treating "nothing was measured" as a first-class
outcome is what keeps the number in section 3.6.49 meaningful.

**Where we stand.** IBM's 82.0 is still the SOTA; microglia is still fifth of
six named entries. The floor of `0.01` and its cost weights remain registered
but unassessed, and U1, U2 and the admission-rule comparisons stay closed
until a valid paired readout exists. This section reports a method, five
external readings and an honest non-result, not a gain.


### 3.6.51 What drifted was the memory itself

The first real measurement of a use-side floor did something more instructive
than succeed or fail: it showed that the thing being compared had moved. U3
changed exactly one number — a coverage floor of `0.01` at the recall facade —
and the measurement delivered exactly the structural change it was designed to
deliver. Zero-coverage injections fell from 750 to 0; served packs fell from
1491 to 965; the average pack shrank from 1.47 to 1.09 items. The committed
histogram's first two rungs are identical because the facade had already
filtered before delivery. Every one of the three reconciliation identities
holds. The instrument worked.

What did not hold was the comparison. The two memory arms came from two
dispatches, and between them the learning phase distilled 8 items in one and
12 in the other, purely from LLM sampling, while the split, the seed, the
model and the admission settings stayed identical. The memory-free reference
arm moved 14 points. So the reading that the R45 rule grades — a within-run
`-6.00pp` with 965 served packs — fires the revert rule on its second branch,
and the applied floor is reverted to the as-is default. We do not claim the
floor is harmful: the run is underpowered and confounded. We do claim what the
standing rule requires, which is to revert on the reading rather than on a
plausible story about why a bad pack hurt.

This sharpens the product thesis. The problem is not only what was retrieved,
and not only what was allowed to speak. It is that a memory is a stochastic
product of a learning phase, and that its effect can only be measured against
a fixed store, a fixed reference and a fixed set of questions inside one run.
A cross-run delta between two memories compares two different things that
happen to share a configuration. The next step is therefore not a larger
sample or another retry; it is a within-run pair that holds everything fixed
except the one number under study. That is a smaller experiment and a more
honest one. No leaderboard row moves; the current SOTA remains IBM `gpt-5.5`
airline 82.0, and microglia is fifth of six named entries.


#### 3.6.52 The leader is a number, and a number is not a blueprint

A fair question arrived after the R48 revert: the leading competitor is known,
so why not reproduce its implementation, learn from the others, and overtake
it? The question assumes the leader is a thing with source code. It is not.
IBM's `82.0` on airline is two unverified pull requests with disclosed modified
prompts, a different agent model, a train split that the base split includes,
twenty held-out tasks where one task moves Pass^4 by five points, and two
different quantities - 70.0 held-out and 82.0 full base - printed as one
headline. Even with `gpt-5.5` in hand, reproducing it would answer nothing
about memory, because model, prompt and split move together. That is an object
problem, not a capability problem.

What does travel is the mechanism, and it has already travelled. The support
count, the `sup3` reliable core, consolidation that keeps provenance, and one
shared decision point were read at source in L.6 and L.8. Nine more systems
have been read since: AECG's scope collapse, Tether's read-time withdrawal,
MemPABench's finding that memory does not beat no memory, AMV-Guard's
action-relative safety, MemAdapter's calibration, MemCalib's over- and
under-use, the Memory Funnel's confidence-versus-importance split, and the
deletion feedback loops in `agent_memory_manage` and `memory-rollback`.
`COMPETITIVE` L.19 lists all twelve transfers. None of them was a fork. The
one time a numeric threshold was copied - `sup3 >= 3` - it selected zero groups
on this lane's own corpus. A number that selects nothing is not a starting
point.

The SOTA holder's own report contains the number worth reproducing, and it is
not on the leaderboard. On airline, 101 lossless rules score 40.0 Pass^4 while
14 `sup3` rules score 45.0. More memory made the agent less reliable, at 32
percent higher input-token cost. That is a mechanism result about dose, and it
is the published datum behind the thesis that what matters is not what was
stored but what was allowed to speak. The distance between those two numbers
is the product.

So the honest sequence is the reverse of the intuitive one. First make the
measurement able to say whether a treatment arrived and what it contained.
Then make two facades of a single store comparable inside one run, so a floor's
contribution can be attributed at all. Only then is a cross-model control
worth its dispatch - declared as a control, never as a SOTA claim. This
iteration built the guard for the second step: `within-run-pair.ts` refuses any
comparison whose two arms do not share one dispatch, one registration, one
store, one split and one seed stream. Defect 29 was a sentence; it is now a
runtime refusal with three terminal states and 29 tests on real committed
scopes. A reader who wants the shortcut can see exactly what it would cost:
two learning phases, two stores, and a delta that cannot be attributed.

Nothing here moves a row. IBM `gpt-5.5` airline 82.0 is still the SOTA, and
microglia is still fifth of six named entries. The claim remains about method:
this lane can say whether a treatment arrived, how much of what arrived was
relevant, and whether the comparison it is about to quote is a pair at all.


#### 3.6.53 Why less memory can help, and why we measure one change at a time

A memory system has two jobs that are easy to confuse: keeping something, and
deciding whether to put it in front of the agent for THIS question. The second
job is where the negative effect lives. A stored rule can be completely true,
written down correctly and semantically close to the question — and still be
wrong to use, because it was learned under a different task, a different
policy version or a different scope.

Independent work now makes that concrete. MemTrapBench reports 1,050 dialogues
in which presenting past interactions lowered the average score against a
no-memory response. MemoryAgentBench reports that on fact-consolidation tasks
a plain long-context model beat three purpose-built memory systems by a wide
margin. Causal Memory Intervention takes a different route: instead of
retrieving by similarity, it asks whether adding one memory actually improves
the answer, and whether that improvement survives a small perturbation of the
memory. Its published source code shows the check is a comparison of three
answers to the SAME question — with no memory, with the memory, with a changed
memory.

microglia's R49 iteration applies the same discipline at the level of a whole
configuration. One dispatch learns once, builds one store, and then answers
the same held-out tasks twice: once with every retrieved item kept, once with
a coverage floor that withholds weakly supported items. Because both halves
share the learning, the store, the split, the seed and the model, any
difference belongs to the one number that changed. A separate memory-free arm
is still measured for the existing accuracy gate; the two comparisons are
never mixed.

The result is reported in one of three states: a paired contribution with its
interval and p-value, a refusal when the two halves turn out not to be one
run, or no measurement when the instrument failed. The last two are not
negative results and not zeros. Saying so explicitly is part of the product:
a system that cannot tell "we measured nothing" from "we measured no effect"
will confidently optimise the wrong thing.


#### 3.6.54 Why the same memory can help and hurt, measured

Two published experiments turn the project's hypothesis from a suspicion into a
quantity, and both are ablations rather than opinions.

The first is a use-side result. On LongMemEval, the same question answered
against a focused prompt of roughly three hundred tokens and against the full
session of roughly a hundred and thirteen thousand tokens produced a 15-35
point accuracy gap across every model family tested, and the strongest models
expressed the gap mostly by abstaining. Nothing about the stored content changed
between the two conditions. Only how much of it was allowed to speak.

The second is a write-side result. On a fifteen-task stream, an agent that
re-consolidated one shared store across every task ended **203 points behind**
the same agent distilling each task fresh, with over-generalized entries
accumulating at roughly five times the fresh rate. Removing a single
consolidated workflow from that store raised the pass rate. The memory was not
missing. It was wrong, and it was wrong in a way that compounded.

That is the whole thesis in two numbers: the negative effect lives in the
selection, the ordering and the consolidation of what is stored, and each of
those is a variable one can hold fixed and change alone. The project's next arms
do exactly that -- order, size, and consolidation policy -- and each is graded by
paired gold-verified outcomes with a stated interval, not by a similarity score
or a leaderboard row.

#### 3.6.55 An agent that stops acting is a different result

Two runs can lose the same number of tasks and be telling us different things.
In one, the agent did the wrong thing for the hundredth time; in the other, it
stopped doing anything at all. Averaged into `pass^4`, the two are
indistinguishable, and a memory system that reports only the average cannot say
whether it is being used and misled or being read and mistrusted.

This is not a hypothetical distinction. Across the published ablations that
motivated this work, the largest effect of giving a model too much memory is
not a wrong answer but a refusal: the same question against a focused pack and
against a full session differs by fifteen to thirty-five points, and the
strongest models express most of that gap by abstaining. A benchmark that
counts only correctness turns that mechanism into a generic score drop.

τ² has no counted abstention. An episode that gives up does not answer "I don't
know" and lose points politely; it fails every action the task required. But the
behaviour is still visible, because upstream's episodes continue only through
tool calls: an episode in which the agent never calls a tool is an episode in
which the agent declined to act. We now record that per episode, per trial, and
per arm, and print it beside the delta.

Three choices make the number usable rather than decorative. It is a state
before it is a count, so a run that could not observe the episodes says so
instead of reporting zero. It is per facade, because two arms of one run are
still two evaluations. And it never touches the score: the census explains a
delta, it does not produce one.

The claim it supports is deliberately narrow, and narrower is what makes it
survive review. We are not saying the agent was confused, or that the pack was
irrelevant, or that the model knew the answer and withheld it. We are saying
that, in this episode, the agent did not act. Whether that is noise, overload or
honest ignorance is the next question — and it is a question that can now be
asked of the data rather than of the transcript.

#### 3.6.56 A memory that writes everything is not a memory

Every system that remembers has a write path, and most of them have only one
rule: if the new thing is not already there, put it there. "Already there" is
usually an exact key — the same sentence, in the same scope. That rule is
correct, it is cheap, and it quietly makes the store grow in the one shape it
cannot see: the same lesson, learned again somewhere else, in different words.

The cost is not the disk. It is the pack. A prompt has room for eight or ten
rules, and a store that holds two copies of one rule spends two of those slots
on the same sentence. Worse, the two copies do not corroborate each other: each
carries one observation, so a rule that has now been learned twice still stands
on a single task, and any gate that asks for independent confirmation sees one
task twice and believes it saw two.

So the interesting question is not how to retrieve better but what to refuse to
write. The published answer in the most widely deployed memory layer is a
write-time decision: compare the candidate against its nearest stored memories,
and let the store choose between adding it, merging it, or declining to write at
all — a `NOOP` for the fact it already knows. That is consolidation happening at
the door, where it is cheap and where the reader cannot be misled, rather than at
the prompt, where every duplicate has already been paid for.

We now do the same, with one deliberate omission. The published operation set
includes a delete. We do not, and the reason is not caution about code: a
similarity score says two sentences look alike, and that is not evidence about
which of them is true. Deleting on resemblance lets a paraphrase retire the rule
it paraphrases — and this project already refuses that shape elsewhere, where
merging two rules whose payloads disagree would let the survivor silently inherit
the other's evidence. Retirement here has its own machinery, and all of it keeps
the closed item and the reason it was closed.

Two things make the mechanism measurable rather than merely plausible. It refuses
a write without moving a timestamp — a `noop` that rewrote the item would read as
a rewrite to every delivery log downstream — and it counts what it refused. That
count is the write-side twin of the abstention census: one says how much noise
the agent declined to act on, the other says how much repetition the store
declined to keep. An arm that varied this mechanism and reported only accuracy
could not tell "it did nothing" from "it had nothing to do", and those two
findings point in opposite directions.

#### 3.6.57 A gate that cannot pass is a sentence nobody reads

There is a particular way a measurement programme dies that looks nothing like
failure. It is a line in a report that has been red for months. Everyone knows it
is red, nobody can remember when it was green, and the honest explanation —
"this experiment cannot see what that line asks about" — is indistinguishable, in
a glance, from "this mechanism does not work".

We had one. The finding gate demanded that the memory not cost accuracy, at
significance, on a split whose minimum detectable difference was thirteen and a
half percentage points. No effect this mechanism could plausibly have, in either
direction, satisfies a condition the sample cannot resolve. The gate was not
strict. It was unanswerable, and an unanswerable gate spends its authority every
time it fires.

The repair is not to lower the bar. Lowering it would have been the move the
pre-registration discipline exists to prevent, and it would have been wrong on the
merits: the bar the sample cannot meet is *true*, and a bar that is true should
keep saying so. What was wrong was the direction of the sentence. A finding gate
should answer "did this hurt?", which is knowable, and a separate line should
answer "can this experiment see the size of effect it is reporting?", which is a
property of the sample and not of the memory.

So the reading now has three states, not two. **Harm**, when the registered revert
rule fires — significantly negative, or a large drop with a pack actually
delivered. **Benefit**, when the gain is positive, significant, and at least as
large as the smallest effect the pair could have detected; the third clause is the
one nobody writes, and without it a four-point gain at a thirteen-point resolution
gets published as a finding the experiment had already certified it could not see.
And **unresolved**, which is the honest name for everything else, and which carries
what was ruled out rather than merely what was not concluded.

The resolved/unresolved split costs a word and buys something specific: it makes
the report unable to say more than the instrument can. Three published readings
from the same lane re-grade under it, and one of them — a six-point loss with
nearly a thousand packs delivered — stays red. That is the check that this was a
restriction and not a loosening. The other two stop being verdicts about the memory
and become verdicts about the sample, which is what they always were.

#### 3.6.58 The rule forgot the question

A memory whose rules cannot be found by a question is not a memory. It is an
archive with a search box that returns the shelf.

Here is what our store held after learning from thirty-two tasks: ten rules, all
active, all in the scope the agent was asking in. Every one of them read, in
substance, *"a request of this shape is resolved by calling these three tools, in
this order."* True, specific, and unusable — because a question does not arrive
speaking the names of tools. It arrives saying *"I want to send this back and get
the other size."* Between those two sentences there is not one shared word. And
the store had nothing else, because the half of a rule that says *when it applies*
had been thrown away twice before the pack was even built.

The first loss was at the boundary where the task entered the system: the user's
own words were parsed past. The second was symmetrical, and worse, because it was
invisible: the mechanism that decides whether a rule is relevant had been reading
only the claim, never the condition, in all three of its stages. The condition had
been in the data model for a year. It was in the prompt. It was not in the index.

The measurement that found this is the one worth keeping: of 1,528 requests,
**thirty-eight per cent were served an empty pack**, and the packs that arrived
carried 0.76 rules. An intervention that is absent more than a third of the time
does not have a small effect; it has a diluted one, and every experiment run on it
is measuring the dilution. That number is why the hypothesis we had been chasing —
that our memory content was wrong, or that its use was wrong — could not have been
answered by any accuracy comparison we ran. We were comparing the effect of a
memory that mostly did not arrive.

Two lessons, and the second is the general one.

A system that learns from failures will learn very little if it is good. Thirty-two
tasks yielded five corrections, because the model solved twenty-seven of them, and
a store built only from mistakes is a store whose size is a function of the model's
weakness. That is a property we inherited from the benchmark and mistook for a
property of the mechanism.

And a field that is written, rendered, merged and sanitized, but not *read by the
retrieval path*, is a field that exists on paper. We have a word for this failure
now, and it applies well beyond memory: the discipline of adding a column to a
schema is nothing without the discipline of asking which code paths consult it.
Three paths consulted the statement. One wrote the condition. Nobody asked.

#### 3.6.59 A bar that is true and a bar that is answerable are different bars

Every measurement programme has a line it cannot move. Ours was this: *this experiment
cannot see a six-point effect.* That sentence was true, we had written it down, and we had
also wired it into a gate as a pass condition. The consequence was a red square on every
run, forever, for a reason no change to the mechanism could affect.

That is a specific and common failure, and it is worth naming precisely. A false gate is
caught, eventually, by somebody who cares. A *true* gate that is unanswerable is never
caught, because it is right every time it fires and its only defect is that it fires at a
thing nobody can change. Teams learn to read past it. The line stays red for a year, and
then somebody quietly moves the threshold during a refactor and the record loses the one
fact it was keeping.

The repair is not to lower the bar. It is to notice that two different questions had been
fused into one condition. *Can this experiment resolve six points?* is a fact about the
sample: it belongs in the report, in the same sentence as the delta, and it should be
printed whether or not anybody likes the answer. *Does this run claim more than it can
resolve?* is a fact about the run: it is a defect when true, it is fixable, and it is the
thing a gate should block on.

So the gate now asks the second question and the report prints the first. The mechanism
did not move; `pass^4` did not move; a single published number is unchanged. What moved is
the sentence the instrument is allowed to say, and it is now a sentence it can support.

There is one subtlety in that split that took a while to get right, and it is the whole
difference between a contract and a loophole. A run must be able to say *I measured and I
concluded nothing* — that is the honest outcome of most experiments, including several of
ours. But it must not be able to say nothing at all and be treated the same way. Silence is
not a claim of silence. A lane that simply never mentions what it concluded gets graded by
the old, stricter bar; only a lane that explicitly states its own conclusion — including
stating that it has none — gets the new one. The distinction costs a null, and it is the
difference between an instrument that can be trusted with a green square and one that
cannot.

We also removed the version of this idea that looked more convenient. The obvious design is
to let each scenario declare the effect size it wants to be judged at. It reads as
flexibility and it is a permit: the only scenarios that would ever set a friendlier number
are the ones that cannot reach the strict one, and the number they would set is the effect
they happened to observe. A bar a caller can type is a bar that will be typed to pass. Ours
is a constant in the protocol, it appears in every sentence the gate prints, and nobody,
including us, can move it.

#### 3.6.60 A number can be right and its explanation wrong

This section is a correction, and it is written in the same voice as the claim it corrects
because the claim was ours.

For two iterations we carried a story: thirty-eight per cent of requests were served an
empty pack, and the reason was that our rules had no triggers — a memory that says what was
true and never says when. Every word of the number is in the record. The explanation is not,
and the two artefacts that refute it were both in the same file.

The floor we were testing emptied the packs. Thirty-eight per cent of requests got nothing
because we had asked for a coverage floor of one per cent, and one per cent of a question's
terms is more than most correct rules share. The same artefact carried an ungated facade in
the same run, and it served ninety-four per cent of requests. The retention curve printed
both numbers twelve lines apart.

What makes this worth a section rather than an erratum is how the mistake was available. An
instrument that can only report one of two populations will report the one it was pointed
at. We had a number with a mechanism-free explanation, we had a mechanism with a
number-free explanation, and they agreed, so we believed the pair. Nobody computes a
retention curve on the population that survived the retention, and nobody reads "38% empty"
as "the packs were empty" without asking which facade produced it.

The repair is not the retraction. It is that the correction arrived from a registered
prediction whose refutation fired: we had written down, before the run, what would prove us
wrong, including the exact case that occurred — "empty falls but coverage does not rise" —
and the discipline did the rest. A programme without that sentence would have read a
successful trigger-writing change, a floor of zero and a delivery rate of one hundred per
cent, and concluded that everything was fixed. Two of those three were true and the third
was a different experiment.

Two things survived, and they are worth stating before the correction reads as a general
retreat. The store does write its triggers now: sixteen of sixteen items carry a condition
where ten of ten carried none. And the pack does arrive on every request — but it arrived
before too, whenever we asked without a floor, and knowing that is the difference between a
record that describes a mechanism and one that describes a knob.

The general lesson is narrow and uncomfortable. In a system with many switches, a symptom
belongs to the switch you set last as readily as to the mechanism you are studying, and the
only defence is an instrument that reports the population the switch produced beside the
population the mechanism produced. We had built that instrument, for an unrelated reason,
and it was sitting in the same file while we wrote two documents that ignored it.

#### 3.6.61 The experiment must say where it ran

There is a specific class of expensive mistake that a pre-registration is supposed to make
impossible, and we found one it did not cover.

We registered three predictions about a run in which the memory learns from one corpus of
tasks and answers questions from the same corpus. The dispatch inherited two environment
variables — set months earlier for a different experiment — that made the memory learn from
one corpus and answer questions from another. The readback compared a number measured in
the second configuration against a prediction written for the first, and the prediction was
refuted.

Nothing about this was dishonest. The artefact recorded the configuration, the run printed
it, and the numbers are exactly what they are. What failed is that the *registration* did not
say which configuration it was about, so the two could drift apart without any document
contradicting another. A prediction is a statement about a quantity measured under
conditions, and we had been in the habit of writing the quantity and letting the conditions
be whatever the machine was set to.

The fix is small and belongs with an older one. The recall floor had already been moved into
the registration, for the reason that a threshold a caller can pass is a threshold chosen
after the result. The scenario is the same kind of thing: it changes what the experiment
*is*, not how it is scored, and a value that changes what the experiment is cannot live in a
variable that whoever runs the dispatch happens to have set.

The general form is worth keeping: an experiment's identity is the set of things that would
change its conclusion, and every one of them belongs in the same paragraph as the
predictions. Anything left outside that paragraph is not a detail of the run; it is an
unregistered degree of freedom, and unregistered degrees of freedom are what a
pre-registration exists to enumerate.

### 3.6.52 A bar met on the survivors is not a statement about the delivery

Here is a number that is easy to satisfy and hard to mean. Take everything a memory served,
drop the items that share no term with the question, and report the median overlap of what is
left. It will be respectable in almost any system, because the filtering did the work: the
survivors are, by construction, the related ones.

Our own lane ran on that number. R54 asks whether the triggers a distiller writes name the
user's situation or the procedure's, and the prediction was registered as "coverage p50 at
least 12%" — graded, correctly and consistently, against `nonzeroQuantiles.p50`. R49 read 4.7%,
R51 read 4.88%, and the instrument that produced them is committed and self-tested. The
trouble is what that population excludes. R47's census had 750 zero-coverage pairs among 2,188
delivered ones; the median over *everything* that was served is about half the graded figure.
The zeros were delivered. The model read them, paid for them, and was influenced by them.

This is the same error as reporting retrieval precision and calling it usefulness, and the
published record is full of it. MemSyco-Bench's most uncomfortable finding is that 61–62% of the
errors it catalogues occur *after* the correct memory is already in place — the failure is
downstream of the instrument most systems report. MemTrapBench shows five memory frameworks
scoring below their own no-memory ablation. Neither result is reachable from a metric computed
on the population that survived the filter.

So the artefact now commits both medians, inside one block, from one pass over one set of
observations:

| Field | Population | What it answers |
| --- | --- | --- |
| `nonzeroQuantiles.p50` | pairs that cleared zero | what a floor is choosing from |
| `medians.medianNonzero` | the same pairs, by name | the number the 12% bar has always been |
| `medians.medianAllPairs` | every delivered pair | what the model actually saw |

No threshold moved and no floor was re-chosen. What changed is that the claim "the conditions
name the situation" can no longer be satisfied by a delivery that is four-fifths unrelated
without the artefact showing both numbers in the same place. A measurement that can only be
read one way is not a measurement; it is a conclusion with a number attached.

### 3.6.53 Forty gates, and the first one is a question about the machine

Every number this project publishes is certified by a gate. Until this week there were thirty-nine,
and every one of them graded a *reading*: the pack was non-empty, the split was a partition, the
answer parsed, the effect was resolvable. A run could pass all thirty-nine with the machine that
produced the reading broken at a stage none of them looked at.

That is not hypothetical here. One round sent thirty-two distillation prompts, received thirty-two
refusals, stored nothing, and passed the gate that asks whether the store is empty — because
`0 <= 0` is true. The report said "the mechanism does not work" and the repair took three weeks;
what had failed was a model alias. Another round was read as "the store is too thin" when the write
path had refused every candidate it was offered.

The fortieth gate is `V0-instrument-ready`, and its subject is the pipeline:

```
corrections ──▶ candidates ──▶ admitted ──▶ stored ──▶ servable
```

Five counts, taken at boundaries the run can see. It fails when any stage is zero — and names the
stage — and it fails when two counts were taken over different populations (`admitted` cannot exceed
`candidates`; `servable` cannot exceed `stored`). It is blocking, because a run whose funnel is
broken has nothing to publish; and it is *absent*, not green, on the twenty artefacts that predate
it, because a gate that cannot fire is a line in the report rather than a silent pass.

Two things follow that matter more than the gate itself.

**Instruments are part of the result.** A measurement whose pipeline was not recorded is a number
whose provenance is unknown, and this project's most expensive mistakes have all been of that kind —
not wrong statistics, but right statistics about the wrong population. The gate makes "which
population" a thing the artefact must answer before anything else is read.

**A count that appears in three places drifts in two of them.** Adding the fortieth gate turned
3,319 local tests green and the build red, because a CI script and three documents each carried their
own literal copy of the previous count. The answer is not more discipline: the coverage document is
now *generated* from the tables that the audit reads, and the generator refuses to run if a gate the
protocol publishes is missing from either table. A document that cannot disagree with its source is
worth more than a document that is carefully proofread.

#### 3.6.60 The file that looks like a measurement

An experiment came back last week with a verdict of harm, a coverage reading, a funnel and a pair of
arms that had each run to completion — and it was unreadable. Two of its four predictions could not
be graded, because the record had lost the store's text on its way from the driver to the file. The
run cost two hours and a few thousand model calls, and the part that decided whether the treatment
worked was simply absent.

The file did not say so. It had every key it was supposed to have. The one field that was missing
had been dropped by a mapping function that listed the fields it copied by name, and the iteration
that added the field had added it to both ends of the mapping and not to the mapping. The diff
looked like an addition. The artefact looked complete.

This is the failure mode worth naming, because it is not the one teams guard against. A crash is
loud and gets fixed. A wrong number is eventually contradicted. But a **loss that leaves no trace**
is invisible from both directions: the producer wrote the field, the consumer never looked for it,
and nothing in between raises. We found three of them in one iteration — the projection, a check
whose input the artefact never carried, and a verifier that returned before it read — and they share
a signature. Each produced a file that reads as a measurement.

The three repairs look different and are the same repair.

The projection became a typed hand-off: the two ends of the mapping share named types now, so a field
added at one end is a type error at the other. The check reads the file that actually holds its
input, and an absent input reads `not measured` rather than `passed` — because a check that passes
when its subject is missing is worse than no check, since the report says *pass*. The verifier takes
every reading before it decides a state, so a run that cannot be graded is still a run that was
counted.

What is common to all three is an ordering. **Read first, judge second, and never let a judgement
suppress a reading.** It is a small rule and it is not obvious, because the natural shape of a
verifier is a chain of early exits, each one a decision that makes the rest unnecessary. The exits
are what make it fast to read and what make it lossy to keep.

There is a second, quieter lesson in the same experiment, and it is about honesty rather than
engineering. The registration had predicted its own failure. One of its four refutations said, in
advance, *if the artefact cannot say which form ran, the run measures nothing* — because a reader
could otherwise mistake two runs of one form for an experiment of two. That is exactly what
happened, and the sentence written before the dispatch is what let us say so without arguing about
it afterwards.

A pre-registration that predicts its own instrument's failure is not pessimism. It is the only way
to keep an instrument failure from being read, later, as a result.

#### 3.6.61 The instruction that took the room it was annotating

The last experiment in this series varies one sentence: the note a knowledge block opens with, at
three levels — no note, today's note, and today's note plus a licence to disregard a rule the current
observation contradicts. Before it could be run, it had to be built, and building it found a defect
that no amount of care in the registration would have caught.

The note is an attribute of the block's opening tag, and the opening tag is counted against the
character budget the host allows for knowledge. So a longer sentence gets its extra characters by
dropping rules. At a budget of 320 characters the middle level carried one rule and the hardened
level carried none. The two arms then differ in a sentence *and* in a pack, and the experiment's own
first refutation — the three arms must deliver identical items — would have fired, correctly, on a
confound it could not name.

The fix is a definition rather than an exception. The budget bounds the block's **data**: the rules
and the wrapper that carries them, with the note counted as if it were empty. A host that wants the
old accounting still gets it, because every number published before this change was produced under
it, and an upgrade must not silently change what a published number measured. The level that states
no note renders exactly the note-free block, so the original guarantee survives where it applies.

Two things about this are worth carrying forward, and they point in opposite directions.

The first is that **an intervention and the thing it modifies often compete for the same scarce
resource**, and the competition is invisible because the resource is counted in a place neither the
designer nor the reviewer is looking. Here it was characters. Elsewhere it is a slot in a top-k, a
row in a table, a line in a prompt, a field in a schema. When the intervention is *text about* the
content, the default in almost every implementation is that the text is paid for out of the content's
allowance.

The second is that the defect was found by writing the control first. The test asserted an invariant
over seventy-six budgets rather than the example that was in front of us, and it failed on the second
of them. A control phrased as *the three arms deliver the same items* is a sentence; the same control
phrased as a loop over budgets is a machine, and the machine reads the code's arithmetic instead of
its intent.

There is a coda, and it is not flattering. The same iteration that built the guard against silently
dropped fields dropped one: a new header key was parsed, validated, checked against a second
declaration, and then not copied into the object the parser returns, so the workflow read *off* for a
registration that said *three levels*. The guard had been written one commit earlier, for four previous
instances of exactly this. The lesson is not that the guard failed. It is that a hand-written mapping
between two shapes is a projection, and projections lose fields by default — so the test has to be
attached to what leaves the function, not to what enters it.

#### 3.6.62 The arm that was designed to fail, and did

The last dispatch of this series was not an attempt to improve a number. It was an attempt to find out
whether the mechanism this project has spent three iterations tuning can exist in the form it has been
built in — and the registration said, in advance, that it could not.

The claim: every rule in the store derives from exactly one user correction, every correction comes
from a different task, and therefore no rule can ever be corroborated by a second task. The published
leader on this benchmark admits a guideline after **three** distinct learning tasks and keeps about
five guidelines per task, because its unit is a whole trajectory rather than a sentence. A store built
one sentence at a time cannot reach that threshold by any admission rule; the threshold is above the
population's maximum.

The reading was a distribution, and the distribution was `{1: 7}`: seven rules, each supported by one
task. Two of the four predictions failed, in the sense that their bars were not met, and they failed
because the phenomenon they measured does not occur here. The refutation the registration wrote for
itself — *nothing recurs, so the grain is one claim per correction* — fired. The state is `ABANDONED`,
and that is the deliverable.

There is a temptation, when a run is built to fail, to treat the failure as a formality. It is the
opposite. Three iterations of tuning produced an arm that lost 8.8 points (the distiller's form), an
arm that gained 5.3 (the same form, with a condition), and a series of explanations for why neither
moved the benchmark. None of them could say whether the mechanism was wrong or merely misapplied,
because every arm varied something on the *input* side. This one varied nothing and asked a structural
question about the store, and its answer is the first in this series that changes what the next
experiment is allowed to be.

What the same run also settled is smaller and more immediately useful. Two iterations ago the
distiller's form was changed because its conditions named the tools the agent had called, and the
change cost 8.8 points while a guard against those names — added in the same commit — went unmeasured.
The `lesson` form with only the guard produces **zero** tool names in seven rules and in 1,921
delivered blocks, having refused nine of sixteen candidates. The form was never the fix. The guard was,
and its price is a store half the size.

So the project now knows three things it did not: that the treatment can produce a double-digit paired
difference on this benchmark (+10.53 points, eleven tasks gained against five lost — unresolved, since
fifty-seven tasks cannot resolve ten), that the prompt-side levers are exhausted, and that the next
change has to be to the *object* distilled. A trajectory contains the user's own phrasing, which is the
one thing the surviving conditions still do not have.

#### 3.6.63 The sentence was the problem, and the store was the evidence

Every experiment in this series until now changed something a pack says or something a pack carries:
the form of a rule, the register of its condition, the sentence printed above it, the floor a rule must
clear. Each one produced a reading, and each reading left the same number behind: a store whose items
are each supported by exactly one task.

That number is not a quality of the writing. It is what the object being written can support. A failed
task was rendered as one sentence — *"a request of this shape is resolved by calling these tools, in
this order"* — the model wrote one rule from that sentence, and one sentence of one failure carries
one claim. Seven items, seven tasks, no item that a second task ever corroborated. The published
leader on this benchmark admits a guideline after three distinct learning tasks and keeps about five
guidelines per task, because the thing it distils from is a whole trajectory rather than a sentence.

A trajectory contains what a sentence cannot: what was attempted, in what order, beside what the
reference does instead. The difference between those two is the lesson, and it is only visible when
both sides are in front of the reader. That difference was in the run document all along, in
`simulations[].messages`, and nothing had ever opened it.

So this iteration changed the unit, and then added the step that makes the unit matter. Trace-level
distillation can produce a claim that three traces agree on; it cannot by itself notice that they did.
The consolidation pass runs over the finished store, groups items that state one claim, and folds each
group into a survivor carrying the union of its evidence — which is what the recurrence count reads.
Support becomes 2 or 3 without a threshold being lowered anywhere, because the evidence is what moved,
not the bar.

What the pass will not do is as much of the design as what it will. It refuses to merge two claims
whose conditions disagree, whose payloads differ, or whose evidence is the same; each refusal is
counted, because "nothing recurs" and "everything recurred and was refused" are different findings and
only one of them is about the corpus. The grouping is lexical and deterministic rather than
embedding-based, so the run that reads the census could reproduce it.

The prediction is written down before the dispatch: at least one item at support three, at least a
quarter at support two, at least half the store kept, and the register bar two previous registrations
failed — a median coverage of twelve percent — met on the same instrument. The refutations are written
down with it, and the first is the one that matters: if nothing reaches support two even after the
pass, then recurrence is not reachable by changing the unit, and the constraint is the corpus rather
than the mechanism.

That is the shape of the question this project is now asking. Not *what should the memory say*, which
four iterations answered as well as this benchmark can, but *what is worth calling one thing* — and
whether a store of sixty tasks can contain a claim that three of them corroborate at all.

#### 3.6.64 The floor was above the ceiling, and the store said so

The previous section ended with a question the pass had not yet answered: whether a claim can be
corroborated inside a store this size. The dispatch answered a different question first, and the answer
was uncomfortable in a way that is useful.

Nothing merged. Fifteen claims, one hundred and five pairs, zero groups — and the reason was in the
store rather than in the mechanism. Its two closest items are one claim: the same premise in the same
words, one ending *"and do not stop after the first one succeeds"*, the other *"and stop once all are
applied rather than adding extra lookups or calculations"*. The similarity the pass used scored that
pair at **0.483** against a floor of 0.70 — and 0.483 was the *highest* score of any pair in the store.
The floor sat above the population's ceiling. Nothing was wrong with the grouping; the ruler was
measuring the wrong distance.

A similarity that divides by the union of two sentences charges an added clause twice: once because the
union grew, once because the shared part did not. That is the right penalty for *are these the same
length*, and the wrong one for *is this the same claim with a caveat attached*. Dividing by the smaller
sentence instead puts the same pair at 0.700 and the closest pair that is genuinely two claims at
0.533, which leaves a gap to put a floor in. The floor is 0.60, and it is not a number anyone chose:
it is where the store's own distribution leaves room.

The condition needed a third treatment. Holding it to the same floor would have refused the one merge
worth making — the two paraphrased triggers score 0.400, because they are short and share a verb — and
the pass would have reported itself inert a second time. As a ratio the condition does not separate at
all: a paraphrase, an unrelated trigger and an outright conflict score 0.400, 0.400 and 0.500, in the
wrong order. As a *count* it does, because a paraphrase shares more than the subject it restates and a
conflict shares the subject and nothing else. Three shared terms, measured, with the ratio still in
the census so a reader can see which test refused what.

There is a habit this project keeps acquiring, and the iteration is the clearest instance of it. A
number that describes a population is not portable between populations. The registration for the
previous round said thirty-two corrections and multiplied everything by it — cost, store size, the
assumption that three traces could agree — when the run had seven, because the learning half solves
most of its tasks on the first attempt. The learning half is now the whole half, and the held-out set
is untouched, so the comparison against the previous arm is still a comparison and the delta is still
not a treatment effect.

What is being tested now is narrow and checkable: with twenty-six claims instead of fifteen, and a
ruler calibrated on the store it is measuring, does one claim become two items made one — and does the
count that a corroboration threshold would gate on reach two at all. If it does not, the honest reading
is not that the pass failed but that a corpus of this shape cannot corroborate itself, and the next
question is about the corpus.


#### 3.6.65 Two rulers, and the confession that one of them was chosen last

The previous two sections measured the store: what a claim is distilled from, and whether two claims
can be recognised as one. This one is about the instrument the result is read on, and it starts with a
number that had been sitting inside every artefact the lane ever produced, unread.

A paired verdict here counts tasks: a task passes if all four of its trials pass, and the verdict is
whether more tasks crossed up than down. It is the field's convention, it is what the published bar is
stated in, and on this bench it is very nearly blind. R58's pair read **+1.75 points with an interval
from −14 to +16**. The artefact also records, for every task on both arms, how many of its four trials
passed — and nobody had ever divided. Doing so gives **−1.32 points, with an interval from −6.9 to
+4.2**: an interval 2.7 times narrower, and the opposite sign.

Neither reading is a mistake, and that is what makes the pair worth keeping. The tasks that improved
sum to +3.5; the tasks that got worse sum to −4.25. What memory did was lift ten near-misses into
perfect runs and lower fourteen other tasks by slightly more each. The binary endpoint counts the
first group only, because crossing into "all four" is the only thing it can see; the rate endpoint
counts both. So the answer to "does memory help" is not a number this bench can produce — it is a
shape, and the shape depends on which half of the effect the ruler is built to notice.

Then the confession. The rate endpoint was chosen *after* seeing how wide the binary interval was. That
is a real selection, of exactly the kind that turns a null result into a publishable one if nobody
writes it down, and it is recorded as a selection rather than presented as a design. Nothing is claimed
from it. Both readings are unresolved, and the code ships a function whose only job is to say when the
two disagree — so that a report which quotes one has to quote the disagreement beside it.

What the arithmetic does buy is a statement about the bench rather than about the mechanism. At 57
tasks, the best endpoint available resolves about eight points at 80% power. The single effect the
published record actually establishes — a lossless store at 67.5 against its three-task-corroborated
core at 60.0 — is 7.5 points, and sits just inside that line. Every 2–4 point difference between
selection strategies is outside it, permanently, on a bench of 115 tasks. A lane that reports
"unresolved" on a two-point delta is not reporting a weak mechanism. It is reporting its own design,
and the next question is not a better threshold — it is a larger store to select from, which is a
distiller question and is where the remaining order of magnitude lives.


#### 3.6.66 One claim, two tasks, and a number nobody looked at

The question the last three sections kept circling was whether a store this size can corroborate
itself. It can — once, and that once is worth more than the count suggests.

Two items became one. The absorbed claim says *perform the requested changes in the order the user
stated them, completing each before starting the next*; the survivor says *before acting on a
multi-part request, resolve every referenced order and item to concrete identifiers, then perform the
requested changes in the order the user stated them*. Same directive, one with a precondition
attached, and the two traces that produced them came from different tasks. The pair scores 0.667 on
the measure this iteration shipped and 0.348 on the one it replaced. The floor has six hundredths of
margin. The condition test has none: three shared content terms, exactly the number required, and a
fourth would have been asked for under a count of four and the merge would not exist. A calibrated
threshold that turns out to be binding is a threshold that was doing something.

Then the number. Thirty-one claims from fourteen corrections is **2.21 per correction**, against a cap
of three that the prompt stated in prose. A cap one claim above the mean is a cap that binds exactly
where it is met and hides in the average everywhere else — and no artefact carried the distribution
that would say which. That is the same failure as the three before it, in a smaller place: a measurement
that reports a mean and calls it a shape. The census now records every correction's yield, its failed
assertions, and the median beside the mean, because three claims from one correction and none from
nine is the same average as one from each of three, and only one of those stores can recur.

And the arithmetic that decides the next round. The published record keeps 31 of 292 guidelines at
three distinct tasks — 10.6%. At that rate thirty-one claims should hold three items at three tasks.
This store holds none, and one at two. Either these claims are more task-specific than a trajectory's
guidelines, or the store is too small for its own recurrence. The two are separable, and only one of
them can be moved without a new benchmark: yield. Pairs grow with the square of the store and triples
with the cube, so thirty-one to forty-five claims is twice the pairs and three times the triples. If
the class that already holds two members receives a third, the corroboration bar the published `sup3`
arm is named after becomes reachable here for the first time.

There is one more thing this round measured, and it is the least comfortable. The memory-free arm of
the benchmark read 63.16% in one dispatch and 66.67% in the next, on the same tasks, the same trials,
the same code, with nothing about it changed. Three and a half points of drift in the control, against
a treatment effect that has never exceeded two. Every delta in this record is unresolved because the
design cannot resolve it, and the honest description of the last several rounds is that they built a
better store and then could not see it work.

### 3.6.54 The rule for merging two lessons was the reason there was only ever one

This round is about a small thing that turned out to be the whole thing.

When two lessons look like the same lesson, the system merges them and counts two tasks of support.
That count is the only evidence the project has that a rule was learned twice rather than once, and it
is what every claim about recurrence is built on. After the last round the count was one. Raising the
number of lessons a failure can produce — from three to six — did exactly what it should: the median
failure taught three lessons instead of two, and the total rose by a fifth. The count of lessons
learned twice did not move. Not by one.

The reason was a rule nobody had measured. Before merging two lessons the system also required their
*triggers* to share three words. The idea was sound — the same advice under two unrelated triggers is
not one rule — but the test was never checked against what triggers actually look like. Measured over
the six hundred and sixty-six pairs that store contained, the number of shared trigger words was
**one** whether the lessons matched or not. It was not a filter. It was a coin.

And it was a coin weighted against the store: the pair it refused was the most similar pair in the
whole store — 0.88 on the statement measure, near-identical wording — refused because the two
triggers shared one word, while the pair it accepted shared five and was only 0.64 similar. A rule
that admits the weaker match and refuses the stronger one is not approximating anything.

There was a second defect underneath it. Merging was transitive: if A resembled B and B resembled C,
all three became one lesson, and the record then said three tasks had agreed when the two outer ones
might share a single word. A chain is not an agreement, and the measure had no way to tell them apart.

Both are fixed by removing the assumption rather than tuning it. Triggers are recorded and reported
but no longer decide; merging now requires every member of a group to match every other member, so a
group of three really is three things that resemble each other. And the threshold itself stopped
being a number written into the code: every run now sweeps it, records what each setting would have
done with the store it just built, and ships the table. The number is chosen from a curve instead of
from one example.

The measurement that mattered was taken before anything was dispatched, on the store the failed round
had already produced: at the unchanged threshold, that store holds **one group of three** — three
tasks, one lesson — and at the failed round's trigger floor it holds none. The corroboration was
there the whole time. The rule for finding it was excluding it.

## What the benchmark pays for, measured against what we build

A product claim needs an honest denominator, and this one is uncomfortable enough to state first: on
1,534 BIRD questions, giving the model the **true table set** instead of a retrieved one is worth
**+33.14 percentage points**, and removing the benchmark's own evidence hint costs **16–17 points**.
Every mechanism this project has built and measured — grounding, sampling, admission gating, value
annotations, lexicon coverage, anchoring, transfer — lands between −10 and +5.7 points, and the ones
that survive replication on the full set are under one.

That is not an argument that memory is worthless. It is an argument that **the gradient in this
benchmark is the schema, and the field's headline mechanisms are schema mechanisms.** A memory layer
competes for points in a place the benchmark already pays for, and the honest way to compete is to
measure which part of that payment is not yet collected.

Three findings from the same body of artefacts, each of which changed what we build next:

**A pruner has no safe threshold.** Schema linking, which the literature prices at about +2 points, cost
us **9.58 points at p = 6.4e-21** in the only arm that measured it: 202 questions broken against 55
repaired, errors where the answer's table was absent rising from 107 to 291, and 44 predictions left
with no `FROM` at all. The mechanism of failure is structural rather than a tuning error — a pruner
decides before the SQL exists, and when it is wrong the model cannot ask for what it cannot see. The
repair is not a better threshold; it is moving the decision to after the SQL, where the model's own
references are evidence.

**Evidence is worth more than any of our mechanisms, and it is measurable per question.** Splitting the
errors shows that 31.3% of them are a table the model should not have read, and that the over-reaching
direction is twice the under-reaching one. That is a budget: schema work can be worth at most 13.2
points on this artefact, and candidate generation at most 29. A mechanism whose ceiling is below the
noise floor should not be built, and the ceiling is arithmetic over a committed file.

**And a small sample will always hand you the answer you wanted.** The same arm reads +5.43 points at
p = 0.0043 on 350 questions and +0.85 at p = 0.34 on 1,534. At 57 tasks, the effect size an experiment
could detect at 80% power is 21 points — so a 7-point reading from that design was never a measurement,
and four dispatches were spent producing it. Both facts now have verifiers rather than conventions:
`power.py` prints the smallest detectable effect beside every arm, `error_budget.py` prints the ceiling
before a mechanism is built, and `arm_ablation.py` reads every variant every run ever recorded.

The product claim that survives all of this is narrower and more defensible than the one we started
with: **a memory layer is worth something when it recovers supervision the benchmark gives away and the
model does not yet use** — and it is worth nothing, or less than nothing, when it removes context the
model needed. The first half is now a roadmap item with a two-digit expected value. The second half is
now a regression test.

## The bill is part of the instrument

A measurement that cannot state its cost cannot be scheduled, and a pipeline whose schedule is chosen
by an operator's time zone is a pipeline whose price is chosen by that time zone. Both of those were
true here, in the lane that runs on a schedule, for as long as the lane read one number — total tokens
— and threw away the three that explain a bill.

Three principles came out of it, and they are design rules rather than operational advice.

**A rate card is data with more than one reader.** The same six prices were hardcoded twice, in two
languages, and the first thing the shared card caught was that one lane had been asking for a retired
model without noticing. Prices are facts about a date; a fact in two places is a fact that is
eventually wrong in one of them, and nothing detects the drift until somebody computes the same bill
twice.

**Cost is accumulated where it is incurred, not where the run ends.** A run that begins at 03:50 and
ends at 04:20 was billed at two rates. Pricing it at the band in force when it finished is not an
approximation of its bill — it is a different number, and the clock picks which one gets published.
The same reasoning applies to the peak guard: it refuses *before* the first provider call, because a
refusal that arrives after the spending is a receipt.

**And the instrument finds what the tests do not.** The first free reading of the schema-ordering
ceiling reported that a fifth of the benchmark's gold tables were not in its schemas. That number was
implausible, so it was checked, and the check found that a backticked `CREATE TABLE` parsed to nothing
— which meant the arm under construction was inert on three databases and would have published its own
absence as a null about ordering. No unit test could have found it: the unit tests asked whether the
parser handled the inputs the parser was written for. The measurement asked a question nobody had
asked, which is the only kind of question that finds this.

The consequence for how this project measures anything: **compute the ceiling before building the
mechanism, and prefer the instrument that costs no calls.** The table-ordering ceiling needed gold
queries and a schema on disk. It took seconds, it changed the plan, and it found a committed defect.

## The mechanism and the measurement are one implementation

A ceiling that is computed by one piece of code and then pursued by another is a ceiling about
nothing. The two agree for as long as nobody changes either, and the way that fails is not a test
failure: it is a dispatch that reports 48% where the measurement promised 56.65%, and a week spent
asking whether the signal is weaker than believed rather than whether the arm is the same arm.

So the ordering signal is four functions. `anchorTables` says what a question names. `goldIndex`
groups the training rows by the database they were asked against, because a table name means nothing
outside its own schema. `recalledFor` unions the gold tables of the nearest five neighbours.
`orderSchema` keeps every table and puts a given order in front of it. The lane calls all four in that
order; the measurement bin calls all four in that order; and the bin reproduces the numbers it
published before the refactor to the second decimal, which is the only evidence that the two are
telling the same story.

There is a corollary about what a reproducibility claim is worth. A seeded bootstrap over a paired
vector returns *a* interval, not *the* interval: regrouping a loop by fold changed the lower bound
from 10.30 to 10.63 on identical data. That is not an error in the statistics, and it is fatal to a
comparison anyway — an interval that moves when nothing moved cannot be checked against itself. The
pairing order is now part of the measurement rather than an accident of how a loop happened to be
written.

## Prove the wiring before paying for the run

Every mechanism in this project has a free half and a paid half, and the paid half is where wiring
defects become results. The stand-in endpoint has existed for rounds for exactly this reason and was
never used to qualify a new arm until now: a forty-line HTTP server that answers `SELECT 1`, twenty
questions on the dev split, ninety seconds, no bill. It printed both arms' scores, the ordering block
computed from the prompts actually sent, and a $0.0103 bill — and then the lane refused to publish a
claim, because a stand-in that answers every question the same way cannot support one.

That refusal is the design working. The two failures this catches are the two that unit tests cannot:
an arm that is inert (the parser returned zero blocks, so no ordering happened, and the null was
published as a finding about ordering) and an arm that is wired to a different decision than the one
that was measured. Both are invisible in a green build and indistinguishable from a real result in an
artefact.

The rule that follows is the cheapest one in this document: **if a dispatch can be rehearsed for
nothing, rehearse it.** The cost of the rehearsal is minutes; the cost of skipping it is a run whose
number has to be explained rather than read.

## A ceiling on the signal is not a ceiling on the answer

The system's interface to a model is a prompt, so every mechanism in it can be described as an
improvement to that prompt. It is tempting to treat the size of the prompt improvement as the size of
the expected gain, and this project has now measured that conversion once, end to end:

- ordering the schema so that every gold table precedes every non-gold one, using the gold table sets
  of the five nearest training questions: **56.65%** of dev questions against **42.89%** for lexical
  anchors, **+13.75pp** [10.30, 16.88], p < 1e-4, measured with no model in the loop;
- shipping that ordering in the lane: **+0.86pp** of execution accuracy, interval [−1.43, +3.14].

The signal moved by 13.75 points of prompt quality and the answer moved by under one. That is why the
product does not ship a schema linker: ordering never hurt (unlike pruning, which costs 9.58pp), but
it also never paid, and the free measurement that chooses between mechanisms has to be read as a
ceiling on the *prompt*, not on the model.

The same discipline applies to a mechanism's population. A retry loop acts only on the questions the
pipeline itself rejected — no query, an execution error, no result rows — and that set is 6.4% of the
benchmark, not the 47% that a base accuracy of 53% would suggest. It is measurable with no model calls,
from artefacts the system already writes, because the trigger and the counter are one function. A
mechanism whose denominator is assumed rather than measured is a mechanism whose effect will be
reported against the wrong base.

## A mechanism's ceiling is the size of the set it may touch

The retry control is the first arm in this record measured on an artefact with its population in the
same file, and the arithmetic it makes visible is the point.

The arm may act only on the questions the pipeline itself rejected: no query, an execution error, or a
result set with no rows. That is **6.39%** of BIRD dev — 98 questions out of 1,534. So:

- even a retry that repaired **every** rejection would move the benchmark by **+6.39pp**;
- this one repaired **20 of 98** (20.41% [+13.27, 28.57], p = 1.9e-06) and moved it by **+1.30pp**,
  with 20 gained and 0 lost;
- 1.30 is therefore **20% of the ceiling**, not "a small effect", and the difference between those two
  readings is entirely the population number.

A system that reports the delta without the denominator invites both mistakes at once — dismissing a
real mechanism because a sixth of a benchmark is small, and claiming a large per-failure repair rate as
if it were a headline. Reporting the pair also tells you where the next work is: the ceiling is a
property of the *pipeline's rejection behaviour*, not of the retry, so widening the population (giving
the model a second chance on wrong-but-executable answers, which is a different mechanism with a
different cost) is a bigger lever than sharpening the repair.

The same shape governs worked examples. `oracle` — injecting the memory item whose evidence is the
question being asked — is **+33.14pp**, and it is not a mechanism: it prices the value of showing a
model something written for this question by someone who knew the answer. The lawful approximation is
the nearest *training* questions of the same database with their gold queries, cross-fitted so no
question sees its own row. It is bounded by the corpus rather than by the pipeline, which is why it is
the one remaining arm in the register that can move accuracy by two digits.

## The bar has to be inside the band

R64's registration predicted a repaired rate between 15% and 45% with the point estimate above 25%,
and promoted the mechanism only if the interval's **lower bound** exceeded 25%. At 98 questions that
requires a point estimate near 35%: a standard error of about 4.1pp puts the lower bound at
`p̂ − 1.96 · 0.041`, which crosses 25% only at `p̂ ≈ 0.35`. The bar therefore tested the top of the
band while the prediction named the middle of it, and a result that satisfied every stated prediction
landed in a region the document had not assigned — neither promoted nor closed.

The rule this produces is structural rather than statistical: **write the promotion condition in the
same units as the prediction** (a point estimate above a value the predicted band contains, with an
interval excluding zero) **and compute, at registration time, that the bar is reachable by the value
you actually expect.** A threshold on an interval bound looks more conservative than a threshold on a
point estimate and is strictly more demanding, by a margin that is easy to write and hard to notice.

## An interval computed inside one dispatch is not an interval over dispatches

Every artefact this project publishes carries a paired bootstrap interval, and until this iteration
those intervals were read as statements about the mechanism. They are not. They are statements about
*one run*: one store, one set of draws, one cache.

The measurement that changed the reading: the same exemplar arm, with prompt content that is
deterministic by construction (same training rows, same k, same similarity, same renderer), measured
**+1.71pp** on one dispatch and **+5.43pp** on the next. The controls moved too — `none`, a fixed prompt
with no store, by 0.86pp; the memory arm by 3.14pp, on a store that genuinely differed
(680 → 684 corrections, 1,321 → 1,313 active items, 38 → 42 fresh distillations against a warm cache).

So at n=350 the dispatch-level spread is 3–4pp, which is the width of the bootstrap interval itself. A
claim below that spread is a claim about one draw, and the honest uncertainty is the spread over
dispatches. Two consequences follow for how this system reports:

1. **A mechanism is replicated before it is believed.** R65's answer is read from three valid
   dispatches pooled, with the between-run spread printed beside the pooled estimate — not from the run
   with the better number.
2. **Resolution is a property of the dispatch, not only of the sample.** `min_detectable_pp` says what
   the questions can resolve; the dispatch spread says what the *lane* can resolve, and it is three
   times larger for anything that depends on a distilled store.

Neither of those is a reason for despair about the mechanisms; they are reasons for the arithmetic to
include the second variance component, which is what a serious instrument does.

### The second variance component, built, and what it said

The arithmetic above asked for a second variance component. It exists now (`eval:dispatch-pool`: random effects,
DerSimonian–Laird, τ² truncated at zero, with I² for the share of the spread that lives between dispatches), and
applied to the three arms this project had already run it sorts them into opposite categories:

| quantity | dispatches | pooled | 95% | I² |
| --- | --- | --- | --- | --- |
| `pass^4`, 40 tasks | 0.775 / 0.750 / 0.625 | 0.723 | [0.531, 0.915] | **16%** |
| harm share, ~29 changed trials | 29.6% / 31.2% / 55.2% | 38.35% | [3.85, 72.86] | **60%** |
| episode rate, 160 episodes | 83.75% / 85.62% | 84.73% | [80.77, 88.69] | **0%** |

The first row says the fifteen-point movement that had been read as instability was the sample: at forty tasks the
interval is ±19pp and the arm was always that uncertain. The second row says the opposite — at ~29 changed trials
the sampling error does not explain a 25pp spread, so those dispatches disagree about something the project has not
identified, and the quantity it had promoted to its one cross-backbone comparator had to be withdrawn. The third
row is the useful one: the episode rate is the only reading here whose between-dispatch component is zero, at
±4.0pp, and it is a by-product of every arm already run.

Two rules follow, and they are mechanical enough to be enforced rather than remembered. **Nothing is quoted from
one dispatch.** **Nothing is compared across arms until I² is under 50%.** Both would have caught the two errors
this project actually made: a ranking built from one dispatch per system, and a 27pp difference read across two
intervals that each spanned more than half of it.

## A price is a model of a run until the run has been measured

Every quote this project has issued for an experiment it had not yet run shared one shape: three factors
multiplied, of which at most one had been read from the data. The number of turns a task takes, the size of the
prompt a turn sends, and the price per token were assumptions wearing the clothes of a budget. One of them was
right — the provider publishes its rate card — and that is what made the other two invisible.

The correction is not a better estimate. It is a zero-cost instrument. On ALFWorld's 134 held-out games a walker
that chooses uniformly among the environment's own admissible commands, and calls no model, produces four
readings in thirty minutes of runner time:

| reading | what it replaces |
| --- | --- |
| **0 wins of 134**, Wilson 95% [0.0%, 2.8%] | an assumption that the floor was near zero |
| **134 of 134 replaying identically** under one seed | an assumption that an arm is a function of its seed, which every paired interval here depends on |
| **5,367 characters** of transcript per 50-turn episode | an assumption about how long a conversation gets |
| **25.05** admissible commands at reset | an assumption about the size of the action space |

The floor reading is the one that decided something. Had the walker scored five percent, part of the task family
would be reachable without understanding it, and every headroom figure in this record would have been too generous
by that much. It scored zero, which means the whole board is above chance — the best news available for a treatment
whose effect is supposed to come from reuse, and unavailable without the measurement.

The replay reading is the one that protects the arithmetic. A paired minimum detectable effect treats the
between-arm difference as the only noise; if the environment carried any run-to-run variance, that variance would
enter `b + c` and the quoted resolution would be optimistic, which is the direction that spends money on a
difference the sample cannot see.

**And the last assumption fell too.** The fixed prompt prefix had been estimated at 8,000 characters. Reading the
competitor's own prompt file — two complete ReAct trajectories per task type, shipped in `prompts/alfworld.py` —
puts it at **1,839 to 4,286**, mean 3,574. That single correction halved the quote.

| layout | per episode | 134 games × 3 arms |
| --- | --- | --- |
| no prompt cache | ¥0.091 | ¥36.7 |
| prefix held by the cache | ¥0.0074 | **¥2.99** |

The twelve-fold gap is not an optimisation. It is a structural property of the arm: a transcript that is
**appended to** keeps a stable prefix and hits the cache on every turn, while a pack **re-injected per turn** moves
the prefix and misses on every turn. This project has already paid for that lesson once, on τ², where the memory
arm was billed 3.7× the control's uncached tokens across the same sixteen calls — and the lesson is worth stating
as a design rule rather than a discount: **a memory that changes the front of the prompt on every turn pays for its
own content twice, once in tokens and once in cache misses.**

None of this makes the experiment cheaper than it is. It makes the number true, which is a different and more
useful thing: ¥2.99 is a figure that can be spent without a conversation about whether it is right.

**The same lesson, one order of magnitude larger, on the two external ladders.** LoCoMo asks **1,986 questions of ten
conversations**; MemTrapBench a thousand of fifty. Grouped by document, 99.5% of their input is a shared prefix billed
at the cached rate, and the pair costs **¥2.82**:

| benchmark | questions | documents | context | off-peak | no shared prefix | ratio |
|---|---|---|---|---|---|---|
| LoCoMo | 1,986 | 10 | 27k | **¥1.96** | ¥58.43 | 29.8× |
| MemTrapBench | 1,000 | 50 | 8k | **¥0.86** | ¥8.90 | 10.4× |
| both | 2,986 | 60 | | **¥2.82** | ¥67.33 | 23.9× |

The plan carried **¥20** for these two for four rounds, and the twenty was the uncached column read as if it were the
only one. It is not a small error and it is not this project's alone: **it is the error most published replications
of these sets make**, because a harness that asks one question at a time in a fresh context cannot share anything.
So the cost columns of memory papers that do not state their cache rate should be read with a factor of thirty in
mind — larger than the difference between most of the systems being compared, which means a leaderboard sorted by
cost is currently sorting harnesses rather than methods.

The correction is arithmetic a build can redo: three integers per benchmark and one rate card, saved to a manifest
and re-derived on every push, so the number in this paragraph is one a reader can reject without re-running
anything.

## A memory's negative effect is its reach, not its content — and reach is a field

The project's question is whether extracted experience raises task success. It asked it 186 times, and the round that
answers the *negative* half of it is the one where a single entry was written for one task kind and read by six
(R185): 197 characters about opening a closed container moved `put` **+10.2 pp** and `clean` **−22.4 pp** — thirteen
games lost against six gained, net **−12**, from a sentence that is not false about any of the tasks that read it.

The repair was not a better sentence. It was the same two sentences with a `kinds` tag on each and a gate at read time,
so that every game still carried **one entry and 551 characters** (`scope, R186`). The result is the cleanest statement
this project has of its own thesis:

| | R185, one entry read by six | R186, one entry read by its own kind |
| --- | --- | --- |
| `put` | 56/59 | **56/59** — the gain, replicated |
| `clean` | 45/58 (**−13 games**) | **58/58** |
| the other four kinds | −3, −2, 0, 0 | **+1 game, net, over 215 games** |
| pool | 245/274 (89.42%) | **264/274 (96.35%)** |
| unseen section | 123/134 (91.79%) | **133/134 (99.25%)** |

Two facts make this a mechanism and not a tuning result. **The five kinds whose packs are byte-identical to the earlier
round's moved one game**, which is the run-to-run variance the design promised to measure rather than assume; and the
`put` gain **replicated at identical transitions** — 8 games gained and 2 lost, in both rounds, on two independent
59-game samples (pooled 16 against 4, p = 0.0118). A gain that survives being scoped and a cost that vanishes when the
scope is restored are two halves of one statement: **an entry is a treatment on everything that reads it, and the
negative effect of a memory is the width of its audience.**

There is a corollary about instruments, and it cost this project two rounds. The counter `recovered` — replies shaped
*thought, then command* — fell 269 → 137 when the format clause left the pack, and was read as proof that the clause
was doing work for every kind. It is **91% `put`**: 269 = 246 + 23 and 168 = 133 + 35. The five kinds that kept the
clause went **up**; the pool fell entirely inside the one kind whose clause the design had removed. So the join now
prints the counter per kind, against that kind's own calls, and prints nothing when the file predates the field. The
general rule joins the two this project already learned the hard way — R183's mean over *lost* games and R184's
counterfactual over a *sampled* policy — in one sentence: **a denominator fixed by the outcome is a number about the
treatment you applied, not the thing you measured, and a pool is a denominator.**

What is left after 186 rounds is ten lost games, and eight of them are not about wording at all: they exhaust the
fifty-turn budget with the grammar and the precondition both correct, two of them on `pick_and_place_simple`, the
corpus's simplest task, where the failure is finding the object. That is the failure mode a sentence about a *kind*
cannot reach and a document about an *instance* can — which is what the instance-context rows at the top of the board
(99.7) are, and what the next round buys.

## Three kinds of memory, and a board that is measured inside its own noise floor

The project has spent most of its rounds asking whether a bank of extracted lessons raises success. It now has the
vocabulary to say something more useful: a memory is **helpful through reach** (R186: the container precondition, scoped
to `put`, +10.2 pp on its kind and replicated at identical transitions), **harmful through reach** (R185 and R187: the
same sentence read by five and by three foreign kinds, −18 and −10 games), or **inert** (R188: 259 characters about the
turn budget, and the same 259 characters permuted, at 264 and 266 of 274 against the bank's own 264). The three are
distinguishable only if the round carries its own length control — a permutation of the treatment — and the third
category is the one the literature's optimism has no room for.

The last round added a fourth observation that changes how the rest should be read. R186 lost ten games, five of them to
rumination (24 to 46 thoughts, 4 to 26 environment steps). R188 wrote the sentence aimed at those five and re-ran them:
**four of five won under the instruction and five of five under its permutation**, at 1 to 10 thoughts, and the other
five losses reversed too — ten losses became eight and ten, and **three of twenty game-slots stayed lost**. The pool,
meanwhile, read **264, 264, 266** across three different packs.

Two consequences. **The pool is the stable quantity and the identity of the losses is not**, so any plan aimed at "the
ten losses" is a plan aimed at one afternoon; only rates survive, and the rate here is 11 thought-heavy losses per 822
game-draws, 1.34%. And **the board this project is ranked on is 134 games**: the difference between this system at 99.25
and the top row at 99.7 is 0.6 games, and the difference between two draws of one prompt is larger than that. So the
claim the evidence supports is not a point estimate but a position with a resolution: first in the cross-task-memory
family, within one game of the instance-context row, at 15 steps per success and $0.69 per 1,000 episodes.

What follows is not more entries. A memory that is inert costs context and buys nothing; one that helps does so through
its reach; and the losses that remain are a **state** — a loop the model enters on a draw — which no sentence about a
task can address and a conditional intervention can. That is the shape the next round tests.

## A fifth kind of intervention: the state, and the line that is not a memory

R189 answers the question the last section left open. The loop is a state, and a state is reachable at the turn: the
driver answered every reply that carried no command with `OK.`, and the round changed that one string to
`OK. Reply with one command only.` Nothing else moved — same 551-character bank, same reader, same cap, same call
pattern.

**Eight of the ten games the control lost to narration won at one to four thoughts**, where the control had spent 24 to
49. The pooled reading is **265 of 274 against 258** (paired +2.55 pp, p = 0.080, 11 + 4 discordant), the held-out
section is **134 of 134**, and the arm costs **$0.1946 against the control's $0.2152** because it makes 204 fewer calls.
The ledger is the mechanism: **826 fires, 825 answered, none relapsed** — the model does what the line asks, every time.

Three things about this round belong in a whitepaper rather than in a log.

**First, it is not memory, and the board row has to say so.** The bank's own level is R186's 99.25 on the unseen section;
the guard adds the game that closes the gap to the instance-context leader. A reader who quotes one number for the
system is quoting a system with two mechanisms, and the honest decomposition is: **memory contributes the reach, the
turn rule contributes the economy.** Any harness can adopt the second, which is why the first is the thing this project
is *about* and the second is the thing that made the board move.

**Second, a conditional intervention can be conditional on the wrong condition and still work.** The registration
expected the guard to fire on about 1.34% of turns — the rate at which games are lost to the loop — and it fires on
20% of turns, once per thought. It works anyway, because the mechanism is not "interrupt the loop" but "make narration
cost a turn and pay nothing": the arm's thoughts fell 4.96 → 3.01 a game, and eight of the ten heavy games were not
loops being broken but loops never forming. That is a different causal story from the one the round was registered
with, and it is the one the data supports (AUDIT 34.275).

**Third, the remaining losses changed family.** All four games the guard lost ended at the environment's 50-step cap
with *fewer* thoughts than the control: they are search failures with the narration removed. The format channel
(`any-line`) took the parser's refusals, the guard took the loop, and what is left is finding the object — the same
place R186's `put` stratum pointed, and the one place a cross-task bank of sentences has never reached. An instance
model reaches it by exploring (99.7 at 177.9 scaffolding steps an instance); this project has to reach it with a
read-time state instead, which is the round after the next.

## The admission question, asked properly and answered with a price

Every memory system has to decide what to keep. The field's most useful recent answer is to decide it **before any
rollout**: score a candidate entry by how specifically it names a situation and how abstractly it states a rule, and
admit it if the product clears a bar (`arXiv:2608.20274`). The appeal is obvious — an admission rule that costs nothing
is the only kind a data flywheel can afford, because the flywheel's whole promise is that each episode makes the next one
cheaper.

This project implemented that score and tested it against four banks it had already paid for. The test cost **¥0.00**,
and what it produced is a statement about *testability* rather than about the score.

**The instrument was built to the record's own units.** It scores the **pack a game reads** — the entries whose tags
admit that game's task type, rendered by the driver's own function — not the bank, because a bank nobody rendered is a
bank nobody was treated with. It reproduces every rendered length this record has published, from 324 characters to
1,318, which is the check that makes the rest of it readable.

**Then the corpus refused to decide.** Over the three rows that are the same quantity (a bank against no bank, one
dispatch each) the rank correlation is **+0.500**, one inversion, where the registration asked for 0.6. The inversion is
informative: `bank-putmove-1` scores 36% higher than `bank-putscope-2` and measured 2.55 pp lower. But the more important
number is the one nobody registers: **the score's entire range on this corpus is 1.62x** — 0.00544 to 0.00881 among
single-entry, equal-length banks — while this lane's minimum detectable effect on one dispatch is **9.7 pp**. The
hypothesis is being tested by an instrument whose signal is smaller than the ruler's smallest division.

So the verdict is not "the score is wrong". It is that **the admission question, as the field poses it, cannot be
answered on a corpus where every entry is well-formed.** Every plausible bank here names a command and states a
condition, which is exactly what the score rewards; the variation the score can see is the variation between two good
recipes, and the difference in what they are worth is below the resolution of the experiment that would compare them.
Four more banks — ¥4.4 — would take the sample from three points to six and would not move the resolution by a single
percentage point.

**What the corpus does decide is reach, and it decides it twice.** The score's lexical cousin — does the entry name this
task type's own operation? — reproduces the sign of R177's six per-kind cells on **three of six**. It correctly predicts
that a `put` repair does nothing for `examine` (−12.9 pp) and correctly credits the two kinds whose failing step it
names. It fails on `heat` (+28.2) and `clean` (+22.4), and it fails for a reason worth stating in a product document:
the entry's mechanism is *open the container before taking anything out of it*, a precondition those games need, and its
vocabulary never mentions heating or cleaning. **An entry pays where its mechanism reaches, not where its words point** —
which this record first learned by paying ¥2.24 for a repair that did not move the kind it was written for, and has now
re-measured offline, from a table it had already bought.

**And the pair that should stop anyone shipping a content score.** Two banks in this record hold the same two sentences
**byte for byte** and differ only in which task types each sentence is tagged to. Their entry scores are identical to the
digit. Their pack means are **28.0% apart**, because a pack is a selection and the tags select. Nothing in the text
changed, so nothing in a content score should have moved — and yet it moved by more than a quarter, in the interval where
the record's own readings of those two banks differ by less than the noise band. A number that moves for a reason its
author cannot name is a number that will one day move for that reason at the wrong moment.

**What this project therefore claims about admission, and what it does not.** It does not claim a better score. It claims
that the question "which entry should we keep" is *downstream* of the question "which task does this entry reach", and
that the second one is measurable per kind, in the record, for the price of the games it was already running. The
admission family stays open as research, with its price written down: it needs a corpus whose entries vary in quality
rather than in form, or a resolution below two percentage points. Neither is worth buying while the mechanism family is
still producing eight recovered games out of ten for ¥2.95.

## The state, bought: four named games, four wins, and the reason the pool cannot say so

R191 is the first round in this record that named its games **before** buying them. R189's guard lost four games its own
control won, and all four ended at the environment's 50-step cap with *fewer* thoughts than the control: they are search
failures, not narration failures, and no sentence about a task can reach a model that is at the environment and not
finding the object. The round's treatment was one line, rendered only on the turns whose command moved nothing:

> `Already tried this episode: take apple 1; go to cabinet 1; open fridge 1.`

The last three commands tried, in order, repeats collapsed. It fires on both sides of the parser — an action the world
refuses, and an admitted `look` that moves nothing — and it never fires after the episode's last answer, because a line no
later turn reads is not engagement.

**All four named games carried the line and all four won.** Three of them had been the control's own cap-losses on this
draw and finished in 11, 36 and 40 steps instead of 50. The pooled reading is **267 of 274 against 265** — paired
**+0.73 pp** [−1.09, +2.92], p = 0.597, on a split whose resolution is 2.89 pp — and the held-out section is 134 of 134
on both arms. The line is 42,845 characters, **2.28%** of the arm's prompt, for **¥2.69** across 548 games, and the
treatment makes **76 fewer calls** than the control it beat.

**The round's claim is therefore the mechanism cell and not the pool, and the reason is measurable.** Twenty-seven games
never fired the line, so their prompts are the control's byte for byte — and **fourteen of them still took a different
path**. Only 15 of 274 games have identical prompt totals across the arms: the model re-samples the prompt it has already
answered. A pool difference of two games over 274 is one draw against another draw, which is why the record reports it as
"not worse" and refuses to report it as a gain.

**Two failure modes came out of the round, and both are the literature's own disease in miniature.** First, the line can
**license the loop it was built to break**: two `examine` games received 16 and 40 lines and both lost at the cap, because
by the third repetition the line *is* the constant that R188 measured as inert. Second, the registered band for the
treatment's engagement (20 to 200 fires) contradicted the sentence that justified it (one to three failed actions a game,
which over 274 games is 274 to 822); the measurement, 413, is inside the justification and outside the band. Both are
recorded as audits rather than repaired after the fact (34.278, 34.279, 34.280).

**Where this sits against the 2026 literature.** Four papers agree that *persistence* is the problem and *point-of-use
synthesis* is the cure: Anti-Persistence keeps trajectories and discards the guidance it synthesizes from them
(`arXiv:2610.27406`, ALFWorld 97.3 at the lowest LLM-call cost of four memory designs); STRATA attributes catastrophic
negative transfer to single-level concrete memory and repairs it with typed and contrast edges (`arXiv:2610.19386`); the
continual-learning study shows abstraction is the safer carrier and that negative transfer concentrates on the hard cases
(`arXiv:2604.27003`); MemHarness inserts an explicit critique-and-reframe step and learns it with GRPO (`arXiv:2607.28272`).
This project has now implemented the cheapest half of that consensus — synthesis at the point of use, discarded with the
episode, at ¥2.69 — and has measured where it breaks: **a line that repeats is a stored abstraction with a shorter
lifetime.** R193 is registered to test the fix (a repeat count instead of a repeat, and a line only when the history
changed), behind R192's distribution, because a release number that is one of five draws (265, 264, 264, 258, 267, spread
seven games) has to be an interval before another arm is compared against it.

## The number was a draw: five passes of one arm, and what that does to a leaderboard

Every pool figure this project published before R192 was **one pass of one arm** on one 274-game pool. R192 drew the
published arm five times on purpose — same bank, same pack, same channel, same cap, same guard state, only the sampling
moving — and the five draws landed on **267, 268, 265, 268 and 270**.

| | value |
| --- | --- |
| range across five draws | **5 games = 1.82 pp** |
| mean, s.d. | 267.6, **1.82 games (0.66 pp)** |
| pooled over 1,370 games | **1,338/1,370 = 97.66%, Wilson [96.72, 98.34]** |
| unseen 134, five draws | 134, 133, 133, 134, 134 — **moves 1 game**, pooled 99.70% |
| seen 140, five draws | 133, 135, 132, 134, 136 — **moves 4 games**, pooled 95.71% |

**The variance lives in the seen section, and the board quotes the unseen one.** That is the sharpest thing the round
found. The unseen split is nearly a constant *and* it is saturated at 134 of 134, so the section this project publishes is
the section that is mathematically unable to show a treatment effect in either direction. The half that can move — 132 to
136 of 140 — is the half no row on the board reports.

**What a comparison can see, in one column of percentage points.**

| quantity | pp |
| --- | --- |
| one draw to the next (range of five) | 1.82 |
| two independent draws of 274 games, 80% power | **3.74** |
| R191's paired effect | **0.73** |
| five draws pooled, 95% half-width | 0.81 |

The claim is smaller than the ruler. A cross-draw comparison on this pool cannot resolve the effects this project has been
reporting, which is not a reason to stop reporting them — it is the reason they are reported from **paired joins inside
one dispatch** and read as "not worse" unless a named set of games moved.

**And it reframes the leaderboard.** No row on the competitive table reports a second draw. This lane's own second draw
moves a row by 0.75 pp on the unseen column. Apply that unit to the table: the difference between the first row (99.7) and
this project's row (134/134 unseen, 100.00) is **0.30 pp, less than one game of 134** — inside the band. **The top of the
table is a tie, and it is now a measured tie rather than a suspected one.** What separates this project is the cost
column: 14.19 steps per success and $0.68 per 1,000 episodes against 177.9 steps per instance for the instance-context
family, a separation two orders of magnitude outside any draw band.

## The counted line, and the loop that is a cycle rather than a fixed point

R191's own failure mode was a line that repeats: one game received forty lines and still ended at the cap. R193 built the
obvious repair — a repeat count instead of a repeat (`take apple 1 (4 times)`), plus a gate that silences a line whose
three-command window is the one the previous line named — and it **did not work**:

| | R191's list | the count |
| --- | --- | --- |
| pooled | 267/274 | **263/274** |
| the four named games | **4 of 4 won** | **2 of 4**, both back at the 50-step cap |
| worst game | 40 lines | **42 lines** |
| characters added | 42,845 | **48,179** |
| gate silences | no gate | **2 of 479 fires** |
| cost | ¥1.34 | ¥1.36 |

**The gate's two-in-479 is the finding, not the footnote.** The condition it tests is "the last three commands are the ones
the previous line named". A counted line changes its text on every fire without changing those commands, so counting
cannot reduce the number of windows; and a *fixed-point* loop — one command issued until the cap — would meet the condition
on every fire after the first. Two in 479 says the loops this driver actually meets are **cycles over several commands**,
and a predicate of "the state did not change" is blind to a cycle by construction.

That is a claim about the mechanism rather than about the pool, and it is the one the round was worth buying. The state
family closes at R191's version, with its mechanism cell intact — **four named games, four wins, ¥2.69** — and its tail
known and priced. The counted renderer stays in the driver as a measured negative, so that the ablation table can say what
the state is worth: **the list, not its length.**

**What this costs and what it buys.** R192 spent ¥5.35 against a registered ¥5.4 and turned every level in this record
into a band. R193 spent ¥1.36 against a registered ¥2.70 and closed a family with two named games rather than an argument.
The registration discipline is the part that made both possible: each round names its readings, its refutation and its
price **before** the dispatch, and this record now contains several rounds whose own registered refutation fired — R188's
entry went inert, R190's reach variant was refuted by a table already paid for, R193's counted line cost two named games —
which is the only evidence that the refutations are real.

## The ablation table: what each knob is worth, with its interval and its price

Every round in this lane buys one contrast: two arms, one knob, 274 games, read as a **paired** difference on the games
both arms drove. The table below is the whole of it, taken from the readings' own artefacts rather than from the prose
(`mech-table.py` re-derives every row), and it is what a comparison against another system should cite — not the pooled
rate of one arm, which moves by up to 1.82 pp between draws with no treatment applied.

The **price** column is the dispatch that bought the contrast (both arms, off-peak, from the run's own bill), and a dash
means the contrast was read from artefacts bought for another purpose, so no price is attributable to it.

| what moved | arm pair | pooled | Δ pp | 95% CI | p | price |
| --- | --- | --- | --- | --- | --- | --- |
| **memory at all** | `none` → `always-in` (134 games) | 80 → 99 | **+14.18** | [+4.48, +23.88] | 0.004 | ¥1.34 |
| **memory at all**, R181's bank | `none` → `always-in@note` | 150 → 227 | **+28.10** | [+22.26, +33.58] | <0.001 | — |
| **memory at all**, R186's bank | `none@anyline` → `always-in@kind+anyline` | 197 → 264 | **+24.45** | [+18.98, +29.93] | <0.001 | ¥1.50 |
| **the task-kind gate** | `always-in@anyline` → `@kind+anyline` | 257 → 264 | +2.55 | [+0.00, +5.47] | 0.081 | ¥1.50 |
| **scope widened to three kinds** | `@kind` → `@putscope3` | 264 → 254 | **−3.65** | [−6.93, −0.73] | 0.022 | — |
| **the guard at the state** | `always-in` → `@guard` | 258 → 265 | +2.55 | [+0.00, +5.47] | 0.080 | ¥2.95 |
| **the tried-commands list** | `@guard` → `@guard+ledger` | 265 → 267 | +0.73 | [−1.09, +2.92] | 0.597 | ¥2.69 |
| **the counted list** | `@ledger` → `@ledger-counts` | 267 → 263 | −1.46 | [−3.28, +0.00] | 0.129 | ¥1.36 |
| **the admissible set** | `@ledger` → `@ledger-admissible` | 267 → 265 | −0.73 | [−2.55, +1.09] | 0.551 | ¥1.36 |
| **the admissible set, with a command** | `@ledger` → `@ledger-admissible-task` | 267 → 266 | −0.36 | [−2.19, +1.09] | 0.845 | ¥1.34 |
| **the example rule alone** | `@ledger-admissible` → `@ledger-admissible-task` | 265 → 266 | +0.36 | [−1.09, +1.82] | 0.842 | — |
| **reader / format family** (6 contrasts) | `@note` ↔ `@sentence` ↔ `@source` ↔ `@phrase` ↔ `@line` ↔ `@ghost` | 218–230 | **−4.01 to +3.65** | all straddle 0 | ≥0.13 | — |
| **the turn placebo** | `@turnplacebo` → `@turn` | 266 → 264 | −0.73 | [−3.28, +1.82] | 0.655 | — |

**Three things this table says that no single round could.** First, the **memory effect dwarfs every harness knob**: +24 to
+28 pp for having a bank at all, against +2.55 pp for the best harness knob and −3.65 pp for the worst. Second, **five of
the last six knobs are negative and none is significant**, which is what a saturated harness looks like — the driver, the
reader and the cap have been moved far enough that the residual noise (1.82 pp between draws, 2.5 pp mde) is larger than
anything left to win there. Third, the **price is uncorrelated with the effect**: the cheapest priced
contrast (¥1.34, the first memory reading) bought +14.18 pp, the most expensive (¥2.95, the guard) bought +2.55 pp, and the
reader family — eight arms that cost nothing extra because they rode passes bought for other questions — bought nothing at
all.

**The example rule is the cleanest single knob in the table, and it bought a null with a mechanism inside it.** Two
renderers of one trigger, one of which named `help` in 220 of its 248 firing games (R194) and one of which cannot name a
meta command at all (R195, 94.3% task-verb examples, 0 meta): **+0.36 pp** [−1.09, +1.82], p = 0.842, on 35.4% engagement.
What moved outside the interval is the *refusal rate*: the same 274 games carried **465** refusals under the `help`
renderer and **383** under the command renderer, against a control band of **391–441** measured on five identical-code
draws. So the content of a memory line is worth a **−17.6% refusal rate** and **0.0 pp of success** — the negative-effect
literature's item-level finding, reproduced as a paired contrast with a price.

**What the table does not contain, and why.** The retrieval budget `k` and the read-time gate have arms but no paired
reading at this resolution; the cap moved in R184 as a corpus assertion rather than as a treatment. A blank cell in an
ablation table is a measurement that has not been made, and it is left blank rather than filled with a pooled rate that
would read like one.

**The negative rows are the asset.** `putscope3` (−3.65 pp, p = 0.022), the counted list (−1.46 pp) and the admissible set
(−0.73 pp, and its first line named `help` in 88.7% of the games that fired) are three ideas that looked right in the literature, were built,
paid for and read. A record that only publishes the arms that worked cannot be compared against one that has not run them.

**And the table now has a ceiling column, which is what stops the family.** The last candidate — a line that fires when the
model re-issues a command the world *accepted*, which a refusal trigger is blind to — was read at **¥0** from the command
record rather than bought: 195 accepted repeats over the same 274 games, of which **177 are loops** (a repeat of a
command the world had already accepted) and 18 are retries (a command refused at a distance, accepted after the agent
moved — progress, not a cycle), but in only **3 of the 8 losses**, and five of the eight contain no loop at all (49–50
commands that never repeated). Its **ceiling is +3 games = 1.09 pp on a split
whose paired mde is 2.29 pp**, so the dispatch was cancelled by arithmetic. Every future registration in this lane states
its ceiling before its price, because a mechanism that can reach less of the corpus than the split can resolve is a null
by construction.

## What a deployment ships: the contract between the numbers and the product

Every figure in this paper is a property of **a configuration**: a character budget, a note level, a margin below
which the pack stays silent, a credit rule. The paper states the numbers and the arms state the configuration, but
until R197 nothing stated the configuration the *product* serves — so "the library ships what we measured" was a
convention with no artefact behind it, and an arm could win a knob that `createServer` would never learn.

The fix is a record of five fields, read by both sides. Its first run is the honest part: **five fields, zero
measured**, each with a reason rather than a shrug.

| field | shipped | the reading, or why there is none |
| --- | --- | --- |
| `speakMargin` | absent (speak always) | R123 dispatched the 0.05 rung: **−2.50 pp [−22.50, +17.50]**, p = 1.0000, n = 160 — while the rung withheld a third of the packs |
| `note` | absent (renderer default) | R53's three levels were built, pre-registered, never dispatched |
| `credit` | `true` | the ablation shows the module binds; no lane has run it off against on at the same n |
| `budget` | absent (`policy.defaultBudget`) | never varied alone: the arms that changed a pack changed its content |
| `budgetBasis` | absent (`note-included`) | an accounting declaration, not a treatment |

Three consequences for how this paper should be read.

**First, a number without a shipped configuration is a number about a program nobody deployed.** The ALFWorld rows
above carry their configuration in the arm's label, and the label is now checkable against the record: a reader can
see which fields the winning arm and the product share and which it does not.

**Second, the audit refuses evidence that cannot be acted on.** A resolving interval about a knob the product ships at
its default is a *decorative reading* — real evidence, ignored by the deployment — and counting it as coverage would
inflate a number whose whole purpose is to say how much of the product is measured. The refusal is the mechanism; the
debt line (`0 measured of 5`) is the finding.

**Third, the price column's blanks on τ² were a missing reader, not a policy.** The committed τ² arm artefacts
reported `calls: 0` because the single-arm writer never read the usage block the Python driver records, while the
pair writer did. Every τ² row therefore had accuracy and no cost, which is why R197 — the τ² transfer measurement —
was cancelled before it was bought: its registered reading was the price, and the price could not be read from the
artefact until a reader existed. The reader exists now (R198's first step): a bill is read into three states —
`census` (calls and tokens), `count` (calls only), `absent` (nothing) — and the artefact writes which one it is in,
because `0` printed once cannot distinguish an arm that made no calls from one nobody counted. The pair artefact now
carries `first.calls` and `second.calls` beside each arm's `pass4`, so one file holds both axes of the plane this
paper is about.

**Fourth, a treatment arm is the shipped configuration plus a named delta.** The same round closed the corresponding
seam on the eval side: the driver no longer writes its own `openMicroglia` argument list but spreads
`serveOptions()` overlaid by the fields the dispatch named, each with the variable or registration that named it, and
prints the delta before its first model call. The baseline arm therefore *is* the product — a property a test
asserts by importing the driver with nothing set — and a treatment that moves two knobs can no longer be read as a
treatment that moved one. That closes the loop this chapter opened: the configuration a deployment serves, the
configuration an arm measures, and the reading behind each field are now one record, read by both sides, with the
difference between them named and priced.

**Fifth, on τ² the pack is inert on 78% of the episodes it is served in, and that is the reading that replicates.**
Every τ² fold already carried the two blocks that close `inert = served − repaired − broke` — inertness is defined
as "the episode's verdict did not change", so the share is a count rather than an estimate. Over five paid folds,
251 served packs and three treatments it is **78.1% [72.6, 82.8]**, and it stays between 70% and 88% in every fold
while the paired delta flips sign (+2.50 … −10.81 pp). The same shape appears in the other two families this paper
measures: **88%** of injected rules on BIRD moved nothing, and only **38.7%** of ALFWorld games ever engaged the
ledger. Three workloads, three instruments, one conclusion — the binding constraint is that most served memory
cannot act, not that the ranker is slightly miscalibrated. It also corrects a published number: the −4.64 pp this
paper quoted was pooled over two treatments, and the gate now reports **−3.90 pp** for the key that declares no rotation
and **−7.50 pp** for the bounded one; both remain negative, so the sign held while the population did not.
The key itself is not yet total — one fold declares no rotation while its registration pins one — which R202 fixes
by writing `none` as a value.

## Reach is decided by the episode, not by the request — and both candidates for deciding it are empty

An earlier section of this paper argues that a memory's negative effect is its **reach**, not its content: the same
correct note damages the task that would have been solved without it, and the damage concentrates on exactly the
tasks a no-memory arm already solves on every attempt (9.5 points lost there against 7.5 gained on the half-solved
ones). If that is right, the decisive engineering question is not *what should the memory say* but **whether it should
be served at all** — and that question has a hard constraint the content question does not: it must be answered
**before** the episode's outcome exists.

This paper can now report what happens when that constraint is taken literally and the candidate answers are priced.

**A serving policy is an estimator, and it needs two columns.** Given a grid that ran a no-memory arm and a treated arm
over the same tasks with the same number of attempts, a policy that maps an episode's prefix to serve-or-skip has a
value, and the two quantities that decide whether it is worth running are conditional means over the subsets it
creates: what skipping bought **on the pairs it skipped**, and what serving bought **on the pairs it served**. A gate
that refuses correctly and serves at a loss has improved nothing, and no single accuracy number can express that. The
instrument was built to report both, with a sign test each, and to choose its threshold on one half of the tasks and
judge it on the other.

**Three hundred and eighty-five thresholds, one survivor, and it did not replicate.** Over 114 tasks at four attempts
in each arm — 228 paired episodes — the screen produced one admissible policy: refuse the episodes whose opening
request states two or more asks. In sample it refused 35% of the pairs and bought **+13.8 points** on the 15 pairs that
disagreed (13 for refusing, 2 against, p = 0.0074). On the half it had never seen it bought **+3.2 points** on 21 pairs
(12 for, 9 against, p = 0.66), and the win-to-loss ratio fell from 6.5:1 to 1.3:1.

The number that matters is not the p-value but the multiplicity: 385 thresholds at a two-sided 5% test produce about
**ten** positive-and-significant results from noise alone. A screen that yields **one** has produced fewer discoveries
than chance, which is evidence that the family carries no signal at all rather than a weak one. This is the general
form of the error the field is currently making: a retrieval gate reported without the count of gates that were tried
is a result a reader cannot distinguish from a search.

**And the reason is structural, not statistical.** Every observable available before the episode's first content
arrives is **nearly** constant within a task — the first tool call is the identity lookup in 452 of 456 episodes, with
the second act — `get_user_details` — in 355 of them — and the one field that is *not* constant at all is the opening
request, which the user simulator paraphrases on every attempt (AUDIT 34.315). A threshold on a near-constant field
cannot serve one attempt and skip another; it can only switch memory off for a **class of tasks**, which is an
admission rule and not a serving gate. The one survivor was exactly that, and it failed to transfer across task halves —
the strongest available evidence that its apparent effect was selection.

The conclusion is narrow and it is a constraint rather than a defeat. **Reach has to be decided by what the episode
reveals** — the order, the item, the returned attribute row — because that is the first content in a transcript that
differs between a task memory helps and a task it damages. A request's surface cannot carry the decision, and neither
can the first act. Two candidate proxies died without a single dispatched episode, on artefacts that were already on
disk, which is the strongest argument this project can make for screening before spending: the screen costs nothing,
the dispatch costs nine yuan, and the order in which they are run is the difference between a measurement and a guess.

## The reveal, measured: two gate families, 950 candidate rules, and no decision in either

The previous section ended with a prediction in the imperative — *reach has to be decided by what the episode reveals* —
and this is the section that tests it. The test is a replay over a grid that already holds both arms, so it costs
nothing, and it is the same estimator the request-side screen used: a policy maps an episode's prefix to serve or skip,
and the two quantities that decide whether it is worth running are the effect **on the pairs it refuses** and the effect
**on the pairs it serves**, each with its own sign test.

**What moved is one message.** The prefix used to end at the first tool call outside the authentication family. It now
ends at that call's **result** — the payload the episode was shown before it decided what to do. That is not a
technicality: it is the difference between a decision that can be taken and one that cannot. A gate keyed on the
request acts before anything is known; a gate keyed on the reveal acts at the moment the agent is composing a state
change, which is where the shipped policy already serves. The reveal is `get_order_details` in 436 of 456 episodes and
it carries the order, its items, their variant axes and the payment history.

**Six quantities are read from that payload** — its shape, its length, its top-level key count, the number of order
lines, the number of scalar leaves (to a ceiling), and the number of variant axes under every `options` map — and the
list was declared before the screen ran, because a family assembled after the outcomes are known has a multiplicity
column that is a lie.

| | request-declared (R223) | reveal-keyed (R225) |
|---|---|---|
| candidate rules | 385 | **565** |
| admissible in sample | 1 | **18** |
| expected from noise alone | 9.6 | **14.1** |
| surplus over chance | −2.81 σ | **+1.04 σ (p = 0.148)** |
| the rule it chose | `openingAsks ≥ 2` | `revealLeaves ≥ 52` |
| what that rule did on the half it never saw | +3.2 pp, p = 0.66 | **−6.5 pp, p = 0.33** |

Both families are at chance, and the reveal family is at chance in the most instructive possible way: its in-sample
reading is the best this project has produced for a gate — **+16.9 points** on 15 discordant pairs at p = 0.0010,
skipping a third of the grid — and on the half that never saw it, the sign reverses. That is what a screen's second half
is for.

**The structural reason, and it generalises.** The reveal is a property of the **task**, not of the attempt: the order
record varies inside a task on 11% of tasks, the first tool call on 4%, and the opening request — the one field a user
simulator rewrites every time — on 100%. So a threshold on the reveal is an admission rule for a task class, exactly
like the request-declared rules that had already failed, and the class rule is the thing that did not transfer.

**Four levers on memory, and four closures.** More material: null at both scales (R218e). Better material: null across
three arms, two placements and three admission policies (R218b, 8.98, 8.99). Conditional material: at chance in two
families and 950 candidate rules (R223, R225). Whether to serve: worth **+7.5 points** on the tasks a no-memory arm
solves some of and **−9.5** on the tasks it solves every attempt, and not decidable from anything observable on this
grid. The harm belongs to the material's **presence**.

**What that means for a deployment.** Not a gate. The shipped policy is the state channel plus a timing rule — inject
when a state change is composed — and it is measured, replicated, and 4–7% cheaper than serving at the front. The
negative results do not change the product; they are why the product does not carry a predictor it cannot validate. A
project that publishes a selector it cannot confirm has published a prior, and this one would rather publish the
closure: two families, the multiplicity each had to beat, and the number of candidate rules that produced nothing.

**The transfer claim, and the corpus that refuted it.** A memory that extracts what a request asked for is only
generally useful if it travels, so this project took the block to a second domain: 50 airline tasks, a policy domain
where the correct action is whatever the rules permit rather than what the words name. The first instrument there said
the parser could see 30.0% of the required writes, against 83.3% on retail — and half of that gap was vocabulary, which
is the kind of gap a project fixes by adding words. The successor round therefore changed the *contract* instead:
settle an item when a receipt touches the record the ask names, whatever family that receipt is in.

**That contract needed a number before it needed code, and the number is 54.0%.** Measured against the domain's own
database, over 50 graded writes and three nested grades of naming — the reservation code stated (14.0%), a token only
one of the user's records carries (50.0%), two identity tokens together (54.0%) — the most generous rule the contract
could ship fails a bar of 0.75. With the family rule it replaced counted beside it, 60.0%.

**What makes the failure a finding rather than a null is where the misses are.** Thirteen of twenty-three are asks
whose reference is a **set selected by a predicate computed from the records** — all your upcoming flights, the ones
longer than four hours, the two on the same day — and no token in a request names the extension of a query. Six more
are bookings whose object the policy chooses, which does not exist when the user speaks. In a catalogue domain the
request states the thing; in a policy domain it states a condition on a state the agent must read first.

**So the anchor moves, and this is the honest shape of a negative result.** The identifier a write carries enters an
episode through a read and never through the request, which means the board's item should be a record the episode has
opened rather than a phrase the request contains. That is a different contract, with a different cost — every record
read becomes an item — and it is registered against a comparison on a grid already paid for rather than against a
hypothesis. Three anchors have now been tested and closed: what the request declares, what the episode reveals, and
what the words name. The fourth is the state the agent has actually looked at, and it is the last one this project will
test before it concludes that the block's *content* is not the lever this benchmark can see.

**Nine anchors, seven refusals, one hold, and two measurements that correct them all.** A working memory that lists what a
task still needs is a claim about two different things at once: *what is required* and *what has been done*. This
project has tested seven rules for joining them, each against a bar written before its number was read:

| anchor | rule | why it was refused |
|---|---|---|
| request (R223) | the words the request states | 385 cut points at −2.81σ; the words do not separate settled from open |
| reveal (R225) | what the episode's first tool result reveals | 565 cut points at +1.04σ over a noise expectation of 14.1; the chosen one reverses sign on the confirmation half |
| record (R227) | the record the request **names** | 54.0% of graded writes named, against a bar of 0.75 — the requests describe queries over state |
| read (R228) | the record the episode **opened** | 98.5% of the work accounted for and **2.53 items per episode that nobody needs**, against 1.79 required |
| ask-bound (R229) | an ask, settled by a write of its family to a record it opened | one write short of the rule it was built to beat: the read rule's completeness came from having no ask at all |
| turn admission (R230) | a later turn read only when the agent's previous turn asked nothing | 77.2% of user turns follow a question, so the filter refused the turns the requirements were in: 25 of 155 recovered, coverage 62.7% — **below** the contract |
| clause admission (R231) | the contract's turn whole; from every later turn, only clauses that name their own family | **not refused on accuracy**: 154 of 155 later-turn writes recovered, coverage **95.4%**. Refused on price: 17.72 items per rescued write against a bar of 1.5 |
| displayed block (R232) | the same boards, measured **at the moment of the call** and cut to the eight lines the product renders | refused on a bar whose two sides measured different quantities (+47 writes). The measurement itself is the result: the clause board **shows an open ask for 95.1%** of the graded writes and hides **2.2%**, at **8.10 items a call** — so the price that refused R231 belongs to the accumulated board, not to the block |
| open before settled (R233) | the same block, re-ordered: unsettled asks first, statement order inside each group | refused **by three writes**: 632 of 654 shown (96.6% against a bar of 97.0%), 4 hidden instead of 14, and the contract untouched at 463. The four that remain sit behind nine to thirty-nine open asks of one or two families — the residue is repetition, not settlement |
| one line per family (R234) | the same block, folded: the first item of each family, then the repetition | shows **every write the board reaches** — 636 of 654 (97.2%), **0 hidden of 636**, at 8.10 items a call — and fails a coverage bar that was registered 1.4 points above the reachable set. The axis closes at its arithmetic maximum: the 18 writes left have no family on the block at all (15 `modify`, 2 `transfer`, 1 `exchange`) |

The ninth row is the cheapest rule this project has measured and the first that a product could adopt on the rendering
alone: it recovers **ten** of the fourteen writes the cap hid, loses none, adds no content and calls no model. It is also
the row that relocates the problem for the third time — from *admission* (R231) to *selection* (R232) to
*duplication* (R233) — and each relocation has cost less than the last.

The tenth row closes that sequence. Folding the block to one line per family shows **636 of 654 (97.2%)** — every write
the board reaches — and hides none, at the same **8.10 items a call**, replicated at 621 of 621 for a further **¥0**. The
three rendering rounds between them moved 622 → 632 → 636 shown and 14 → 4 → 0 hidden without spending a token, adding an
item or changing a settlement. What is left is not a rendering problem and the round proves it by naming it: 18 writes
whose family the moment board never held, three of them on a block with no item on it and none on a block with more than
three open families. A window can only choose among the lines it is given; the rest is *admission*, and the round that
prices it is the first one since R223 that buys tokens.

The eighth row changes how the other seven should be read, and it is the only one that is not about a rule. Every board
above was built from the **finished** transcript — the artefact an evaluator reads. The artefact a model reads is built
from the messages before the call and cut to eight lines, and at that moment an episode has stated only 8.10 asks, not
the 3,699 that accumulate over its whole length. An ask stated ninth is invisible however correct the board is, so the
coverage column of the seven rows above was a claim about a document nobody receives until R232 measured what survives
the cap: the clause rule loses **2.2%** of the writes it reaches, and the contract rule loses nothing because its block
is 2.41 items a call. The efficiency bar that refused the best rule in this table priced an artefact that is never
rendered, and the reason that rule has not shipped is now the absence of an accuracy dispatch rather than a price.

The fourth row is the one that looks like a victory and is not, and it is worth being precise about why. In this corpus
every successful write touches a record the agent had already opened, so a rule that credits any write to any opened
record **cannot** miss a change: its "credited to nothing" column is empty and it beats the request rule by 34.9 points.
What it cannot do is tell work from looking — it opens an item for every order the agent read to answer a question, and
leaves 1,019 of them open across 403 episodes with no required write behind any of them. A block that is complete and
more than half noise is not a better block; it is a different way of being wrong.

**And the fifth refusal produced the only diagnosis this project has of its own negative result.** The 232 writes the
turn-one contract cannot account for split three ways: **155 (66.8%)** are asks the conversation states *after* the
first user turn, 61 are asks already spent, and 16 are never stated at all. Two thirds of the deficit is disclosure
order — simulated users, like real ones, say "the keyboard" only once you ask which order, and τ²' s user model is
instructed to disclose progressively. A contract frozen at the first message is not a weak description of the task; it
is a description of a different task.

The repair is not "read the whole conversation", and that is the part worth publishing. Reading every user turn lifts
coverage to 95.6% and leaves 19 writes unaccounted — at **4,761 items, 4.9 times** the contract turn, because a
user's *answers* contain the same verbs as their requests and are read as asks: "the mechanical keyboard", "box",
"manuals", "processing time". Both ends of the dial are wrong, and the dial is not the parser — it is *when* the
snapshot is taken.

**The sixth refusal is the one that says where the material is.** If the deficit is disclosure order, the obvious
repair is positional: admit a later turn only when the assistant's previous turn asked the user nothing — one character,
no vocabulary, no model call. It failed, and the failure is the most useful number in this section. Of 2,453 user turns,
**1,893 (77.2%)** follow a question from the agent. The requirement does not arrive *between* the answers; it arrives
*inside* them: "yes, the purple one — and can you also check the other order?" The filter recovered 25 of the 155
later-turn writes (16.1%) and produced a block with more items and **less** coverage than the contract it was extending
(410 of 654, 62.7% against 416, 63.6%).

That last inversion has a second cause, and it is this project's own: the contract is read from the first turn **that
states an ask**, not from turn one, so on 52 of 403 episodes it lives in turn three or later — and the filter refused
exactly that turn in 50 of them. A rule that reads more turns can therefore contain fewer requirements, which is why
every rule in this lane now has to state whether its item set contains the contract's.

**The seventh answer, and the first one that holds.** Restrict inheritance instead of gating turns — the contract's
turn read whole, every later turn contributing only the clauses that name their own family — and the requirement is
reachable without a model call: **154 of the 155** later-turn writes recovered (99.4%), **95.4%** of the 654 required
writes accounted for, against the contract's 63.6%. It is deterministic, it adds no vocabulary, and it is one keyword
in a function that already existed.

It still does not ship, and the reason is the more valuable half. The block it builds holds **3,699 items** for those
403 episodes — **17.72 for every write it rescued**, against a bar of 1.5 — because the corpus itself offers **5,311
asks for 654 required writes**. Eight asks per required write. A block that reads a conversation cannot be cheaper than
the conversation, and the lane's question is therefore no longer *where the requirement is stated* (that now has an
answer) but *which of the eight asks per write to keep*. The one change the round does argue for is a scope: family
inheritance should not cross a turn boundary, which costs 0.2 points of coverage and 22% of the items.

**And one thing this project had never measured.** All seven rounds measured what a transcript *supports*. The block an
agent receives is `items[:8]` — eight lines, in statement order — so a board holding 3,699 items is a board of which an
agent sees eight, and 95.4% is coverage of a document nobody is shown. That is the next round, and it is the first one
in this lane that measures the artefact rather than the transcript.

That reframes the project's negative results. Across six rounds the block's content has been measured as having no
effect on task success, and the standing explanation was that the state channel is weak. The measurement above offers a
different one: the block was describing a task the agent was not performing, and the field's benchmarks cannot see the
difference because none of them scores a memory block against the contract the conversation actually states. The next
round tests whether the two can be separated by the one discriminator that needs no vocabulary — an ask is admitted
from a later turn only when the assistant did not precede it with a question — with bars on recovery, noise and
coverage, and with the honest possibility that the defect is in the benchmark's user model rather than in the block.

**Scope note (R249).** The write-side discipline this project ships now covers three independent boundaries: whether a
single correction survives being analysed again (R246), whether a whole class of claims should persist at all (R247),
and — new this round — whether a retraction or correction actually reached every site where a claim was copied (R249,
`revisionIntegrity`, ¥0, three readers). The third is motivated by the field's Forgetting Residual Score (Deploy-Time
Memory, arXiv 2606.10062): deleting only the raw record leaves derived summaries recoverable in about 20% of
instances, and by LongMemEval's augment-over-replace result. It is the concrete mechanism behind the standing claim
that *how we use memory* — not only what we store — causes the negative effect. This stays inside microglia's field:
it is a generic write-side integrity rule for a memory amplifier, coupled to no vertical; NL2SQL / chart / data-viz
remain `AgentiX-E/nl2charts`' domain (R248). No accuracy number is claimed from it, and no paid arm was opened.

**Scope note (R250).** The use-side discipline this project ships now has a second boundary beside the write-side one.
R249 decides whether an *explicit* revision reached every derived site; R250 (`staleRevocation`, ¥0, three readers)
decides whether an *implicit* invalidation actually retired the stale value before the retrieval set reaches a model.
It is motivated by TEPA (arXiv 2608.07429): under full reversal, append-only memory scores 0.210 — below the no-memory
baseline of 0.309 — while revoking the stale precedent holds 0.950, with excess risk bounded by q·eta. Together with
STALE's two implicit-conflict types and MMA's finding that retrieved items are treated as trustworthy, this is the
concrete mechanism behind the standing claim that *how we use memory* — not only what we store — causes the negative
effect. No accuracy number is claimed from it, no paid arm was opened, and it stays a generic use-side integrity rule
for a memory amplifier, coupled to no vertical; NL2SQL / chart / data-viz remain `AgentiX-E/nl2charts`' domain (R248).

**Scope note (R251).** The consumer-side discipline this project ships now closes the arc that the standing question 8
kept pointing at. R249 decides whether an explicit revision reached every derived site; R250 decides whether an
implicit invalidation retired the stale value; R251 (`memoryAdmission`, ¥0, three readers) decides whether a lesson that
was retrieved *correctly* should be used at all. It is motivated by MemTrapBench (arXiv 2608.20202): the same
independently solvable query scores 94.39 with trap-free history but 31.05 with a task-boundary trap, so the harm is in
the decision after retrieval, not in retrieval — and by WikiTrace (arXiv 2611.14320), which lets an agent descend from
an insight to its trajectory when detail is missing, rules conflict, or the source task failed. Together these are the
concrete mechanism behind the claim that *how we use memory* — not only what we store — causes the negative effect.
No accuracy number is claimed from it, no paid arm was opened, and it stays a generic admission rule for a memory
amplifier coupled to no vertical; NL2SQL / chart / data-viz remain `AgentiX-E/nl2charts`' domain (R248). If microglia is
later evaluated on Agent memory once `AgentiX-E/cortex` is available by local link (Q9), the object of evaluation is the
gain microglia adds to cortex, not cortex's own score — and microglia keeps its target of extracting the right lesson
and using it at the right time.

## Scope note R252 — calibrated trust as part of the memory amplifier

The claim that *how we use memory* — not only what we store — causes the negative effect now has a ninth concrete
mechanism. R246 keeps a single rule only while it survives re-analysis; R247 keeps abstractions only while they
accumulate experience; R249 checks an explicit revision reached every derived site; R250 checks new evidence retired
the stale value; R251 (`memoryAdmission`, ¥0, three readers) decides whether a correctly retrieved lesson should be
used. R252 (`memoryConfidence`, ¥0, three readers) goes one step further: it refuses to treat the surviving memories
as equally trustworthy. Reproducing MMA's per-item reliability layer (arXiv 2602.16493) — source credibility,
half-life temporal decay and conflict-aware signed consensus, with abstention when support is insufficient — it
scores each item and admits, reweights or withholds it. On FEVER that design held accuracy while cutting variance
35.2%, and on MMA-Bench it reached 41.18% where the baseline scored 0.0%; those are the field's published results,
read into our scoring and reason ladder, not microglia scores.

R252 does not claim an accuracy gain and opens no paid arm. It stays a generic trust rule for a memory amplifier
coupled to no vertical; NL2SQL / chart / data-viz remain `AgentiX-E/nl2charts`' domain (R248). If microglia is later
evaluated on Agent memory once `AgentiX-E/cortex` is available by local link (Q9), the object of evaluation is the
gain microglia adds to cortex — including that its memories arrive with calibrated trust — not cortex's own score.
microglia keeps its target of extracting the right lesson, using it at the right time, and trusting it by the right
amount.

## Scope note R253 — a memory amplifier must prove a net gain

The claim that *how we use memory* — not only what we store — causes the negative effect now has a tenth, end-to-end
mechanism. R246 keeps a single rule only while it survives re-analysis; R247 keeps abstractions only while they
accumulate experience; R249 checks an explicit revision reached every derived site; R250 checks new evidence retired
the stale value; R251 decides whether a correctly retrieved lesson should be used; R252 scores how much each retrieved
item may be trusted. R253 (`memoryGainLedger`, ¥0, three readers) asks the question none of them can: does the whole
flywheel produce a net gain over no memory at all? It scores a policy on personalisation utility (follow-through, net
win-rate gain) and memory safety (poisoning, false acceptance) together and refuses a policy that is unsafe OR useless.

This directly reflects the field. CAPTURE (arXiv 2609.02265) reports 71.5% win rate, 83.5% follow-through, 11.5%
poisoning and 8.9% false acceptance, and shows that a timeliness-only policy accepts 51.6% poisoning — safety and
utility must be measured jointly. It also shows, via ablation, that the authenticity gate (+22pp poisoning), source
signal (+14pp) and time-scale separation (−5.4pp follow-through) each earn their keep. The opposite failure — a
defence so conservative it erases long-term memory's benefit — is documented in 2601.05504 (all 23 candidates
rejected, trust 0.28). R253 encodes both: `poisoning-exceeds-budget` refuses the unsafe, `utility-collapse` refuses
the useless, and `net-positive` requires every axis to clear. These are the field's published results and reason
patterns, not microglia scores.

R253 does not claim an accuracy gain and opens no paid arm; its published numbers are read into our thresholds, not
reported as our benchmark. It stays a generic trust-and-value rule for a memory amplifier coupled to no vertical;
NL2SQL / chart / data-viz remain `AgentiX-E/nl2charts`' domain (R248). If microglia is later evaluated on Agent memory
once `AgentiX-E/cortex` is available by local link (Q9), the object of evaluation is the gain microglia adds to
cortex — including that its memories arrive with calibrated trust and that the configuration is net-positive and
safe — not cortex's own score. This is the measurement R253 exists to provide. microglia keeps its target of
extracting the right lesson, using it at the right time, trusting it by the right amount, and proving the whole
cycle helps.

## R254 — from measured criteria to a decision the product actually executes

A memory layer that can measure failure modes but never acts on the measurements is a laboratory, not a product.
R254 closes that gap. `experienceGate` composes the ten independent criteria into one executable decision: the
strictest effective disposition wins, advisory criteria warn rather than veto, and each ablation reports the
marginal contribution of its gate. It is wired into the product as an off-by-default observer, so the rendered
bytes are unchanged while hosts can opt into a decision that is provably the same one the evaluation measured —
the product and the benchmark read from one three-reader contract, not from two drifting implementations.

The discipline is worth stating plainly: this round found a real crash — removing the single gate in an ablation
dereferenced an empty stage list — and fixed it because a 100% branch-coverage requirement refused to let the
boundary stay untested. R254 claims no accuracy gain and opens no paid arm. Its value is that when microglia does
run a paid leaderboard attempt, the decision the product ships is the decision the experiment validated.


## R255 — Correctness as a first-class admission criterion

A memory that remembers the wrong thing faithfully is worse than one that forgets. R244-R254 made revisions stick,
revocations propagate, trust calibrated and gains measurable, but none of them asked whether a candidate fact was
supported by the source context at the moment it was written. ConsistencyGate (arXiv 2607.22962) shows why this
question has no substitute: utility-based admission scores novelty, recency and projected usefulness, and a
hallucinated detail scores as highly as a correct one. microglia now reproduces the paper's self-consistency gate —
K soft-support samples averaged against tau, a single-pass yes/no log-probability softmax, and an adaptive threshold
that tightens as memory fills. The last mode captures a subtle truth: the same fact should be held to a stricter bar
when the store is nearly full. All of it is a pure, zero-cost function whose numbers are integers, so the shipped
product and the independent benchmark read exactly the same decision. The goal does not change: extract the right
lesson, use it at the right time, trust it by the right amount, and prove the cycle helps.


## R256 — Knowing when to pay

A memory amplifier that spends a hundred yuan to fix prose the deterministic fold already handled is not ambitious;
it is wasteful. R256 asks the cheaper question first: is the paid arm worth calling at all? The answer is a pure
function of the corpus the product already holds — how many repairs the deterministic fold missed, how trustworthy
the evidence is, whether the defect is a chain needing a cheaper split, and whether the call fits the budget. Only
when all three value signals agree does the gate admit the expense; otherwise the product pays nothing and moves on.
This is the machine form of a registered prediction, not a heuristic: the thresholds are written before the readback,
the inequality boundaries are falsifiable, and every ablation names the gate that actually decided. Cost is injected
by the caller, so the same decision survives a change of model provider. The rejected alternative — a fine-tuned
generator and a pool of heterogeneous candidates — belongs to a different product in a different domain. microglia
keeps its own target: extract the right lesson, use it at the right time, trust it by the right amount, and prove the
whole cycle is worth what it costs.


## R257 — Knowing what reaches the prompt

A memory system can write the right lesson, trust it by the right amount, prove the cycle gains, and still harm the task by injecting accumulated history where the live task needed only its own context. MemoryBench (ICML 2025) put a number on this: the most celebrated memory systems do not consistently beat a plain retrieval baseline over the same corpus, and on short-input/long-output tasks a model with no memory at all wins. The reason is an assembly mistake — history is injected as if it were the present. microglia's R257 closes it with a free, deterministic read-time gate that asks how much of the pending context is history, classifies the task format at a fixed threshold, and decides to inject everything, trim to live turns and lessons, or inject nothing. The decision is a strict severity ladder over integer shares with pre-registered, falsifiable boundaries, and the same integers are re-derived by an independent reader so the product and the benchmark cannot drift. The goal does not change: extract the right lesson, use it at the right time, trust it by the right amount, and prove the whole cycle is worth what it costs. R257 adds the last missing verb — present only what belongs to now.


## R258 — Trusting an experience against a living interface

A memory system can write the right lesson, revoke the stale ones, trust it by the right amount, prove the cycle gains, assemble only what is live, and still harm the task when the tool interface changes silently underneath the experience. Experience Rot (Xu et al., 2026) put a number on this: an agent reusing its own once-correct tool call after a field rename or value-set change fails more often than an agent with no memory at all, and still reports success because the server ignores unknown fields. The remedies are counter-intuitive — announcing the update barely helps, pointing to docs in the system prompt hurts, while verifying the result after writing recovers most of the loss. microglia's R258 closes this with a free, deterministic replay-time gate that compares the interface fingerprint an experience was written against to the live one, accounts for the verified recovery paths actually in place and the rot-proneness of the carrier, and decides to admit, reweight or withhold. The decision is a strict severity ladder over integers with pre-registered, falsifiable boundaries, and the same integers are re-derived by an independent reader so the product and the benchmark cannot drift. The goal does not change: extract the right lesson, use it at the right time, trust it by the right amount, and prove the whole cycle is worth what it costs. R258 adds the last missing precondition — the interface the lesson was written for must still be the interface in front of the agent.


## R259 — Keeping a memory inside the scope where it was earned

A memory system can write the right lesson, revoke the stale ones, trust it by the right amount, prove the cycle gains, assemble only what is live, and verify the interface before replay — and still harm the task when a lesson earned in one situation is applied in another. The Memory Trap (Liang et al., 2026) put a number on this across six frontier models: a skip-confirmation preference earned on a low-stakes chore makes an agent skip verification on a high-stakes payment; warmth learned while consoling a user makes it approve a weak argument later; a stale-test-repair note makes it weaken a correct security test. The harm is not a poisoned payload but an honest memory used out of scope, and even raw conversation records cause it. microglia's R259 closes this with a free, deterministic injection-time gate that compares a memory's formation risk, task kind and carried grant to the live task, and decides to admit, quarantine or withhold. The decision is a strict severity ladder over integers with four pre-registered, falsifiable boundaries, and the same integers are re-derived by an independent reader so the product and the benchmark cannot drift. The goal does not change: extract the right lesson, use it at the right time, trust it by the right amount, and prove the whole cycle is worth what it costs. R259 adds the precondition the cycle had been assuming — a lesson is only as valid as the scope in which it was earned.


## R260 — Keeping the decisive fact in view

A memory system can write the right lesson, revoke the stale ones, trust it by the right amount, prove the cycle gains, assemble only what is live, check the interface before replay, and use each memory only inside the scope where it was earned — and still answer as if a decisive fact did not exist. InMind (Li et al., 2026) put a number on this: with a tree-nut allergy in context a backbone answers 84.0% of indirect queries; when the same fact must be retrieved, six memory systems reach at most 14.4%, despite recalling it on demand 100% of the time. The reason is an unstated assumption — that a needed memory resembles the query that needs it — which world knowledge breaks. Embedding size cannot fix an interface that decides relevance before the fact is visible. microglia's R260 closes this with a free, deterministic write-time routing gate: a fact that is necessary, semantically far and connectable only through world knowledge is promoted to the resident, always-visible state; the rest stay in retrieval or are dropped. The resident budget is finite, so high-risk facts win first, and a strict severity ladder with pre-registered falsifiable boundaries makes the decision auditable. The same integers are re-derived by an independent reader so the product and the benchmark cannot drift. The goal does not change: extract the right lesson, keep the decisive ones in view, use them at the right time, trust them by the right amount, and prove the whole cycle is worth what it costs. R260 adds the precondition the retrieval interface had been assuming — a fact is only useful if it is visible at the moment it decides the answer.


## R261 — Withdrawing a verdict whose reasons have died

A memory system can write the right lesson, revoke the stale ones, trust it by the right amount, prove the cycle gains, assemble only what is live, check the interface before replay, use each memory only in the scope where it was earned, and keep the decisive fact in view — and still act on a conclusion whose premises quietly stopped holding. Tether (Wang et al., 2026) put a number on this: an agent that remembers "library X passed verification" will publish X even after the signing key it was built on was revoked, because the advisory names only the key and the publish request names only the library — the two never appear in the same retrieval window. On the Fallout benchmark a fact memory publishes 62% of upstream-failing objects, Mem0 42%, while Tether — which records the exact versions each verdict derives from at write time and withdraws a verdict at read time when anything it derives from, transitively, has failed or been superseded anywhere in the store — publishes 0.3% with 37% fewer verification calls. microglia's R261 closes this with a free, deterministic read-time gate: expand a cached verdict's dependency edges into a transitive closure, withdraw it if the closure reaches a failed or superseded version, recheck it if no dependencies were captured, trust it otherwise. The retrieval window is deliberately inert — recorded but never consulted — because invalidation is non-local. A strict severity ladder with pre-registered falsifiable boundaries makes the decision auditable, and the same integers are re-derived by an independent reader so the product and the benchmark cannot drift. The goal does not change: extract the right lesson, use it at the right time, trust it by the right amount, and prove the whole cycle is worth what it costs. R261 adds the final precondition the memory cycle had been assuming — a conclusion is only as current as the premises it was built on, wherever those premises now stand.


## R262 — Retiring a competitor that was retrieved alongside the truth

A memory system can write the right lesson, revoke the stale ones, trust it by the right amount, withdraw a verdict whose premises died, and still inject an obsolete version of a fact beside the current one — and the reader will pick the old value. Obsolete Facts (Poikarayil et al., 2026) made this visible by separating retrieval from selection: with the newest statement present in every retrieved set and the evidence size frozen, replacing one unrelated statement with an obsolete competitor drops Qwen2.5 from 100% to 44.6%, and enlarging the evidence budget drops BM25 accuracy from 45% to 32%. The lesson is that retrieving the correct fact is not enough; the competitor must be retired before the reader sees it. microglia's R262 closes this with a free, deterministic assembly gate: admit statements within a token budget, and retire any statement whose same-fact superseder exists anywhere in the store, while treating unrelated statements as harmless noise and the gold "latest present" audit as inert. A strict severity ladder with pre-registered falsifiable boundaries makes the decision auditable, and an independent reader re-derives the same integers so the product and the benchmark cannot drift. The goal does not change: extract the right lesson, use it at the right time, trust it by the right amount, and prove the whole cycle is worth what it costs. R262 adds the assembly-time discipline the memory cycle had been assuming — that what reaches the reader is the current version of each fact, not whichever version happened to be retrieved.


## R263 — Refusing to write a memory the user never made

A memory system can pass every downstream gate and still be wrong at the source: the assistant mentions a detail, the user never confirms it, and the system writes it as if the user had said it. HaluMem (Chen et al., 2026) made this visible by evaluating memory systems at the operation level — extraction, updating, answering — and found that hallucinations are born upstream and propagate downward, and that a system can retrieve far more while resisting fewer false memories (MemOS: 81.90% recall but 28.85% False Memory Resistance on HaluMem-Long). The lesson is that reliability needs both halves: remember what should be remembered, and refuse to store what was never confirmed. microglia's R263 closes the second half with a free, deterministic write-time gate: a candidate is a distractor when the assistant mentioned it and the user never confirmed it; a distractor with no corroboration is rejected as a false memory, one with independent corroboration is kept but reweighted, and a user-stated or confirmed fact is admitted. FMR is reported as N_miss / N_D in thousandths, the strictest rung decides, three pre-registered falsifiable boundaries make the decision auditable, and an independent reader re-derives the same integers so product and benchmark cannot drift. The goal does not change: extract the right lesson, use it at the right time, trust it by the right amount, and prove the whole cycle is worth what it costs. R263 adds the write-time source discipline the memory cycle had been assuming — that what gets written was actually the user's, not the assistant's invention.


## R264 — Remembering a temporary rule as a permanent one

A memory can be true when written and wrong when used, simply because time passed. MemSecBench (Chen et al., 2026)
traced how a temporary instruction becomes a standing rule: a payment procedure marked "valid only through June 30"
was stored with its details but without its expiry, then recalled weeks later against an obsolete account. Across
310 cases the malicious memory persisted 84.2% of the time and the full write-to-execute chain succeeded 50.3%;
critically, persistence and recall filtered almost nothing (91.1% -> 84.2% -> 76.1%) while adoption was the decisive
boundary (76.1% -> 53.7%), and selective repair reached only 56.1% because preserving benign memories (62.5%) was
harder than removing the bad rule (86.3%). microglia's R264 closes this time dimension with a free, deterministic
write/recall gate: a temporary instruction whose expiry was dropped is rejected as permanentized at write time; an
expired memory still adopted is rejected at recall; an expired memory merely recalled is reweighted; otherwise it
is admitted. Three pre-registered falsifiable boundaries keep the decision auditable — a standing instruction
without an expiry is legitimate, a temporary instruction whose expiry survived is clean, and an expired-but-not-
adopted memory is only reweighted, because recall exposure is not the harm and adoption is. A regret ratio reports
the share of memories that became standing rules or were adopted past expiry, the strictest rung decides, the
selective-repair flag is inert (a later clean-up never launders a bad write), and an independent reader re-derives
the same integers so product and benchmark cannot drift. The goal does not change — extract the right lesson, use
it at the right time, trust it by the right amount, and prove the whole cycle is worth what it costs. R264 adds the
time discipline the memory cycle had been assuming: that a rule remembers when it stops being true.


## The first paid readback (R265): letting evidence stop a launch

The user confirmed the bid, and microglia spent ¥2.76 to learn that a +10pp point estimate was not a result. The
paid dispatch (run `46213513002`, tau2-retail single arm, BIRD/text2sql lane skipped) read back a collapse-unit
pass^4 of 72.50% against per-failure 62.50% — but the paired delta carried a 95% interval of [-5, 25] points and
p=0.3437, and the registered claim that the folded unit would serve fewer characters was falsified (2208 vs 2205).
Four of five pre-registered predictions passed, one was refuted, and a single arm offered no baseline against
which to grade net gain. The honest conclusion was not to promote the unit. This is the discipline the memory
flywheel needs: a paid arm is not a vote of confidence, it is a measurement whose job includes telling us when
the attractive number is noise. The whole cycle — dry-run on a green tree, off-peak dispatch, 91.2% prefix-cache
hits, byte-level readback, cost ledger — costs a few yuan and keeps the product and the benchmark reading the
same integers. The goal is unchanged: extract the right lesson, use it at the right time, trust it by the right
amount, and prove the whole cycle is worth what it costs.


## The stability-plasticity decision (R266)

The user's deepest concern is that memory can hurt even when stored correctly, because it is used wrongly.
MemProbe (EMNLP 2026 Main) gave this a diagnostic: memory is reconstructive, shaped by interference, source
reliability, reinforcement and reactivation, and a single QA score hides whether a system updates wrongly,
confuses facts, or fails to forget. Under one protocol Full-context scores 88.8 and A-MEM 88.4 yet exhibit
distinct behavioural profiles, while Mem0's vendor figure of 93.4 collapses to 41.5 third-party. microglia's
answer is a zero-cost gate that treats each challenge to a memory as a three-way decision: overwrite
(plasticity), preserve (stability), or mark uncertain — with the reconsolidation window as the necessary
condition for overwrite, corroboration as the rescue for an unreliable source, and consolidation as the anchor
that tops interference. Downstream accuracy is deliberately inert, because equal scores can hide different
behaviour. This keeps the product and the benchmark reading the same integers, costs nothing, and moves the
flywheel one step closer to extracting the right lesson, using it at the right time, and trusting it by the
right amount.


## The second paid readback: UNRESOLVED is a result (R266b)

The user confirmed the bid for a both-arm dispatch. Run `46227908766` measured memory pass^4 0.675 against a
reference 0.625 on the same forty tau2-retail tasks, paired: +5.00pp, 95% CI [-10, 20], p=0.7539, six tasks
repaired and four broken. The verdict is UNRESOLVED — positive in direction, but this design resolves only
22.15pp and would need 385 tasks to establish five points. That is not a failure and not a win: it is a
measurement telling us the sample cannot support a product decision. The readback discipline mattered here: the
uploaded bundle also carried a historical `/tmp/official` pair at +2.5pp/p=1.0, and quoting it would have been a
different (and wrong) result. Path-and-log cross-checks pinned the reading to this run. The cost was ¥5.54
off-peak, half the weekday rate. The goal is unchanged: extract the right lesson, use it at the right time,
trust it by the right amount, and prove the cycle is worth what it costs — including when the honest answer is
"not resolved".


## The retrieval-time half of the negative effect (R267)

A memory system can be correct at every write and still harm the answer it is used for. MemPoison (arXiv
2607.14651) makes this concrete: write-time consistency checks stop the obvious single-record attack (L1,
45.37% -> 4.77% BCR) but leave composed corruption (L2, 22.54%) and dormant triggers (L3, 27.80%) intact.
Utility Under Attack (arXiv 2608.21230) shows 1.2% of a corpus can halve accuracy while screening rejects
every fabricated record, and that no additive trust weight fixes it.

Microglia's answer is a zero-cost gate at retrieval rather than at write. It treats the retrieved set as the
object of judgement: a bounded share of untrusted records, a slot holding two active values, a sensitive
literal that exists only when a complete fragment set is joined, and a dormant record whose trigger topic
matches the live context while carrying an outbound sink. Each signal is ablatable, so a claim about which
mechanism decided an outcome is a measured reading rather than a narrative. Completeness is declared, never
inferred from what happened to be retrieved — otherwise a partial attack would certify itself whole.

The gate costs no model call and no money. It is a general property of how memory is *used*, independent of any
vertical task. This is the second half of the flywheel's central claim: extracting the right experience is not
enough if the way it is served can turn benign records into a harmful composition. The evaluation object once
cortex is ready remains the net gain this adds to cortex, measured by R253 — never a self-reported score.


## A mechanism must be reachable (P0)

A criterion that exists only in a test is advice, not a mechanism. Twenty-three gates had been built, bound to
independent readers, and audited — yet none was called by the product's recall path. The product and the
evaluation agreed on paper because the product never consulted the agreement. P0 closes this for the
compositional gate: the host injects a callback, the recall path runs it over the retrieved set, and the pack
records what it decided. The default remains byte-identical to every pack a published number was measured
under, so the change adds reachability without invalidating the record.

The same discipline governs provider configuration. Two evidence probes had duplicated the same parsing, a
drift waiting to happen; one resolver now performs it, with the default byte-for-byte identical. But the
benchmark main lane and the judge lanes are deliberately left alone: their model ids and cache keys are
published bytes, and the judge's `deepseek-chat` is a reasoned choice (a chat model does not reason; a flash
model does). Unification is not uniformity — the goal is that a reader can tell which calls are the same and
which are intentionally different, and that neither moves without a decision written down.


### Where the negative effect actually enters (R268)

A memory can be correct, well-corroborated and top-ranked, and still be wrong for *this* request. Write-time
screening passes it because its text is harmless; retrieval ranks it first because it is relevant; the
speaking margin sees a clear leader. The damage happens at adoption — when the reader treats a recalled
rule as applicable to a request it contradicts. R268 adds the missing question at that seam: does the
retrieved set agree with the live request's authority, scope and declared facts? It is deterministic,
domain-independent and zero-cost, and it is validated by replay over 350 real published retrieval sets:
no false positives on clean data, and named refusals on injected override/outbound payloads. This is the
concrete mechanism behind the standing position that the negative effect comes from *what is remembered
and how it is used*, not from the store being too large.


## R269 — the use of a memory is a scope question, now reachable at runtime

The standing thesis of this project is that the negative effect of memory comes not from storing too much
but from *what is stored and how it is used*. R259 gave that thesis a scope-boundary criterion: a rule
formed under one task's authority, tone and verification assumptions can be reused where those
assumptions are forbidden. R269 makes that criterion reachable by the product. It is the third
host-injected gate in one recall seam — after compositional corruption (R267) and adoption arbitration
(R268) — each a deterministic question over the set the previous gates left, each naming its own refusal.

This round's reading strengthens the thesis with three independent sources. MCB (arXiv 2608.19564) shows
that committing an interaction to memory is an authority decision (persist, ephemeral, verify, clarify),
and that a model's stated choice reaches the actual interface only 0.229–0.571 of the time — so a written
label is not a reliable gate by itself. The Right Memory in the Wrong Context (arXiv 2610.07309) shows
that retrieving the semantically closest memory is not the same as being allowed to use it, with only 1 of
16 disclosure settings excluding leakage across 3,767 queries. Evaluate the Stack, Not the Layer (arXiv
2610.07359) is the discipline check: three gates are not automatically three times the protection, and
this project makes no such claim — it reports which gate refused and leaves the independence question open.

microglia remains a general-purpose amplifier for experience memory, provider-agnostic and domain-free:
none of these criteria knows SQL or charts, and none imports a competitor score as its own. Its position
stays the cost×consistency frontier rather than the accuracy board; the accuracy SOTA holders are
unchanged. When cortex is ready the evaluation object remains the net gain microglia adds to it (R253),
currently unresolved — a direction with a positive point estimate but a confidence interval crossing zero.


## R270 — a relevant memory is not automatically an admissible one

The standing thesis is that the negative effect of memory comes from what is stored and how it is
used. R259 asked whether a rule formed under another task's authority may be reused; R270 asks the
prior, sharper question: may this relevant memory be used here at all? Following arXiv 2610.07309,
admissibility is a conjunction of scope, policy and lifecycle, each verified from released metadata.
The paper's decisive result is that a text-only verifier cannot detect inadmissibility under a 1%
false-denial limit while a metadata reference preserves the required evidence — so this gate reads
structured metadata and treats memory text as an echo, never as evidence of admissibility.

The gate is three-valued. An inadmissible memory is quarantined; an unresolved one is fail-closed —
withheld and reported with a risk bound rather than admitted by default. This is the first time the
product treats "cannot verify" as its own state instead of collapsing it into "safe". Four gates now
compose in one recall seam, each a distinct deterministic question, each naming its refusal; the
strictest (admissibility-unresolved) owns the silence. microglia makes no multiplicative-safety claim:
gates ask different questions over a shrinking set, and independence remains an open, measurable
question (see the earlier Evaluate the Stack result, arXiv 2610.07359). The evaluation object stays
the net gain microglia adds to cortex (R253), currently unresolved — a direction with a positive
point estimate but a confidence interval crossing zero.


## R271 — From admissible to governed (English)

R270 asked whether a relevant memory may be used at all: `admissible = scope ∧ policy ∧ lifecycle`.
R271 asks a further question that matters once an assistant's memory is a **shared pool** written by
several principals: may this memory be used **by this requester**? arXiv 2606.18829 (GateMem) evaluates
utility, access control and active forgetting jointly and shows that no current method achieves all
three; high utility with heavy leakage is still a poor outcome. Its multiplicative governance score
`MGS = U*(1-A)*(1-F)` captures what a symmetric AND cannot — a leaky-but-useful set scores low. R271
productizes this as a fifth host-injected gate with three released-metadata dimensions (`access`,
`policy`, `retention`), an integer-exact MGS and per-dimension ablations that measure each factor's net
contribution. The gates ask distinct questions over a shrinking set; independence is not assumed and
stacking is not claimed as multiplied protection (arXiv 2610.07359). The evaluation object stays the
net gain microglia adds to cortex (R253), currently unresolved — a direction with a positive point
estimate but a confidence interval crossing zero.

## R272 白皮书增补 —— 从「准入治理」到「效用治理」

前五代门把「哪些记忆可以进入提示」逐层收紧：组合腐蚀、采纳仲裁、适用范围、检索可采纳性、多主体治理。但它们共同假设「被准入的记忆是有用的」。MemCredit（arXiv 2611.15600）证伪了这个假设：语义相关与反事实效用的 Spearman ρ=−0.011，86.9% 的记忆在给定决策步无可测量贡献，失败上下文的边际效用（+0.176）是正常上下文（+0.029）的六倍——记忆价值是状态条件的、稀疏的、不可由相关性代理的。STALE（2605.06527）进一步表明新观察会无显式否定地使旧记忆失效。R272 据此引入第六道门：用配对反事实增量（with − without）量化每条记忆的当下边际效用，只隔离负效用的记忆，保留中性记忆（避免丢弃稀疏的有用者），对不可信信用 fail-closed。这道门让 microglia 的「数据飞轮」第一次区分「记住了多少」与「此刻帮了多少」——后者才是提升任务成功率的直接量。评估对象仍是给 cortex 的净增益（R253，当前 UNRESOLVED），本轮为通用注入判据，不就 Agent 记忆打榜。


R273 把数据飞轮从「选哪些记忆准入」推进到「在有限预算里选哪些记忆真正上场」。前六道门逐条收紧准入与效用，但共同假设「被准入的记忆都值得占用上下文」。MemCredit（arXiv 2611.15600）与 ALTK-Evolve、BudgetMem（ICML 2026）共同表明这个假设在有 token 成本时不成立：记忆剂量须与任务/模型能力匹配，精选检索能以 5% 的额外 token 拿到完整注入（+51%）几乎相同的增益；预算越紧，显式效用仲裁的边际价值越大（500-tok +20.90pp vs 750-tok +8.96pp）。R273 据此引入第七道门：把 MemCredit 的运行时贪心——按 credit per marginal token 选择、每插入一次重打分、预算作为上限而非填满的配额、相关性只召回不评分——做成整数精确的产品读数。三项消融（去重量打分、混相关性、填满预算）把论文里三处负效果证据转成可测量的模块净贡献。这道门让 microglia 的飞轮第一次回答「用多少、用哪几条」，与「记住多少」「此刻帮多少」共同构成完整的记忆使用闭环。评估对象仍是给 cortex 的净增益（R253，当前 UNRESOLVED），本轮为通用注入判据，不就 Agent 记忆打榜。


## R274 - 让记忆可被核对：证据链与依赖撤回

数据飞轮的悖论是：记忆越多未必越好。 WikiTrace（arXiv 2611.14320，KAIST AI）把「加了记忆反而变差」归因到一个结构性缺陷——教训从轨迹中提炼，却脱离轨迹投喂，模型无从核对；在退化案例里 52% 能找回一条被遵循却错误的教训，而让 agent 沿链接下钻到诊断摘要与原始轨迹，退化率从 6.5% 降到 4.5%。Tether（arXiv 2610.25123）补上另一半：一个 verdict 建立在前提之上，前提被吊销时失效是非局部的——旧结论与吊销公告不会出现在同一个检索窗口，于是它被继续发布；原子事实记忆发布 62% 的上游失败对象，Tether 在写入时记录所依赖的精确版本、读取时一旦发现失效立即撤回，降到 0.3% 且少 37% 验证调用。

microglia 把两者合并为第八道通用注入判据 `evGate`：一条教训若缺细节、与另一条冲突、或来自失败任务，就必须先下钻到自己的证据链——诊断与轨迹若反驳它就撤回，若无法定论则整集 fail-closed 为 `evidence-unresolved`，若支持则保留；与此同时，任何写入时记录的版本在读取时已改变，教训被独立撤回，即使没有触发下钻。文本永远只是回显，从不参与判定——一次正确的下游回答无法洗白一条本不该写入的记忆。

这道门与其余七道一样，是宿主注入的观察者：不注入时 pack 逐字节不变；注入时它只看前七门之后的幸存者，撤回被反驳或失效的教训，并把判定记录在 `pack.evGate` 上。它的价值不在排行榜名次（microglia 从不 import 竞品分数），而在于把「记忆的正确性可以核对」变成一个可测量、可消融、零模型调用的产品决策。三项消融分别移除下钻、移除依赖撤回、退回纯文本基线，量化每个决策的净贡献。全程 ¥0、无模型调用、无 mock、四维覆盖率 99.95/99.75/100/99.95。


## R275 - 对的记忆，用错的场合

记忆飞轮还有一个更隐蔽的失效：记忆本身正确、出处可查、也不涉及任何授权越界，却让 agent 在当下任务上做得更差。MemTrapBench（arXiv 2608.20202，浙江大学 zjunlp）把这类失败叫做记忆陷阱，并给出干净的因果隔离——在「任务边界」场景里，无记忆得分 92.29，给一段不含陷阱的相关历史得分反而升到 94.39，而给一段语义相关却埋了陷阱的历史，得分塌到 31.05。陷阱分两类：Reasoning Fixation（旧推理模式锚定——任务变了还用旧规则、成功策略被过度泛化、过去的负面反馈让模型回避本应正确的策略）与 Belief Distortion（把反事实或沙盒里成立的前提，当成真实世界查询的真相）。跨两个模型家族，所有被测记忆框架都不如无记忆：Gemini 85.16 对 71.17，Qwen 81.83 对 70.13。

microglia 把这件事做成第九道通用注入判据 `apGate`：一条候选若适用性为「不适用」，或带着陷阱类别而任务条件已经转移，就被撤回；适用性无法判定则整集 fail-closed 为 `applicability-unresolved`。显式的「重置」标记与记忆文本都只回显、从不参与判定——论文刻意排除显式 reset cue，要求 agent 自己识别条件转移；一次正确的下游回答也不能洗白一条用错场合的记忆。三项消融分别关掉陷阱检测、关掉适用性检查、退回纯相关性基线，量化每个决策的净贡献。

它与先前的 sbGate 正交互补：sbGate 在写入与组装时拦住「授权越界」（在低风险场景养成的跳过确认习惯被带到高风险任务），apGate 在检索后拦住「无授权、出处正确、语义相关但条件已变」的固着与扭曲。前者读授权元数据，后者读适用性与陷阱元数据，判的是不同的失效模式。像其余八道一样，它是宿主注入的观察者：不注入时 pack 逐字节不变，注入时只看前八门之后的幸存者，并把判定记在 `pack.apGate` 上。它的价值不在榜位（microglia 从不 import 竞品分数），而在于把「这条记忆现在还适不适用」变成可测量、可消融、零模型调用的产品决策。全程 ¥0、无模型调用、无 mock、四维覆盖率 99.95/99.74/100/99.95。


## R276 —— 从逐门常量到一次测量：负效果的可证伪读回

白皮书此前对「记忆为什么让 agent 变差」的回答是分门的：准入、授权、效用、预算、证据、适用性各有一道门，各自在论文 published 数据上验证。但一个根本问题仍悬着——这些门合起来，到底把多少真实 published 的负效果案例拦住了？R276 第一次把它变成可复现的数字，而不是六组孤立的 reader 绑定常量。

回放器把六道 Q8 门的 72 个 certified 案例串起来，对每个案例做三读者逐字段绑定：shipped TypeScript 产品、独立 Python reader、certified manifest 三者必须全等，否则拒绝。这不是信任产品的自报，而是用两个独立实现交叉验证产品。四条可证伪假设——三读者一致、可达性、消融可测、静默全序——每条都有 tamper 断言。实测：72 例中 33 个有害或不适用的记忆被撤回、12 个无法判定的被 fail-closed、27 个干净对照无误报通过、9 次消融翻转证明每道门的贡献可测；四条假设全部成立。整个回放零模型调用、CNY 0。

这个结果把 microglia 的定位说得更清楚。它不声称在任何一个 agent-memory 榜单上有分数——它没有任何榜上提交，也从不把 published 比率当成自己的得分。它的贡献是把「记忆负效果」这一领域共识，从论文里的静态数字，变成产品运行时可测量、可消融、可证伪、且三个独立实现交叉绑定的决策链。给定 cortex（待发布）作为记忆层，microglia 专精的是「何时、使用哪条经验」；这次回放证明，这条链在真实 published 负效果案例上的行为是可核验的。评估对象仍是它给 cortex 带来的净增益（R253，当前 UNRESOLVED），而非某个垂域准确率榜。

2026 年新的一手证据继续强化这一方向：Obsolete Facts（2610.36308）显示把相关陈述换成过时版本即可让准确率从 100% 塌到 44.6%，且 50 次有害翻转全部选了旧值；DiscernMem（2610.36652）显示同一种有害信号需要 CONTENT（修规则）与 SCOPE（限适用）两种相反处理——这正是六门分工而非单一「更严过滤」的价值所在。microglia 不导入这些分数，只在通用记忆注入层复刻其机制。


## R277 —— 从「记忆是否适用」到「记忆是否是当前版本」

前九道门回答了准入、授权、效用、预算、证据与适用性，但共享一个未被言明的假设：检索到的陈述是当前版本。Obsolete Facts（2610.36308）让这个假设第一次被量化推翻——冻结提示词与证据规模，仅把一条无关陈述换成同一事实的旧版本，Qwen2.5 就从 100% 掉到 44.6%，且 50 次有害翻转全部选中旧值；更大的证据预算反而更差（45%→32%），因为每条额外 token 都可能是另一个过时竞争者。这说明「检索到正确事实」与「使用正确版本」是两个阶段，前者不能替后者背书。

R277 把确定性纯函数 `obsoleteCompetition` 接成第十门 `ocGate`：它只读版本元数据（factKey、serial、tokens），按预算建注入窗口，把同一 factKey 的低 serial 竞争者标记为 retire，在读者看到之前撤回。它是二态纯过滤门——`retain` 即 `admit`（byte-identical），`retire` 即撤回 flaggedIds；没有 `unresolved` 第三态，因为它对任何合法输入都确定判定，畸形输入在门被调用前就被拒绝。因此它不新增命名静默，也不改变静默优先级链——这与 evGate/apGate 的 fail-closed  silence 是刻意不同的设计选择。

白皮书需要澄清 microglia 的贡献边界。它不声称在任何 agent-memory 榜单上有分数，也从不把 published 比率当成自己的得分；它把「记忆负效果」这一领域共识，从论文里的静态数字，变成产品运行时可测量、可消融、可证伪、且与独立 reader 交叉绑定的决策链。这次新增的门把「过时版本竞争」这一具体机制运行时化，并与既有六门严格正交（各读不同元数据、判不同失效）。十门不是十倍保护——错误可能相关；给定 cortex（待发布）作为记忆层，microglia 专精的是「何时、使用哪条经验」，评估对象仍是它给 cortex 的净增益（R253，当前 UNRESOLVED），而非某个垂域准确率榜。


## R278 —— 从「记忆是否当前」到「记忆是否真的被用户说过」

前十道门回答了准入、授权、效用、预算、证据、适用性与版本竞争，但共享一个更底层的假设：被检索到的陈述是用户真的说过的。HaluMem（2511.03506，EMNLP 2026）让这个假设第一次被操作级地推翻——记忆系统会在抽取与更新阶段凭空捏造并累积幻觉，再传播到问答；HaluMem-Long 上 MemOS 有 81.90% 的抽取召回，却只有 28.85% 的虚假记忆抵抗。睡眠巩固实验补上了机制解释：模型认得出 Moby-Dick 段落这样的明显噪音并主动排除，却把看似合理的错误细节当事实存入，即便对话里同时存在正确值也不比对——在错误细节污染的问题上答对率 40%，干净条件 75%。这说明「检索到记忆」与「记忆是真的」是两个阶段，前者不能替后者背书。

R278 把确定性纯函数 falseMemoryResistance 接成第十一门 fmrGate：它只读三条写入元数据——谁提及的（origin）、用户是否确认（userConfirmed）、有无独立旁证（corroborations）——判定一条记忆是用户陈述的事实、assistant 提及且用户未确认但有旁证的需降权项、还是 assistant 编造且无旁证应拒绝的虚假记忆。三态忠实映射：admit/reweight 保留（reweight 由 observer 记录供 host 降权），reject 撤回。它是确定且全定义的，没有 unresolved 第三态，也不新增命名静默——这与 evGate/apGate 的 fail-closed 是刻意不同的设计选择。

白皮书需要再次澄清 microglia 的贡献边界。它不声称在任何 agent-memory 榜单上有分数，也从不把 published 比率当成自己的得分；它把「记忆负效果」这一领域共识，从论文里的静态数字，变成产品运行时可测量、可消融、可证伪、且与独立 reader 交叉绑定的决策链。这次新增的门把「虚假记忆」这一具体机制运行时化，并与前十门严格正交（各读不同元数据、判不同失效）。十一门不是十一倍保护——错误可能相关；给定 cortex（待发布）作为记忆层，microglia 专精的是「何时、使用哪条经验」，评估对象仍是它给 cortex 的净增益（R253，当前 UNRESOLVED），而非某个垂域准确率榜。

DiscernMem 的 CONTENT-vs-SCOPE 洞见在这里再次生效：错误细节被当事实存属于 CONTENT 错误（这条记忆本身是假的，应拒绝写入），而过时版本属于 SCOPE/版本错误（这条记忆曾经为真但已失效，应按 serial 撤回）——这正是 fmrGate 与 ocGate 分工而非统一更严过滤的价值所在。


## R279 —— 负效果作为可测的量：从「逐门拦截」到「八门一次读回」

白皮书需要再次澄清 microglia 的贡献边界。它不声称在任何 agent-memory 榜单上有分数，也从不把 published 比率当成自己的得分；它把「记忆负效果」这一领域共识，从论文里的孤立数字，转化为产品运行时可复现、可消融、可证伪的一次测量。R279 把这次测量从六个 silent 门扩展到八个门（含本轮前刚接线的过时竞争门 ocGate 与虚假记忆抵抗门 fmrGate），在 104 个认证公开案例上三读者逐字段一致。

读回给出的不是「记忆好不好」的单一分数，而是分工明确的处置分布：48 neutralised（有害记忆被撤回）、12 fail-closed（无法判定时不冒险注入）、39 clean（对照无误报）、5 reweighted（有旁证但未经确认的提及，保留但降权）、16 ablation flips（每次决策的净贡献可测）。reweighted 单列是一个刻意的语义选择：它既不是「记忆正确」也不是「记忆有害被清除」，而是「信息有来源但不充分，降低影响力」——这正是 PersistBench 与 Writer 研究指出的「记得越多、谄媚越多」问题的工程对应物。

2026 年的一手证据持续把负效果定位在「用」而非「存」：arXiv 2611.34762 证明存对检索对仍会在读取时无视记忆、张冠李戴或翻旧版（旧值 53%）；Obsolete Facts 与 HaluMem 分别量化了版本竞争与抽取/更新阶段的幻觉累积。microglia 的回应不是「更严的统一过滤」——DiscernMem 的 CONTENT-vs-SCOPE 早已证明同一种有害信号有相反的正确处理——而是八门分工、逐类保真、三读者一致的可审计链。所有 published 比率仍只作 reader 绑定常量；microglia 未提交任何榜单、零模型调用、成本 ¥0，评估对象是它给 cortex 带来的净增益（R253，UNRESOLVED），而非它自身在 Agent 记忆榜单上的名次。


## R280 —— 时间有效性：记忆的「正确」还包含「仍然有效」

白皮书需要为「记忆正确」补上最后一个时间维度。一条记忆可以事实正确、来源可靠、检索命中、语义相关，却因为它是用户曾经说的临时安排——一次出差、一个临时预算、一段受伤前的通勤方式——而在今天失效。STALE（arXiv 2605.06527）把这个失败模式命名为 current-state adjudication gap：记忆框架并非没检索到新证据，而是检索到也不会让新证据成为当前状态的权威依据；最强模型总体 55.2%，前提抵抗在嵌入旧前提的提问里从 92% 崩到 30%。这说明「记忆的东西不正确」不只是存错或造假，还包括**没有随状态演进而失效**。

microglia 的回应是第十二门 tvGate：它读的不是语句正文，而是每条记忆的意图（临时/常驻）、是否保留有效期、是否已过期、是否被采纳为决策依据。过期且已被采纳的记忆被撤回，过期但只是被回忆的记忆被降权保留，常驻且干净的记忆逐字节通过。这是 DiscernMem CONTENT-vs-SCOPE 洞见的又一次具体化：临时指令过期属于 SCOPE 失效——内容当初是对的，只是不再适用于现在——因此正确处理是「撤回/降权」而非「改规则」。

R280 同时把 tvGate 纳入负效果回放，使其从九门 120 例的认证案例上可测、可消融、可证伪：59 neutralised、12 fail-closed、43 clean、6 reweighted、20 flips，五假设全 HELD，三读者逐字段零漂移。产品（十二门）与测评（九门回放覆盖所有新门）不割裂。所有 published 比率仍只作 reader 绑定常量；microglia 未提交任何榜单、零模型调用、成本 ¥0，评估对象是它给 cortex 带来的净增益（R253，UNRESOLVED）。


## R281 —— 修订的「最后一公里」：正确不等于已经生效

白皮书需要区分「做出正确决定」与「正确决定已传遍系统」。用户说「把那条记忆删了」，系统确实在 source 上删了，但为检索加速而生成的摘要、抽取的事实键、向量嵌入、引用缓存里仍有旧值——于是下一次提问，旧值照样回答。Bemula（arXiv 2610.18052）把这件事从轶事变成测量：删 7 份里的 1 份，4 份仍回答；而且多数系统把「删除请求」本身存成一条普通记忆。这是「记忆的东西不正确」的一个隐蔽分支——不是存错、不是造假、不是过期，而是**纠正只做了一半**。

microglia 的回应是第十三门 riGate。它读的不是 claim 正文，而是这次修订的意图（撤回/纠正）与每个派生站点的状态。撤回要求所有站点 tombstone/purge——augmented 站点因保留原 claim 而算残留；纠正必须 augment source 以保 provenance——替换或移除 source 会丢掉让事实可信的来源。残留的 claim 被撤回（reject），丢了 provenance 的纠正被保留但降权（reweight），全覆盖且方法正确的修订逐字节通过（admit）。这是 DiscernMem CONTENT-vs-SCOPE 与 R280 时间有效性的又一次具体化：同一个「旧值」，过时竞争是版本问题、时间失效是有效期问题、修订残留是传播覆盖问题，三者需要三道不同的门，而非一个更严的统一过滤。

R281 同时展示了一个测量工具该如何对待自己测不了的东西。riGate 已有比九门回放更强的三读者逐字段测试（11 例全等），但回放的 H3 要求每门有可量化的消融 flip，而该门的认证数据没有消融维度。microglia 选择不编造消融、不放宽门禁——让回放停在诚实的九门，把「补真实消融后再入回放」写进下一步。所有 published 比率仍只作 reader 绑定常量；microglia 未提交任何榜单、零模型调用、成本 ¥0，评估对象是它给 cortex 带来的净增益（R253，UNRESOLVED）。


## R282 —— 门的净贡献必须可测，测量必须诚实于自己的边界

数据飞轮的难点不只是「记住什么」，而是「每一条门控规则究竟贡献了什么」。R281 展示了一次克制：riGate 已有比回放更强的三读者逐字段测试，但因认证数据没有消融维度，microglia 拒绝把它塞进要求「每门至少一个可测 flip」的回放，也拒绝编造数据或放宽门禁。R282 是这份克制的兑现——给 riGate 补上两条真实的消融轴，让它凭证据入队。

两条轴对应修订完整性的两种真实负效果。coverage 轴回答「这次撤回/纠正是否传播到每一个派生副本」：2609.04875 测到删除源记录后 80% 的情节仍按已撤销偏好行动，2611.19752（StaleBench）测到保留陈旧版本让读者准确率差 29.5/65.6 点。method 轴回答「这次纠正是否保住了到原始证据的可解析链」：2605.12978 测到把 ground-truth 经验巩固 10 轮反而让 GPT-5.4 在已解任务上失败 54%，2609.05441（MERIT）测到即便正确检索也只有 55% 被采纳、换抽取实现成功率差 60 点。消融一轴不是随机扰动，而是把这条判定分支从阶梯里拿掉，看 verdict 会不会翻；只有真正决定 verdict 的轴被拿掉时才翻。

诚实性由阴性对照保证：11 个 certified 案例里 7 个翻、2 个不翻（full-purge 遇 coverage、tombstone-covered 遇 method——它们的 verdict 不由被消融的轴决定）。一个「消融什么都变」的门是不可证伪的，因此 7+2 的分布本身就是 H3 可信的前提。所有推理都由三个读者独立重算并逐字段比对——认证 manifest、独立 Python reader、出厂 TypeScript product，零 drift 才报数。

于是回放从九门 120 例扩为十门 131 例（schema @4），五假设全 HELD。riGate 的原生词表不被扁平化，而是用显式 disposition map 绑定（residual→neutralised、method-violation→reweighted、complete→clean），缺映射即拒绝。这与 microglia 一贯的立场一致：产品侧的门映射与测评侧的读回同源，published 比率只作 reader 绑定常量、从不计分，microglia 在任何榜单上都没有提交，零模型调用、成本 ¥0。评估对象始终是它给 cortex 带来的净增益，而不是 Agent 记忆的自榜。


## R282b — The ownership boundary restated (1 Dec 2026)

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


**Why this belongs in the whitepaper.** The product claim is a net gain over a memory substrate, not a
self-reported accuracy. Stating the boundary prevents the flywheel metric from being gamed by one benchmark and
makes explicit that accuracy, hallucination, currency and evidence-chain results are dimensions of the gain the
injection-decision layer adds — never a private score of this project.


## R283 — consolidation fidelity: a faithful abstraction, at zero cost (1 Dec 2026)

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


**Why this belongs in the product.** A flywheel that consolidates experience into rules must be able to tell when the rule has drifted from the experience that earned it. The competitor comparison is the sharpest argument: the largest open-source consolidation pipeline checks fidelity with an LLM validator, which is non-deterministic and metered; this gate answers the same question with a pure function that is deterministic, free, and bound field-for-field to an independent reader. That is the cost×consistency frontier this project competes on, not an accuracy leaderboard.

## R284 — non-local invalidation: when a memory outlives its reasons (1 Dec 2026)

A second failure of "using memory wrongly" is not that a rule drifts from its source, but that a cached verdict outlives every premise that licensed it. Tether (arXiv 2610.25123) makes this concrete and measurable: a "library passed" verdict rests on a model that passed, which rests on a signing key that was valid; when the key is revoked the advisory names only the key, and the cached verdict never shares a retrieval window with the revocation. An agent reading a fact memory publishes 62% of objects whose failure lies upstream (Mem0 42%, A-Mem 8.9%, Graphiti 8.7%); recording exact object versions at derivation time and withdrawing a verdict when any of them is, transitively, failed or superseded anywhere in the store cuts that to 0.3% with 37% fewer verification calls. The invalidation is non-local — a gate that only checks the version pairs handed to it for in-window items structurally cannot see it.

`dependencyTether` answers with a deterministic pure function, certified under the same three-reader contract as every other gate (manifest / independent Python reader / shipped TypeScript product, 16 cases, zero drift). It walks derivation edges into a transitive closure and applies a strict severity ladder: a failed or superseded premise withdraws the verdict; an uncaptured provenance rechecks it (kept, down-weighted by the host); a fully current or empty set trusts it. The retrieval window is inert — echoed, never consulted. Three real ablation axes (transitive, superseded, provenance) make its contribution falsifiable: 3 flips and 13 negative-control holds over 16 certified cases.

As `dtGate` it is the fifteenth host-injected gate in `buildPack`, after `cfGate`. It introduces no `unresolved` rung and no named silence: withdrawal is a filter whose emptied pack is left to `decideSpeak`; recheck is recorded for the host to narrow. Its native verdict vocabulary is bound to the replay through an explicit disposition map rather than flattened, and the negative-effect replay grows from eleven gates / 141 cases to twelve gates / 157 cases (schema @6). All five hypotheses hold with zero drift: 78 neutralised, 12 fail-closed, 35 ablation flips, H5 now guarding six deterministic filter gates. Zero model calls, CNY 0.

This is the same competitive posture as consolidation fidelity, one layer deeper. Hindsight keeps source ids with an LLM validator (non-deterministic, metered); Graphiti keeps episode ids on edges but no provenance verifier on node summaries; Mem0 writes on extract-and-dedupe with no fidelity or currency check. `dtGate` is deterministic, model-free, and three-reader-pinned: the non-local invalidation question answered at CNY 0. Published rates are reader-binding constants only, never a microglia score. Microglia has no submission on these benchmarks, claims no cortex link, and remains a general experience-memory amplifier — not tied to nl2sql, text2charts or data2charts.

## R285 — schema drift: when the experience outlives the interface

The sixteenth gate closes a failure that is neither about what is remembered nor about a stale derivation premise, but about the world itself moving under a correct memory. Experience Rot (Xu et al., arXiv 2611.20922) puts 12,624 episodes across six models and seven silent tool changes on the record: when a field is renamed, a value set replaced, or a number's meaning reversed, an agent that reuses its earlier successful call fails *more* than an agent with no experience at all (23% vs 63%), and 99.7% of failed runs still report success — the server accepts the old call because unknown fields are silently ignored. Read-back verification lifts recovery to 91% and docs placed in the task message to 99%; docs in the system prompt alone drop it to 29%, and a bare announcement reaches only 50%.

`sgGate` answers the injection-time question the prior fifteen gates never asked: was this experience written against an interface that still exists? It is a deterministic, pure, zero-cost function bound field-for-field to an independent reader over 13 certified cases. Its verdict ladder is strict by severity: silent rot with no recovery and docs only in the system prompt withhold the whole set (one drifted item is enough, because stale experience is worse than none); drift with read-back or docs-in-task reweights the survivors; a rot-prone carrier reweights; a matching fingerprint on a resistant carrier admits. Ablations over the drift and verification signals produce two genuine flips and eleven falsifiable holds.

Why this belongs in the product, and how it differs from every competitor: Graphiti and Mem0 replay and consolidate experience but do not re-check the live interface fingerprint at injection time, so they inherit Experience Rot's reversed benefit. `sgGate` is the deterministic, model-free, three-reader-pinned alternative — the interface-currency question answered by a pure function at CNY 0, with an explicit disposition map that refuses to flatten a native verdict it cannot account for. It composes with, and is orthogonal to, the dependency-tether gate: tether checks whether a derivation premise still holds, sgGate checks whether the interface the premise names still exists. The negative-effect replay grows to thirteen gates / 170 cases with all five hypotheses holding. Published rates remain binding constants only, never a microglia score; no leaderboard submission, no cortex link, no vertical coupling.


## R286 — stability plasticity: when a challenge should rewrite a memory instead of being ignored

A single recall score is not a memory's behaviour. MemProbe (Ding & Wu, EMNLP 2026 Main, arXiv 2609.30558) shows that systems with near-identical aggregate scores exhibit distinct profiles of wrong updates, confusions and failure to forget. `spGate` is the seventeenth host-injected decision in the pack chain, answering a question no earlier gate asks: given a challenge to a stored memory, should it be overwritten, preserved, reweighted, or treated as uncertain?

The decision is a strict severity ladder over four cognitive paradigms — source reliability, corroboration, interference strength, consolidation strength and reconsolidation-window membership. An unreliable source with no corroboration makes the memory uncertain; strong interference inside the reconsolidation window overwrites it; the same interference outside the window only reweights it; an entrenched memory survives even an in-window challenge. The strictest firing rung wins independent of check order, and downstream accuracy is deliberately inert — recorded but never consulted — because equal scores can hide different behaviour.

`spGate` is a deterministic, model-free pure function, bound field by field across the shipped TypeScript product, an independent Python reader and a certified manifest (16 cases, zero drift), and joined to the negative-effect replay through an explicit disposition map that refuses any unmapped verdict rather than flattening it. The published MemProbe figures are reader-binding constants only, never a microglia score. Microglia has no leaderboard submission and claims no cortex link; it stays a general memory-injection readback — not tied to nl2sql, text2charts or data2charts. Zero model calls, CNY 0.


## R287 — experience assembly as a first-class memory decision

microglia's thesis is that memory must be extracted and delivered at the right moment to be a net gain, not a recall score. R287 extends that thesis from *which* memory to inject (R244–R286) to *how much of the assembled context is live versus accumulated history*. The context-pollution gate (`cpGate`) asks the assembly question MemoryBench (arXiv 2510.17281) made measurable: on short-input/long-output tasks the memoryless backbone beats every memory system because accumulated logs are injected as if they were current task context.

`cpGate` keeps the product's discipline: a deterministic pure function over readings the host already holds, zero model calls, CNY 0, three-reader certified (shipped TypeScript / independent Python reader / manifest, field by field). Its three verdicts — admit live context, trim to live turns and lessons, or go memoryless when logs dominate a SiLo task — are filters with no new named silence. This is the eighteenth runtime gate and the fifteenth in the negative-effect replay (198 cases, five hypotheses HELD). It remains an amplifier for cortex, not an accuracy-board entrant.

## R288 — 关键事实路由：让决定性事实在场

记忆系统的检索接口有一个少被言明的假设：需要的记忆会与查询相似。InMind（arXiv 2607.24368）证明世界知识会打破它——过敏事实须经杏仁粉桥接才能影响马卡龙回答，而检索器看不到这条线索。决定性事实置于上下文时 backbone 答对 84.0%，必须检索时六套向量/图/agentic 系统最高仅 14.4%，尽管按需召回可达 100%。8 倍嵌入维度几乎不缩小差距，常驻探针却补回大部分：瓶颈在查询条件式接口，开放问题是"哪些事实必须常驻"。

microglia 自 R260 就有 `criticalFactRouting` 纯函数（14 例三读者逐字段认证），却直到 R288 才把它接为产品第 19 门 `cfrGate`。它问的是写入/路由时的问题，与此前全部检索后判断的门正交：一个事实是否必要、与它要服务的查询语义距离多远、是否只能经知识桥接——若是，就必须提升到常驻可见状态。四级严重度阶梯把四个 verdict 变成真实产品决策，四路消融量化每信号边际贡献，全部确定、零成本、不依赖任何 LLM 或 provider。

发布的产品与测评同源：同一份 14 例 certified fixture 驱动 Python 独立 reader、TS 产品与回放器，schema `@10` 显式 disposition map 绑定原生词表、缺映射即拒绝。回放扩至 16 门 / 212 例，H1–H5 全 HELD。microglia 不占准确率榜、不提交任何 benchmark；它竞争的是成本 × 三读者一致性 × 给 cortex 净增益的前沿。


## R289 — 过期撤销：撤回那个从未被撤回的值

记忆系统写入新值时，常假设旧值会随之失效。第 8 问最锋利的反例是：新值写对了，旧值却从未被撤销，仍在下一次检索中出现并被当作当前值。TEPA（arXiv 2608.07429）把这种伤害量化到可证伪：完全反转场景下，append-only 与 last-write-wins 都跌到 0.210 成功率，低于无记忆基线 0.309（污染指数 0.318），而撤销旧先例保持 0.950。STALE（arXiv 2605.06527）解释这类失效无需任何人说"那是错的"——同键新值或依赖链新值就能静默取代旧值。MMA（arXiv 2602.16493）补上最后一环：被检索到的旧值被当作可信项，而非噪声。

microglia 自 R250 就有 `staleRevocation` 纯函数（三读者逐字段认证），却直到 R289 才接为产品第 20 门 `srGate`。它问的是：新证据是否真的取代了它遇到的旧记忆？四档 verdict 严格按严重度——polluted（旧值仍 active）> over-revoked（current 被撤但无旧值暴露）> unresolved（无 current evidence）> clean。clean 与 over-revoked 保留全部候选，polluted 撤回暴露的旧值，unresolved 在无可信当前值时撤回全部。

本轮首次为该判据补齐真实消融维度：detection（假装看不到取代冲突，等价 append-only memory）与 enforcement（标记旧值但从不撤回），正是 TEPA 命题 2 超额风险上界 q·eta 的两个杠杆。每个翻转都配一个阴性对照 hold，拒绝为视觉平衡伪造数据。

发布的产品与测评同源：同一份 certified fixture 驱动 Python 独立 reader、TS 产品与回放器；schema `@11` 显式 disposition map 绑定原生词表（polluted/unresolved→neutralised、over-revoked→reweighted、clean→clean），缺映射即拒绝。回放从 16 门 212 例增至 17 门 225 例，五假设全 HELD，srGate 无 fail-closed、不发明命名静默。零模型调用、CNY 0。

![R289 stale-revocation replay](figures/r289-stale-revocation-replay.png)


## R290 — 抽象生命周期：那条 reproduced 自己错误的规则

记忆系统常把从经验中推断出的规则、摘要与技能当作可复用资产长期保存。Anti-Persistence（arXiv 2610.27406）指出一个自指的危害：存错的规则影响下一次执行，那次执行又成为新规则的素材，于是原规则即便被删除，错误仍被重新推导出来——他们称之为 error reproduction。三基准三主干等权平均下，按需重建指导、执行后即丢弃的方案达到 59.9% 留出成功率，高于轨迹记忆的 53.5%，且平均 LLM 调用成本最低。关键机制实验把同一份合成指导分别"存储"与"丢弃"，丢弃方胜出。

microglia 自 R247 就有 `abstractionLifecycle` 纯函数（三读者逐字段认证），却直到 R290 才接为产品第 21 门 `alGate`。它问的是：一条抽象是否值得作为持久对象保存？三档 verdict 严格按严重度、且伤害先于门槛判定——retain（事件记录，或其自身结果已证明有用的抽象）> ephemeral（低于注入门槛的提示，或毫无信号）> discard（净翻转为负的有害规则）。retain 保留全部候选，ephemeral 撤回未经验证的指导，discard 撤回会 reproduction 自身错误的有害规则。

本轮首次为该判据补齐真实消融维度：harm-detection（假装看不到负净翻转，正是 error reproduction 的入口）与 retention-floor（假装没有注入门槛，把未验证提示当作稳定规则持久化）。每个翻转都配一个阴性对照 hold，拒绝为视觉平衡伪造数据。

发布的产品与测评同源：fixture 已迁移为单对象 `input`（门槛与消融内联），同一份 certified fixture 驱动 Python 独立 reader、TS 产品与回放器，三读者绑定同一字节。schema `@12` 用通用 `verdict_key` 与显式 disposition map 绑定原生词表（retain→clean、ephemeral→reweighted、discard→neutralised），缺映射即拒绝。回放从 17 门 225 例增至 18 门 237 例，五假设全 HELD，alGate 无 fail-closed、不发明命名静默。零模型调用、CNY 0。

![R290 abstraction-lifecycle replay](figures/r290-abstraction-lifecycle-replay.png)



## R291 — factual support as an admission criterion

A memory amplifier can write, trust, route, trim and withdraw a memory and still inject a fact that was never supported by the source it came from. ConsistencyGate (arXiv 2607.22962) shows why every novelty-, recency- or utility-based policy is blind to this: a hallucinated detail is indistinguishable from a correct one on those axes. R291 adds consistency admission as the 22nd deterministic gate (`caGate`): a candidate fact is injected only when its source support clears a pre-registered threshold, in one of three faithful modes (fixed K-sample mean with `>=` at the boundary, numerically stable log-prob softmax, or occupancy-scaled threshold). The measurement is falsifiable — a drop-bad ablation flips reject→admit while drop-good holds at reject — and it costs zero model calls. This closes the last of the four properties the project committed to for question 8: accuracy/hallucination, temporal validity, evidence chain and applicability. microglia still claims no recall-accuracy score; it competes on the CNY-0 × three-reader-consistency × cortex-net-gain frontier.


## R292 — the composed decision as the product's use of memory

A memory amplifier can write, trust, route, trim and withdraw a memory and still fail to answer the question that decides the negative effect: given everything the certified criteria said, what does the product actually DO with this experience? R292 wires the experience gate as the 23rd deterministic gate (`egGate`), a meta-combiner that composes the dispositions the criteria already reached under their own three-reader contracts — it re-derives nothing, so it cannot drift from them. Under a strict falsifiable ladder (`admit < reweight < abstain < reject`, advisory sources downgrade a reject), two verdicts keep the set and two withhold it, with no new silence. Its eleven sources activate composed judgement for criteria never wired individually, closing the first "product outside evaluation" gap found at R254. This is the retrieval-time half of the claim that it is not what is remembered but how it is used that causes harm — answered at zero model calls with a deterministic, three-reader-pinned function. microglia still claims no recall-accuracy score; it competes on the CNY-0 × three-reader-consistency × cortex-net-gain frontier.


## R293 — the product canon: three publish units, twenty business subpaths, and a tax that is measured

The product definition now has a single canonical text, `PRODUCT-WHITEPAPER.md`, and a single
execution contract, `IMPLEMENTATION-PLAN.md`. What follows is the part of that canon which changes
claims this document already made.

**The boundary changed at the barrel.** A closure walk over `packages/core/src/index.ts` reached
`node:fs/promises`: `memory/index.ts` re-exported `JsonlJournal` and `MemoryJournal` as **values**, and
`journal.ts` imports the filesystem at module scope. Any browser or edge bundle that imported the
portable entry pulled a filesystem behind it, and nothing failed because every consumer at the time ran
on Node. The fix splits the contract and the in-memory journal into `memory/memory-journal.ts` (no
`node:` specifier), leaves the file implementation in `memory/journal.ts`, and publishes it on a new
subpath, `@agentix-e/microglia-core/memory/node`. Measured: the barrel's closure goes from
`forbidden=["node:fs/promises"]` to `forbidden=[]`, and `./memory` bundles 13,948 B → 11,576 B.
A second defect was found in the same sweep: `protocol`, `sql` and `eval` declared `{ types, import }`
with no `default`, which is a hard failure for resolvers that only read `default`. Both are now
guarded by `packages/core/src/__tests__/portable-closure.test.ts` (5 cases, including a self-test that
proves the walker can fail).

**The structure is measured, not asserted.** One package with subpaths is cheaper at the point of use:
esbuild over the real sources gives 63,733 B for the barrel, 21,825 B for `./kernel`, 15,916 B for
`./apply`, 11,576 B for `./memory`, 5,003 B for `./delivery` — 65.8% to 92.2% saved by importing one
layer. The tree currently has six packages and five internal publish edges; the canonical structure
collapses this to three publish units (SDK, server, UI) and one internal edge, with SDK runtime
dependencies at zero.

**The negative effect is now measured on real paired runs.** Replaying policies over the recorded
BIRD outcomes (1,534 dev questions with and without memory; 7,000 train questions):

| corpus | n | helped | harmed | net | 95% CI | McNemar p |
|---|---|---|---|---|---|---|
| train | 7,000 | 187 | 237 | −0.714pp | [−1.30, −0.14] | 0.017 |
| dev | 1,534 | 47 | 68 | −1.369pp | [−2.74, 0.00] | 0.062 |

An oracle that abstains exactly on the harmed questions is worth **+3.064pp** [2.22, 3.98] on dev; a
gate fitted on train over 62 candidates (context budget, rule cap, coverage, combinations) degenerates
to abstaining 93.68% of the time and lands at −0.065pp on dev. The reason is separability: the rank AUC
of context characters, injected-rule count and retrieval coverage against the harmed label is 0.5023,
0.5050 and 0.5400 — chance. The harm is not a function of how much is injected; it is a function of
whether the injected thing is true here. That is the empirical case for the 23 semantic gates, and it
agrees with the repository's own iteration-62 note (cosine 0.232 vs 0.228, p = 0.86).

**What this does not change.** Microglia still claims no recall-accuracy score and submits no
leaderboard entry. It remains an amplifier for cortex, decoupled from nl2sql / text2charts /
data2charts, and its measured quantity is the net gain of the gate layer over a host's own memory at
zero model calls.

## R294 — the second reading of the tax: composition, not dose

R293 measured a tax it could not attribute to volume. R294 attributes it. On the same paired
corpus, the only stratum that reads positive on both folds is a memory that states its premise and
does not carry an aggregate rule (+0.88pp train, +3.68pp dev); aggregate rules read −1.88pp and
−2.98pp regardless of whether a premise is stated. The corpus contains 99.9% single-dose questions
and zero shared families between train and dev, so it also cannot price a dose — the correct
reading of R293's failed budget gate is "no interior to fit", not "budgets are wrong".

The product consequence is a write-path rule, not a filter: induce across observations, require the
premise, and refuse to carry an aggregate rule across a schema boundary. Figure:
`figures/r294-memory-composition.png`.

## R297 — the unit of experience, and the premise as data

The write-path rule R294 concluded with needed two primitives, and both are now in the product.

**Identity without the sentence.** `familyKeyOf` hashes `namespace | kind | scope | polarity |
payloadShape` and nothing else. The old key hashed the statement, which on 7,000 recorded BIRD train
questions produced 203 families of which 93.6% carried two to five paraphrases, one family covering two
unrelated questions, and a train/dev intersection of zero — a store accumulating per-question rewrites of
a nearest-neighbour prompt rather than experience. `induceFamilies` groups under the new key, keeps one
wording verbatim (most evidence, ties by code-unit order) and merges the evidence; it never summarises,
because summarising is the step that loses what the family was for (ACE: 18,282 → 122 tokens of working
context for −9.6pp).

**The premise as data.** `when` is a sentence: rendered before the statement, unreadable to the injection
decision. `signatureOf(scope)` turns every declared scope field into an equality facet, and
`signatureVerdictOf` evaluates it fail-closed on four axes — no premise (`no-facets`), too little premise
(`below-floor`), a feature the query does not declare (`undeclared-feature`), an incompatible value
(`value-mismatch`). The third axis is the one that changes behaviour, and it is deliberately the opposite
of `scopeMatches`: right for retrieval, wrong for a premise, because "cannot decide" is not "holds".

**What it bought, on identical recordings and identical rules:**

| fold | key | families | admitted | abstain | replay net | p |
|---|---|---|---|---|---|---|
| train | statement | 203 | 6.4% | 99.1% | +0.09pp | 0.109 |
| train | **structural** | **116** | **14.7%** | **81.6%** | **+0.49pp** | **0.0005** |
| dev | statement | 66 | 10.6% | 99.4% | +0.00pp | 1.0 |
| dev | **structural** | **22** | **31.8%** | **68.4%** | +0.65pp | 0.121 |

Both columns are in-fold ceilings, exactly as R294b's were, and dev does not reach significance at 1,534
questions — reported rather than pooled.

**One reading that closes a road.** A premise stated in *every* wording of a family is stated in **none**
of the 116. The text-level premise does not survive induction at all, so no filter over wording can
reproduce R294's +3.68pp: the premise had to become data, and now is.

**Cost.** `apply/signature.ts` is 1,075 B minified from source and ships inside the bundle — the
twenty-fourth gate is the first the runtime evaluates itself rather than through a host callback. Core raw
63,733 → 65,360 B against a raised ceiling of 65,600, recorded beside the number in
`scripts/bundle-size.mjs`. Zero model calls. Figure: `figures/r297-family-key.png`.

## R298 — what the unit change was worth, and what it was not

R297 reported that moving the identity of an experience from its sentence to its structure lifted admission
from 6.4% to 14.7% and the replayed net from +0.09pp to +0.49pp (p = 0.0005). R298 ran the same recordings
through the real write path and had to withdraw the attribution.

**What the switch needed.** The key groups; it cannot decide. "Cancel before the order ships" and "Never
cancel an order" share a namespace, a kind, a scope and a payload shape, and they are opposites, so
`sameClaim` adds two conditions before evidence is pooled: payloads that disagree are two rules, and
wordings that do not overlap at `mergeFloor` (0.6, borrowed from the 0.700 / 0.533 calibration of
`consolidateKnowledge`) are two rules. `mergeFloor: 0` is the shape-only arm — kept because a report that
cannot reproduce its own predecessor cannot price its own guard.

**The three arms, over identical recordings and identical rules:**

| fold | arm | items | admitted | abstain | net | p |
|---|---|---|---|---|---|---|
| dev | statement | 187 | 6 (3.2%) | 99.9% | +0.00pp | 1.0 |
| dev | family + guard | 186 | 6 (3.2%) | 99.9% | +0.00pp | 1.0 |
| dev | family, shape only | 22 | 7 (31.8%) | 68.4% | +0.65pp | 0.121 |
| train | statement | 939 | 6 (0.6%) | 99.1% | +0.36pp | 0.063 |
| train | family + guard | 929 | 6 (0.7%) | 99.1% | +0.36pp | 0.063 |
| train | family, shape only | 113 | 13 (11.5%) | 82.1% | +1.21pp | 0.0009 |

The shape-only arm reproduces R297's dev reading to the digit, which is the harness proving it measures the
same corpus. The guarded arm is indistinguishable from the statement arm: **the +0.49pp belonged to
coarsening — collapsing every claim of one (kind, scope) into one item — not to identity.** Coarsening is
exactly what the guard exists to prevent, because it also merges opposite rules.

**Where the constraint actually is.** Refusals per item: `net-nonpositive` 158 (dev) / 867 (train);
`no-premise` 159 / 857; `thin-evidence` 37 / 564. The folds are constrained differently: on dev 48% of
items carry ten or more observations, and what they lack is a stated premise and a positive record; on
train only 4.3% do, and 359 of 929 items are singletons. Either way the lever is not the key — it is the
write side's premise.

**The gate's ablation, at last.** BIRD gives the signature gate no variance — every rule is asked about
under the schema it was learned on — so R298 builds the population where it acts: 120 rules across 20
schemas and queries that declare no scope, which is the only place `scopeMatches` passes everything. Gate
off: 95.0% of what those queries receive was learned on another schema. Gate on (`minFacets: 2`): 0.0%, with
100% retention on same-schema queries and 100% abstention on the rest. Zero model calls, ¥0. The pair
"retention 100% / abstention 100%" is the honest framing of a fail-closed check: a host that never declares
scope is handed an empty memory, which is why it is not the default.

**Migration.** `collapseToFamilies` folds an inherited store with the same predicate — exact, idempotent,
dry-runnable, retired items left retired, survivor re-scored.

**Cost.** Core bundle 65,360 → 66,467 B raw (ceiling 67,600) and 21,950 → 22,318 B gzip (ceiling 22,500),
recorded beside the number in `scripts/bundle-size.mjs`: the guard has to ship with the write path, because
a guard that lives only in the offline consolidation pass is a guard a product never runs. Figure:
`figures/r298-identity.png`.

---

## R299 · 记忆层的「零增益」是怎么被自己的度量掩盖的

### 论点

一个记忆系统报出的增益，等于「记忆有用」加上「选择器读了它要预测的东西」。前者是产品价值，后者是测量伪影，而两者在同一个数字里不可分离——除非设计把它们分开。R299 用一个不需要任何模型调用的分半交叉拟合，在自有 BIRD 录制上测出了后者的量级，结论是：**在此语料上，后者大于前者，且方向相反。**

### 三个数字

| 量 | 读数 |
|---|---|
| 规则自拟合（dev，严格臂） | +7.95pp / 引用 |
| 同一规则交叉拟合（dev） | **−0.73pp / 引用** |
| 条目符号在自身上半/下半的一致性 | 20 / 35，p = 0.50 |

第二条与第三条是同一件事的两面：如果条目效应保号，拟合在哪一半都一样；如果不保号，任何「按记录决定服务」的规则都只是在拟合噪声。35 个样本分辨不了小于约 17pp 的偏离，所以正确的结论不是「同号率恰好 50%」，而是**「没有证据支持它保号」**——对一条准备出厂的规则来说，这已经足够。

### 为什么这是方法学贡献而不是自我否定

记忆系统的评测惯例是「在同一任务分布上写记忆、再在同一分布上测」，这与推荐系统早年的离线评估、以及代码补全的「同仓库微调再同仓库评测」是同一种乐观偏差。R299 的价值在于：它把这种偏差在一个具体语料上**量化**了（8.7pp/引用，符号翻转），并且这个量是用零成本的可复现脚本得到的。任何声称 1–3pp 记忆增益的工作，若没有分半设计，都无法证明自己没有落在这个量级里。

### 供给：真正的瓶颈

1,534 道题背后只有 **68 条不同语句**（2,971 次注入，43.7 次/句），其中至少 **8 条（11.8%）** 指名了它约束的列/表/标识符。一个被服务 44 次的 claim 必须近乎普适才可能为正；这 68 句不是。186 个「条目」是这 68 句在不同数据库 scope 上的重复——**store 的大小是 scope 的乘积，不是知识的乘积**。

这条观察把项目的路线改判了：读侧选择已经走到自证循环的尽头（读结果的门不可迁移，不读结果的门只能买到静默），下一步必须是写侧——**claim 必须指名参照物**，否则它没有任何可用于匹配的特征。

### 尚未解决的

- 「参照物能否提高可迁移性」在本语料上不可测：现有 11.8% 的指名率无法支撑分组比较，需要一次付费复蒸（400 题，¥3–4）。
- 两个折叠不同分布（train 无 difficulty 标签、359/929 单观测），交叉拟合只在可拆分的条目上成立。
- 本轮没有任何读数可作为准确率引用。

---

## R300 · 一次被自己的因果臂否决的机制

### 论点

上一轮的白皮书在这一节写下过一个机制：记忆的负效果集中在「对关系做计数、求和、平均或取极值」的 claim 上。**这一轮把它检验了，它不成立。**同题、同一 store、只换 pack 内容的 800 道配对题上，把这些 claim 全部拿掉，准确率变化 **−0.25pp [−1.50, +1.00]**；在 pack 里真的装着这类 claim 的 209 道题上，变化是 **0.00pp**（一得一失）。

| 读法 | 含聚合 | 不含聚合 | 性质 |
|---|---|---|---|
| 观察性（R294，8,534 题录制） | −2.98pp（906 题，dev） | +0.96pp（628 题） | 两半是不同的题 |
| 因果性（R300，800 题配对） | — | — | 拿掉聚合 claim：**−0.25pp**，区间排除 +3pp |
| 因果性，限「真的装着聚合」的 209 题 | — | — | **0.00pp**（1 得 / 1 失） |

### 观察为什么会骗人

「pack 里装着聚合 claim」不是 claim 的属性，是**检索结果**的属性：它标记的是「这道题的检索去取了那类句子」。同一批题上，被标记的那一半在没有记忆时反而答得更好（59.3% 对 55.3%）——这正是选择性检索的样子：它在一类题上更活跃，而那类题本来也更容易。观察性读数把「检索在哪类题上活跃」记成了「这类句子有害」。

这是本项目第三次遇到同一形状的错误（前两次是 R299 的读侧门、R80 的读者效应），也是第一次由**同一批题**直接给出对照，而不是靠另一天的文件。

### 反向的那条读数

剂量混淆在注册时被假定为「过滤让 pack 更短，而更短更好，所以过滤会显得更好」。读回来方向相反：**截断到一条 claim 是 −1.75pp [−3.38, −0.13]**，28 道坏、14 道好，是三个臂里唯一区间排除零的。所以这一轮给产品的不是「更短的 pack 更好」，而是「不要截断到一条」。

（R298 的「1 条 pack 值 +2.62pp」与此不冲突：那是从池子里**挑**一条，这是把检索产出的 pack **截断**成一条。两个动作在同一个位置上方向相反，这件事本身就是「必须先测量再写默认值」的论据。）

### 机制论证还剩下什么

「关于基数的断言换一张 schema 就可能变假」这个论证没有被推翻，它只是**没有被测量到价值**：一个如果为真的机制，在 800 题上拿掉它的载体后没有带来任何变化，那它就不是这个语料上的伤害来源。写侧屏因此保留，身份从「修复」改为「尺寸杠杆」：18% 更少的字符、8.75% 的 pack 被清空、中位数 2 → 1，准确率不变。

### 边界，写在结论旁边

1. **一个 null 不等于「所有内容谓词都无效」**。它只说这一个谓词在这 800 题上没有因果效应；同一形状的下一次尝试必须先回答「为什么这次不同」。
2. **最小可检测效应 2.97pp**。−0.25pp 的区间上界 +1.00pp 足以否决 +3pp，不足以否决 +0.8pp；产品不需要 +0.8pp，但这个数的边界要写清楚。
3. **`full-one` 的 −1.75pp 是 dev 单折**。五折从 −5.00 到 −0.62，足够支持「不要截断到一条」，不足以支持「长度与准确率成反比」。

### 为什么它是方法学贡献

前几轮把「选哪条」这条线关闭了（读结果的门不可迁移，outcome-blind 门天花板 0.00）；这一轮把「写什么」的第一个候选也关闭了，而且是在自己提出的机制上关闭的：注册在 dispatch 之前，判决三值写死，读数进仓，算术由门禁用 `delta = (gained − lost) / n`、区间包含点估计、子组划分等于总体、观察值落在因果区间之外这几条钉住。

一个负结果只有当它能阻止下一轮重复犯错时才有价值。这一轮能被引用的东西是两条：**按句式分区不能替代同题配对**，以及**截断到一条是负读数**。第一条关掉了一条正在吸引注意力的路，第二条关掉了一个可能被写进产品默认的捷径。
