# Network - Raw Slingshot

This folder provides data and visualisation scripts for raw/direct HPE Cray Slingshot-11 network metrics.
The results are reported in the KPI tables in D4.2.

## Requirements

- Access to a Slingshot-enabled System
- Python 3.11
  - see global README for package requirements

## Usage

### Gather Data

1. Run `measurement_src/benchmark_cxi.sh`

An example invocation may be:

```bash
./benchmark_cxi.sh \
  --hosts cn06,cn07 \
  --outpath ~/code/system-characterization/network-characterization/raw-slingshot/data
```

The output will be placed at `--outpath`.

### Visualise Data

1. (Optional) Adapt `visualisation/analyze_raw_cxi.py`
    - see notes below
2. Run `visualisation/analyze_raw_cxi.py` using your configured Python.
3. The resulting figures are saved in `visualisation/figures`.

Notes:
This script expects the measurement CSVs to be stored in `data/` and loads & visualises these by name.
Move the above created folder(s) `measurements_{timestamp}` into `data/`.


### Analysed Data

The data reported in the KPI figures in D4.2 have been taken from the annotations in figures `cxi_{bandwidth,latency}_p{1,2}.pdf`.