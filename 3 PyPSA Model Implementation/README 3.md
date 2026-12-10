# PyPSA Model Implementation

## 1. Folder Contents

This folder contains the original `clab_pypsa` directory used on the high-performance computing cluster (HPC) to perform the electricity system optimizations presented in this study.

The directory contains the Python scripts and associated files required to configure and execute the PyPSA model.

## 2. Capacity Factor Data

The only omitted subdirectory is the one containing the location-specific hourly solar and wind capacity factor CSV files, which is too large to include in the Zenodo repository.

These CSV files can be generated using the extraction scripts and instructions provided in Folder 2.

Once generated, the solar and wind capacity factor CSV files should be placed in a common directory within `clab_pypsa`. The relevant input file paths must be configured accordingly.

## 3. Running the Model

The Python environment required to execute the model is documented in Folder 1.

The model input files and SLURM execution scripts used to perform the optimizations are provided in Folder 4.

File paths and computing cluster settings may need to be modified to accommodate other computing environments.

## 4. Longitude Indexing

Before performing the optimizations, refer to `IMPORTANT - Longitude Index.md` in Folder 2.

The choice of capacity factor extraction script determines whether a longitude correction is required during the subsequent aggregation and post-processing of the optimization results in Folder 5.
