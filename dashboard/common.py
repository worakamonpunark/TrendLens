"""Shared helpers for the TrendLens dashboard.

The dashboard reads only the result tables that the notebook saved in outputs/analysis/
(cell 7.7 for the sentiment part). It does not need PostgreSQL, so it runs on any computer
that has the TrendLens folder.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _output_dir() -> Path:
    """outputs/ folder: TRENDLENS_OUTPUT_DIR if set, otherwise the one in config.py, otherwise ROOT/outputs."""
    env = os.getenv("TRENDLENS_OUTPUT_DIR")
    if env:
        return Path(env)
    try:
        sys.path.insert(0, str(ROOT))
        import config as cfg  # the project's settings file

        return Path(cfg.OUTPUT_DIR)
    except Exception:
        return ROOT / "outputs"


OUTPUT_DIR = _output_dir()
ANALYSIS_DIR = OUTPUT_DIR / "analysis"

_cache: dict[str, tuple[float, pd.DataFrame]] = {}
USED: set[str] = set()      # tables the pages asked for (shown on the status page)
MISSING: set[str] = set()   # tables that were asked for but are not in outputs/analysis


def load(name: str) -> pd.DataFrame:
    """Read outputs/analysis/<name>.csv (cached until the file changes). A missing file gives an empty table."""
    USED.add(name)
    path = ANALYSIS_DIR / f"{name}.csv"
    if not path.exists():
        MISSING.add(name)
        return pd.DataFrame()
    MISSING.discard(name)
    mtime = path.stat().st_mtime
    hit = _cache.get(name)
    if hit and hit[0] == mtime:
        return hit[1].copy()
    df = pd.read_csv(path)
    _cache[name] = (mtime, df)
    return df.copy()


def bullets(text) -> list[str]:
    """The AI tables store lists as 'a | b | c'; split them for display."""
    if not isinstance(text, str) or not text.strip():
        return []
    return [part.strip() for part in text.split(" | ") if part.strip()]


def fmt_signed(x, digits: int = 3) -> str:
    return f"{x:+.{digits}f}"


def pct(x, digits: int = 0) -> str:
    return f"{x * 100:.{digits}f}%"
