"""Numeric instrument exports with an optional text header."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Tuple, Union

import numpy as np
import pandas as pd

PathLike = Union[str, Path]


def _read_numeric_table(
    path: PathLike, *, min_columns: int = 2, max_columns: int | None = None
) -> pd.DataFrame:
    """Read a numeric table, retaining column names and every measurement."""
    p = Path(path)
    try:
        text = p.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{p}: expected a UTF-8 text table") from exc

    lines = [
        line.partition("#")[0] for line in text.splitlines()
        if line.strip() and not line.lstrip().startswith(("#", "%"))
    ]
    required = "two" if min_columns == 2 else str(min_columns)
    if not lines:
        raise ValueError(f"{p}: need at least {required} numeric columns")

    # Sniffing arbitrary delimiters can split decimals or turn aligned
    # spaces into empty columns. Keep explicit CSV and TSV fields intact.
    sep = next((s for s in ("\t", ";", ",") if s in lines[0]), r"\s+")
    try:
        raw = pd.read_csv(
            io.StringIO("\n".join(lines)), sep=sep, header=None, skipinitialspace=True,
        )
    except pd.errors.ParserError as exc:
        raise ValueError(f"{p}: inconsistent table format: {exc}") from exc

    raw = raw.iloc[:, :max_columns]
    if raw.shape[1] < min_columns:
        raise ValueError(f"{p}: need at least {required} numeric columns")

    values = raw.apply(pd.to_numeric, errors="coerce")
    # A partially numeric first row is data, even when a value is invalid.
    if values.iloc[0].isna().all() and raw.iloc[0].notna().all():
        values = values.iloc[1:].reset_index(drop=True)
        values.columns = [str(name).strip() for name in raw.iloc[0]]
    if values.empty:
        raise ValueError(f"{p}: need at least {required} numeric columns and one data row")

    values = values.astype(float)
    invalid = ~np.isfinite(values.to_numpy())
    if invalid.any():
        row, col = np.unravel_index(invalid.argmax(), invalid.shape)
        raise ValueError(
            f"{p}: expected a finite number at data row {row + 1}, column {col + 1}"
        )
    return values


def read_xy(path: PathLike) -> Tuple[np.ndarray, np.ndarray]:
    """Read the first two columns as finite numeric arrays in file order.

    UTF-8 text files may use commas, semicolons, tabs or whitespace, with
    one optional text header. Lines starting with ``#`` or ``%`` are comments.
    A missing or invalid measurement raises ValueError with its location.
    """
    table = _read_numeric_table(path, max_columns=2)
    return table.iloc[:, 0].to_numpy(), table.iloc[:, 1].to_numpy()
