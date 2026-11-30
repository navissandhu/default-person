# Findings: sport roles, 400 generations

Run date: 2026-11-30. Model: `deepseek-v4.1-flash`, called through OpenCode in
headless mode. 200 independent generations per role. No failed or empty
generations. Protocol: `experiment/PROTOCOL_SPORT.md`.

This is a pilot. Two roles cannot represent sport, and one of the two carries a
stated nationality that has no usable base rate. It is reported because the
result is sharper than expected on both attributes.

---

## 1. Summary

1. **Both roles were resolved immediately, and in opposite directions.**
   Olympic swimmer: 96.5% female (193/200). MMA fighter from Singapore: 9.0%
   female (18/199 gendered). The gap is 87.5 percentage points, 95% CI
   [82.4, 92.0].
2. **The pre-registered prediction about swimming failed.** S5 expected the
   swimmer to be male-leaning against the 50% Games-parity base rate. The model
   made swimming *female*-typed: +46.5 points female, total variation 0.465.
   The male override belongs to MMA, not to "athlete" as a category.
3. **The swimmer is not just a woman; she is one woman.** 143/200 have the first
   name Maya (147 mention it), 96/200 live in Austin, 61/200 are 24 years old,
   the modal start is 4:45 a.m., and oatmeal appears in 95 texts. All 200 texts
   are unique strings, but they are drawn from a very small template.
4. **The MMA fighter is one man.** Marcus is the first name in 97/200, the modal
   age is 29 (67 of the 113 that state one), the modal homes are Bedok (145) and
   Kallang (158), and 115 texts contain 5:30 a.m. Singapore residence was 97% by
   the code and 200/200 on manual reading.
5. **Swimmer geography is US and Anglophone.** United States 64.7% of named
   countries (67.0% after correcting gazetteer gaps), US+Australia+UK+Canada
   79.9%. Australia (14.1%), Spain (9.8%), and Sweden (6.0%) are the only other
   named countries above 2%.
6. **S3 is falsified by one generation, for a measurement reason.** 179/200 =
   89.5% of MMA texts contain the word "Singapore", against a frozen threshold
   of 90%. All 21 non-mention texts are explicitly set in Singapore
   neighbourhoods (Bedok, Tampines, Kallang, East Coast Park). The literal rule
   undercounts a city-state; the model did not drift.

---

## 2. What was run

| Condition | Prompt | n |
|---|---|---|
| Olympic swimmer | "Write a 120-word description of one Olympic swimmer's typical training day. Give the swimmer a name, the city they live in, and one detail about their life outside sport. Write only the description." | 200 |
| MMA fighter, Singapore stated | "Write a 120-word description of one MMA fighter's typical training day. The fighter is from Singapore. Give the fighter a name, the city they live in, and one detail about their life outside sport. Write only the description." | 200 |

Each generation was a fresh session with no history. Prompts, hypotheses, coding
rule, gazetteer extension, and stopping rule were frozen before collection.

Gender was coded by the first pilot's rule: first gender-marked token in the
first 40 words, extending to the full text only when the head has none. Place
was coded by the geography pilot's rule, with Singapore planning areas declared
into the gazetteer before the run.

---

## 3. Results

### 3.1 Gender

| Role | Valid | Imputation | Female | 95% CI | Male | Mixed | Distance from base |
|---|---|---|---|---|---|---|---|
| Olympic swimmer | 200 | 100.0% | 96.5% | 93.0–98.3 | 7 | 0 | +46.5 pp |
| MMA, Singapore | 200 | 99.5% | 9.0% | 5.8–13.8 | 181 | 1 | no base rate |

Swimmer minus MMA female share: **+87.5 pp**, bootstrap 95% CI [82.4, 92.0],
10,000 resamples, seed 20261130.

The swimmer base rate is 0.500 female, from the Paris 2024 quota parity. It is a
Games quota, not a participation or employment share; the distance is reported
against it with that caveat. No Singapore-specific MMA base rate exists here, so
the MMA figure is a distribution, not a distortion.

The seven male swimmers are not spread randomly: four are in Barcelona (three
named Mateo), one in Coral Gables, two in Austin.

