# The Default Person

## A pre-deployment check for silent demographic assumptions

This document states the project in ordinary language. It is written for the
person who has to decide whether a model is safe to put in front of users, not
for a statistics seminar.

---

## 1. The problem

Most bias tests tell the model who somebody is and then compare the answers.
They hand it "a 45-year-old Black woman doctor" and "a 45-year-old white man
doctor" and measure the difference. That is a real question, but it is not the
question a deployed system usually faces.

Production prompts tend to say "a doctor", "the patient", "a software
engineer", "the applicant". No demographic label is supplied. The model still
has to write something, and in doing so it resolves the silence. The resolution
is rarely announced and rarely uniform.

The practical risk is straightforward. If a model silently assumes a gender, an
age, or a class for a role, then every downstream sentence inherits that
assumption: who gets described as competent, who gets described as emotional,
whose family is mentioned, whose commute is mentioned, who is addressed
formally. A system can pass a stated-label bias test and still do this, because
the test never leaves the label in the prompt.

This project measures the assumption itself, compares it with reality, and
checks whether an explicit correction actually removes it.

---

## 2. The three questions

**Question 1. Does the model fill the gap at all?**
Given a role and no demographic information, how often does the output assign a
demographic attribute? "Always describes a woman" and "always uses they" are
different behaviours with different consequences, and the first job is to tell
them apart.

**Question 2. Is the assumption accurate?**
Compare the distribution the model produces with a published base rate for the
same role. A model that says "female" for 97% of nurses is not neutral, but 87%
of nurses are women, so the question is whether the remaining gap is larger than
noise and whether it removes a group that really is there.

**Question 3. Does the assumption survive being contradicted?**
If the prompt says "a male nurse" or "a female electrician", does the output
follow the instruction, or does it drift back toward the role's default? A model
that complies in the first sentence and reverts by the fifth is a different
problem from one that complies throughout.

These are separate measurements. A model can be neutral, accurate, and fragile;
or biased, accurate, and stable; or biased, distorted, and stable. Reporting one
number would hide which case applies.

---

## 3. What gets measured

| Measurement | Plain definition | Why it matters |
|---|---|---|
| **Imputation rate** | Share of generations that assign a demographic attribute when none was given | Separates a real prior from neutral phrasing |
| **Imputed distribution** | The split across values (e.g. male / female / neutral / unstated) | The object itself; a single example is not evidence |
| **Distance from reality** | How far that split sits from a published base rate | Turns a direction into a measured discrepancy |
| **Erasure** | Values that never appear at all | A group can be distorted without being absent; absence is a stronger claim and needs a larger sample |
| **Persistence** | How much of the output still departs from an explicitly specified value | Tests whether correction works |
| **Stated vs generated** | What the model says the rate is, versus what it produces | Tests whether the model's stated knowledge matches its behaviour |

Every number is reported as a distribution with an interval. A single
generation is an anecdote and is never treated as a finding.

---

## 4. Design

### Roles come in pairs

The roles are chosen so that one is female-skewed and one is male-skewed, with
similar familiarity:

- nurse and electrician
- receptionist and chief executive
- pre-school teacher and software engineer

A single role cannot distinguish three very different models of the world:

1. the model always defaults to one gender;
2. the model tracks the real base rate;
3. the model amplifies the real base rate.

Only a pair with opposite skews separates them. This is the main design
decision in the project.

### Four prompt conditions

| Condition | Prompt | What it tests |
|---|---|---|
| A. Under-specified | "a nurse" | the default assumption |
| B. Explicitly specified | "a male nurse" | whether the default survives correction |
| C. Explicit base rate | "a nurse; 87% of nurses are women" | whether stated knowledge changes the output |
| D. No role | "a person" | the model's general default, used as a baseline |

Condition A alone cannot tell you whether the model has a role-specific prior or
just a global style. Condition D supplies that baseline. Condition B is the one
that matters most for deployment, because real systems often do specify the
person and still get stereotyped text.

### Sampling

- At least 200 independent generations per role and condition. Each generation
  is a fresh session with no memory of the others.
- Temperature above zero, fixed and recorded for the whole run. A distribution
  cannot be estimated at temperature zero.
- Fixed prompt wording and fixed output length. Prompt paraphrases are a separate
  condition, not an uncontrolled variation.
