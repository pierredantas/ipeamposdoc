#!/bin/zsh
# Run of arm S0r (amendment v1.2) on the claims and conditions of the main run. The model is loaded by hand at context 16384.
S=/private/tmp/claude-502/s/343556957718/scratchpad
SRC=$S/tablebench_data/TableBench.jsonl
cd /Users/user/Claude/6_IPEAM/hallucination_research/research/certify-abstain/claims
step() { echo "$(date +%H:%M) start $1" >> $S/s0r_status.txt; "${@:2}" > $S/s0r_$1.log 2>&1; echo "$(date +%H:%M) end $1 exit $?" >> $S/s0r_status.txt; }
step setT python3 -I smoke_arms.py $SRC claims_v0.jsonl s0r_T_run.jsonl --ids main_ids.txt --arms S0r
step outside python3 -I run_items.py outside $SRC s0r_outside_run.jsonl --arms S0r
step seth python3 -I run_items.py seth $SRC s0r_seth_run.jsonl --arms S0r
lms unload google/gemma-4-26b-a4b-qat > /dev/null 2>&1
echo done > $S/s0r_done.txt
