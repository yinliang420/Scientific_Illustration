"""Check the plotted data, including the first measurement in instrument exports."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest

import huitu


SAMPLES = Path(__file__).resolve().parents[1] / "examples" / "sample_data"


@pytest.mark.parametrize("name", ["rietveld", "bode", "band", "cohp"])
def test_sample_with_commented_header_keeps_all_points(name):
    path = SAMPLES / f"{name}.txt"
    values = np.loadtxt(path)
    fig, ax = getattr(huitu, f"plot_{name}")(path)
    try:
        x, y = ax.lines[0].get_data()
        if name == "cohp":
            x, y = y, x
        np.testing.assert_allclose(x, values[:, 0])
        np.testing.assert_allclose(y, values[:, 1])
        if name == "rietveld":
            np.testing.assert_allclose(
                fig.axes[1].lines[0].get_ydata(), values[:, 1] - values[:, 2]
            )
    finally:
        plt.close(fig)


@pytest.mark.parametrize("header", ["", "cycle,capacity,ce\n"])
def test_cycle_keeps_first_cycle_and_efficiency(tmp_path, header):
    path = tmp_path / "cycling.csv"
    path.write_text(header + "1,160,91\n2,158,98\n3,157,99\n", encoding="utf-8")
    fig, ax = huitu.plot_cycle(path)
    try:
        np.testing.assert_array_equal(ax.lines[0].get_xdata(), [1, 2, 3])
        np.testing.assert_array_equal(fig.axes[1].lines[0].get_ydata(), [91, 98, 99])
    finally:
        plt.close(fig)


@pytest.mark.parametrize("header", ["", "energy,total,Fe_d\n"])
def test_dos_keeps_first_energy_and_projection_labels(tmp_path, header):
    path = tmp_path / "dos.csv"
    path.write_text(header + "-1,2,0.1\n0,3,0.2\n1,1,0.3\n", encoding="utf-8")
    fig, ax = huitu.plot_dos(path)
    try:
        np.testing.assert_array_equal(ax.lines[0].get_xdata(), [-1, 0, 1])
        np.testing.assert_allclose(ax.lines[1].get_ydata(), [0.1, 0.2, 0.3])
        if header:
            assert ax.lines[1].get_label() == "Fe_d"
    finally:
        plt.close(fig)


def test_scatter_reads_headerless_error_bars(tmp_path):
    path = tmp_path / "scatter.csv"
    path.write_text("0,2,0.3\n1,3,0.2\n2,4,0.1\n", encoding="utf-8")
    fig, ax = huitu.plot_scatter(path)
    try:
        np.testing.assert_array_equal(ax.lines[0].get_xdata(), [0, 1, 2])
        np.testing.assert_allclose(ax.collections[0].get_segments()[0], [[0, 1.7], [0, 2.3]])
    finally:
        plt.close(fig)


def test_bet_reads_aligned_columns_and_desorption(tmp_path):
    path = tmp_path / "isotherm.txt"
    path.write_text(
        "P/P0  adsorption  desorption\n"
        "0.05    10   15\n0.10    13   16\n0.20    15   18\n",
        encoding="utf-8",
    )
    fig, (ax, _), _ = huitu.plot_bet(path)
    try:
        np.testing.assert_allclose(ax.lines[0].get_ydata(), [10, 13, 15])
        np.testing.assert_allclose(ax.lines[1].get_ydata(), [15, 16, 18])
    finally:
        plt.close(fig)


def test_rietveld_rejects_one_dimensional_input():
    with pytest.raises(ValueError, match="2theta, I_obs, I_calc"):
        huitu.plot_rietveld(np.array([10, 42, 41]))
