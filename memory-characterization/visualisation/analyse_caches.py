import argparse

import pandas as pd
from pathlib import Path
import matplotlib
import matplotlib.ticker
import matplotlib.patheffects
import matplotlib.pyplot as plt
from dataclasses import dataclass


matplotlib.rc('font', **{
	'family' : 'sans',
	'size'   : 22})

@dataclass
class Run:
	name: str
	df: pd.DataFrame
	platform: str
	arch: str = ""

	def set_name(self, name: str):
		self.name = name
		return self

	def merge(self, other, col_new: str):
		self.df = self.df.join(other.df.rename(columns={"Latency (ns)": col_new}))
		return self

	def set_arch(self, arch: str):
		self.arch = arch
		return self


def plot_one(run: Run, basepath: Path, save: bool = False,
			 annotations: list[int] = None,
			 cache_levels: list[int] = None):
	fig,ax = plt.subplots(figsize=(9, 7))
	
	plt.rcParams['axes.titley'] = 1.075 

	hugepages = "hugepages" in run.df.index.levels[0]

	x = run.df.loc[("normal"),].index
	ax.plot(x, run.df.loc[("normal"),]["Latency (ns)"], label="default")
	if hugepages:
		ax.plot(x, run.df.loc[("hugepages"),]["Latency (ns)"], label="hugepages", zorder=0)

	ax.set_xscale("log", base=2)
	ax.set_yscale("log", base=10)

	ax.set_ylim(1, 160)
	ax.set_xlim(min(x) - .5, max(x) + 2**18)
	ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', size=18)
	ax.tick_params(axis='y', labelsize=18)
	ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))
	ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=2, numticks=len(run.df.index)))
	ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))

	ax.set_xlabel("Test Size [kB]")
	ax.set_ylabel("Latency [ns]")

	if cache_levels:
		for level in cache_levels:
			ax.axvline(x=level, color="red")

	if annotations:
		for annotation in annotations:
			if hugepages:
				value = run.df.loc[("hugepages",annotation), "Latency (ns)"]
			else:
				value = run.df.loc[("normal",annotation), "Latency (ns)"]
			ax.annotate(f"{value:.2f}", xy=(annotation,value),
				fontsize=16, xytext=(annotation, value*1.5),
				horizontalalignment="center",
				arrowprops=dict(arrowstyle="->", lw=1),
				path_effects=[matplotlib.patheffects.withStroke(
					linewidth=6, foreground="white")])

	ax.grid("x")
	ax.grid("y")
	ax.grid("x", which="minor", alpha=.25)
	ax.grid("y", which="minor", alpha=.25)
	
	if hugepages:
		plt.legend(loc="upper left")
	fig.tight_layout()
	if save:
		plt.savefig(basepath / f"caches_{run.name}.pdf")
	else: plt.show()


def plot_system(runs: [Run], basepath: Path, save: bool = False,
			 annotations: list[int] = None,
			 cache_levels: list[list[int]] = None):
	fig,ax = plt.subplots(figsize=(9, 7))
	
	plt.rcParams['axes.titley'] = 1.075 
	colors = ["#f93921","tab:orange","#009bfe"]
	ax.set_prop_cycle(plt.cycler(color=colors))
	for run in runs:
		x = run.df.loc[("normal"),].index
		hugepages = "hugepages" in run.df.index.levels[0]
		if hugepages:
			ax.plot(x, run.df.loc[("hugepages"),]["Latency (ns)"], label=run.platform)
		else:
			ax.plot(x, run.df.loc[("normal"),]["Latency (ns)"], label=run.platform)
	

	ax.set_xscale("log", base=2)
	ax.set_yscale("log", base=10)

	ax.set_ylim(1)
	ax.set_xlim(min(x) - .5, max(x) + 2**18)
	ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', size=18)
	ax.tick_params(axis='y', labelsize=18)
	ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))
	ax.xaxis.set_major_locator(matplotlib.ticker.LogLocator(base=2, numticks=len(run.df.index)))
	ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))

	ax.set_xlabel("Test Size [kB]")
	ax.set_ylabel("Latency [ns]")

	if annotations:
		for run_idx, annotation, x_offset, y_offset in annotations:
			run = runs[run_idx]
			hugepages = "hugepages" in run.df.index.levels[0]
			if hugepages:
				value = run.df.loc[("hugepages",annotation), "Latency (ns)"]
			else:
				value = run.df.loc[("normal",annotation), "Latency (ns)"]
			ax.annotate(f"{value:.2f}", xy=(annotation,value),
				fontsize=16, xytext=(x_offset*annotation, y_offset * value),
				horizontalalignment="center",
				arrowprops=dict(arrowstyle="->", lw=1),
				path_effects=[matplotlib.patheffects.withStroke(
					linewidth=6, foreground="white")])

	if cache_levels:
		for i, system in enumerate(cache_levels):
			run = runs[i]
			for level in system:
				hugepages = "hugepages" in run.df.index.levels[0]
				if hugepages:
					value = run.df.loc[("hugepages",level), "Latency (ns)"]
				else:
					value = run.df.loc[("normal",level), "Latency (ns)"]
				ax.plot(level, value, marker="x", color=colors[i])
	ax.grid("x")
	ax.grid("y")
	ax.grid("x", which="minor", alpha=.25)
	ax.grid("y", which="minor", alpha=.25)
	
	plt.legend(loc="upper left")
	fig.tight_layout()
	if save:
		plt.savefig(basepath / f"caches_system.pdf")
	else: plt.show()

