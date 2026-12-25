# Targeted search for formal checks on military plans

December 25, 2026. Run after the main searches to test the claim that no study checks a model's military plan with a
formal method. Script: `scripts/search_formal.py`. Raw responses: `exports/formal_*`.

**Query.** A language-model term, a military or unmanned-vehicle term (military, defense, tactical, UAV, mission
planning, and the main search's military terms), and a formal-method term (temporal logic, LTL, signal temporal logic,
formal verification, model checking, PDDL, theorem prover, SMT, formal specification, runtime verification, runtime
monitoring, formal methods, constraint solver). OpenAlex title and abstract, and arXiv title and abstract, from 2022.

**Counts.** OpenAlex 147 and arXiv 80 gave 183 distinct records. 3 were already in `records.csv` and 180 were new. The
loose terms "defense" and "mission" matched many security and agent papers: 44 of the 180 mention a military,
unmanned-vehicle, or mission term, and 6 mention a core military word (military, battlefield, wargame, combat,
warfare, armed forces, command and control). Screened on title and abstract by Claude alone, `claude-sonnet-5-5`.

**Correction, December 25, 2026.** The core-word count below matched American spelling only. It missed arXiv 2610.08928
("defence"), now included as M0590 with a formal check. The result paragraph is the first screening and is wrong on that point.

**Result.** No new study has a military framing and a formal check on a plan a model writes. The 6 with a core military
word are an operating-systems review, a cargo-aircraft concept, two cyber-defense agent papers, an edge-AI series
installment, and a psychology review; none writes a plan checked formally.

**Formal checks on plans a model writes, outside a military framing**, found by this search:

| Hit | What it does |
|---|---|
| LLM-Enabled Low-Altitude UAV Natural Language Navigation via Signal Temporal Logic Specification Translation a | Natural language to signal temporal logic, then a trajectory by mixed-integer programming |
| Reachability-based Temporal Logic Verification for Reliable LLM-guided Human-Autonomy Teaming | A feasibility filter checks the model's temporal-logic formula by reachability analysis |
| SPAR: Scalable LLM-based PDDL Domain Generation for Aerial Robotics | Model-generated PDDL domains for UAV tasks |
| Natural Language Task Planning for Mobile Robots Using Behavior Trees | Natural language to linear temporal logic, then a behavior tree for mobile robots |
| Intent-Aware UAV Communications for Embodied Agents via LLM-Enabled Temporal Service Specifications | Natural language to signal temporal logic for UAV communication |

These show the technique exists for uncrewed-vehicle commands and has not reached a military framing in our results.

**Neighbor to watch.** A systematic review protocol, "Agentic AI-based mission planning in unmanned aerial vehicle
fleets" (INPLASY, 10.37766/inplasy2026.10.0006), asks how formal verification gives safety guarantees for agent-written
UAV mission plans. It covers UAV fleets, not military plans, and is a protocol with no results. It is the closest
overlap with this study found so far.

**Limits.** One screener, abstracts only, two sources, and the military terms rest on the abstract mentioning them. A
military study that uses a formal check without naming it in the abstract would be missed.
