import argparse

import pandas as pd
import numpy as np
from pathlib import Path
from mpl_toolkits import axes_grid1
import matplotlib
import matplotlib.colors
import matplotlib.ticker
import matplotlib.pyplot as plt
from dataclasses import dataclass

matplotlib.rc('font', **{
	'family' : 'sans',
	'size'   : 36})

@dataclass
class Run:
	name: str
	df: pd.DataFrame
	arch: str = ""

	def merge(self, other):
		_vals = np.array([self.df.values, other.df.values])
		self.df = pd.DataFrame(np.mean(_vals, axis=0))
		return self

	def set_name(self, name: str):
		self.name = name
		return self

	def set_arch(self, arch: str):
		self.arch = arch
		return self

	def reorder(self):
		self.df = reorder(self.df)
		return self

# courtesy to https://stackoverflow.com/a/33505522
def add_colorbar(im, aspect=20, pad_fraction=0.5, **kwargs):
	"""Add a vertical color bar to an image plot."""
	divider = axes_grid1.make_axes_locatable(im.axes)
	width = axes_grid1.axes_size.AxesY(im.axes, aspect=1./aspect)
	pad = axes_grid1.axes_size.Fraction(pad_fraction, width)
	current_ax = plt.gca()
	cax = divider.append_axes("right", size=width, pad=pad)
	plt.sca(current_ax)
	return im.axes.figure.colorbar(im, cax=cax, **kwargs)

def reorder(df: pd.DataFrame) -> pd.DataFrame:
	"""
	Convert Linux ordering to Windows orderning (for SMT systems)
	Place physically related cores next to each other
	"""
	num_cores = len(df)
	num_physical_cores = num_cores//2
	mapping = {}
	for core in range(num_physical_cores):
		mapping[core] = core*2
		mapping[num_physical_cores+core] = core*2+1

	df.rename(columns=mapping, inplace=True)
	df = df.reindex(sorted(df.columns), axis=1)

	df.rename(index=mapping, inplace=True)
	df.sort_index(inplace=True)
	
	return df

def plot_one(run: Run, basepath: Path, save: bool = False, ticker_locator = None, zoom: (int,int)=None,
	yslim: bool = False):
	fig,ax = plt.subplots(figsize=(14, 14))
	plt.rcParams['axes.titley'] = 1.1 
	im = ax.imshow(run.df, cmap="viridis")

	cbar = add_colorbar(im)
	if not yslim:
		cbar.set_label("Core-to-Core Latency [ns]")
	ax.tick_params(axis='x', labelrotation = 90, labelsize=36)
	ax.tick_params(axis='y', labelsize=36)
	if ticker_locator:
		ax.xaxis.set_major_locator(ticker_locator)
		ax.yaxis.set_major_locator(ticker_locator)

	ax.set_xlabel("Core ID")
	if not yslim:
		ax.set_ylabel("Core ID")
	ax.xaxis.tick_top()
	ax.xaxis.set_label_position("top")

	if zoom:
		ax.set_xlim(zoom[0]-.5, zoom[1]+.5)
		ax.set_ylim(zoom[1]+.5, zoom[0]-.5)
	fig.tight_layout()
	if save: 
		plt.savefig(basepath / f"c2c_{run.name}{'_zoom' if zoom else ''}.pdf")
		plt.savefig(basepath / f"c2c_{run.name}{'_zoom' if zoom else ''}.png", transparent=True, dpi=300)
	else:    plt.show()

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

	runs = {}

	for f in list(filter(lambda x: x.suffix == ".csv", basepath_data.iterdir())):
		df = pd.read_csv(f, header=None)
		df = df.combine_first(df.T)
		name = f.stem.replace(".csv", "")

		r = Run(name=name, df=df)
		runs[r.name] = r

	save = True

	# Infrastructure Node
	df_amd = runs["infra2_c1"]
	plot_one(df_amd,
		ticker_locator=matplotlib.ticker.MultipleLocator(2),
		save=save, basepath=basepath_figures)

	plot_one(df_amd,
		ticker_locator=matplotlib.ticker.MultipleLocator(1),
		zoom=[12,19],
		save=save, basepath=basepath_figures)



	# Ampere Altra Node
	plot_one(runs["cn02_c1_2"],
		ticker_locator=matplotlib.ticker.MultipleLocator(4),
		save=save, basepath=basepath_figures, yslim=True)

	# AmpereOne Node
	plot_one(runs["cn07_c1"],
		ticker_locator=matplotlib.ticker.MultipleLocator(8),
		save=save, basepath=basepath_figures, yslim=True)

	# Seine Node
	plot_one(runs["cn09_c1"],
		ticker_locator=matplotlib.ticker.MultipleLocator(4),
		save=save, basepath=basepath_figures, yslim=True)

	## Example for custom measurement
	# df_example = runs["server1"].reorder()
	# plot_one(df_example,
	# 		 ticker_locator=matplotlib.ticker.MultipleLocator(2),
	# 		 save=save, basepath=basepath_figures)

if __name__ == "__main__": main()
