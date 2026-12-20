#!/bin/zsh
# Main run of the certify-or-abstain study (gate G5). Environments live outside the repository:
# PY is the system Python 3.9; MC and SC are the MiniCheck and SelfCheckGPT environments (see log.md).
S=/private/tmp/claude-502/s/343556957718/scratchpad
PY=python3
MC=$S/mc_env/bin/python
SC=$S/sc_env/bin/python
SRC=$S/tablebench_data/TableBench.jsonl
cd /Users/user/Claude/6_IPEAM/hallucination_research/research/certify-abstain/claims
step() { echo "$(date +%H:%M) start $1" >> $S/main_status.txt; "${@:2}" > $S/main_$1.log 2>&1; echo "$(date +%H:%M) end $1 exit $?" >> $S/main_status.txt; }
lms load google/gemma-4-26b-a4b-qat --context-length 8192 --gpu max -y > /dev/null 2>&1
step setT $PY -I smoke_arms.py $SRC claims_v0.jsonl main_T_run.jsonl --ids main_ids.txt --arms S0,S1,S2,S3,S4,S4p
step outside $PY -I run_items.py outside $SRC main_outside_run.jsonl
step seth $PY -I run_items.py seth $SRC main_seth_run.jsonl
export MC_CACHE=$S/mc_cache
step mcT $MC -I minicheck_score.py $SRC claims_v0.jsonl main_ids.txt main_T_minicheck.jsonl
step mcOutside $MC -I detect_items.py minicheck outside $SRC main_outside_minicheck.jsonl
step mcSeth $MC -I detect_items.py minicheck seth $SRC main_seth_minicheck.jsonl
step scT $SC -I selfcheck_score.py $SRC claims_v0.jsonl main_ids.txt main_T_selfcheck.jsonl --samples 20
step scOutside $SC -I detect_items.py selfcheck outside $SRC main_outside_selfcheck.jsonl --samples 20
step scSeth $SC -I detect_items.py selfcheck seth $SRC main_seth_selfcheck.jsonl --samples 20
lms unload google/gemma-4-26b-a4b-qat > /dev/null 2>&1
echo done > $S/main_done.txt
