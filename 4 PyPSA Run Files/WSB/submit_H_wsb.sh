#!/bin/bash
set -euo pipefail

OPT_ROOT="/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems"
TEMPLATE_XLSX="${OPT_ROOT}/input_template_H_wsb.xlsx"
PYPSA_SCRIPT="${OPT_ROOT}/clab_pypsa/HPC_run_pypsa.py"

# 6-degree chunks across 181 latitudes from +90 to -90
CHUNK_SIZE=6
N_TASKS=31

sbatch \
  --array=0-$((N_TASKS-1)) \
  --job-name="H_wsb" \
  --export=ALL,OPT_ROOT="$OPT_ROOT",TEMPLATE_XLSX="$TEMPLATE_XLSX",PYPSA_SCRIPT="$PYPSA_SCRIPT",CHUNK_SIZE="$CHUNK_SIZE" \
  "${OPT_ROOT}/run_H_wsb.sh"