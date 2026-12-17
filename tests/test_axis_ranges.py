"""Regression tests for shared and operando axis ranges."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pytest

import huitu


def test_share_axes_preserves_reversed_x_union():
    fig, axes = plt.subplots(1, 2)
    try:
        axes[0].set_xlim(4000, 400)
        axes[1].set_xlim(3500, 500)

        huitu.share_axes(axes, which="x")

        for ax in axes:
            assert ax.get_xlim() == pytest.approx((4000, 400))
    finally:
        plt.close(fig)


def test_share_axes_preserves_reversed_y_union():
    fig, axes = plt.subplots(1, 2)
    try:
        axes[0].set_ylim(10, -2)
        axes[1].set_ylim(8, 0)

        huitu.share_axes(axes, which="y")

        for ax in axes:
            assert ax.get_ylim() == pytest.approx((10, -2))
    finally:
        plt.close(fig)


@pytest.mark.parametrize(
    "kwargs, expected",
    [
        ({"x": np.arange(3), "y": np.arange(4)}, "x must have length 4"),
        ({"x": np.arange(4), "y": np.arange(2)}, "y length 3"),
    ],
)
def test_operando_diffmap_rejects_coordinate_length_mismatch(kwargs, expected):
    with pytest.raises(ValueError, match=expected):
        huitu.plot_operando_diffmap(np.ones((3, 4)), **kwargs)


def test_operando_diffmap_accepts_matching_coordinate_lengths():
    fig, ax = huitu.plot_operando_diffmap(
        np.ones((3, 4)), x=np.arange(4), y=np.arange(3)
    )
    try:
        assert ax.get_xlim() == pytest.approx((0, 3))
        assert ax.get_ylim() == pytest.approx((0, 2))
    finally:
        plt.close(fig)