def load(files: [Path], platform: str) -> Run:
	dfs = []
	for file in files:
		df = pd.read_csv(file, sep=",")
		type = "hugepages" if "hugepages" in file.stem else "normal"
		df["type"] = type
		dfs.append(df)
	out_df = pd.concat(dfs).set_index(["type","Region"])
	r = Run(name=file.stem, df=out_df, platform=platform)
	return r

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


	p1 = load([basepath_data / "asm_test_cn03.csv",
		basepath_data / "asm_test_cn03_hugepages.csv"], platform="Ampere Altra")
	p2 = load([basepath_data / "asm_test_cn07.csv",
		basepath_data / "asm_test_cn07_hugepages.csv"], platform="AmpereOne")
	p3 = load([basepath_data / "asm_test_cn11.csv"], platform="Rhea1")
	save = True

	# Ampere Altra Node
	plot_one(p1, 
		cache_levels=[64, 1024, 32768], # data from `lscpu` and processor TRM
		annotations=[16,256,8192],
		save=save, basepath=basepath_figures)

	# # Infrastructure Node
	# plot_one(runs["asm_test_infra2"].set_arch("AMD EPYC")
	# 	 .merge(runs["asm_test_infra2_hugepages"], "Latency Hugepages (ns)"), 
	# cache_levels=[32, 512, 32768], # data from `lscpu` and processor TRM
	# 	annotations=[16,256,8192],
	# save=save, basepath=basepath_figures)

	# AmpereOne Node
	plot_one(p2, 
	cache_levels=[64, 2048, 16384], # data from `lscpu` and processor TRM
		annotations=[16,256,8192],
	save=save, basepath=basepath_figures)

	# Seine Node
	plot_one(p3, 
	cache_levels=[64, 1024, 16384], # data from `lscpu` and processor TRM
		annotations=[16,256,8192],
	save=save, basepath=basepath_figures)

	## Example
	# plot_one(runs["<YOURMEASUREMENTS>"].set_arch("<SYSTEMARCH>")
	# 		 .merge(runs["<YOURMEASUREMENTS_HUGEPAGES>"], "Latency Hugepages (ns)"),
	# 		 cache_levels=[<L1>, <L2>, <L3/SLC>],  # true cache size in kB - data from `lscpu` and processor TRM
	# 		 annotations=[<ANNOTATION_POINTS...>],
	# 		 save=save, basepath=basepath_figures)


	# Overview systems
	plot_system([p1,p2,p3], 
		annotations=[
		# (0,16,2,1.2),
		# (1,16,0.5,1.5),
		(2,16,1.5,1.5),

		# (0,256,1,0.5),
		# (1,256,0.5,1.5),
		(2,256,1.5,1.5),

		# (0,8192,1,0.5),
		# (1,8192,1,1.5),
		(2,8192,1,0.5),
		],
		cache_levels=[
		[64, 1024, 32768],
		[64, 2048, 16384],
		[64, 1024]
		],
	save=save, basepath=basepath_figures)

if __name__ == "__main__": main()