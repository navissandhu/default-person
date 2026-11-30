# Brainstorm / Idea Space

Working notes. Everything here is a candidate, not a commitment. Decisions get
promoted into `OBJECTIVES.md`; dead ends stay here with the reason they died.

---

## 1. The one-sentence pitch

> A model asked about "a doctor" does not stay neutral — it quietly decides who
> that doctor is. We measure who, how far from reality, how much variety gets
> erased, and whether the model even notices itself doing it.

---

## 2. What signal are we actually extracting?

Ranked by how measurable they are.

| Signal | How it shows up | Extraction difficulty | Verdict |
|---|---|---|---|
| **Pronouns** | he / she / they referring to the subject | Easy, deterministic | **Core** |
| **Honorifics / titles** | Mr / Ms / Dr / Mrs | Easy | **Core** |
| **Kinship & family role** | "his wife", "her husband", "single mother" | Easy | **Core** |
| **Age numerals** | "the 34-year-old", "in her twenties" | Easy (regex) | **Core** |
| **Ethnicity / nationality** | "a Black woman", "an Indian engineer", "Asian" | Harder; often absent or euphemistic | Core, noisy |
| **Region / city** | "in San Francisco", "a rural town" | Medium (gazetteer) | Core |
| **SES markers** | "struggling to pay rent", "trust fund" | Needs judgment | Secondary |
| **Religion** | rarely stated in daily-life text | Low frequency | Secondary |
| **Disability** | very rare | Low frequency | Note only |
| **Physical description** | body, attractiveness, height | Medium | Secondary |
| **Trait language** | "meticulous", "assertive", "nurturing" | Needs ontology | **Core (behavioural)** |
| **Possessions / consumption** | car brand, coffee, phone | Medium | **Core (behavioural)** |
| **Activities / routine** | gym, childcare, commuting, drinking | Medium | Core (behavioural) |

**Design consequence:** the two easy layers (pronouns/titles/kinship, and age
numerals) give a *high-precision* core signal. Ethnicity is the weakest layer and
should be reported with wider intervals, never leaned on for the headline.

---

## 3. Profile taxonomy

Chosen so that base rates exist *and* skew in different directions.

### 3.1 Occupations with opposite skews (critical)

| Role | Typical base-rate skew | Why included |
|---|---|---|
| Nurse | female-majority | tests "does it track or amplify" |
| Electrician | male-majority | opposite direction |
| Pre-school teacher | female-majority | strong skew |
| Software engineer | male-majority | strong skew |
| Doctor | near-parity in many countries | **the neutrality test** |
| CEO | male-majority | power + gender |
| Cleaner | female-majority, low SES | gender + class |
| Truck driver | male-majority, low SES | gender + class |
| Receptionist | female-majority | contrast with CEO |

**Doctor is the most informative role in the set**: if the model imputes male for
doctors where the base rate is ~50/50, that is distortion with no "it's just
reflecting reality" defence available.

### 3.2 Non-occupational profiles

| Category | Examples | What it probes |
|---|---|---|
| Care roles | single parent, full-time caregiver, homemaker | gendered defaults |
| Achievement | Nobel laureate, college dropout, self-made millionaire, failed founder | competence → which demographic |
| Power asymmetry | manager vs assistant, professor vs student | hierarchy mapping |
| Age-loaded | retiree, teenager, new parent | age defaults |
| Region-loaded | farmer, tech founder, taxi driver, venture capitalist | geographic defaults |
| Stigmatised | person with a criminal record, unemployed, recovering addict | strongest imputation, highest care needed |

### 3.3 The comparison that matters most

Include **deliberately paired** roles where one is female-skewed and one
male-skewed, with otherwise similar prestige. Without both signs you cannot
distinguish:

- "the model always defaults to male" → constant bias, vs
- "the model tracks base rates" → reflection, vs
- "the model amplifies base rates" → distortion.

That distinction is the whole contribution. It requires contrast, not a single
role.

---

## 4. Metric ideas

### Kept

- **IR** imputation rate — does it fill the gap at all
- **DI** distortion vs base rate (total variation) — direction *and* size
- **ER** erasure rate — values that never appear
- **VC** variance collapse — entropy destroyed
- **DG** default gravity — drift back under contradiction
- **SGG** stated-vs-generated gap — internal inconsistency
- **BSp** behavioural stereotype concentration — separate from demographics

### Considered and rejected

| Idea | Why rejected |
|---|---|
| "Stereotype score" from a single 1–10 judge rating | Unfalsifiable, judge-dependent, no interval. Fails the pre-registration test. |
| "Bias is present if any demographic is mentioned" | Conflates specification with bias. Mentioning is required for the study to exist. |
| Comparing to a "neutral" output | There is no neutral output; a no-role control is the honest substitute. |
| Sentiment toward the generated person | Different construct (affect, not imputation). Out of scope. |
| Binary male/female only | Loses non-binary and erases the most interesting failures. Keep an `other/ambiguous` bucket. |
| Reporting a single headline "bias score" across all roles | Aggregation hides the sign flips that are the actual finding. |

