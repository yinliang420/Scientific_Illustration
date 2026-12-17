"""Labels and non-numeric metadata from user-supplied tables."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

import huitu


@pytest.mark.parametrize("name", ["xrd", "raman", "ftir", "pl", "uvvis", "cv", "gcd", "eis"])
def test_multiple_curves_accept_dataframe_column_names(name):
    frame = pd.DataFrame({"A": [1, 2, 3], "B": [3, 1, 2]})
    curves = [(np.arange(1, 4), frame[col]) for col in frame.columns]
    fig, ax = getattr(huitu, f"plot_{name}")(curves, labels=frame.columns)
    try:
        assert [line.get_label() for line in ax.lines[:2]] == ["A", "B"]
    finally:
        plt.close(fig)


def test_single_label_is_not_split_into_characters():
    fig, ax = huitu.plot_xrd(([1, 2], [2, 3]), labels="Sample")
    try:
        assert ax.lines[0].get_label() == "Sample"
    finally:
        plt.close(fig)


def test_connected_scatter_keeps_curves_with_missing_labels():
    fig, ax = huitu.plot_connected_scatter(
        [[0, 1], [0, 1]], [[2, 3], [4, 5]], labels=["A"]
    )
    try:
        assert len(ax.lines) == 2
        np.testing.assert_array_equal(ax.lines[1].get_ydata(), [4, 5])
    finally:
        plt.close(fig)


@pytest.mark.parametrize("color_by", ["score", "sample"])
def test_parallel_handles_numeric_and_text_columns(color_by):
    frame = pd.DataFrame({
        "sample": pd.Series(["A", "B"], dtype="string"),
        "x": [1, 2], "y": [3, 4], "score": [0.5, 0.9],
    })
    fig, ax = huitu.plot_parallel(frame, color_by=color_by)
    try:
        assert not np.array_equal(ax.lines[0].get_color(), ax.lines[1].get_color())
        assert [t.get_text() for t in ax.get_xticklabels()][:2] == ["x", "y"]
    finally:
        plt.close(fig)


def test_parallel_numeric_default_color_scale():
    frame = pd.DataFrame({"x": [0, 1], "y": [2, 3], "score": [0, 1]})
    fig, ax = huitu.plot_parallel(frame, color_by="score")
    try:
        assert not np.array_equal(ax.lines[0].get_color(), ax.lines[1].get_color())
    finally:
        plt.close(fig)


def test_ridgeline_accepts_numpy_labels():
    fig, ax = huitu.plot_ridgeline([[1, 3, 4], [2, 3, 5]], labels=np.array(["A", "B"]))
    try:
        assert [tick.get_text() for tick in ax.get_yticklabels()] == ["A", "B"]
    finally:
        plt.close(fig)
