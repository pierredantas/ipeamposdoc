# Research gap: formal checks on model-written military plans

## The gap

Language models write operational military plans, such as courses of action, task allocations, and commands to units or uncrewed systems. Those plans often reach use without a formal check. The studies that check them use written rules, simulations, a second model, or a person. None writes its rules as a formal specification. One study applies a formal method to model-written course of action, a Petri-net and temporal-logic check of an LLM-generated plan (M0312). It is the only such study among 46, and it reports no independent validation.

Formal checks on LLM plans are an established line of work outside the military setting: robotics and multi-robot task allocation, UAV mission planning, manufacturing, and precision agriculture. They translate model output into LTL, STL, PDDL, or automata and then check it. The method is not new. What the military setting adds is doctrinal rules that must be written as specifications, and that step is untested.

## Open questions

1. Does a formal check catch errors in model-written military plans that ad hoc checks miss, and how does that compare with the single existing military case (M0312)?
2. Can a model write the formal specification from the rules stated in plain text?

## Evidence

- **Military review.** Of 46 studies that have a model write a plan or command, 18 (39%) have no check before use. One study applies a formal method, a Petri net.
- **Targeted search.** The search added 180 records. Six mention a core military term, and none pairs a military setting with a formal check on a model-written plan that we could confirm from its abstract. The search did not find M0312 by its formal-method terms alone, so it may miss similar work.
- **Pilot on synthetic plans.** The formal checker (Z3) flags all 105 injected errors and no valid plan. The ad hoc checker flags 30 of 105, and none of the 75 errors of the rule types it does not cover.

## What remains open

- Question 2 is untested. The model-written specification (H1) has not run.
- The pilot uses synthetic scenarios and injected errors. Plans written by models (natural plans) have not been generated, so the pilot says nothing about real model output.
- The gold specification behind the formal checker has not had a line-by-line review.
- The targeted search covers two sources and rests mainly on abstracts.
- A later web search found formal and runtime checks on LLM plans in robotics, UAV, and manufacturing settings, and a 2026 preprint on runtime monitors that check LLM agent actions against formal obligations in defence staff work. Neither has been read in full, and the preprint's identifier is still to be confirmed. Both sit near the gap and must be read before the gap is claimed.
- The military review has no human check of its coding.

## Closest related work

A registered review protocol (Ogbonoko, Johnson, and Mohaghegh, INPLASY, 2026, DOI 10.37766/inplasy2026.10.0006) asks how formal verification can support model-written mission plans for UAV fleets. Its scope is UAV fleets, not operational military plans. A search did not locate the protocol record, so the citation is unverified and must pass the citation check before it appears in a shareable document.

A 2025 systematic review of agentic AI for UAV mission planning (MDPI, *AI* 7(12), 518) reports that formal planning and verification remain under-explored for that setting. That supports the gap for UAVs, and it is a separate review, not the protocol.

The robotics and UAV papers that check LLM plans with LTL, STL, or PDDL form the method background. Their snippets have not been checked against the full texts.

## Scope of this note

This note states the gap and what supports it. It does not state results beyond the pilot's synthetic scenarios, and it does not claim that formal checks improve real military planning.
