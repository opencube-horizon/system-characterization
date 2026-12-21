import argparse
import pathlib

import pandas as pd
from pathlib import Path
import matplotlib
import matplotlib.ticker
import matplotlib.patheffects
import matplotlib.pyplot as plt
from dataclasses import dataclass

import re 
import io 

matplotlib.rc('font', **{
	'family' : 'sans',
	'size'   : 22})

@dataclass
class Measurement:
	name: str
	df: pd.DataFrame
	mtype: str
	platform: str
	index: int

def plot_multiple(measurements: list[list[Measurement]],
				  ylabel: str,
				  basepath: Path,
				  name: str = "",
				  save: bool = False,
				  annotations: list[(int, str, int,int,int)] = None):
	fig,ax = plt.subplots(figsize=(9, 9))
	plt.rcParams['axes.titley'] = 1.075 

	for measurement_class in measurements:
		df = pd.concat([m.df for m in measurement_class]).groupby(level=0)
		df_mean = df.mean()
		match measurement_class[0].mtype:
			case "latency":
				ax.errorbar(df_mean.index, df_mean["Mean[us]"],
							yerr=df_mean["StdDev[us]"], label=measurement_class[0].name)
				yerr_lower = df.min()["Mean[us]"]
				yerr_higher = df.max()["Mean[us]"]
			case "bandwidth":
				ax.plot(df_mean.index, df_mean["BW[MB/s]"], label=measurement_class[0].name)
				yerr_lower = df.min()["BW[MB/s]"]
				yerr_higher = df.max()["BW[MB/s]"]
			case _:
				print("Measurement Type not recognised!")
				return
		ax.fill_between(df_mean.index, yerr_lower, yerr_higher, alpha=.25)

	ax.set_xlabel("Size [B]")
	ax.set_ylabel(ylabel)
	ax.set_xscale("log",base=2)
	ax.set_yscale("log", base=10)
	ax.grid(axis="x")
	ax.grid(axis="y")
	ax.grid(axis="x", which="minor", alpha=.25)
	ax.grid(axis="y", which="minor", alpha=.25)
	ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))
	ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=2, numticks=len(measurements[0][0].df.index)))
	ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))
	ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', size=18)
	
	if annotations:
		for a_idx, col, a_pos, a_offset_x,a_offset_y in annotations:
			if a_idx >= len(measurements):
				continue
			value = measurements[a_idx][0].df.loc[a_pos, col]
			ax.annotate(f"{value:.2f}", xy=(a_pos,value),
				fontsize=16, xytext=(a_pos*a_offset_x, value*a_offset_y),
				horizontalalignment="center",
				arrowprops=dict(arrowstyle="->", lw=1,path_effects=[matplotlib.patheffects.withStroke(
					linewidth=2, foreground="white")]),
				path_effects=[matplotlib.patheffects.withStroke(
					linewidth=4, foreground="white")])

	plt.legend()
	fig.tight_layout()
	if save:
		plt.savefig(basepath / f"{name}.pdf")
	else: plt.show()

