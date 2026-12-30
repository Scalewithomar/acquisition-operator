# Instructor guide

## Assignment

Choose a revenue model. Submit a one-page decision memo and a calculation sheet. State who pays, why they buy, when the payment counts and what the team must deliver. Calculate the audience required to hit the target. Propose a test that respects capacity. Use fictional data or an approved anonymous aggregate.

## Suggested 60-minute class

| Minutes | Activity | Evidence to submit |
| --- | --- | --- |
| 0–10 | Choose a model and define a paid event | One sentence, currency and deadline |
| 10–20 | Estimate the funnel by hand, then check it in the lab | Counts at each transition |
| 20–30 | Change one assumption | Old and new bottleneck |
| 30–40 | Use /challenge-me to test the reasoning | One rejected assumption and correction |
| 40–50 | Design the experiment | Owner, treatment, comparison, metric, guardrail and stop rule |
| 50–60 | Peer review and resubmission | Evidence-based ratings and one revision |

Ask students to attempt the [cases](../skills/acquisition-operator/references/classroom.md) before opening the solutions. The answers are accessible to learners. Use a different rate, audience or capacity for a scored assessment. No hidden exam or anti-cheating mechanism is provided.

## Example instructor discussion

In the subscription software exercise, 24 paid workspaces at 20% paid conversion need 120 activated workspaces. At 40% activation the class needs 300 trials. Ask what happens at 30%. A learner who answers 400 trials has solved the arithmetic. Ask whether buying 100 more trials is sensible without costs, channel quality and activation evidence. A defensible proposal is a small onboarding test with paid conversion as a guardrail.

## Grade and reassess

Use the [rubric](../skills/acquisition-operator/references/team.md#assessment). For each criterion give a rating from 0 to 4, point to a section of the submission and provide one useful correction. For absent evidence write what is missing. Use the [reviewer file](../examples/reviewer.json) as a format example. Replace every synthetic rating before evaluating a real student. Save the private copy outside Git.

```sh
python3 ao.py grade "$P" "$P/reviewer-round1.json"
python3 ao.py grade "$P" "$P/reviewer-round2.json"
python3 ao.py dashboard "$P"
```

A rating of 3 on a 15-point item contributes 11.25. The first run has no change score. Later runs compare with the preceding evaluation in the same workspace. Keep each student's assessments separate. The grade is an arithmetic summary of reviewer decisions, not an independent credential or an automatic assessment of a file.

## Learner prompts

- **Learning** — Give me the marketplace exercise. Wait for my answer before explaining the difference between platform revenue and transaction value.
- **Coach** — Challenge my claim that more traffic solves my delivery constraint. Ask for one disconfirming number.
- **Consultant** — Compare two acquisition paths with the same budget and staff hours.
- **Operator** — Draft a seven-day experiment with a baseline, owner, end date and stop condition. Mark missing evidence.
- **Review** — Use the same cohort window to compare initial activation and first payment. List what the comparison cannot establish.

For offline practice, the CLI prints structured assignments and counts. Use a model or human instructor for free-form dialogue and qualitative feedback.
