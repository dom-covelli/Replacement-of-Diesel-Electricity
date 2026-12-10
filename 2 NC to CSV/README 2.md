# Capacity Factor Extraction

## 1. Input Data

The original NetCDF (.nc) files contain hourly solar and wind
capacity factors on a global 0.25° × 0.25° grid.

Due to their large combined file size, the complete NetCDF
dataset is not included in this repository.

Due to their large file sizes, the example files are not duplicated in subsequent versions of this repository. Please download these files from [Version 1 of the Zenodo repository](https://doi.org/10.5281/zenodo.22667534).

## 2. Extraction Method

The Python scripts extract hourly solar and wind capacity
factors at 1° latitude and longitude intervals.

Data are sampled directly from the original grid without
spatial averaging. Only one longitude is extracted at each pole.

The extraction produces 64,442 location-specific CSV files
for each renewable resource.

By default, the scripts extract hourly capacity factors
for 2010–2019, inclusive. The PyPSA simulations presented
in this study used data from 2015–2019.

Capacity factors below 1 × 10⁻⁶ are set to zero.

## 3. Longitude Indexing

Both the original extraction scripts and subsequently
corrected versions are included in this folder.

### Original scripts

- `Solar_Cf_nc_to_csv.py`
- `Wind_Cf_nc_to_csv.py`

These scripts incorrectly interpreted the longitude
indexing of the original NetCDF files, resulting in a
180° displacement of the geographic labels.

The original simulation results were geographically
corrected during post-processing using the code provided
in Folder 5.

### Corrected scripts

- `solar_cf_nc_to_csv_correct_indexing.py`
- `wind_cf_nc_to_csv_correct_indexing.py`

These scripts correctly interpret the longitude indexing
of the NetCDF files.

Results generated using the corrected scripts must not
undergo the additional longitude correction in Folder 5.

See `IMPORTANT - Longitude Index.txt` for a detailed
explanation of the indexing error, its correction, and
the validation performed.

## 4. Running the Extraction Scripts

The extraction was performed on the Caltech HPC cluster
using the `era5` Conda environment described in Folder 1.

The supplied SLURM submission scripts divide the global
grid into 37 array tasks, each processing up to five
consecutive latitudes.

Before submitting the jobs, modify the input and output
directory paths and Conda installation path in the
submission scripts as necessary.

To reproduce the original extraction workflow, navigate
to the directory containing the extraction scripts and
submit the following jobs:

```bash
sbatch Solar_CF_nc_to_csv.sh
sbatch Wind_CF_nc_to_csv.sh
```

To use the corrected extraction scripts, modify the
Python filenames called by the corresponding SLURM
submission scripts and specify new output directories.

Job status can be monitored using:

```bash
squeue -u $USER
```

If a shell script contains Windows-style line endings,
these can be converted to Unix-style line endings using:

```bash
sed -i 's/\r$//' Solar_CF_nc_to_csv.sh
sed -i 's/\r$//' Wind_CF_nc_to_csv.sh
```

The extraction period can be specified using the
`--year-start` and `--year-end` arguments in the Python
commands within the submission scripts.

## 5. Organizing the Extracted CSV Files

The extraction scripts initially organize the CSV files
into subdirectories corresponding to latitude bands.

The `remove_cf_subfolders.py` script moves the CSV files
into a single root directory and removes empty
subdirectories.

Modify the `root_dir` variable in this script to match
the solar or wind capacity factor output directory.
Run the script separately for each resource.

After this step, each directory should contain 64,442
CSV files.

The solar and wind capacity factor files should then
be copied into a common directory accessible to PyPSA.

For example:

```bash
rsync -a --info=progress2 "/path/to/solar_csvs/" "/path/to/all_cfs/"
rsync -a --info=progress2 "/path/to/wind_csvs/" "/path/to/all_cfs/"
```

The combined directory should contain 128,884 CSV files.

Ensure that the solar and wind files were generated
using the same longitude indexing convention.
