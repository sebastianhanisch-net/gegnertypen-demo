"""Gemeinsame Fixtures: die Mini-Instanz von Hand und die vorgerechneten Daten."""

import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

import gtp_experiments as X  # noqa: E402


@pytest.fixture
def mini():
    """Drei Linien, ein Team: Sorte 1 gewinnt 10, 10, 0 Euro, Sorte 2 gewinnt 0, 10, 10 (umgekehrte Reihenfolge)."""
    return [np.array([10.0, 10.0, 0.0]), np.array([0.0, 10.0, 10.0])]


@pytest.fixture(scope="session")
def daten():
    d = X.lade_beispiel()
    assert d is not None, "python tools/make_data.py ausführen"
    return d


@pytest.fixture(scope="session")
def faelle():
    d = X.lade_faelle()
    assert d is not None
    return d


@pytest.fixture(scope="session")
def reihenfolgen():
    d = X.lade_reihenfolgen()
    assert d is not None
    return d
