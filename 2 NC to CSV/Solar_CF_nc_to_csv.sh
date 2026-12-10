#!/bin/bash
#SBATCH --job-name=solar_cf_csv
#SBATCH --output=solar_cf_%A_%a.out
#SBATCH --error=solar_cf_%A_%a.err
#SBATCH --array=0-36
#SBATCH --time=24:00:00
#SBATCH --mem=12G
#SBATCH --cpus-per-task=1



source /home/dcovelli/miniconda3/etc/profile.d/conda.sh
conda activate era5

echo "Python used: $(which python)"
python -c "import sys; print('sys.executable:', sys.executable)"
python -c "import netCDF4; print('netCDF4 OK:', netCDF4.__version__)"

echo "--------------------------------------"
echo "Job ID: $SLURM_JOB_ID"
echo "Array Task: $SLURM_ARRAY_TASK_ID"
echo "Running on node: $(hostname)"
echo "Start time: $(date)"

# compute latitude range
CHUNK=5
LAT_START=$(( -90 + SLURM_ARRAY_TASK_ID * CHUNK ))
LAT_END=$(( LAT_START + CHUNK ))

echo "Processing latitude band:"
echo "$LAT_START to $LAT_END"
echo "--------------------------------------"

python Solar_Cf_nc_to_csv.py \
  --task-id $SLURM_ARRAY_TASK_ID \
  --chunk-deg 5 \
  --nc-root "/resnick/groups/lewisgroup/Dominic Diesel/ERA 5 Capacity Factors/Solar CFs" \
  --out-root "/resnick/groups/lewisgroup/Dominic Diesel/ERA 5 Capacity Factors/CSV Solar CFs"

echo "Finished at: $(date)"