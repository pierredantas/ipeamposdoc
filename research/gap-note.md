# Research gap: formal checks on model-written military plans

## The gap

Language models write operational military plans, such as courses of action, task allocations, and commands to units or uncrewed systems. Those plans often reach use without a formal check. The studies that check them use written rules, simulations, a second model, or a person. None writes its rules as a formal specification, and none applies a formal method to a model-written military plan.

Formal checks exist for model-written commands to uncrewed vehicles. The evidence we found for them comes from settings outside a military framing.

## Open questions

1. Does a formal check catch errors in model-written military plans that ad hoc checks miss?
2. Can a model write the formal specification from the rules stated in plain text?

## Evidence

- **Military review.** Of 46 studies that have a model write a plan or command, 18 (39%) have no check before use. One study applies a formal method, a Petri net.
- **Targeted search.** The search added 180 records. Six mention a core military term, and none pairs a military setting with a formal check on a model-written plan.
- **Pilot on synthetic plans.** The formal checker (Z3) flags all 105 injected errors and no valid plan. The ad hoc checker flags 30 of 105, and none of the 75 errors of the rule types it does not cover.

## What remains open

- Question 2 is untested. The model-written specification (H1) has not run.
- The pilot uses synthetic scenarios and injected errors. Plans written by models (natural plans) have not been generated, so the pilot says nothing about real model output.
- The gold specification behind the formal checker has not had a line-by-line review.
- The targeted search covers two sources and rests mainly on abstracts.
- The military review has no human check of its coding.

## Closest related work

A registered review protocol (Ogbonoko, Johnson, and Mohaghegh, INPLASY, 2026, DOI 10.37766/inplasy2026.10.0006) asks how formal verification can support model-written mission plans for UAV fleets. Its scope is UAV fleets, not operational military plans. The contribution here depends on keeping that scope boundary and stating it in the paper.

## Scope of this note

This note states the gap and what supports it. It does not state results beyond the pilot's synthetic scenarios, and it does not claim that formal checks improve real military planning.
