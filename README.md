# The Unofficial Guide

<!-- Replace this line with your name and which corpus you picked. -->

> **This file is your submission.** Fill it in as you go — most sections get
> written during the milestone that produces them, not at the end.
>
> How the starter works, and every command you'll need, is in `RUNNING.md`.
> Leave that file alone.
>
> **Paste everything as text.** No screenshots, no video. A typed table gets
> full credit; a picture of the same table gets none.
>
> Delete these instruction blocks as you replace them. The `<!-- -->` comments
> are notes to you and don't show up when the page renders — you can leave them
> or remove them.

---

# Unit 1

## What This Does

This project answers specific travel questions using the `city_guides` corpus,
a collection of 14 fictional town and regional guides. The guides cover
individual towns as well as regional transport, food, seasons, walking, and
accessibility. It can answer questions such as how long the train to
Brightwater takes, whether the Kestrelford bus runs on Sundays, or which town
is easiest to navigate with limited mobility. It retrieves relevant guide
passages, answers with the source filename, and refuses questions the guides
do not support.

## Chunking Strategy

**Chunk size:** 800 characters  
**Overlap:** 120 characters

The city guides are long, structured documents averaging about 2,068
characters, so 800-character chunks split a guide into a few searchable
sections instead of treating the whole guide as one result. I used a 120-
character overlap to retain some context across chunk boundaries. The sample
also shows that fixed character windows can cut words and sentences, so the
overlap helps preserve context but does not fix awkward boundaries.

## Sample Chunks

**Chunk 1** — source: `guide_accessibility.md#0` — produced by: `chunker.py::fallback_split`

```
# Getting around the region with limited mobility

An honest assessment rather than a promotional one. Some of these places are
difficult and it is better to know in advance.

## Straightforward

**Thornby Wells** is the easiest town in the region. It is flat, compact, and
everything is within three minutes of everything else. Parking is free for two
hours anywhere in town and the station is central. The pump room and gardens
are level throughout.

**Marchwood** has a modern tram network with level boarding on all four lines,
running every 8 minutes on weekdays. The city museum and covered market are both
step-free. The distances between districts are the main consideration.

**Brightwater** is level along the river and through the centre. The mill museum
is step-free. The station is a 15-
```

**Chunk 2** — source: `guide_corry_vale.md#2` — produced by: `chunker.py::fallback_split`

```
the second village is 12th century and always unlocked.

## Where to stay

Perhaps thirty beds in the entire valley, spread across two pubs and a handful of farmhouse rooms. In summer these are booked months ahead. Camping is permitted on two marked fields and nowhere else.

## When to go

May to September. Outside those months the pub in the third village closes, the farm shop reduces its hours, and several footpaths become genuinely boggy rather than merely wet. The road is not gritted above the second village and is impassable in snow.

## Practical notes

Cash is still useful at the market and in smaller places, though cards are
accepted almost everywhere now. Mobile coverage is good in the centre and
patchy on the outskirts. The nearest full hospital is in Brightwater; there is
a mino
```

**Chunk 3** — source: `guide_givens_mill.md#0` — produced by: `chunker.py::fallback_split`

```
# Givens Mill

Givens Mill is a village of 700 built around a working watermill that still grinds flour commercially. It is the sort of place people visit for an afternoon and then talk about for longer than the visit lasted.

## Getting there

No station and no bus on Sundays; four buses a day from Brightwater on weekdays, taking 30 minutes. Driving is 20 minutes. The village car park holds about forty cars and is full by 11am on summer Saturdays.

## Getting around

Everything is on one street along the river. The mill is at one end and the church at the other, eight minutes apart. The riverside path continues in both directions for as far as you want to walk.

## Eat and drink

A tearoom attached to the mill, open 10 to 4 daily except Tuesdays, which sells bread made from the flour grou
```

**Chunk 4** — source: `guide_kestrelford.md#3` — produced by: `chunker.py::fallback_split`

```
irts. The nearest full hospital is in Brightwater; there is
a minor injuries unit locally with limited hours.
```

**Chunk 5** — source: `guide_regional_transport.md#1` — produced by: `chunker.py::fallback_split`

```
oncentrate on weekday daytimes. Sunday service is minimal to non-existent
outside the Brightwater town routes.

The Kestrelford service is hourly on weekdays, two-hourly on Saturdays, and
does not run on Sundays. The Halden Bay coast service runs four times daily
year-round.

## Driving

Roads are good between the towns and poor on the approaches to both Kestrelford
and Halden Bay. The Kestrelford approach is single-track with passing places
for the final eight minutes. The Halden Bay coast road is cut into the cliff
and is slow rather than difficult.

Parking is the constraint rather than driving. Both Halden Bay lots fill by
10am on summer weekends. Kestrelford's lower car park is free and involves a
steep walk up.

## Walking and cycling

The river path from Brightwater runs four miles
```

## Sample Answer

**Question:** How long is the train ride from Brightwater to the regional hub?

**Answer:** The train ride from Brightwater to the regional hub takes 50
minutes, according to `guide_brightwater.md` and `guide_regional_transport.md`.

**Sources retrieved:** `guide_brightwater.md`, `guide_kestrelford.md`,
`guide_regional_transport.md`, `guide_walking.md`

**My relevance cutoff:** 0.6

The in-scope questions had best distances from 0.2852 to 0.4778; the
out-of-scope questions ranged from 0.8293 to 0.9026. Since 0.6 falls in the
gap between the groups, this run passed all five in-scope questions and
rejected all five out-of-scope questions.

