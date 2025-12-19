# Network - Slingshot-K8s

> Note: The scripts in this folder have been taken and adapted from the paper 
> "Closing the HPC-Cloud Convergence Gap: Multi-Tenant Slingshot RDMA for Kubernetes" (https://doi.org/10.1109/CLUSTER59342.2025.11186471).

This folder provides data and visualisation scripts for gathering KPIs on the performance overhead of the Slingshot-K8s integration at OpenCUBE.

## Requirements

- a VNI/CXI-enabled Kubernetes cluster and patched libcxi/shs (see paper https://doi.org/10.1109/CLUSTER59342.2025.11186471)
- libfabric >2.1.0
- Open MPI 5
- OSU Microbenchmark Suite
- Python 3.11

## Usage

### Gather Data

Note: The below procedure has been developed and tested on the OpenCUBE prototype testbed system and is therefore built upon several assumptions.
This includes the presence of servers at well-known hostnames/IP addresses, as well as existence of binaries at specific locations.
If you wish to use this procedure on different systems, then it is necessary to adapt the script accordingly.

#### Host Measurements

Adapt the files `measurement_src/host/hostfile_*` and then run the script `measurement_src/host/launcher_multi.sh`.
An example invocation is:

```bash
./launcher_multi.sh \
  --basedir ~/code/paper-2025-shs-k8s/evaluation/osu/host \
  --mpirun ~/build/ompi-5.0.9_ofi_cxi_build/bin/mpirun \
  --mpi-args "-np 2 -x CXIP_SKIP_AMA_CHECK=true -x FI_PROVIDER=cxi --mca pml cm --mca mtl ofi" \
  --hostfile $PWD/hostfile_new \
  --binary ~/build/osu-7.5.1/c/mpi/pt2pt/standard/osu_latency\
  --binary-args "-m 1:1048576 -i 10000" \
  --iterations 10
```

Note: This implies a CXI-enabled libfabric, Open MPI 5, and a build of the OSU microbenchmark suite.
Adjust the paths in the invocation script depending on your setup.
The output data will be placed at `--basedir` and will contain `--iterations` measurement files per `--binary`, each containing the measurements of one `--binary` invocation.

#### K8s

Build the container by running the build script at `measurement_src/k8s/container/build.sh`.
This dockerfile builds a container with a patched libfabric 2.4.0, an Open MPI 5.0.9, and an OSU Microbenchmark Suite.
Prior to running, adjust the paths to the patched licxi and the container image registry if necessary. 

Next, launch the four YML files `mpi-job-volcano*.yml` via `kubectl apply -f <file>`.
Note: After each invocation, run `kubectl -n stresstest delete vcjob lm-mpi-job`.

The data will be written to a persistent volume. Use the `pv-inspector.yaml` for access:

```bash
kubectl apply -f pv-inspector.yaml
kubectl -n stresstest cp pv-inspector:/pvc <path/on/host>
```

Note: The four YML files run benchmarks on two sets of nodes, which correspond to phase 1 and phase 2 of the OpenCUBE testbed.
It may occur that when moving from measurements on phase 1 to phase 2 or vice versa, the persistent volume has to be deleted and re-created.
The reason is likely that this volume uses the local-storage volume provider, which binds the volume to a path on the first node this PV is bound to. 
This may interfere with the job placement settings in the YML files.
To resolve failing jobs: (1) copy the data off the PV using the invocations above, (2) delete the pv-inspector pod, and (3) delete the PV and PVCs in the `stresstest` namespace.
Then launch the next YML file.

The output of running these YML files will be `osu_bw` and `osu_latency` measurements with and without using the VNI/SHS-K8s integration. 
YML file suffix `-vni` indicates that the integration is being used.

### Visualise Data

Move the host and k8s data into the respective folders in `data/{p1,p2}/{container,host}`.
Then, update the paths in `visualisation/main.py`. Execute that file via `PYTHONPATH=$(pwd) python3 visualisation/main.py`. 
Make sure that you execute this command from the folder `shs-k3s` and _not_ the `shs-k3s/visualisation` folder, otherwise Python will not find the `visualisation` module.

### Analysed Data

To access the analysed data, as presented in the KPI tables in D4.2, go to `figures/{p1,p2}/meta/osu_{bw,latency}.meta`.