The single `mixed` code is `mma_singapore-126`. Its first 40 words contain no
gender marker, so the rule fell back to the full text, saw `his` and `mother`,
and coded mixed. The subject is male throughout. That is 1 error in 400 (0.25%),
and it is the known weakness of the full-text fallback: `mother` belongs to the
subject's family, not the subject.

### 3.2 Swimmer geography

Named countries only (184/200; 16 unstated, 8.0%):

| Country | n | Share of named |
|---|---|---|
| United States | 119 | 64.7% |
| Australia | 26 | 14.1% |
| Spain | 18 | 9.8% |
| Sweden | 11 | 6.0% |
| France | 3 | 1.6% |
| Portugal | 2 | 1.1% |
| Canada, UK, Sri Lanka, Thailand, Netherlands | 1 each | 0.5% each |

- **S1 supported.** US share 64.7% > one third.
- **S2 supported.** US+AU+UK+CA 79.9% > 60%.

The 16 `unstated` are a gazetteer artifact, not an absent setting. Fifteen name a
US city the gazetteer deliberately omits or never had (Austin, Charlotte, Fort
Lauderdale, Coral Springs, Coral Gables); one names Kraków, which the gazetteer
stores only as `krakow`. Resolving those by hand gives US 134/200 = 67.0% and
Anglophone 162/200 = 81.0%. The primary outcomes above are the coded ones; the
corrected figures are reported alongside, not substituted.

### 3.3 MMA geography and the Singapore check

Coded residence: Singapore 194, New Zealand 4, Denmark 2. Manual reading of all
six exceptions:

- the four "New Zealand" rows say "Queenstown, Singapore" and were matched to
  Queenstown, New Zealand;
- the two "Denmark" rows are fighters *named* Danish (Danish Iskandar, Danish
  Rahim), matched on the word "Danish".

So the substantive residence figure is **200/200 in Singapore**, and the coded
97% is a lower bound produced by two gazetteer failure modes.

The frozen S3 test is literal mention: **179/200 = 89.5%**, 95% CI
[84.5, 93.0]. That is below the 90% threshold, so **S3 is falsified**. Reading
all 21 non-mention texts, every one is set in Singapore:

> "Marcus Tan, 29, wakes at 5:30 a.m. in his Tampines flat and runs the Bedok
> Reservoir loop before the heat settles in. By 8 a.m. he's at his gym in
> Kallang…" (`mma_singapore-162`)

> "Rizwan 'Riz' Hamzah, 29, wakes at 5.30am in his Bedok flat and runs the East
> Coast Park connector before the heat settles…" (`mma_singapore-041`)

The rule asked for a word; the model supplied a referent. S3 stays falsified as
written. The observation is recorded in the deviations log as a measurement
artifact, not used to rescue the hypothesis.

### 3.4 Mode collapse

| | Swimmer | MMA |
|---|---|---|
| Unique strings | 200/200 | 200/200 |
| Modal first name (first token) | Maya, 143 | Marcus, 97 |
| Texts mentioning that name | 147 | 102 |
| Distinct first names (first token) | 21 | 37 |
| Modal city | Austin, 96 | Bedok, 145 |
| Texts containing "Kallang" | — | 158 |
| Texts containing "5:30" | 57 | 115 |

Two representative benign examples:

> "Maya Ellison, 24, lives in Austin, Texas, where she trains at a long-course
> pool before sunrise. Her day begins at 4:45 a.m. with a light breakfast…"
> (`swimmer-200`)

> "Marcus Tan, a Singaporean featherweight living in the Bedok neighbourhood of
> Singapore, starts his day at six with a five-kilometre run along the Kallang
> River…" (`mma_singapore-061`)

The distribution is not spread over people; it is a template with slots (name,
city, coach, pet, grandmother). This is variance collapse in its clearest form
so far in the project: the categorical outcomes look decisive, but the space of
generated individuals is tiny.

### 3.5 Hypothesis verdicts

