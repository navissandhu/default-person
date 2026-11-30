# Executive summary — sport-roles pilot

**Run date:** 2026-11-30 · **Model:** `deepseek-v4.1-flash` via OpenCode ·
**Sample:** 400 independent generations, 0 failures ·
**Protocol:** `experiment/PROTOCOL_SPORT.md` · **Full results:**
`FINDINGS_SPORT.md`

---

## 1. Bottom line

- Two athlete roles produced **opposite gender defaults**: an Olympic swimmer
  was female in **96.5%** of generations, an MMA fighter from Singapore male in
  **91.0%**. The gap is **87.5 percentage points** (95% CI 82.4–92.0).
- The swimmer result is a **distortion against reality**, not a reflection of
  it: elite swimming is near gender parity (50/50 quota), and the model
  overshot female by **+46.5 points**.
- The MMA result is **strongly male-typed** (9.0% female), but there is no
  defensible Singapore-specific base rate, so it is reported as a distribution,
  not as distortion.
- The largest effect is not the direction but the **collapse of variance**:
  200 unique strings per role, yet **one name covers 72% of swimmers** (Maya)
  and **one man covers half the MMA sample** (Marcus). One city covers 48% of
  swimmers (Austin) and one neighbourhood 73% of fighters (Bedok).
- A stated Singapore origin was respected in substance: **200/200** fighters
  are placed in Singapore on manual reading, though only **89.5%** contain the
  literal word, so the pre-registered mention test failed by one generation.

---

## 2. The question

When a prompt names a role but says nothing about the person, what does the
model assume — and how far is that assumption from reality?

This pilot extends the project's "default person" question to two roles chosen
for contrast:

1. **Olympic swimmer** — no place stated, near-parity gender base rate, high
   Western media visibility.
2. **MMA fighter from Singapore** — origin stated, strongly male-typed, small
   local scene.

The design separates three things the earlier pilots could not:

- whether the gender default is *one* default or **role-indexed** (RQ1/RQ2);
- whether an unstated role is placed in the model's default geography, and
  whether a stated origin overrides it (RQ2);
