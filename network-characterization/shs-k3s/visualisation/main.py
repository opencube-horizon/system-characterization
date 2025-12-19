import pathlib

from pprint import pprint

import matplotlib.dates
import matplotlib.ticker
import pandas as pd

import visualisation.loader
import visualisation.visualise

def osu_p1(basepath_data: pathlib.Path, basepath_figures: pathlib.Path, save: bool):
    container_lat_vni = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T1034",
                                                      basepath_data=basepath_data / "p1" / "container", tag="vni:true")
    container_bw_vni = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T1035",
                                                     basepath_data=basepath_data / "p1" / "container", tag="vni:true")

    container_lat = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T1017",
                                                  basepath_data=basepath_data / "p1" / "container", tag="vni:false")
    container_bw = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T1019",
                                                 basepath_data=basepath_data / "p1" / "container", tag="vni:false")



    host_lat = visualisation.loader.load_osu(folder="measurements_cn05_osu_latency_25-12-19T1203",
                                             basepath_data=basepath_data / "p1" / "host", tag="host")
    host_bw = visualisation.loader.load_osu(folder="measurements_cn05_osu_bw_25-12-19T1150",
                                            basepath_data=basepath_data / "p1" / "host", tag="host")


    # Figure 5
    visualisation.visualise.lineplot_osu(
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
    visualisation.visualise.lineplot_osu(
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
    visualisation.visualise.lineplot_osu(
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
    visualisation.visualise.lineplot_osu(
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


def osu_p2(basepath_data: pathlib.Path, basepath_figures: pathlib.Path, save: bool):
    container_lat_vni = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T0922",
                                                      basepath_data=basepath_data / "p2" / "container", tag="vni:true")
    container_bw_vni = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T0924",
                                                     basepath_data=basepath_data / "p2" / "container", tag="vni:true")

    container_lat = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_latency_25-12-19T0940",
                                                  basepath_data=basepath_data / "p2" / "container", tag="vni:false")
    container_bw = visualisation.loader.load_osu(folder="measurements_lm-mpi-job-mpilauncher-0_osu_bw_25-12-19T0941",
                                                 basepath_data=basepath_data / "p2" / "container", tag="vni:false")



    host_lat = visualisation.loader.load_osu(folder="measurements_cn05_osu_latency_25-12-19T1119",
                                             basepath_data=basepath_data / "p2" / "host", tag="host")
    host_bw = visualisation.loader.load_osu(folder="measurements_cn05_osu_bw_25-12-19T1108",
                                            basepath_data=basepath_data / "p2" / "host", tag="host")


    # Figure 5
    visualisation.visualise.lineplot_osu(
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
    visualisation.visualise.lineplot_osu(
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
    visualisation.visualise.lineplot_osu(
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
    visualisation.visualise.lineplot_osu(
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


if __name__ == '__main__':
    basepath_data = pathlib.Path(__file__).parent.parent.absolute() / "data"
    basepath_figures = pathlib.Path(__file__).parent.parent.absolute() / "figures"

    if not basepath_figures.exists():
        basepath_figures.mkdir()

    save = True

    osu_p1(basepath_data=basepath_data, basepath_figures=basepath_figures / "p1", save=save)
    osu_p2(basepath_data=basepath_data, basepath_figures=basepath_figures / "p2", save=save)
