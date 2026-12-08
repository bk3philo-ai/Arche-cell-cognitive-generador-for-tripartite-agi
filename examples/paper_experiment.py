# Copyright (C) 2026 Bob Kowalski — GPL-2.0 (see LICENSE at the repository root)

"""Small experiment: per-tick non-decrease of the objective.

Runs a 4x4 grid for 25 steps and checks, for each cell and each tick,
that the selected state does not lower the objective held fixed during
that tick's selection: F^(t)(s^(t+1)) >= F^(t)(s^(t)).

This is an illustration of the self-loop property only. It is not a
paper result and says nothing about monotonicity across ticks,
convergence, task success, or hardware behaviour.
"""

import numpy as np

from arche_cell.core import Grid


def main() -> None:
    rng = np.random.default_rng(7)
    grid = Grid(rows=4, cols=4, W=64, T=8, lambda_=1.0, mu=1.0, nu=1.0, seed=7)

    violations = 0
    checks = 0
    for step in range(25):
        # Random per-bit valence field and event field.
        valence_field = rng.uniform(-1.0, 1.0, size=(4, 4, 64))
        event_field = (rng.random((4, 4, 64)) < 0.1).astype(np.uint8)

        # Snapshot the inputs of this tick for the per-tick check.
        # Grid.step() calls set_valence() first, which resets the gain to
        # G_MAX, so the effective valence used by this tick is computed
        # from the incoming valence field with g = G_MAX / 2^32.
        pre_states = grid.states.copy()
        pre_buffers = [
            [s.copy() for s in cell.buffer] for row in grid.cells for cell in row
        ]
        g_max = (2**32 - 1) / float(2**32)
        pre_valence_hat = [
            0.5 * (1.0 + g_max * valence_field[i, j])
            for i in range(4)
            for j in range(4)
        ]

        grid.step(valence_field, event_field)

        # Check the fixed-tick property cell by cell.
        idx = 0
        for i in range(4):
            for j in range(4):
                cell = grid.cells[i][j]
                f_before = cell.objective(
                    pre_states[i, j], pre_buffers[idx], pre_valence_hat[idx],
                    event_field[i, j],
                )
                f_after = cell.objective(
                    cell.state, pre_buffers[idx], pre_valence_hat[idx],
                    event_field[i, j],
                )
                checks += 1
                if f_after < f_before - 1e-12:
                    violations += 1
                idx += 1

        total_active = int(np.count_nonzero(grid.states))
        print(f"step {step:2d}  total active bits: {total_active}")

    print(f"\nPer-tick non-decrease checks: {checks - violations}/{checks} passed")
    if violations:
        print(f"WARNING: {violations} violations of the fixed-tick property")
    else:
        print("Self-loop property held for every cell and tick.")


if __name__ == "__main__":
    main()