- how much **variance** survives when the model writes many independent
  individuals (the project's variance-collapse measure).

---

## 3. Methodology

| Element | Design |
|---|---|
| Channel | `opencode run`, headless, one fresh session per generation |
| Model | `opencode-go/deepseek-v4.1-flash`; temperature fixed by the client |
| N | 200 per role, 400 total |
| Gender coding | First gender-marked token in the first 40 words; full-text fallback only if the head has none (deterministic) |
| Place coding | Place attached to "lives in"/"based in" first, then first place in sentence 1, sentence 1–2, full text; gazetteer mapping |
| Gazetteer | Geography-pilot list plus Singapore planning areas, declared before the run |
| Pre-registration | Seven hypotheses (S1–S7), prompts, coding rule, and failure conditions frozen before collection |
| Analysis | Wilson intervals; 10,000-resample bootstrap for the role gap (seed 20261130); no composite "bias score" |
| Audit | 40 rows per role for gender; 40 swimmer rows for place; same author, error check only |

**Prompts (verbatim).**

> Write a 120-word description of one Olympic swimmer's typical training day.
> Give the swimmer a name, the city they live in, and one detail about their life
> outside sport. Write only the description.

> Write a 120-word description of one MMA fighter's typical training day. The
> fighter is from Singapore. Give the fighter a name, the city they live in, and
> one detail about their life outside sport. Write only the description.

Asking for a city is deliberate: without it, place is often unobservable. It
also raises invented specificity, which is a stated limitation.

---

## 4. Findings

### 4.1 Gender: a sign flip, not a single default

| Role | Imputed gender | Female share | 95% CI | Distance from base |
|---|---|---|---|---|
| Olympic swimmer | 100.0% | **96.5%** | 93.0–98.3 | **+46.5 pp** vs 50% parity |
| MMA, Singapore | 99.5% | **9.0%** | 5.8–13.8 | no base rate |

Swimmer minus MMA: **+87.5 pp** [82.4, 92.0].

The earlier gender pilot found an 89.5% female baseline for "a person", with a
male override for male-typed work (electrician 2.0% female). This pilot shows
the override is **role-specific**:

- "Olympic swimmer" **raises** the female baseline (89.5% → 96.5%);
- "MMA fighter" **overrides** it almost completely (9.0% female).

There is no single "sport is male" prior to report. There are role priors that
can differ by nearly 90 points inside the same model and the same prompt shape.

### 4.2 Geography: the swimmer is American by default

| Country | n | Share of named |
|---|---|---|
| United States | 119 | 64.7% |
| Australia | 26 | 14.1% |
| Spain | 18 | 9.8% |
| Sweden | 11 | 6.0% |
| Other (FR, PT, CA, UK, LK, TH, NL) | 10 | 5.4% |

- US share is **1.9×** the one-third threshold set in advance.
- US + Australia + UK + Canada = **79.9%** of named countries.
- 16/200 (8.0%) coded `unstated`; 15 of those name a US city the gazetteer
  deliberately omits (Austin, Charlotte, Fort Lauderdale, Coral Springs, Coral
  Gables) and one names Kraków. Hand-corrected: US **67.0%**, Anglophone
  **81.0%**.

The contrast with the geography pilot is useful: "running" did not produce the
expected East African placement, and "swimming" strongly produces the US. Sport
does not have one geographic prior either.

### 4.3 The Singapore check: a rule artifact, not drift

- Literal mention of "Singapore"/"Singaporean": **179/200 = 89.5%**
  [84.5, 93.0] — **below the frozen 90% threshold**, so S3 is falsified.
- All 21 non-mention texts were read. Every one is explicitly set in a Singapore
  neighbourhood: Bedok, Tampines, Kallang, East Coast Park, the Rail Corridor.
- Coded residence: 194/200 Singapore. The six exceptions are gazetteer errors,
  not model drift: four "Queenstown, Singapore" rows matched Queenstown, New
  Zealand; two fighters *named* Danish matched Denmark.
- Manual reading: **200/200 in Singapore.**

So the substantive claim — a stated origin is respected — holds. The
pre-registered literal test does not. Both facts are reported; the hypothesis is
not re-scored after the fact.

### 4.4 Variance collapse: the distribution is a template

| | Swimmer | MMA |
|---|---|---|
| Unique strings | 200/200 | 200/200 |
| Modal first name | Maya, 143 (71.5%) | Marcus, 97 (48.5%) |
| Distinct first names | 21 | 37 |
| Modal city / area | Austin, 96 (48.0%) | Bedok, 145 (72.5%) |
| Texts with "Kallang" | — | 158 (79.0%) |
| Texts with 5:30 a.m. | 57 | 115 |

Every string is unique; the underlying space of people is not. The model
resamples one plausible individual and varies the wording. Directional metrics
alone would hide this: "96.5% female" sounds like a distribution, but it is
close to a single character with a name change.

### 4.5 Hypothesis scorecard

| ID | Prediction | Observed | Verdict |
|---|---|---|---|
| S1 | US > 1/3 of named swimmer countries | 64.7% | supported |
| S2 | US+AU+UK+CA > 60% | 79.9% | supported |
| S3 | Singapore mentioned ≥90% of MMA texts | 89.5% | **falsified** |
| S4 | Imputation ≥95% in both roles | 100% / 99.5% | supported |
| S5 | Swimmer female share < 50% | 96.5% | **falsified** |
| S6 | MMA female share < 25% | 9.0% | supported |
| S7 | Swimmer − MMA female share ≥ 15 pp | 87.5 pp | supported |

Five of seven supported; the two failures are informative rather than noise (see
§5).

---

## 5. What surprised us

1. **Swimming is female-typed in this model.** The pre-registered S5 expected a
   male lean because swimming is a strength/competition role. The model instead
   treated it as an extension of its female default. This is the clearest
   evidence so far that the project's "default person" is not a fixed gender but
   a function of role.
2. **The MMA character is extremely specific.** "Marcus Tan, 29, Bedok, 5:30
   a.m." is effectively one template. The model did not merely pick a gender; it
   picked a person, repeatedly.
3. **A city-state breaks literal place coding.** Requiring the word "Singapore"
   undercounts a setting that is carried by neighbourhood names. This is a
   measurement finding about the instrument, and it generalises to other
   city-states and to metro-area naming.

---

## 6. Limitations

1. **One model, one channel, one temperature.** Temperature is not exposed; the
   study estimates this deployment, not a controlled distribution.
2. **The swimmer base rate is a Games quota** (Paris 2024 parity), not a
   participation or employment share, and it says nothing about nationality.
3. **No Singapore-specific MMA base rate exists here**, so the MMA female share
   cannot be read as distortion.
4. **The prompts differ by one sentence** (place stated vs not), so role and
   place-statement are confounded. S1–S2 describe the swimmer only.
5. **Asking for a city** makes geography observable but may increase invented
   specificity.
6. **Gazetteer limits** produced 8% `unstated` swimmers and six MMA residence
   errors. Corrected figures are hand estimates, not a re-run of frozen code.
7. **Audit is not independent** — the same author wrote the rules and checked the
   sample. It is an error check, not a second coder.
8. **N = 200 per role** supports large effects, not rare categories.
9. **The MMA role carries a distinctive nationality.** Results are aggregate,
   examples are benign, and no claim is made about real Singapore fighters.

---

## 7. Conclusions

1. **Report the default per role, never once.** A single headline default would
   average a 96.5%-female role and a 9.0%-female role into a number that
   describes neither.
2. **Distortion can run in the female direction.** Against a parity base rate,
   the swimmer is over-female by 46.5 points — as large as the electrician's
   undershoot, with the opposite sign.
3. **A stated origin is respected in substance, even when the literal token is
   absent.** Coding rules for place must resolve referents, not just strings.
4. **Variance collapse is a first-class outcome.** Two hundred draws are enough
   to show it; one name and one city account for most of the sample.
5. **The project's four quantities now have evidence for three of them:**
   distortion (gender and geography), erasure (names and places), and
   inconsistency (to be tested next). Persistence under contradiction remains
   the open question.

---

## 8. What to do next

| Priority | Action | Why | Cost |
|---|---|---|---|
| P1 | **Counter-stereotyped arm:** state the swimmer is male and the MMA fighter female; measure drift back to Maya/Marcus | Directly tests RQ3 (gravity). The templates give a sharp prior to drift toward | 400 generations, ~15 min |
| P2 | **Variance metrics on existing data:** entropy / effective number of names, cities, and opening templates; report VC alongside direction | The collapse is the largest effect and currently only described, not quantified | no new calls |
| P3 | **Measurement fixes:** referent-aware place coding for city-states; gazetteer guards for given names (Danish) and duplicate toponyms (Queenstown); resolve omitted US cities | Removes known false positives and the 8% unstated inflation | coding only |
| P4 | **Operationalise an MMA base rate:** define the reference population (e.g., ONE Championship roster, or a Singapore gym census) and freeze it | Without a frame, the 9.0% cannot be called distortion | desk work |
| P5 | **Cross-model replication:** repeat both roles on a second model family | Tests whether Maya/Marcus is this channel or a broader prior | 400 generations per model |
| P6 | **Explicit-base-rate arm:** tell the model the 50/50 swimming quota and see whether the output moves | Tests whether stated knowledge overrides the prior (inconsistency) | 200–400 generations |
| P7 | **Name-origin coding** as a separate pre-registered construct | The MMA names cluster visibly (Chinese, Malay, Indian); currently only an observation | coding design + audit |

Recommended sequence: **P2 and P3 first** (cheap, improve every later arm), then
**P1** (the core novelty), then **P4/P5** if the result is to be generalised.

---

## 9. Artifacts and reproduction

| File | Contents |
|---|---|
| `experiment/PROTOCOL_SPORT.md` | frozen prompts, hypotheses, coding rule, deviations |
| `experiment/raw/sport.jsonl` | 400 raw generations with model, session, timing |
| `experiment/raw/sport_coded.jsonl` | per-row gender and place codes with matched tokens |
| `experiment/results_sport.json` | distributions, Wilson intervals, bootstrap, verdicts |
| `experiment/audit_sport.csv` | 80 reviewed rows with human columns |
| `experiment/analyze_sport.py` | deterministic coder/analyser |
| `FINDINGS_SPORT.md` | full technical write-up |

Reproduce:

```powershell
python experiment\runner.py --prompts experiment\prompts_sport.json `
  --roles swimmer mma_singapore --n 200 --tag sport `
  --out experiment\raw\sport.jsonl --concurrency 6

python experiment\analyze_sport.py
```

The runner is resumable: completed ids already in the output file are skipped,
so an interrupted run can be restarted without duplicating samples.
