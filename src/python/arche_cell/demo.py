# Copyright (C) 2026 Bob Kowalski — GPL-2.0 (see LICENSE at the repository root)

"""Small demo: run a reduced Arche-Cell grid (8x8 cells, W=64, T=8).

Illustrates one tick per cell: a travelling wave of event activity plus a
per-bit valence field. Design-stage illustration only — no hardware or
closed-loop result is claimed.
"""

import numpy as np

from arche_cell.core import Grid, compute_xi


def main() -> None:
    rng = np.random.default_rng(42)
    grid = Grid(rows=8, cols=8, W=64, T=8, lambda_=1.0, mu=1.0, nu=1.0, seed=42)

    steps = 20
    print("Arche-Cell demo — 8x8 grid, W=64, T=8, r=1")
    print("Design-stage reference model; no hardware result is claimed.\n")
    for step in range(steps):
        # Event field: a travelling wave of activity plus sparse noise.
        event_field = (rng.random((8, 8, 64)) < 0.05).astype(np.uint8)
        wave_col = step % 8
        event_field[:, wave_col, :] = (
            rng.random((8, 64)) < 0.4
        ).astype(np.uint8)
        # Valence field: per-bit targets with a smooth spatial pattern.
        phase = np.linspace(0, 2 * np.pi, 64, endpoint=False)
        base = 0.5 * np.sin(phase + 0.3 * step)
        valence_field = np.clip(
            base[None, None, :]
            + 0.1 * rng.standard_normal((8, 8, 64)),
            -1.0,
            0.999,
        )

        states = grid.step(valence_field, event_field)
        pop = int(np.count_nonzero(states))
        mean_xi = float(np.mean([compute_xi(states[i, j]) for i in range(8) for j in range(8)]))
        mean_sda = float(np.mean(event_field))
        print(
            f"step {step:2d}  active bits: {pop:5d}  mean Xi: {mean_xi:5.2f}  "
            f"mean SDA: {mean_sda:.3f}"
        )

    print("\nDone. Final total active bits:", int(np.count_nonzero(grid.states)))


if __name__ == "__main__":
    main()