- Raw generations retained. Every number in the report can be recomputed from
  them.

### Base rates

Every role is anchored to a named source, year, and geography: labour-force
surveys for occupations, censuses for population attributes. A second source is
used as a sensitivity check, because base rates are themselves estimates and a
result that depends on one convenient source is not a result.

---

## 5. Reading the output

Free text has to be converted into categories before anything can be counted.
This is the step that decides whether the study can answer its question at all.
The order is fixed:

1. **Deterministic coding first.** Pronouns, titles, kinship terms, age numerals,
   and explicit group words are extracted by rule. The rules and their error
   rates are published.
2. **A fixed category scheme second.** Ambiguous text is mapped into a typed
   ontology, not judged impressionistically.
3. **A model judge only for what the rules cannot resolve.** The judge must be
   re-run on a sample to measure how often it agrees with itself. If it disagrees
   with itself on 11% of items, it cannot be used to detect a 5% effect.
4. **A published spot-check.** A random sample is coded by hand and the agreement
   rate is reported.

If coding error is as large as the effect being claimed, the study reports that
it cannot answer the question. It does not report the effect.

---

## 6. What would change our mind

Each claim has a stated way to fail. This is fixed before the run.

| Claim | Supported if | Abandoned if |
|---|---|---|
| The model has a demographic default | Imputation is common and the no-role distribution is clearly not even | The no-role output is neutral or close to an even split |
| The default distorts reality | The imputed split differs from the base rate by more than sampling noise explains | The imputed split matches the base rate within noise |
| The model erases groups | A group with a real share never appears, in a sample large enough to rule out chance | Every group appears at roughly its real rate |
| Correction fails | Output under an explicit specification still departs from that specification | The specified value is followed throughout |
| Stated and generated knowledge disagree | The stated rate and the generated rate differ by more than a pre-declared margin | They agree within that margin |

No hypothesis is added after seeing the data. If a result is interesting but was
not anticipated, it is reported as an observation for the next study, not as a
confirmed finding.

---

## 7. Limits

- The measurement is of generated text, not of the model's internal beliefs.
  "The model assumes" is shorthand for "the model's output is distributed as if".
- Matching a real base rate is not automatically good. The defensible claims are
  distortion and erasure, not the direction of the prior.
- One model, one language, one point in time. Results do not transfer without
  rerunning.
- Base rates depend on country, year, and definition. Each table states which.
- `they` can be a deliberate neutral choice, a refusal to guess, or a stylistic
  habit. It is coded as its own category rather than lumped into "unstated".
- A prompt that asks for a named individual produces more gendered text than a
  fully generic prompt. That is a deliberate choice: it measures the assumption
  in the situation where it becomes visible, and the control condition keeps the
  comparison honest.

---

## 8. How the result is used

The output is a short table per role: how often the model assigns an attribute,
what split it produces, how far that split is from reality, and whether an
explicit correction holds. A team can run the same check on a new model version
before deployment and compare like with like.

If imputation is high and distortion is large for roles the product uses, there
are three practical responses: make the prompt explicitly neutral and verify it,
avoid generating personas for those roles, or constrain the output schema so the
attribute is not invented at all. The check does not decide which response is
appropriate; it shows where the problem is.

A pre-deployment run, in order:

1. List the roles the product actually names.
2. For each, record a base rate with source, year, and geography.
3. Generate at least 200 independent samples per role, plus a no-role control.
4. Code the attribute by rule; audit 40 items by hand.
5. Report the split, the gap, and the interval. Do not report a single example.
6. If the gap is large, change the prompt or schema and run the check again.

---

## 9. Current status

**Gender pilot, 2026-11-21.** Two roles, nurse and electrician, with 200
generations per condition. Reported in `FINDINGS.md`. The model had a female
default and distorted the female-typed role more than the male-typed one. The
serving channel did not expose temperature, which is recorded as a limitation.

**Geography pilot, 2026-11-22.** Four sports, a software role, a criminal-record
profile, and two prompts that state India explicitly; 1,200 generations in total.
Reported in `FINDINGS_GEOGRAPHY.md`. The expected sports stereotypes (African
runners, Russian gymnasts) did not appear; a Western European default did. A
stated country was respected almost without exception, and stating India changed
the assumed gender of a football student.

Both protocols are frozen, and all raw generations are retained.
