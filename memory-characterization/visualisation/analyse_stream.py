from argparse import ArgumentParser

import pandas as pd
import re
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
	df: pd.DataFrame
	platform: str
	name: str = ""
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


def plot_one(run: Run, basepath: Path, save: bool = False):
	fig,ax = plt.subplots(figsize=(9, 7))
	name = run.name
	df = run.df
	plt.rcParams['axes.titley'] = 1.075
	grouper = df.groupby("num_cpus")
	mean = grouper.mean()
	x = mean.index
	ax.plot(x, mean["rate"]/1000)
	ax.fill_between(x, 
		grouper.quantile(0.05)["rate"]/1000,
		grouper.quantile(0.95)["rate"]/1000,
		alpha=0.33
		)


	# ax.set_xscale("log", base=2)
	# ax.set_yscale("log", base=10)

	# ax.set_ylim(1, 160)
	# ax.set_xlim(min(run.df.index) - .5, max(run.df.index) + 2**18)
	# ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', size=18)
	# ax.tick_params(axis='y', labelsize=18)
	ax.yaxis.set_major_locator(matplotlib.ticker.AutoLocator())
	ax.yaxis.set_major_formatter("{x:.0f} GB/s")
	# ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))

	ax.set_xlabel("Number of Threads")
	ax.set_ylabel("Bandwidth [GB/s]")


	ax.xaxis.grid(which="major")
	ax.xaxis.grid(which="minor", alpha=.25)
	ax.yaxis.grid(which="major")
	ax.yaxis.grid(which="minor", alpha=.25)
	
	fig.tight_layout()
	if save:
		plt.savefig(basepath / f"{name}.pdf")
		plt.savefig(basepath / f"{name}.png", dpi=300, transparent=True)
	else: plt.show()
	plt.close()


def plot_system(runs: list[Run], basepath: Path, save: bool = False):
	fig,ax = plt.subplots(figsize=(9, 7))
	
	plt.rcParams['axes.titley'] = 1.075
	colors = ["#f93921","tab:orange","#009bfe","#7fcdfe"]
	for i, run in enumerate(runs):
		df = run.df
		grouper = df.groupby("num_cpus")
		mean = grouper.mean()
		x = mean.index
		x /= max(x)
		ax.plot(x, mean["rate"]/1000, color=colors[i], label=run.platform)
		ax.fill_between(x, 
			grouper.quantile(0.05)["rate"]/1000,
			grouper.quantile(0.95)["rate"]/1000,
			alpha=0.33, color=colors[i]
			)


	# ax.set_xscale("log", base=2)
	# ax.set_yscale("log", base=10)

	# ax.set_ylim(1, 160)
	# ax.set_xlim(min(run.df.index) - .5, max(run.df.index) + 2**18)
	# ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', size=18)
	# ax.tick_params(axis='y', labelsize=18)
	ax.yaxis.set_major_locator(matplotlib.ticker.AutoLocator())
	ax.yaxis.set_major_formatter("{x:.0f} GB/s")
	ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(xmax=1))
	# ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(r"{x:.0f}"))

	ax.set_xlabel("Cores involved")
	ax.set_ylabel("Bandwidth [GB/s]")
	ax.legend()

	ax.xaxis.grid(which="major")
	ax.xaxis.grid(which="minor", alpha=.25)
	ax.yaxis.grid(which="major")
	ax.yaxis.grid(which="minor", alpha=.25)
	
	fig.tight_layout()
	if save:
		plt.savefig(basepath / f"memory_system.pdf")
		# plt.savefig(basepath / f"memory_system.png", dpi=300, transparent=True)
	else: plt.show()
	plt.close()

def load(basepath: Path, platform:str) -> Run:
	pattern = re.compile(r"Copy:\s+(?P<rate>[\d.]+)\s+(?P<tavg>[\d.]+)\s+(?P<tmin>[\d.]+)\s+(?P<tmax>[\d.]+)",
		 flags=re.MULTILINE)
	data = []
	for file in list(filter(lambda x: x.suffix == ".dat", basepath.iterdir())):
		with open(file, "r") as infile:
			lines = infile.read()
		matches = pattern.search(lines)
		components = file.stem.split("_")
		data.append({
			"num_cpus": int(components[0]),
			"iter": int(components[1]),
			"rate": float(matches.group("rate")),
			"avg_time": float(matches.group("tavg")),
			"min_time": float(matches.group("tmin")),
			"max_time": float(matches.group("tmax")),
		})
	df = pd.DataFrame(data).set_index(["num_cpus","iter"]).sort_index()
	df = df.reset_index(drop=False)
	r = Run(df=df,platform=platform, name=basepath.stem)
	return r


def main():

	parser = ArgumentParser()
	parser.add_argument("--data", required=True, type=Path)
	parser.add_argument("--output", type=Path)

	args = parser.parse_args()
	basepath_data: Path = args.data
	basepath_figures = args.output
	if basepath_figures is None:
		basepath_figures = basepath_data.parent / "figures"
	if not basepath_figures.is_dir():
		basepath_figures.mkdir(parents=True)


	if basepath_data.stem.startswith("measurements_"):
		run = load(basepath_data)
		save = True
		plot_one(run, basepath=basepath_figures, name=basepath_data.stem, save=save)
	else:
		p1 = load(basepath_data / "measurements_cn01_26-11-13T1759-1", platform="Ampere Altra")
		p2 = load(basepath_data / "measurements_cn07_26-10-04T1935", platform="AmpereOne")
		p3hbm = load(basepath_data / "measurements_cn09_26-10-07T0941", platform="Rhea1 HBM")
		p3ddr = load(basepath_data / "measurements_cn11_26-11-16T1021", platform="Rhea1 DDR")
		save = True

		plot_one(p1, basepath=basepath_figures, save=save)
		plot_one(p2, basepath=basepath_figures, save=save)
		plot_one(p3hbm, basepath=basepath_figures, save=save)
		plot_one(p3ddr, basepath=basepath_figures, save=save)
		plot_system([p1,p2,p3hbm,p3ddr], basepath=basepath_figures, save=save)


if __name__ == "__main__": main()