def plot_systems(measurements: list[Measurement],
				  ylabel: str,
				  basepath: Path,
				  name: str = "",
				  save: bool = False,
				  annotations: list[(int, str, int,int,int)] = None):
	fig,ax = plt.subplots(figsize=(9, 9))
	plt.rcParams['axes.titley'] = 1.075 

	ax.set_prop_cycle(plt.cycler(color=["#f93921","tab:orange","#009bfe"]))
	for measurement_class in measurements:
		df = pd.concat([m.df for m in measurement_class]).groupby(level=0)
		df_mean = df.mean()
		match measurement_class[0].mtype:
			case "latency":
				ax.errorbar(df_mean.index, df_mean["Mean[us]"],
							yerr=df_mean["StdDev[us]"], label=measurement_class[0].platform)
				yerr_lower = df.min()["Mean[us]"]
				yerr_higher = df.max()["Mean[us]"]
			case "bandwidth":
				ax.plot(df_mean.index, df_mean["BW[MB/s]"], label=measurement_class[0].platform)
				yerr_lower = df.min()["BW[MB/s]"]
				yerr_higher = df.max()["BW[MB/s]"]
			case _:
				print("Measurement Type not recognised!")
				return
		ax.fill_between(df_mean.index, yerr_lower, yerr_higher, alpha=.25)

	ax.set_xlabel("Size [B]")
	ax.set_ylabel(ylabel)
	ax.set_xscale("log",base=2)
	ax.set_yscale("log", base=10)
	ax.grid(axis="x")
	ax.grid(axis="y")
	ax.grid(axis="x", which="minor", alpha=.25)
	ax.grid(axis="y", which="minor", alpha=.25)
	ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))
	ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=2, numticks=len(measurements[0][0].df.index)))
	ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))
	ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', size=18)
	
	if annotations:
		for a_idx, col, a_pos, a_offset_x,a_offset_y in annotations:
			if a_idx >= len(measurements):
				continue
			value = measurements[a_idx][0].df.loc[a_pos, col]
			ax.annotate(f"{value:.2f}", xy=(a_pos,value),
				fontsize=16, xytext=(a_pos*a_offset_x, value*a_offset_y),
				horizontalalignment="center",
				arrowprops=dict(arrowstyle="->", lw=1,path_effects=[matplotlib.patheffects.withStroke(
					linewidth=2, foreground="white")]),
				path_effects=[matplotlib.patheffects.withStroke(
					linewidth=4, foreground="white")])

	plt.legend()
	fig.tight_layout()
	if save:
		plt.savefig(basepath / f"{name}.pdf")
	else: plt.show()

