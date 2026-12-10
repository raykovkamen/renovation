#!/bin/bash
# Print every page (one at a time: parallel Chrome runs fail silently), then merge both PDFs.
cd "$(dirname "$0")"
while read n h; do ./pr.sh $n $h; done <<'LIST'
board 2500
board-bg 2300
room3d 5560
room3d-bg 5590
plan-final 1750
plan-final-bg 1730
kitchen 1400
kitchen-bg 1400
electrical 2500
electrical-bg 2560
walls 1800
walls-bg 1800
shopping 3950
shopping-bg 4070
bath-board 2100
bath-board-bg 2100
bath3d 5520
bath3d-bg 5540
bath-plan 2970
bath-plan-bg 3060
bath-shopping 3660
bath-shopping-bg 3760
options 1450
options-bg 1530
LIST
python -I merge.py
