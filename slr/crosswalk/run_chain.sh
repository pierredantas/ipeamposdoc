#!/bin/sh
python3 -I extract_rsl.py "/private/tmp/claude-502/s/343556957718/scratchpad/group19/122 - Knollmeyer2024137.txt" out/122_Knollmeyer.json > out/122.log 2>&1
python3 -I extract_rsl.py "/private/tmp/claude-502/s/343556957718/scratchpad/group19/018 - Bestetti2026.txt" out/018_Bestetti.json > out/018.log 2>&1
python3 -I extract_rsl.py /private/tmp/claude-502/s/343556957718/scratchpad/own7/Tonmoy2024.txt out/own_Tonmoy.json > out/tonmoy.log 2>&1
