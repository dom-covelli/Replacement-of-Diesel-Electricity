#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:40:00
#SBATCH --output=/resnick/groups/lewisgroup/Dominic\ Diesel/Optimized\ Systems/slurm_missing_M_%A_%a.out
#SBATCH --error=/resnick/groups/lewisgroup/Dominic\ Diesel/Optimized\ Systems/slurm_missing_M_%A_%a.err

set -eo pipefail

source /home/dcovelli/miniconda3/etc/profile.d/conda.sh
conda activate base

: "${OPT_ROOT:?OPT_ROOT not set}"
: "${TEMPLATE_XLSX:?TEMPLATE_XLSX not set}"
: "${PYPSA_SCRIPT:?PYPSA_SCRIPT not set}"
: "${MISSING_FILE:?MISSING_FILE not set}"
: "${N_ROWS:?N_ROWS not set}"
: "${N_TASKS:?N_TASKS not set}"

TASK_ID="${SLURM_ARRAY_TASK_ID}"
OUT_DIR="${OPT_ROOT}/output_data/no_CoC_M_wsb_M_d"

fmt_lat() { printf "%+03d" "$1"; }
fmt_lon() { printf "%+04d" "$1"; }

# Split rows as evenly as possible across N_TASKS
ROWS_PER_TASK=$(( (N_ROWS + N_TASKS - 1) / N_TASKS ))
START_ROW=$(( (TASK_ID - 1) * ROWS_PER_TASK + 2 ))   # +2 because row 1 is header
END_ROW=$(( START_ROW + ROWS_PER_TASK - 1 ))
MAX_ROW=$(( N_ROWS + 1 ))

if (( END_ROW > MAX_ROW )); then
    END_ROW=$MAX_ROW
fi

echo "Task ${TASK_ID} processing CSV lines ${START_ROW} to ${END_ROW}"

JOB_TMP="${SLURM_TMPDIR:-/tmp}/missing_M_${SLURM_JOB_ID}_${TASK_ID}"
mkdir -p "$JOB_TMP"

cleanup() {
    rm -rf "$JOB_TMP"
}
trap cleanup EXIT

for ((csv_row=START_ROW; csv_row<=END_ROW; csv_row++)); do
    row=$(sed -n "${csv_row}p" "$MISSING_FILE")
    [[ -z "$row" ]] && continue

    lat=$(echo "$row" | cut -d',' -f1 | tr -d '[:space:]')
    lon=$(echo "$row" | cut -d',' -f2 | tr -d '[:space:]')

    lat_tag=$(fmt_lat "$lat")
    lon_tag=$(fmt_lon "$lon")

    out_name="noCoC_M_wsb_M_d_lat_${lat_tag}_lon_${lon_tag}"
    solar_file="scf_lat${lat_tag}_lon${lon_tag}.csv"
    wind_file="wcf_lat${lat_tag}_lon${lon_tag}.csv"

    XLSX_OUT="${OUT_DIR}/${out_name}.xlsx"
    PICKLE_OUT="${OUT_DIR}/${out_name}.pickle"

    if [[ -f "$XLSX_OUT" && -f "$PICKLE_OUT" ]]; then
        echo "Skipping completed lat=${lat_tag}, lon=${lon_tag}"
        continue
    fi

    temp_input="${JOB_TMP}/input_${lat_tag}_${lon_tag}.xlsx"
    cp "$TEMPLATE_XLSX" "$temp_input"

    echo "Running lat=${lat_tag}, lon=${lon_tag}"

    python - "$temp_input" "$out_name" "$solar_file" "$wind_file" <<'PYCODE'
import sys
from openpyxl import load_workbook

xlsx_path  = sys.argv[1]
out_name   = sys.argv[2]
solar_file = sys.argv[3]
wind_file  = sys.argv[4]

wb = load_workbook(xlsx_path)
ws = wb.active

ws["B29"] = out_name
ws["I52"] = solar_file
ws["I54"] = wind_file

wb.save(xlsx_path)
PYCODE

    python "$PYPSA_SCRIPT" -f "$temp_input"

    rm -f "$temp_input"

    echo "Completed lat=${lat_tag}, lon=${lon_tag}"
done

echo "Task ${TASK_ID} finished."