| Question | In corpus? | Best distance |
|---|---|---|
| How long is the train ride from Brightwater to the regional hub? | Yes | 0.2852 |
| Does the Kestrelford bus run on Sundays? | Yes | 0.3970 |
| Which months are highlighted as the best time to visit Brightwater? | Yes | 0.3439 |
| Which street offers Brightwater food for about a third less than the riverside strip? | Yes | 0.3188 |
| Which town is described as easiest for visitors with limited mobility? | Yes | 0.4778 |
| What is the capital of Mongolia? | No | 0.8874 |
| How do I change the oil in a diesel engine? | No | 0.8969 |
| Who won the 1994 World Cup? | No | 0.9026 |
| What is the recommended dosage of ibuprofen for a headache? | No | 0.8293 |
| How do I write a for loop in Rust? | No | 0.8529 |

## How I Used AI

**1.** AI helped me shape facts from `city_guides` into a small retrieval
evaluation. It suggested questions across travel time, transit, seasons, food,
and accessibility, along with short expected phrases. I used these as a
starting point and kept questions tied to specific facts so I could check
answers consistently.

**2.** AI helped me diagnose a command-line error when I indexed a non-default
corpus. The first command put `--corpus` after `index`, which argparse
rejected. AI explained that this is a global option, so I moved it before the
subcommand: `python app.py --corpus city_guides index`.

<!-- ── Stretch features ─────────────────────────────────────────────────────
     Doing one? Say so here BEFORE you start. A feature this README never
     claims earns nothing.
     ───────────────────────────────────────────────────────────────────────── -->

---

# Unit 2

<!-- These sections get ADDED to what's already above. Don't delete or rewrite
     unit 1 — the point is that someone can see what you said before you knew
     how it went. -->

## Run Log — Before

<!-- Your five criteria, three runs each. `python run_eval.py --label before`
     runs the questions, puts the OUT_OF_SCOPE ones through the gate, and
     writes it all into results/ for you. Targets come from criteria.md; the
     verdict column is your call.

     Criterion 3 is measured in one deterministic pass rather than three, so
     the same number goes in all three run columns. That's correct, not lazy.

     Milestone 1. -->

| Criterion | Target | Run 1 | Run 2 | Run 3 | Verdict |
|---|---|---|---|---|---|
| 1. Retrieved chunk contains the answer | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |
| 2. Every answer names a source | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |
| 3. Gate stops out-of-corpus questions | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |
| 4. Chunks do not start or end in the middle of a word or sentence | 4 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | MISSED |
| 5. Answers name the guide document containing the supporting fact | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |

<!-- Underneath, paste the REAL output for each criterion from one of your
     runs — the actual text your system produced, not a description of it.
     Name the file and function that produced it. -->

     

## Verdicts

<!-- MET or MISSED for each of the five, against the target you wrote last
     unit — not a new one. Plus a sentence on how you decided. That sentence
     matters most where it was close.

     If your target said 4 of 5 and your runs came out 4, 3, 4, that's a MISS.
     The target has to hold, not show up occasionally.

     Milestone 2. -->

| # | Criterion | Verdict | How I decided |
|---|---|---|---|
| 1 | Retrieved chunks contain the answer | MET | All five test answers were supported by retrieved guide content in each run. |
| 2 | Every answer names a source | MET | All 15 generated answers named at least one source filename. |
| 3 | Gate stops out-of-corpus questions | MET | The deterministic gate refused all 5 out-of-scope questions, exceeding the 4-of-5 target. |
| 4 | Chunks avoid mid-word or mid-sentence boundaries | MISSED | None of the five sampled chunks had clean starts and ends; all 5 failed the 4-of-5 target. |
| 5 | Answers name the guide containing the supporting fact | MET | All 15 answers cited a guide that contained the fact used in the answer. |

## Diagnoses

Criterion 4 was the only miss in the before run, and the problem was in
chunking. At that point, `split_documents` called `fallback_split`, which cut
fixed 800-character windows with 120 characters of overlap. Since those cut
points ignored word and sentence boundaries, samples ended or began with
fragments such as "the station is a 15-" and "oncentrate". All five sampled
chunks had at least one broken boundary.

## The Improvement

**What I changed:** I replaced the fixed character slicing in
`split_documents` with paragraph-aware packing. Markdown headings stay with
the paragraph that follows, and whole paragraphs are carried over at chunk
boundaries to preserve context.

**Why I picked it:** The miss came from arbitrary character-based cut points.
Packing whole paragraphs directly addresses that cause and prevents the
mid-word and mid-sentence boundaries seen in the original sample.

### Run Log — After

<!-- Same format, same five criteria, three runs each.
     `python run_eval.py --label after` -->

| Criterion | Target | Run 1 | Run 2 | Run 3 | Verdict |
|---|---|---|---|---|---|
| 1. Retrieved chunk contains the answer | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |
| 2. Every answer names a source | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |
| 3. Gate stops out-of-corpus questions | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |
| 4. Chunks do not start or end in the middle of a word or sentence | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |
| 5. Answers name the guide document containing the supporting fact | 4 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | MET |

**Did it help?**

Yes. The paragraph-aware chunker changed criterion 4 from MISSED to MET:
all five sampled chunks in all three runs began and ended at complete paragraphs
rather than at mid-word or mid-sentence fragments. The other four criteria
remained MET, with 5 of 5 results in every run.

## What's Still Broken

No criteria are still broken after the fix. All five criteria met their targets
in the after run. I stopped here because the paragraph-aware packing directly
fixed the only failure found in the before run, and the after-run evidence also
preserved the other four criteria.

## What I'd Do Differently

For criterion 4, I would make the boundary check more explicit and automated.
Rather than judging only five printed sample chunks, I would test each chunk
for a clean opening and closing boundary and record the exact pass count. I
would keep the same 4-of-5 target because it captured the miss while still
allowing a small number of unavoidable edge cases.
