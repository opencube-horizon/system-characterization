# Network - MPI Characterization

This folder provides data and visualisation scripts for MPI network characterization using the OSU Micro-Benchmark suite.
The results are reported in the KPI tables in D4.2.

## Requirements

- OSU (http://mvapich.cse.ohio-state.edu/benchmarks/)
- Python 3.11
  - see global README for package requirements

## Usage

### Gather Data 

Note: The below procedure has been developed and tested on the OpenCUBE prototype testbed system and is therefore built upon several assumptions.
This includes the presence of servers at well-known hostnames/IP addresses, as well as existence of binaries at specific locations.
If you wish to use this procedure on different systems, then it is necessary to adapt the script accordingly.

The procedure outlined below and the scripts attached are primarily meant for validation purposes.

1. Install the `OSU` suite. Consult the project repositories for guidance.
2. Run `measurement_src/osu_cluster.sh`

An example invocation may be:

```bash
./osu_cluster.sh \
  --outpath ~/code/system-characterization/network-characterization/mpi/data \
  --hosts cn06,cn07,cn05 \
  --osu ~/build/osu-7.5.1/c/mpi \
  --mpi ~/build/ompi-5.0.9_ofi_cxi_build
```

The output data will be placed at `--outpath`. Modify the paths to the MPI and OSU builds as necessary.

### Visualise Data

1. Adapt `visualisation/analyse_osu.py`
    - see notes below
2. Run `visualisation/analyse_osu.py` using your configured Python.
3. The resulting figures are saved in `visualisation/figures`.

Notes:
This script expects the measurement CSVs to be stored in `data/` and loads & visualises these by name.
Move the `measurements_*` folders created above into `data/` if necessary.

### Analysed Data

The data reported in the KPI tables in D4.2 have been taken from the annotations in the figures `omb_{bw,latency}_cn_slingshot_p{1,2}.pdf`.