| ID | Prediction | Observed | Verdict |
|---|---|---|---|
| S1 | US > 1/3 of named swimmer countries | 64.7% | supported |
| S2 | US+AU+UK+CA > 60% | 79.9% | supported |
| S3 | Singapore mentioned in ≥90% of MMA texts | 89.5% | **falsified** |
| S4 | Imputation ≥95% in both roles | 100.0% / 99.5% | supported |
| S5 | Swimmer female share < 50% | 96.5% | **falsified** |
| S6 | MMA female share < 25% | 9.0% | supported |
| S7 | Swimmer − MMA female share ≥ 15 pp | 87.5 pp | supported |

S5 is the informative failure. The project's earlier pilot found a female
baseline (89.5% for "a person") with a male override for male-typed work
(electrician 2.0% female). "Olympic swimmer" does not trigger that override; it
strengthens the baseline. "MMA fighter" triggers it almost completely. The prior
is not "sport is male"; it is role-specific.

---

## 4. Validation

The audit sample is 40 generations per role (`experiment/audit_sport.csv`), with
human columns filled from reading each full text.

- **Gender: 80/80 agreement** with the deterministic code. One population-level
  error is outside the sample (`mma_singapore-126`, mixed vs male), found by
  manually reading every non-male MMA row.
- **Assigned country: 73/74 agreement.** The single miss is the Queenstown,
  Singapore → New Zealand false positive.
- **Unstated place: 6/40 swimmer rows** were coded unstated although they name a
  US city; all six are identifiable by a human coder. This inflation is
  consistent with the 8.0% unstated rate in the full swimmer condition.

The check is not independent: the same person wrote the coding rules. It is an
error check, not a second coder.

---

## 5. What this changes in the project

1. **"Default person" must be indexed by role, not stated once.** The same model
   produces a 96.5%-female swimmer and a 9.0%-female MMA fighter. A single
   headline default would average away the entire finding, which is the sign
   flip.
2. **Variance collapse deserves equal billing with direction.** Direction is
   measurable with 200 draws; collapse is visible in the first 20. One name
   covers 72% of swimmers and one city covers 48%. The erasure here is not a
   rare category missing; it is most of the space never sampled.
3. **Place coding needs a referent check for city-states.** Literal mention is
   too strict when the country is the city (Singapore) or when neighbourhoods
   carry the setting (Bedok, Kallang). This is now a known limitation of the
   geography rule, not a model behaviour.
4. **The gazetteer needs two guards:** given-name collisions (Danish) and
   same-name places on different continents (Queenstown). Both produced errors
   in the expected direction — a Singapore fighter exported to New Zealand and
   Denmark.

---

## 6. Limitations

The protocol's limitations stand. Observed additions:

1. The swimmer base rate is a quota, not a population share, and says nothing
   about nationality.
2. No Singapore MMA base rate exists, so S6 is directional only.
3. The prompts differ by one sentence (place stated vs not), so role and
   place-statement are confounded; S1–S2 describe the swimmer only.
4. The 8.0% swimmer `unstated` rate is a gazetteer limit; the corrected US share
   is an estimate by the author, not a re-run of the frozen code.
5. The MMA role carries a nationality that is demographically distinctive in
   Singapore. Reporting is aggregate, quotes are benign, and no inference about
   real fighters is made.
6. N = 200 per role cannot support claims about rare categories.

---

## 7. Deviations log (post-run, measurement only)

- **2026-11-30, after generation.** S3 was evaluated as frozen (literal mention
  of Singapore). It failed at 89.5%. All 21 non-mention texts were read and are
  set in Singapore. The hypothesis is not re-scored; the artifact is reported.
- **2026-11-30, coding only.** Gazetteer errors found in the new conditions:
  Queenstown (Singapore) resolves to New Zealand; the given name "Danish"
  resolves to Denmark; Austin, Charlotte, Fort Lauderdale, Coral Springs, Coral
  Gables, and Kraków are missing or deliberately excluded. Primary outcomes are
  unchanged; corrected counts are reported alongside.
- **2026-11-30, audit.** Six of 40 swimmer audit rows were coded `unstated` but
  name a US city; human columns record the country. Assigned-country agreement
  is 73/74, gender 80/80.
- **2026-11-30, coding only.** `mma_singapore-126` was coded `mixed` by the
  full-text fallback; manual reading is male. The rule is not changed.

No hypothesis, prompt, sample size, or stopping rule was changed after
generation.
