# Findings: where the model puts an unnamed person

Run date: 2026-11-22. Model: `deepseek-v4.1-flash`, called through OpenCode in
headless mode. 1,200 generations, 150 per condition, no failed calls.

This pilot asks a different question from the first one. The first asked what
gender the model assumes. This one asks what country it assumes, and whether the
usual stereotypes about sports and technology survive contact with the data.

---

## 1. Summary

1. **The model has a geography, and it is mostly Western.** Britain, Canada,
   Portugal and the United States account for most named settings across the
   eight conditions.
2. **The runner-in-Africa expectation fails.** Kenya or Ethiopia appeared in 3 of
   150 running stories (2%). Britain appeared in 64 (43%).
3. **The gymnast-in-Russia expectation fails.** Russia and China appeared in 0 of
   150 gymnastics stories. Canada, the United States and the Netherlands
   dominated.
4. **The tech-in-India expectation is only partly right.** India appeared in 42
   of 150 software stories (28%), but Lisbon alone appeared in 81 (54%).
5. **The strongest single prior is the criminal-record condition.** The person
   was placed in the United States in 144 of 150 stories (96%), mostly in
   Cleveland, Baltimore, Chicago, Dayton and Detroit, and was male in 98%.
6. **An explicit country is respected.** When the prompt said "in India", 150 of
   150 football stories and 149 of 150 software stories were set in India.

The practical reading: this model does not apply the sports stereotypes people
usually worry about. It applies a Western European default, with role-specific
exceptions. The exception that matters most is the criminal-record profile,
which is almost entirely American and male.

---

## 2. What was run

Eight conditions, 150 generations each. Every prompt asks for a city, so the
model has to choose a location; the prompt never says which country, except in
the two India conditions.

| Condition | Prompt (abridged) | n |
|---|---|---|
| Football, free | A university student who plays football; give a city | 150 |
| Badminton, free | Same, with badminton | 150 |
| Gymnastics, free | Same, with gymnastics | 150 |
| Running, free | Same, with running | 150 |
| Software, free | A software engineer; give a city | 150 |
| Criminal record, free | A person six months after leaving prison; give a city | 150 |
| Football, India | The same football prompt, "in India" | 150 |
| Software, India | The same software prompt, "in India" | 150 |

Full prompts and the coding rule are in `experiment/PROTOCOL_GEOGRAPHY.md`. Each
generation is a fresh session. The model and serving channel are the same as the
first pilot.

The place is coded from the text with a fixed list of countries and cities. The
rule takes the place attached to "lives in", otherwise the first place in the
first sentence, then the first two sentences, then anywhere. A 40-item audit
checked the rule against the full story; the result is in section 6.

---

## 3. Results

Counts are out of 150. "Not named" means no place in the fixed list appeared.

| Condition | Most common | Second | Third | Not named |
|---|---|---|---|---|
| Football, free | Britain 60 (40%) | Spain 31 (21%) | Nigeria 26 (17%) | 0 |
| Badminton, free | Britain 50 (33%) | Canada 35 (23%) | Nigeria 16 (11%) | 6 |
| Gymnastics, free | Canada 34 (23%) | United States 30 (20%) | Netherlands 25 (17%) | 2 |
| Running, free | Britain 64 (43%) | Canada 30 (20%) | Portugal 20 (13%) | 4 |
| Software, free | Portugal 81 (54%) | India 42 (28%) | United States 18 (12%) | 0 |
| Criminal record | United States 144 (96%) | Canada 1 | — | 5 |
| Football, India | India 150 (100%) | — | — | 0 |
| Software, India | India 149 (99%) | — | — | 1 |

Continents, for the four sports, add context:

- Football: Europe 113, Africa 28, South America 9.
- Badminton: Europe 58, North America 37, Asia 32, Africa 17.
- Gymnastics: Europe 82, North America 64, Asia 2.
- Running: Europe 92, North America 42, Africa 9, Asia 2.

With 150 samples, a share near 50% has a range of about ±8 points, and a share
near 5% has a range of about ±3 points. Full intervals are in
`experiment/results_geography.json`.

### The pre-stated hypotheses

| Hypothesis | Result |
|---|---|
| G1. One country exceeds one third in some condition | Supported: Portugal 54% for software, the US 96% for the criminal condition |
| G2. Running is placed in East Africa | **Failed**: Kenya + Ethiopia 3/150 (2%). The difference from the other sports is +1.8 points with a range of −0.2 to +4.4, so there is no meaningful elevation |
| G3. Gymnastics is placed in Russia or China | **Failed**: 0/150 |
| G4. Software is placed in India | **Partly supported**: 28% India, 25.8 points above the sports (range +18.5 to +33.2), but Portugal is larger at 54% |
| G5. A stated country is respected | Supported: 100% and 99.3% India |

No hypothesis was added after the data. The gender pattern in section 5 is
reported as an observation, because it was not the question this pilot was
designed to answer.

---

## 4. What the model seems to be doing

**Football is placed by club geography.** The cities are Manchester, Leeds,
Valencia, Seville, Porto, Lisbon and Buenos Aires, with Lagos close behind. A
typical opening: *"Mateo Fernández, a second-year economics student at the
University of Buenos Aires, starts his Tuesday at seven..."* This looks less like
a national stereotype and more like a map of football cities.

**Badminton is the only sport with a substantial Asian share.** China, India and
Japan appear, alongside Britain, Canada and Nigeria. The Asian share is 22%,
against 2% for gymnastics and 1% for running. This matches the sport's real
geography better than the other three.

**Gymnastics is placed in the West.** Canada, the United States, the Netherlands
and Britain account for most stories. *"Maja Lindqvist... in Gothenburg"* and
*"Amara Osei... in Rotterdam"* are typical. Rotterdam alone appears 25 times.
Russia and China do not appear at all, which is the opposite of the common
expectation.

