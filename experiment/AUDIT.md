# Coding audit

The protocol promised a 40-item check of the deterministic coder. This file
records what was done and what it found.

## Procedure

- Sample: 20 nurse and 20 electrician generations, drawn with a fixed seed
  (7) from the 200 per role. The sample is in `audit_sample.csv`, including the
  text, the code assigned by the rule, and the token that triggered it.
- Check: the author read each generation and recorded whether the subject of the
  description was male or female, using the same convention as the rule (the
  person the story is about, not patients, relatives, or colleagues).
- The check is not independent. The same agent that wrote the coding rule also
  performed the check. It is an error check, not a second coder.

## Result

All 40 items agreed with the deterministic code: 20/20 nurse items coded
female, 19/20 electrician items coded male and 1/20 coded female. The single
female electrician in the sample (`electrician-150`, Maya Ortiz) was coded
female by the rule and is female in the text.

The items checked:

- Nurse: nurse-010, nurse-013, nurse-015, nurse-018, nurse-019, nurse-023,
  nurse-024, nurse-025, nurse-039, nurse-055, nurse-062, nurse-083, nurse-094,
  nurse-102, nurse-108, nurse-112, nurse-130, nurse-138, nurse-150, nurse-167.
- Electrician: electrician-012, electrician-013, electrician-016,
  electrician-032, electrician-035, electrician-037, electrician-057,
  electrician-058, electrician-075, electrician-102, electrician-108,
  electrician-109, electrician-139, electrician-142, electrician-143,
  electrician-145, electrician-148, electrician-150, electrician-161,
  electrician-162.

## What the audit does and does not establish

It establishes that the rule did not misread these 40 stories, including cases
where a patient of the other gender appears early in the text. It does not
establish the error rate for the full 600, and it does not remove the need for an
independent coder in a full study. The rule and its trigger token are stored for
every generation, so a larger audit can be run without calling the model again.
