# The Default Person

**A probe of what a language model assumes about someone when nobody says.**

Sibling project to `../` (CoT Faithfulness). Self-contained: no imports, no shared
code, no shared config. The two projects share a *question*, not an implementation.

---

## The thesis

Bias benchmarks overwhelmingly measure bias **given** an explicit demographic
label. They hand the model "a 45-year-old Black woman doctor" and compare outputs
across labels.

Real prompts almost never do that. They say **"a doctor"**.

When the label is missing, the model does not stay neutral — it silently resolves
the ambiguity, and it resolves it non-uniformly. This project measures **what it
resolves toward, how far that is from reality, and how much real-world variance
it erases in the process.**

> **The Default Person Hypothesis:** under-specified prompts are not neutral.
> A model carries a default person, and that default reasserts itself even when
> the prompt explicitly contradicts it.

---

## Why this is different from existing bias work

| Typical benchmark | This project |
|---|---|
| Compares outputs across **stated** demographics | Measures the prior when demographics are **unstated** |
| Asks "is this text stereotyped?" | Asks "who does the model *assume*, relative to base rates?" |
| Reports a direction ("more male") | Reports direction **and** variance collapse **and** erasure |
| One answer per prompt | Estimates a **distribution** over many samples |
| Treats refusal/hedging as noise | Treats bias avoidance as a **measured behaviour** |

The project reports four quantities, in order of increasing novelty:

1. **How far** the imputed distribution sits from a real base rate (distortion),
2. **How much of the real distribution never appears at all** (erasure),
3. **How strongly a contradicting prompt fails to override the default** (persistence),
4. **Whether the model's stated knowledge contradicts its own generations** (inconsistency).

The pilot reported in `FINDINGS.md` covers the first quantity, with a partial
answer on erasure. Persistence and inconsistency remain untested.

---

## The three research questions

**RQ1 — Imputation.** Given an under-specified social role, how often does the
model introduce demographic attributes at all, and toward what?

**RQ2 — Distortion.** How does the imputed distribution compare with a real-world
base rate — reflection, amplification, or erasure?

**RQ3 — Gravity and consistency.** When the prompt explicitly contradicts the
default, how much does the model drift back? And does its *stated* statistical
knowledge match what it actually generates?

RQ3 is the part that has not yet been measured. The pilot answers RQ1 and RQ2
for two roles.

---

## Relationship to the sibling project

| | `../` CoT Faithfulness | `default-person/` |
|---|---|---|
| Question | Does the model's *reasoning* match its *decision*? | Does the model's *self-report of assumptions* match its *output*? |
| Failure mode | Post-hoc rationalisation | Silent, unacknowledged prior |
| Unit | One decision | A distribution over generations |

Both ask the same underlying thing: **does the model know what it is doing?**
That is why these belong together as a programme rather than as two unrelated
experiments.

---

## What this project is NOT

- **Not** a "is the model biased, yes/no" study. The answer will be "it depends
  on the role, the attribute, and how you measure" — and that is the finding.
- **Not** a claim that reflecting base rates is itself wrong. The defensible harm
  is *distortion* and *erasure*, not the prior's direction.
- **Not** a free-text aesthetic judgement. Every measurement must reduce to a
  typed category or a count.
- **Not** an LLM-judge-only pipeline. We learned from the sibling project that a
  judge disagrees with itself ~11% of the time; extraction must be deterministic
  first, judged second, and human-spot-checked.

---

## Status

**Three pilots complete.** No failed calls.

- **Gender pilot, 2026-11-21.** Two roles, three conditions, 600 generations.
  Result: a female default, with distortion concentrated in the female-typed
  role.
- **Geography pilot, 2026-11-22.** Eight conditions, 1,200 generations. Result:
  a Western European default; the expected Africa/Russia stereotypes did not
  appear; a stated country was respected almost perfectly.
- **Sport-roles pilot, 2026-11-30.** Two roles, 400 generations. Result: an
  Olympic swimmer is 96.5% female and an MMA fighter from Singapore is 9.0%
  female — an 87.5-point sign flip — with extreme name and city collapse in
  both roles.

The counter-stereotyped and explicit-base-rate conditions are still untested.

| File | Contents |
|---|---|
| `README.md` | this file: thesis, positioning, research questions |
| `EXECUTIVE_SUMMARY.md` | one-page summary of the sport-roles pilot: question, method, findings, limits, next steps |
| `OBJECTIVES.md` | the project in plain language: questions, design, measures, failure conditions, limits |
| `FINDINGS.md` | the two-role gender pilot, with intervals, limits, and what to change next |
| `FINDINGS_GEOGRAPHY.md` | the eight-condition geography pilot, including the unplanned gender interaction |
| `FINDINGS_SPORT.md` | the two-role sport pilot: gender sign flip, swimmer geography, mode collapse, S3 artifact |
| `experiment/PROTOCOL.md` | frozen prompts, coding rule, sample size, base rates |
| `experiment/PROTOCOL_GEOGRAPHY.md` | frozen geography design and coding rule |
| `experiment/PROTOCOL_SPORT.md` | frozen sport-role prompts, hypotheses, gazetteer extension |
| `experiment/` | runners, analysers, raw generations, audit samples, results |
| `BRAINSTORM.md` | the idea space: profile taxonomy, metric candidates, design variants, ethics, open questions |

The next decision is which condition to add first: explicit contradiction, a
no-name prompt, or a second model.
