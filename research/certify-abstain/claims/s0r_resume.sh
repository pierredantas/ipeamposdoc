#!/bin/zsh
# Resume of the S0r run on set H after the stall of 2026-12-21; items already in the output file are skipped.
S=/private/tmp/claude-502/s/343556957718/scratchpad
SRC=$S/tablebench_data/TableBench.jsonl
cd /Users/user/Claude/6_IPEAM/hallucination_research/research/certify-abstain/claims
echo "$(date +%H:%M) start sethResume" >> $S/s0r_status.txt
python3 -I run_items.py seth $SRC s0r_seth_run.jsonl --arms S0r --resume > $S/s0r_sethResume.log 2>&1
echo "$(date +%H:%M) end sethResume exit $?" >> $S/s0r_status.txt
lms unload google/gemma-4-26b-a4b-qat > /dev/null 2>&1
echo done > $S/s0r_done.txt
