#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=24:00:00
#SBATCH --output=/resnick/groups/lewisgroup/Dominic\ Diesel/Optimized\ Systems/slurm_M_wsb_%A_%a.out
#SBATCH --error=/resnick/groups/lewisgroup/Dominic\ Diesel/Optimized\ Systems/slurm_M_wsb_%A_%a.err

set -eo pipefail
KEEP_LOG_TASK=1

if [[ "${SLURM_ARRAY_TASK_ID:-}" == "$KEEP_LOG_TASK" ]]; then
    set -x
else
    exec >/dev/null 2>/dev/null
fi

echo "=== JOB START ==="
date
hostname
whoami
pwd
echo "SLURM_JOB_ID=${SLURM_JOB_ID:-unset}"
echo "SLURM_ARRAY_TASK_ID=${SLURM_ARRAY_TASK_ID:-unset}"
echo "OPT_ROOT=${OPT_ROOT:-unset}"
echo "TEMPLATE_XLSX=${TEMPLATE_XLSX:-unset}"
echo "PYPSA_SCRIPT=${PYPSA_SCRIPT:-unset}"
echo "CHUNK_SIZE=${CHUNK_SIZE:-unset}"

source /home/dcovelli/miniconda3/etc/profile.d/conda.sh
conda activate base

set -u

[[ -f "$TEMPLATE_XLSX" ]] || { echo "Missing template: $TEMPLATE_XLSX"; exit 1; }
[[ -f "$PYPSA_SCRIPT" ]] || { echo "Missing PyPSA script: $PYPSA_SCRIPT"; exit 1; }

echo "Template exists."
echo "PyPSA script exists."

: "${OPT_ROOT:?OPT_ROOT not set}"
: "${TEMPLATE_XLSX:?TEMPLATE_XLSX not set}"
: "${PYPSA_SCRIPT:?PYPSA_SCRIPT not set}"
: "${CHUNK_SIZE:?CHUNK_SIZE not set}"

TASK_ID="${SLURM_ARRAY_TASK_ID}"

# --------------------------------
# Compute latitude chunk
# --------------------------------
LAT_START=$((90 - TASK_ID * CHUNK_SIZE))
LAT_END=$((LAT_START - (CHUNK_SIZE - 1)))

if (( LAT_END < -90 )); then
    LAT_END=-90
fi

JOB_TMP="${SLURM_TMPDIR:-/tmp}/M_wsb_${SLURM_JOB_ID}_${SLURM_ARRAY_TASK_ID}"
mkdir -p "$JOB_TMP"

cleanup() {
    rm -rf "$JOB_TMP"
}
trap cleanup EXIT

LOCAL_TEMPLATE="${JOB_TMP}/input_template_M_wsb.xlsx"
cp "$TEMPLATE_XLSX" "$LOCAL_TEMPLATE"

fmt_lat() {
    printf "%+03d" "$1"
}

fmt_lon() {
    printf "%+04d" "$1"
}

echo "Job started: $(date)"
echo "Array task ID: $TASK_ID"
echo "Latitude range: ${LAT_START} down to ${LAT_END}"
echo "Template copied to: $LOCAL_TEMPLATE"

# --------------------------------
# Main run loop
# --------------------------------
for ((lat=LAT_START; lat>=LAT_END; lat--)); do

    if (( lat == 90 || lat == -90 )); then
        lon_list=(0)
    else
        lon_list=()
        for ((lon=-180; lon<=179; lon++)); do
            lon_list+=("$lon")
        done
    fi

    for lon in "${lon_list[@]}"; do

        lat_tag=$(fmt_lat "$lat")
        lon_tag=$(fmt_lon "$lon")

        out_name="M_wsb_lat_${lat_tag}_lon_${lon_tag}"
        solar_file="scf_lat${lat_tag}_lon${lon_tag}.csv"
        wind_file="wcf_lat${lat_tag}_lon${lon_tag}.csv"

        temp_input="${JOB_TMP}/input_lat_${lat_tag}_lon_${lon_tag}.xlsx"
        cp "$LOCAL_TEMPLATE" "$temp_input"

        echo "--------------------------------------------------"
        echo "Running lat=${lat_tag}, lon=${lon_tag} at $(date)"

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

        echo "Completed lat=${lat_tag}, lon=${lon_tag} at $(date)"

    done
done

echo "Finished task ${TASK_ID} at $(date)"