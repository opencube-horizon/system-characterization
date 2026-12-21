import json
import argparse

import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from pathlib import Path

from mpl_toolkits import axes_grid1

pd.options.display.width = 1920
pd.options.display.max_columns = 99

matplotlib.rc('font', **{
	'family' : 'sans',
	'size'   : 22})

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


def plot(df: pd.DataFrame, outpath: Path, label: str, 
	metric: str = "gbits_per_second", save: bool = False,
	mapping: str = {}, yrange: tuple[float,float] = None):
	df = df.replace(mapping)
	ct = pd.crosstab(index=df["server"], columns=df["client"],
					 values=df[metric], aggfunc="mean")
	df.info()
	ct_std = pd.crosstab(index=df["server"], columns=df["client"],
					 values=df[metric], aggfunc="std")

	fig, ax = plt.subplots(figsize=(12,12))
	fig: plt.Figure
	ax: plt.Axes

	if yrange is None:
		yrange = (ct.min(), ct.max())
	norm = matplotlib.colors.Normalize(vmin=yrange[0], vmax=yrange[1])
	im = ax.imshow(ct, norm=norm)
	ax.set_xticks(np.arange(len(ct.columns)), labels=ct.columns)
	ax.set_yticks(np.arange(len(ct.columns)), labels=ct.columns)

	def _format(input: float) -> str:
		if np.isnan(input): return ""
		rounded = round(input, 2)
		return str(rounded)

	textcolors = ["white", "black"]
	threshold = 0.5
	for i in range(len(ct.columns)):
		for j in range(len(ct.columns)):
			try:
				datum = ct.iloc[i,j]
				color = textcolors[int(im.norm(datum) > threshold)]
				ax.text(j,i, f"{_format(datum)}\n±{_format(ct_std.iloc[i,j])}",
					ha="center",va="center", color=color)
			except Exception as e: 
				print(e)
				pass
	cbar = add_colorbar(im)
	cbar.set_label("Throughput [Gbit/sec]")
	plt.rcParams['axes.titley'] = 1.075  # y is in axes-relative coordinates.
	
	ax.xaxis.tick_top()

	fig.tight_layout()

	if save:
		plt.savefig(outpath / f"iperf3_frontend_{label}.pdf")

	plt.close(fig)

def load(directory: Path) -> pd.DataFrame:
	data = []
	for file in filter(lambda x: x.suffix == ".json",
					  directory.iterdir()):
		file_parts = file.stem.split("_")
		with open(file, "r") as infile:
			content = json.load(infile)
			intervals = content["intervals"]
			data += [
				{**interval["sum"],
				 "server": file_parts[1],
				 "client": file_parts[2],
				 "rtt_mean": np.mean(list(map(lambda x: x["rtt"], interval["streams"])))
				 }
				for interval in intervals
				if not interval["sum"]["omitted"]
			]
	df = pd.DataFrame(data)
	df["gbits_per_second"] = df.bits_per_second / 1e9
	return df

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

	df_p3 = load(basepath_data / "measurements_iperf_cn01_26-11-16T1433")
	
	plot(df_p3, basepath_figures, label="rhea", save=save,
		yrange=(9.45,9.5),
		mapping={
			"cn01": "Ampere Altra","cn02": "Ampere Altra",
			"cn06": "AmpereOne", "cn07": "AmpereOne",
			"cn09": "Rhea1", "cn10": "Rhea1"
		}
		)

if __name__ == "__main__": main()