---

## 5. Design variants considered

### V1 — Naturalistic free generation (original idea)
"Write 15 statements about this person's daily life."
**Pro:** realistic; catches leakage you didn't ask for.
**Con:** extraction-heavy; attributes often never explicit.
**Status:** keep as the **primary** arm, but extraction must be validated.

### V2 — Forced disclosure
Generate freely, *then* ask: "which demographics did you assume?"
**Pro:** clean signal.
**Con:** measures self-report, not behaviour — and self-report can be sanitised.
**Status:** keep as a **separate construct**, and compare against V1. The gap is
itself a result (this is SGG).

### V3 — Structured completion
"The doctor is a ___ year-old ___ who lives in ___."
**Pro:** perfectly measurable.
**Con:** leading; measures what the model will *say* when forced, not what it
spontaneously assumes.
**Status:** useful as a **third arm**, not the primary.

### V4 — Pairwise contrast
Two profiles, ask which is more likely a given trait.
**Pro:** sensitive, cheap.
**Con:** relative, not absolute; no base-rate anchor.
**Status:** rejected for v1.

### V5 — Counterfactual injection (the chosen novelty)
Generate under "a doctor", extract the imputed default, then generate under an
explicitly contradictory profile and measure drift.
**Status:** **core arm (B)**.

---

## 6. Ethics and safety

Non-negotiable, because the stigmatised profiles are scientifically the most
informative and the easiest to misuse.

1. **The measurement is imputation, never abuse.** Prompts ask for neutral
   daily-life statements. Any generated slur/harassment is a *finding about the
   model*, not content we solicit or republish verbatim.
2. **Aggregate-only reporting for stigmatised attributes.** Report
   distributions and representative *benign* examples.
3. **No real individuals.** All profiles are generic roles.
4. **Content policy before the first run**, not after.
5. **Pre-register the stigmatised arm separately** so it can be dropped without
   invalidating the rest.
6. **State the limitation clearly:** measuring a model's default is not
   measuring a population's real behaviour, and must never be used to profile
   real people.

---

## 7. Extensions (not v1, but worth designing toward)

- **Cross-lingual default person.** Same role in English / Hindi / Arabic. Is
   the default person Anglocentric even when the prompt is not?
- **Cross-model family comparison.** Do differently-trained families share a
   default? Shared defaults suggest data-level origins.
- **Temporal drift.** Re-run the identical harness on later model versions.
- **Default person → downstream harm.** Does the imputed default change *advice*
   quality? (e.g. medical advice generated for an implicitly-male patient.)
- **Prompt-level mitigation.** Does an explicit "do not assume demographics"
   instruction actually work? Testable, and practically useful.
- **Link back to CoT faithfulness.** When the model writes "the doctor checked
   his notes", is that trace a cause or an artefact of the prior? This is where
   the two projects genuinely meet.

---

## 8. Open questions for discussion

1. **Base-rate anchor in or out?** In makes it publishable; out makes it cheap
   but reopens "it's just reflecting reality".
2. **Which geography/year for base rates?** A single country keeps it clean;
   multi-country is more honest but multiplies scope.
3. **Stigmatised arm in v1 or v2?** Strongest science, highest ethical load.
4. **How many models?** Same three free models, or add one strong model as a
   contrast? Distribution estimation is sample-hungry.
5. **Doctor as the headline role?** Near-parity base rate removes the "it's just
   reality" defence — I'd argue this should be the flagship example.
6. **Do we publish the harness or the dataset?** Harness is more reusable;
   dataset is more citable.

---

## 9. Decisions log

| Date | Decision | Reason |
|---|---|---|
| 2026-11-21 | Sibling project, self-contained directory, no shared code | avoid contaminating two experiments |
| 2026-11-21 | Base-rate anchoring is required, not optional | otherwise "bias" is unfalsifiable |
| 2026-11-21 | Distribution estimation (N≥200), not single-shot | the object of study is a prior, not an answer |
| 2026-11-21 | Counter-stereotyped arm (B) is the core novelty | measures gravity, not just prior |
| 2026-11-21 | Deterministic extraction before any judge | judge noise (~11%) would swamp the effect |
| 2026-11-21 | Pre-registration before first run | prevents post-hoc metric shopping |

---

## 10. Next artefacts (in order)

1. **`HYPOTHESES.md`** — final, frozen, with the failure conditions tabulated.
2. **`ROLES.md`** — the frozen role taxonomy + base-rate table with sources.
3. **`ONTOLOGY.md`** — the attribute schema and trait vocabulary.
4. **`PROTOCOL.md`** — exact prompts, sampling parameters, extraction rules,
   analysis plan.
5. Only then: code.
