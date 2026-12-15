#!/bin/sh
S=/private/tmp/claude-502/s/343556957718/scratchpad
run() { [ -s "out/$2.json" ] || python3 -I extract_rsl.py "$1" "out/$2.json" > "out/$2.log" 2>&1; }
for f in "$S"/group19/*.txt; do
  b=$(basename "$f" .txt); id=${b%% *}
  case $id in 122|018) continue;; esac
  run "$f" "g$id"
done
run "$S/own7/Ji2023.txt" own_Ji
run "$S/own7/Rawte2023.txt" own_Rawte
run "$S/own7/Zhang2025_Siren.txt" own_Zhang
run "$S/own7/Huang2025.txt" own_Huang
run "$S/own7/Alansari2025.txt" own_Li
run "$S/own7/Li2025.txt" own_Alansari
echo done > out/ALL_DONE
