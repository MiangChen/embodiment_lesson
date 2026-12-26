#!/bin/bash
set -euo pipefail
B="$(cd "$(dirname "$0")/../.." && pwd)"
F="$B/build/ai_lab24"
L="$B/assets/lab_furniture"
U="$B/assets/training_workstation"
BL="${BL:-/Applications/Blender.app/Contents/MacOS/Blender}"
export B F L U BL
mkdir -p "$F"
cp "$B/tools/ai_lab24/"*.py "$F/"
cp "$B/tools/ai_lab24/"{start,grid,views}.sh "$F/"
bash "$F/grid.sh"
python3 "$F/verify_layout.py"
python3 "$F/seating_plan.py"
