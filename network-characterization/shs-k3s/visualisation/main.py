import argparse
from pathlib import Path

from pprint import pprint

import matplotlib.dates
import matplotlib.ticker
import pandas as pd

import loader
import visualise

def osu_p1(basepath_data: Path, basepath_figures: Path, save: bool):
    container_lat_vni = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T1034",
                                                      basepath_data=basepath_data / "p1" / "container", tag="vni:true")
    container_bw_vni = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T1035",
                                                     basepath_data=basepath_data / "p1" / "container", tag="vni:true")

    container_lat = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T1017",
                                                  basepath_data=basepath_data / "p1" / "container", tag="vni:false")
    container_bw = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T1019",
                                                 basepath_data=basepath_data / "p1" / "container", tag="vni:false")



    host_lat = loader.load_osu(folder="measurements_cn05_osu_latency_25-12-19T1203",
                                             basepath_data=basepath_data / "p1" / "host", tag="host")
    host_bw = loader.load_osu(folder="measurements_cn05_osu_bw_25-12-19T1150",
                                            basepath_data=basepath_data / "p1" / "host", tag="host")


    # Figure 5
    visualise.lineplot_osu(
        run_baseline=host_bw,
        run_b=[
            container_bw_vni,
            container_bw,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="",
        y_decimals=0,
        metric_name="Throughput (MB/s)",
        metric="Bandwidth (MB/s)",
        xlabel="Packet Size",
        fname="raw",
        y_major_locator=matplotlib.ticker.LogLocator(base=10),
        y_minor_locator=matplotlib.ticker.LogLocator(base=10, subs="auto"),
    )

    # Figure 6
    visualise.lineplot_osu(
        run_baseline=host_bw,
        run_b=[
            container_bw_vni,
            container_bw,
            host_bw,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="speedup_inverse",
        y_decimals=0,
        # y_lim=(-.018, .015),
        y_major_locator=matplotlib.ticker.MultipleLocator(0.05),
        y_minor_locator=matplotlib.ticker.MultipleLocator(0.01),
        metric_name="Overhead",
        metric="Bandwidth (MB/s)",
        xlabel="Packet Size",
    )

    # Figure 7
    visualise.lineplot_osu(
        run_baseline=host_lat,
        run_b=[
            container_lat_vni,
            container_lat,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="",
        metric="Latency (us)",
        metric_name="Latency (us)",
        xlabel="Packet Size",
        y_decimals=0,
        fname="raw",
        y_major_locator=matplotlib.ticker.LogLocator(),
        y_minor_locator=matplotlib.ticker.LogLocator(subs="auto"),
    )

    # Figure 8
    visualise.lineplot_osu(
        run_baseline=host_lat,
        run_b=[
            container_lat_vni,
            container_lat,
            host_lat,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="speedup",
        metric="Latency (us)",
        metric_name="Overhead",
        xlabel="Packet Size",
        y_decimals=0,
#         y_lim=(-.013, .013),
        y_major_locator=matplotlib.ticker.MultipleLocator(0.01),
        y_minor_locator=matplotlib.ticker.MultipleLocator(0.002),
        # metric_name="Latency Δ (μs)",
    )


def osu_p2(basepath_data: Path, basepath_figures: Path, save: bool):
    container_lat_vni = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T0922",
                                                      basepath_data=basepath_data / "p2" / "container", tag="vni:true")
    container_bw_vni = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T0924",
                                                     basepath_data=basepath_data / "p2" / "container", tag="vni:true")

    container_lat = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T0940",
                                                  basepath_data=basepath_data / "p2" / "container", tag="vni:false")
    container_bw = loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T0941",
                                                 basepath_data=basepath_data / "p2" / "container", tag="vni:false")



    host_lat = loader.load_osu(folder="measurements_cn05_osu_latency_25-12-19T1119",
                                             basepath_data=basepath_data / "p2" / "host", tag="host")
    host_bw = loader.load_osu(folder="measurements_cn05_osu_bw_25-12-19T1108",
                                            basepath_data=basepath_data / "p2" / "host", tag="host")


    # Figure 5
    visualise.lineplot_osu(
        run_baseline=host_bw,
        run_b=[
            container_bw_vni,
            container_bw,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="",
        y_decimals=0,
        metric_name="Throughput (MB/s)",
        metric="Bandwidth (MB/s)",
        xlabel="Packet Size",
        fname="raw",
        y_major_locator=matplotlib.ticker.LogLocator(base=10),
        y_minor_locator=matplotlib.ticker.LogLocator(base=10, subs="auto"),
    )

    # Figure 6
    visualise.lineplot_osu(
        run_baseline=host_bw,
        run_b=[
            container_bw_vni,
            container_bw,
            host_bw,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="speedup_inverse",
        y_decimals=0,
        # y_lim=(-.018, .015),
        y_major_locator=matplotlib.ticker.MultipleLocator(0.05),
        y_minor_locator=matplotlib.ticker.MultipleLocator(0.01),
        metric_name="Overhead",
        metric="Bandwidth (MB/s)",
        xlabel="Packet Size",
    )

    # Figure 7
    visualise.lineplot_osu(
        run_baseline=host_lat,
        run_b=[
            container_lat_vni,
            container_lat,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="",
        metric="Latency (us)",
        metric_name="Latency (us)",
        xlabel="Packet Size",
        y_decimals=0,
        fname="raw",
        y_major_locator=matplotlib.ticker.LogLocator(),
        y_minor_locator=matplotlib.ticker.LogLocator(subs="auto"),
    )

    # Figure 8
    visualise.lineplot_osu(
        run_baseline=host_lat,
        run_b=[
            container_lat_vni,
            container_lat,
            host_lat,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="speedup",
        metric="Latency (us)",
        metric_name="Overhead",
        xlabel="Packet Size",
        y_decimals=0,
        # y_lim=(-.013, .013),
        y_major_locator=matplotlib.ticker.MultipleLocator(0.01),
        y_minor_locator=matplotlib.ticker.MultipleLocator(0.002),
        # metric_name="Latency Δ (μs)",
    )

def osu_p3(basepath_data: Path, basepath_figures: Path, save: bool):
    container_lat_vni = loader.load_osu(folder="measurements_osu_benchmark-osu-mpilauncher-0_26-12-16T1303/osu_latency",
                                                      basepath_data=basepath_data / "p3", tag="vni:true")
    container_lat_vni.name = "osu_latency"
    container_bw_vni = loader.load_osu(folder="measurements_osu_benchmark-osu-mpilauncher-0_26-12-16T1303/osu_bw",
                                                     basepath_data=basepath_data / "p3", tag="vni:true")
    container_bw_vni.name = "osu_bw"

    container_lat = loader.load_osu(folder="measurements_osu_benchmark-osu-mpilauncher-0_26-12-16T1325/osu_latency",
                                                  basepath_data=basepath_data / "p3", tag="vni:false")
    container_lat.name = "osu_latency"
    container_bw = loader.load_osu(folder="measurements_osu_benchmark-osu-mpilauncher-0_26-12-16T1325/osu_bw",
                                                 basepath_data=basepath_data / "p3", tag="vni:false")
    container_bw.name = "osu_bw"


    # Figure 5
    visualise.lineplot_osu(
        run_baseline=container_bw,
        run_b=[
            container_bw_vni,
            container_bw,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="",
        y_decimals=0,
        metric_name="Throughput (MB/s)",
        metric="Bandwidth (MB/s)",
        xlabel="Packet Size",
        fname="raw",
        y_major_locator=matplotlib.ticker.LogLocator(base=10),
        y_minor_locator=matplotlib.ticker.LogLocator(base=10, subs="auto"),
    )

    # Figure 6
    visualise.lineplot_osu(
        run_baseline=container_bw,
        run_b=[
            container_bw_vni,
            container_bw,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="speedup_inverse",
        y_decimals=0,
        # y_lim=(-.018, .015),
        y_major_locator=matplotlib.ticker.MultipleLocator(0.05),
        y_minor_locator=matplotlib.ticker.MultipleLocator(0.01),
        metric_name="Overhead",
        metric="Bandwidth (MB/s)",
        xlabel="Packet Size",
    )

    # Figure 7
    visualise.lineplot_osu(
        run_baseline=container_lat,
        run_b=[
            container_lat_vni,
            container_lat,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="",
        metric="Latency (us)",
        metric_name="Latency (us)",
        xlabel="Packet Size",
        y_decimals=0,
        fname="raw",
        y_major_locator=matplotlib.ticker.LogLocator(),
        y_minor_locator=matplotlib.ticker.LogLocator(subs="auto"),
    )

    # Figure 8
    visualise.lineplot_osu(
        run_baseline=container_lat,
        run_b=[
            container_lat_vni,
            container_lat,
        ],
        basepath=basepath_figures, save=save, title=False, figsize=(12, 5),
        mode="speedup",
        metric="Latency (us)",
        metric_name="Overhead",
        xlabel="Packet Size",
        y_decimals=0,
        # y_lim=(-.013, .013),
        y_major_locator=matplotlib.ticker.MultipleLocator(0.01),
        y_minor_locator=matplotlib.ticker.MultipleLocator(0.002),
        # metric_name="Latency Δ (μs)",
    )




if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    basepath_data = args.data
    basepath_figures = args.output
    if basepath_data is None:
        basepath_figures = basepath_data.parent / "figures"
    if not basepath_figures.is_dir():
        basepath_figures.mkdir(parents=True)


    if not basepath_figures.exists():
        basepath_figures.mkdir()

    save = True

    osu_p1(basepath_data=basepath_data, basepath_figures=basepath_figures / "p1", save=save)
    osu_p2(basepath_data=basepath_data, basepath_figures=basepath_figures / "p2", save=save)
    osu_p3(basepath_data=basepath_data, basepath_figures=basepath_figures / "p3", save=save)
