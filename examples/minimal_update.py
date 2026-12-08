# Copyright (C) 2026 Bob Kowalski — GPL-2.0 (see LICENSE at the repository root)

"""Minimal example: one Arche-Cell update step.

Uses reduced demo parameters (W=8, T=4) for readability; the paper's
reference configuration is W=64, T=8. Design-stage illustration only.
"""

import numpy as np

from arche_cell.core import ArcheCell, compute_xi


def main() -> None:
    cell = ArcheCell(
        W=8,
        T=4,
        lambda_=1.0,
        mu=1.0,
        nu=1.0,
        initial_state=np.array([1, 0, 1, 1, 0, 0, 1, 0], dtype=np.uint8),
    )
    # Per-bit valence targets from AI-2: Valence, and a binary event map.
    valence = np.array([0.8, -0.6, 0.4, 0.2, -0.9, 0.1, 0.7, -0.3])
    event_map = np.array([1, 0, 1, 0, 0, 1, 1, 0], dtype=np.uint8)
    cell.set_valence(valence)

    print("initial state:", cell.state.tolist(), " Xi =", compute_xi(cell.state))
    for tick in range(6):
        cell.step(event_map, tick)
        print(f"tick {tick}: state {cell.state.tolist()}  Xi = {compute_xi(cell.state)}")


if __name__ == "__main__":
    main()