def load_measurements(basepath: Path, ts: str, platform: str) -> dict[str,list[Measurement]]:
	pattern_index = re.compile(r"measurement_(\d+)*")
	pattern_header_split = re.compile(r"(.*?)(?>  +|$)")
	pattern_remove_first_prefix = re.compile(r"^\s+", flags=re.MULTILINE)
	pattern_to_csv = re.compile(" +", flags=re.MULTILINE)

	measurements = {}
	for dir in list(filter(lambda x: x.is_dir(), (basepath / ts).iterdir())):
		for file in list(filter(lambda x: x.suffix == ".dat", dir.iterdir())):
			with open(file, "r") as infile:
				lines = infile.read()
			file: pathlib.Path
			index = int(pattern_index.match(file.stem).group(1))
			# get lines starting with '--- [...]' and their index
			#  data lies between second and third '---' line
			_lines = lines.split("\n")
			enumerated = list(enumerate(_lines))
			enumerated = list(filter(lambda t: t[1].startswith("---"), enumerated))
			lines = '\n'.join([_lines[i] for i in range(enumerated[1][0]+2, enumerated[2][0])])
			headers = pattern_header_split.findall(_lines[enumerated[1][0]+1])
			lines_without_header = pattern_remove_first_prefix.sub("", lines)

			data = pattern_to_csv.sub(";", lines_without_header)
			data_buf = io.StringIO()
			data_buf.write(data + "\n")
			data_buf.seek(0)
			df = pd.read_csv(data_buf, sep=";", names=headers, index_col=headers[0])
			name = dir.stem
			mtype = "bandwidth" if "_bw" in dir.stem else "latency"
			if name not in measurements:
				measurements[name] = []
			measurements[name].append(Measurement(df=df, name=name, mtype=mtype, index=index, platform=platform))
	return measurements


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("--data", required=True, type=Path)
	parser.add_argument("--output", type=Path)
	args = parser.parse_args()

	basepath_data: Path = args.data
	basepath_figures = args.output
	if basepath_figures is None:
		basepath_figures = basepath_data.parent / "figures"
	if not basepath_figures.is_dir():
		basepath_figures.mkdir(parents=True)

	save = True

	# Testbed phase 1
	measurements_p1 = load_measurements(basepath_data, "measurements_cn11_26-11-13T1625",
		platform="Ampere Altra")
	plot_multiple([
		measurements_p1["cxi_write_lat"],
		measurements_p1["cxi_read_lat"],
		measurements_p1["cxi_send_lat"],
	],
		ylabel="Mean Latency [vs]",
		annotations=[
			(0, "Mean[us]", 4194304, .35, .75),
			(2, "Mean[us]", 4194304, .75, .35),
			(0, "Mean[us]", 4, .5, 1.5),
			(2, "Mean[us]", 4, 1.75, 1.5),
		],
		name="cxi_latency_p1",
		save=save,
		basepath=basepath_figures)

	plot_multiple([
		measurements_p1["cxi_write_bw"],
		measurements_p1["cxi_read_bw"],
		measurements_p1["cxi_send_bw"],
	],
		ylabel="Bandwidth [MB/s]",
		annotations=[
			(0, "BW[MB/s]", 524288, .15, .4),
			(2, "BW[MB/s]", 524288, 1, .3),
		],
		name="cxi_bandwidth_p1",
		save=save,
		basepath=basepath_figures)

	# Testbed phase 2
	measurements_p2 = load_measurements(basepath_data, "measurements_cn05_25-12-18T1145",
		platform="AmpereOne")
	plot_multiple([
		measurements_p2["cxi_write_lat"],
		measurements_p2["cxi_read_lat"],
		measurements_p2["cxi_send_lat"],
	],
		ylabel="Mean Latency [vs]",
		annotations=[
			(0,"Mean[us]", 4194304,.35,.75),
			(2,"Mean[us]", 4194304,.75,.35),
			(0,"Mean[us]", 4,.5,1.5),
			(2,"Mean[us]", 4,1.75,1.5),
		],
		name="cxi_latency_p2",
		save=save,
		basepath=basepath_figures)

	plot_multiple([
		measurements_p2["cxi_write_bw"],
		measurements_p2["cxi_read_bw"],
		measurements_p2["cxi_send_bw"],
	],
		ylabel="Bandwidth [MB/s]",
		annotations=[
			(0,"BW[MB/s]", 524288,.15,.4),
			(2,"BW[MB/s]", 524288,1,.3),
		],
		name="cxi_bandwidth_p2",
		save=save,
		basepath=basepath_figures)

	# Testbed phase 3
	measurements_p3 = load_measurements(basepath_data, "measurements_benchmark-cxi-mpilauncher-0_26-12-15T1021",
		platform="Rhea1")
	plot_multiple([
		measurements_p3["cxi_write_lat"],
		measurements_p3["cxi_read_lat"],
		measurements_p3["cxi_send_lat"],
	],
		ylabel="Mean Latency [μs]",
		annotations=[
			(0,"Mean[us]", 4194304,.35,.75),
			# (2,"Mean[us]", 4194304,.75,.35),
			(0,"Mean[us]", 4,.5,1.5),
			(2,"Mean[us]", 4,1.75,1.5),
		],
		name="cxi_latency_p3",
		save=save,
		basepath=basepath_figures)

	plot_multiple([
		measurements_p3["cxi_write_bw"],
		measurements_p3["cxi_read_bw"],
		measurements_p3["cxi_send_bw"],
	],
		ylabel="Bandwidth [MB/s]",
		annotations=[
			(0,"BW[MB/s]", 524288,.15,.4),
			# (2,"BW[MB/s]", 524288,1,.3),
		],
		name="cxi_bandwidth_p3",
		save=save,
		basepath=basepath_figures)


	# Overview
	plot_systems([
		measurements_p1["cxi_write_bw"],
		measurements_p2["cxi_write_bw"],
		measurements_p3["cxi_write_bw"],
	],
		ylabel="Bandwidth [MB/s]",
		annotations=[
			(0,"BW[MB/s]", 524288,.15,.4),
		],
		name="cxi_bandwidth_systems",
		save=save,
		basepath=basepath_figures)

	plot_systems([
		measurements_p1["cxi_write_lat"],
		measurements_p2["cxi_write_lat"],
		measurements_p3["cxi_write_lat"],
	],
		ylabel="Mean Latency [μs]",
		annotations=[
			(0,"Mean[us]", 4194304,.35,.75),
			# (2,"Mean[us]", 4194304,.75,.35),
			(0,"Mean[us]", 4,.5,1.5),
			(1,"Mean[us]", 4,1,0.75),
			(2,"Mean[us]", 4,1.75,1.5),
		],
		name="cxi_latency_systems",
		save=save,
		basepath=basepath_figures)

if __name__ == "__main__": main()