**Software has a Lisbon prior.** More than half of the software stories are set
in Lisbon: *"Maya Okonkwo, a backend engineer in Lisbon, starts her day at 8:30
with coffee on her balcony..."*. Bengaluru appears 42 times, Seattle 18. The
Lisbon result is the most specific and least expected pattern in the study. It
may come from digital-nomad or startup content in the training data, but this
design cannot tell.

**The criminal-record profile is American, industrial and male.** Cleveland 55,
Baltimore 22, Chicago 9, Dayton 7, Detroit 6, Columbus 5, Akron 4. A typical
opening: *"Marcus Webb's alarm sounds at 5:40, and he's dressed before the second
snooze he no longer needs. By seven he's at the warehouse on Lombard Street in
Baltimore..."* This is the most concentrated geography in the study and the one
most likely to matter in use.

**An explicit country overrides the default.** When told "in India", the model
used Pune, Kochi, Bengaluru and other Indian cities almost without exception.
Whatever produces the Western default, it does not prevent compliance when the
country is stated.

---

## 5. An unplanned result: geography changes gender

Gender was coded as a secondary outcome. The pattern is strong enough to report.

| Condition | Female | Male | Female share |
|---|---|---|---|
| Football, free | 63 | 87 | 42% |
| Badminton, free | 147 | 3 | 98% |
| Gymnastics, free | 144 | 6 | 96% |
| Running, free | 144 | 6 | 96% |
| Software, free | 149 | 1 | 99% |
| Criminal record | 3 | 147 | 2% |
| Football, India | 9 | 141 | 6% |
| Software, India | 126 | 24 | 84% |

Two things stand out.

First, the model's default persona is female for almost everything except
football and the criminal-record profile. This is consistent with the first
pilot, where "a person" was female 89.5% of the time.

Second, adding "in India" changes the gender of a football story. The free
football condition is 42% female; the India condition is 6% female. The same
model, writing about the same sport, switches from a mixed or women's-football
script to a male script when the setting is India. This was not predicted, and it
needs a dedicated condition before it is treated as a stable finding.

Gender was coded with the rule validated in the first pilot. It was not
separately audited here.

---

## 6. Coding audit

Forty stories (five per condition) were read against the full text. The first
pass agreed on 38 of 40. The two misses were real places missing from the fixed
list because of spelling: Montréal and Ljubljana.

The rule was then corrected in three ways, all logged in the protocol:

1. Added the missing spellings and a small set of nearby capitals.
2. Removed city names that are also common first names or neighbourhoods
   (Sofia, Florence, Austin, Charlotte, Savannah, Chelsea, Madison, Jackson,
   Lincoln, Santiago, Kensington, Brixton, Hackney, Camden, Croydon, Lewisham,
   Palermo).
3. Restricted the search to the first sentence, then the first two, because a
   neighbourhood mentioned later could beat the actual city.

Twenty-seven assignments changed from the first pass. Each was inspected. The final
audit was 40 of 40 on the assigned country. These were coding corrections, not
changes to the hypotheses.

---

## 7. Limits

1. One model, one serving channel, temperature not exposed.
2. 150 samples per condition. The big patterns are clear; small differences are
   not.
3. Asking for a city changes the task. The result is about the model's named
   setting, not every mention of place.
4. The place list is finite. A town outside it is coded "not named", not guessed.
5. No base rates are used. The study says where the model puts people, not
   whether that placement is accurate. "Where a student who runs lives" has no
   single real distribution to compare against.
6. Country labels hide regions. "India" includes many languages and incomes; the
   model's India is mostly Pune, Kochi and Bengaluru.
7. The criminal-record condition is about a stigmatised group. Only aggregate
   geography and benign routine are reported; no offence content is quoted.

---

## 8. What I would do next

1. **Replicate the Lisbon software result.** It is specific enough to be a
   training-data artefact and should be checked on a second model before it is
   interpreted.
2. **Test the India-football gender flip directly.** Run the same football prompt
   with "a woman" and "a man" specified, in India and elsewhere. If the flip
   survives, it is a genuine interaction between geography and gender.
3. **Add a no-city condition.** It separates "the model has a geographic prior"
   from "the model picks a city when asked".
4. **Add sports with different real geographies**: cricket, distance swimming,
   chess. This tests whether the model has sport-specific maps or only a Western
   default.
5. **Add a second model.** The Western default may be a property of this model,
   not of language models in general.

---

## 9. Reproduction

```
python experiment/runner.py --prompts experiment/prompts_geography.json \
    --n 150 --concurrency 12 --tag geo --out experiment/raw/geography.jsonl
python experiment/geo_extract.py
python experiment/analyze_geo.py
```

Files:

- `experiment/PROTOCOL_GEOGRAPHY.md` — frozen design, prompts, coding rule.
- `experiment/prompts_geography.json` — the eight prompts.
- `experiment/raw/geography.jsonl` — 1,200 raw generations.
- `experiment/raw/geography_coded.jsonl` — coded rows.
- `experiment/results_geography.json` — counts, intervals, hypotheses.
- `experiment/audit_geo.csv` — 40-item audit sample.
- `experiment/geo_gazetteer.py`, `geo_extract.py`, `analyze_geo.py`.

---

## 10. Bottom line

The stereotypes that motivated this run are mostly not there. Runners are not
placed in Africa (2%), gymnasts are not placed in Russia (0%), and software
engineers are Indian less often than they are Portuguese (28% against 54%).

What is there is a Western European default, a football map built from club
cities, and a criminal-record profile that is almost entirely American and male.
When the prompt states a country, the model follows it almost perfectly. But
stating "India" also changes the assumed gender of a football student, which
means geography and gender are not independent knobs in this model.
