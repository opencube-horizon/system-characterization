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
	name: str
	df: pd.DataFrame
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


def plot_one(run: Run, basepath: Path, name: str, save: bool = False):
	fig,ax = plt.subplots(figsize=(9, 7))
	df = run.df
	plt.rcParams['axes.titley'] = 1.075
	for idx, group in df.groupby("num_groups"):
		ax.plot(group["bandwidth_mbyte_s"]/1000, label=f"{idx} NUMA domain{'s' if int(idx) > 1 else ''}")
	ax.legend()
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
	ax.set_title(run.name)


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

def load(basepath: Path) -> Run:
	pattern_threads = re.compile(r"Using (?P<threads>\d*) threads", flags=re.MULTILINE)
	pattern_groups = re.compile(r"Using (?P<groups>\d*) work groups", flags=re.MULTILINE)
	pattern_type = re.compile(r"LIKWID_BENCH:\s(?P<name>.*)", flags=re.MULTILINE)
	pattern = re.compile(r"MByte\/s:\s+(?P<bw>\d+.?\d*)",
		 flags=re.MULTILINE)
	data = []
	for file in list(filter(lambda x: x.suffix == ".dat", basepath.iterdir())):
		with open(file, "r") as infile:
			lines = infile.read()
		matches = pattern.search(lines)
		data.append({
			"num_cpus": int(pattern_threads.search(lines).group("threads")),
			"num_groups": int(pattern_groups.search(lines).group("groups")),
			"bandwidth_mbyte_s": float(matches.group("bw")),
		})
	df = pd.DataFrame(data).set_index("num_cpus").sort_index()
	with open(basepath/"meta.md", "r") as infile:
		lines = infile.read()
		name = pattern_type.search(lines).group("name")
	run = Run(name=name, df=df)
	return run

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


	run = load(basepath_data)
	print(run.df)
	
	save = True

	plot_one(run, basepath=basepath_figures, name=basepath_data.stem, save=save)


if __name__ == "__main__": main()