"""Post-hoc axis-sharing helper."""

from __future__ import annotations

import math

import numpy as np


def _union_limits(limits):
    """Return the numeric union while preserving the first axis direction."""
    low = min(min(limit) for limit in limits)
    high = max(max(limit) for limit in limits)
    if limits[0][0] > limits[0][1]:
        return high, low
    return low, high


def share_axes(axes, which: str = "x"):
    """Link limits on an existing axes grid and hide inner tick labels.

    Parameters
    ----------
    axes
        Array of axes (as returned by ``make_subplots``) or any iterable.
    which
        ``'x'``, ``'y'``, or ``'both'``.
    """
    if which not in ("x", "y", "both"):
        raise ValueError("which must be 'x', 'y', or 'both'")

    flat = np.asarray(axes).ravel() if hasattr(axes, "ravel") else list(axes)
    flat = list(flat)
    if not flat:
        return axes

    ref = flat[0]
    if which in ("x", "both"):
        xlims = [a.get_xlim() for a in flat]
        lo, hi = _union_limits(xlims)
        for a in flat:
            a.set_xlim(lo, hi)
            if a is ref:
                continue
            a.sharex(ref)
    if which in ("y", "both"):
        ylims = [a.get_ylim() for a in flat]
        lo, hi = _union_limits(ylims)
        for a in flat:
            a.set_ylim(lo, hi)
            if a is ref:
                continue
            a.sharey(ref)

    arr = np.asarray(axes)
    if arr.ndim == 2:
        nrows, ncols = arr.shape
        for i in range(nrows):
            for j in range(ncols):
                a = arr[i, j]
                if which in ("x", "both") and i < nrows - 1:
                    a.tick_params(labelbottom=False)
                if which in ("y", "both") and j > 0:
                    a.tick_params(labelleft=False)
    elif arr.ndim == 1 and arr.size > 1:
        # Detect row (same y0) vs column layout via axes positions. Use
        # math.isclose so floating-point reflow under constrained_layout
        # doesn't push us into the column branch by accident.
        same_row = math.isclose(
            arr[0].get_position().y0,
            arr[-1].get_position().y0,
            abs_tol=1e-6,
        )
        n = arr.size
        for k in range(n):
            a = arr[k]
            if same_row:
                if which in ("y", "both") and k > 0:
                    a.tick_params(labelleft=False)
            else:
                if which in ("x", "both") and k < n - 1:
                    a.tick_params(labelbottom=False)
    return axes
