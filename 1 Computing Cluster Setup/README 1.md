# Computing Cluster Setup

The computations in this project were performed using the Caltech high-performance computing (HPC) cluster, accessed through the web portal:

https://interactive.hpc.caltech.edu/

## Python environments

Two Conda environments were used:

1. `era5`: Used to extract hourly wind and solar capacity factors from NetCDF files and save them as location-specific CSV files.
2. `base`: Used for the PyPSA optimizations and other cluster-based data processing.

The files `era5.yml` and `base_environment.yml` document the package versions installed in these environments. Although the base environment contains the packages required for capacity factor extraction, a separate environment was used for this step.

## Accessing a compute node

After accessing the HPC portal, open an interactive terminal. From the login node, request an interactive compute session using:

```bash
srun --pty -N 1 -c 4 --mem=32G -t 02:00:00 bash
```

This command requests one compute node, four CPUs, 32 GB of memory, and a two-hour allocation.

Computationally intensive operations should be performed on compute nodes rather than login nodes. Batch jobs can also be submitted from the login node using SLURM.

## Recreating the environments

With Conda installed, the environments can be recreated using:

```bash
conda env create -f era5.yml
conda env create -n pypsa_model -f base_environment.yml
```

The second command uses an alternative environment name to avoid conflicts with an existing base environment.

Activate the appropriate environment using:

```bash
conda activate era5
```

or:

```bash
conda activate pypsa_model
```

The supplied environment files were exported from a Linux-based computing cluster. Package availability and compatibility may differ on other operating systems.

A valid Gurobi license is required when using Gurobi as the optimization solver.

The supplied SLURM scripts contain cluster-specific paths, resource allocations, and environment names. These should be modified as necessary for the user's computing environment.