#!/bin/bash
set -euo pipefail

OPT_ROOT="/resnick/groups/lewisgroup/Dominic Diesel/Optimized Systems"
TEMPLATE_XLSX="${OPT_ROOT}/input_template_noCoC_M_wsb_L_d.xlsx"
PYPSA_SCRIPT="${OPT_ROOT}/clab_pypsa/HPC_run_pypsa.py"
MISSING_FILE="${OPT_ROOT}/missing_locations_noCoC_M_wsb_L_d.csv"

N_ROWS=$(($(wc -l < "$MISSING_FILE") - 1))
N_TASKS=25

if (( N_ROWS < N_TASKS )); then
    N_TASKS=$N_ROWS
fi

echo "Missing rows: $N_ROWS"
echo "Submitting $N_TASKS array tasks"

sbatch \
  --array=1-${N_TASKS} \
  --job-name="rerun_missing_noCoCHL" \
  --export=ALL,OPT_ROOT="$OPT_ROOT",TEMPLATE_XLSX="$TEMPLATE_XLSX",PYPSA_SCRIPT="$PYPSA_SCRIPT",MISSING_FILE="$MISSING_FILE",N_ROWS="$N_ROWS",N_TASKS="$N_TASKS" \
  "${OPT_ROOT}/run_no_CoC_M_wsb_L_d.sh"