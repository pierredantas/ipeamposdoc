# Research gap: formal checks on model-written military plans

Revised December 25, 2026, after an audit disproved the first version. The narrowed gap below is provisional.

## What the first version got wrong

- It said no study writes military rules as a formal specification. Kekatos et al. do (arXiv 2610.08928): formal monitors block an LLM agent's tool calls in medical-evacuation and logistics scenarios before each call takes effect. Our targeted search retrieved that preprint and the screening missed it, because a filter matched "defense" and not "defence".
- It used a count of 46 studies from before the scope ruling. The review now includes 38.
- It described one study (M0312) as using temporal logic. M0312 checks a Petri net; we found no temporal-logic formula in it.

## What the evidence supports

- Of 38 studies in which a model writes a military plan or command, 14 (37%) have no check before use. Two apply a formal method: M0312 (Petri net) and M0590 (Kekatos et al.).
- M0312 checks the structure of the model's own activity sequence for deadlocks and conflicts.
- M0590 checks single tool calls, with trace memory, against clauses its authors wrote for invented scenarios. It compares them with a per-call guardrail baseline.
- Formal checks on LLM plans are established outside the military setting.

## The narrowed gap

Neither military formal study has a model write the specification, and neither derives it from published doctrine. We did not record who wrote the written rules in the other 36 studies.

This is an absence in the work we read, not a shown gap. Turning plain text into formal specifications is widely studied outside the military setting, and we have not yet searched for it with military text.

## Prior result that weakens the first research question

"A formal check beats an ad hoc check" is partly shown for single actions by Kekatos et al. A new study would have to add plan-level constraints or doctrine-derived rules.

## Related review

Ogbonoko, Johnson, and Mohaghegh, "Agentic AI-Based Mission Planning in Unmanned Aerial Vehicle Fleets: A Systematic Review", *AI*, 7(12), 518, 2026, DOI 10.3390/ai7120518. Its protocol is on INPLASY (10.37766/inplasy2026.10.0006). The study table we read lists no military domain; we did not read its middle sections in full.

## Limits

- One AI coder and no human check.
- Five of six planned sources; the targeted search used two and was screened once.
- The pilot uses synthetic plans and invented rules, so it does not test the narrowed gap.
