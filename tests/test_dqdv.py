"""Regression tests for dQ/dV input normalisation."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from huitu import plot_dqdv


def _three_column_data(n: int = 9):
    voltage = np.linspace(2.5, 4.1, n)
    charge = 2.0 * voltage + 1.0
    discharge = -voltage + 5.0
    return voltage, charge, discharge


@pytest.mark.parametrize("form", ["tuple", "array", "dataframe", "path"])
def test_three_column_input_plots_charge_and_discharge(tmp_path, form):
    """A documented V/Qcharge/Qdischarge table must produce two traces."""
    voltage, charge, discharge = _three_column_data()
    if form == "tuple":
        data = (voltage, charge, discharge)
    elif form == "array":
        data = np.column_stack([voltage, charge, discharge])
    elif form == "dataframe":
        data = pd.DataFrame(
            {"V": voltage, "Q_charge": charge, "Q_discharge": discharge}
        )
    else:
        data = tmp_path / "gcd.tsv"
        rows = ["V\tQ_charge\tQ_discharge"]
        rows.extend(
            f"{v:.8g}\t{q_c:.8g}\t{q_d:.8g}"
            for v, q_c, q_d in zip(voltage, charge, discharge)
        )
        data.write_text("\n".join(rows) + "\n", encoding="utf-8")

    fig, ax = plot_dqdv(data, smooth=None, show_zero=False)
    try:
        assert len(ax.lines) == 2
        assert np.allclose(ax.lines[0].get_ydata(), 2.0)
        assert np.allclose(ax.lines[1].get_ydata(), -1.0)
        assert all(len(line.get_xdata()) == len(voltage) - 1 for line in ax.lines)
    finally:
        plt.close(fig)


def test_two_column_input_remains_one_trace():
    voltage, charge, _ = _three_column_data()
    fig, ax = plot_dqdv((voltage, charge), smooth=None, show_zero=False)
    try:
        assert len(ax.lines) == 1
        assert np.allclose(ax.lines[0].get_ydata(), 2.0)
    finally:
        plt.close(fig)


def test_list_of_cycles_is_flattened_and_labels_are_preserved():
    voltage, charge, discharge = _three_column_data()
    fig, ax = plot_dqdv(
        [(voltage, charge), (voltage, discharge)],
        labels=["charge", "discharge"],
        smooth=None,
        show_zero=False,
    )
    try:
        assert len(ax.lines) == 2
        assert [line.get_label() for line in ax.lines] == ["charge", "discharge"]
    finally:
        plt.close(fig)


def test_list_of_three_column_tables_keeps_both_channels():
    voltage, charge, discharge = _three_column_data()
    table = np.column_stack([voltage, charge, discharge])
    fig, ax = plot_dqdv(
        [table, table],
        labels=["cycle 1 charge", "cycle 1 discharge", "cycle 2 charge", "cycle 2 discharge"],
        smooth=None,
        show_zero=False,
    )
    try:
        assert len(ax.lines) == 4
        assert [line.get_label() for line in ax.lines] == [
            "cycle 1 charge",
            "cycle 1 discharge",
            "cycle 2 charge",
            "cycle 2 discharge",
        ]
    finally:
        plt.close(fig)
