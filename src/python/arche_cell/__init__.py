# Copyright (C) 2026 Bob Kowalski — GPL-2.0 (see LICENSE at the repository root)

"""Arche-Cell reference implementation (design-stage, November 2026 paper)."""

from .core import ArcheCell, Grid, compute_xi, hamming

__all__ = ["ArcheCell", "Grid", "compute_xi", "hamming"]
__version__ = "0.2.0"
