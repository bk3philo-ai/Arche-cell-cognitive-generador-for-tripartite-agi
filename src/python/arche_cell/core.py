# Copyright (C) 2026 Bob Kowalski — GPL-2.0 (see LICENSE at the repository root)

"""Core Arche-Cell primitives.

Implements the formal definitions of Section 2 of the revised paper
(Kowalski, 2026, SSRN abstract 7212581) in floating-point arithmetic,
with O(1) incremental candidate-score updates via column counters
(Section 6.3).

Reference model (per cell i, per tick t):
  state s in {0,1}^W, W = 64, temporal buffer of T = 8 states
  valence: per-bit target vector V in [-1, 1)^W (AI-2: Valence)
  gain g in [0, 1): Q0.32 integer recurrence, K = 21 (Section 2.4)
  event map E in {0,1}^W (sensor front-end)
  objective F(s') = Xi(s')/W + lambda*Gamma(s', M) + mu*Theta(s', Vhat)
                    + nu*Psi(s', E)
  Vhat_k = (1/2)(1 + g*V_k)
  admissible set: Hamming ball of radius 1 (self + W single-bit flips)
  tie-break: retain self if it is a maximiser, otherwise the maximising
    flip with the smallest rotating priority index (r(k) - t) mod W,
    with r(k) = k in the reference chain order.

This is a design-stage reference model. It is not an RTL model and no
hardware performance is claimed for it.
"""

from typing import List, Optional

import numpy as np

# Gain representation (paper Section 2.4): Q0.32, K = 21.
K_DECAY = 21
G_MAX = (1 << 32) - 1

# Tolerance for treating two floating-point scores as tied. The paper's
# exact integer formulation has exact ties; float rounding needs a small
# tolerance to reproduce the self-retention rule.
_TIE_EPS = 1e-12


def hamming(a: np.ndarray, b: np.ndarray) -> int:
    """Hamming distance between two binary vectors."""
    return int(np.count_nonzero(a != b))


def compute_xi(state: np.ndarray) -> int:
    """Transition density Xi = popcount(s XOR rotate_right(s, 1))."""
    rotated = np.roll(state, 1)
    return int(np.count_nonzero(state != rotated))


def xi_delta_after_flip(state: np.ndarray, k: int) -> int:
    """Change in Xi after flipping bit k. In {-2, 0, 2} (Section 2.2).

    Only the three-bit neighbourhood of k matters: the transitions
    (k-1, k) and (k, k+1) modulo W.
    """
    W = state.shape[0]
    a = state[(k - 1) % W]
    b = state[k]
    c = state[(k + 1) % W]
    before = int(a != b) + int(b != c)
    after = int(a != (1 - b)) + int((1 - b) != c)
    return int(after - before)


class ArcheCell:
    """One Arche-Cell.

    Parameters
    ----------
    W : int
        State width in bits (paper: 64).
    T : int
        Temporal buffer depth (paper: 8).
    lambda_ : float
        Weight of the temporal similarity term Gamma (demo choice).
    mu : float
        Weight of the valence alignment term Theta (demo choice).
    nu : float
        Weight of the sensor fidelity term Psi (demo choice).
    initial_state : array_like, optional
        Initial W-bit state. Random if omitted.
    seed : int, optional
        Random seed for the initial state.
    """

    def __init__(
        self,
        W: int = 64,
        T: int = 8,
        lambda_: float = 1.0,
        mu: float = 1.0,
        nu: float = 1.0,
        initial_state: Optional[np.ndarray] = None,
        seed: Optional[int] = None,
    ) -> None:
        self.W = int(W)
        self.T = int(T)
        self.lambda_ = float(lambda_)
        self.mu = float(mu)
        self.nu = float(nu)

        rng = np.random.default_rng(seed)
        if initial_state is None:
            self.state = rng.integers(0, 2, size=self.W).astype(np.uint8)
        else:
            self.state = np.asarray(initial_state, dtype=np.uint8).copy()
            assert self.state.shape == (self.W,)

        # Temporal buffer: last T states, newest last. Initially filled
        # with copies of the initial state.
        self.buffer: List[np.ndarray] = [
            self.state.copy() for _ in range(self.T)
        ]
        self.col_counts = np.zeros(self.W, dtype=np.int64)
        self._rebuild_column_counters()

        # Valence: per-bit target vector V in [-1, 1), plus a scalar
        # Q0.32 gain G. A scalar valence is NOT a valid substitute:
        # it would cancel in the argmax.
        self.valence = np.zeros(self.W, dtype=np.float64)
        self.gain = G_MAX

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _rebuild_column_counters(self) -> None:
        self.col_counts = np.zeros(self.W, dtype=np.int64)
        for s in self.buffer:
            self.col_counts += s.astype(np.int64)

    @property
    def gain_float(self) -> float:
        """Scalar gain g = G / 2^32 in [0, 1)."""
        return self.gain / float(1 << 32)

    def effective_valence(self) -> np.ndarray:
        """Effective per-bit target Vhat_k = (1/2)(1 + g*V_k)."""
        return 0.5 * (1.0 + self.gain_float * self.valence)

    # ------------------------------------------------------------------
    # Valence input and decay (paper Section 2.4)
    # ------------------------------------------------------------------
    def set_valence(self, v: np.ndarray) -> None:
        """Write a new per-bit valence vector from AI-2: Valence.

        Resets the gain to G_max. Values must lie in [-1, 1).
        """
        v = np.asarray(v, dtype=np.float64)
        assert v.shape == (self.W,), f"valence must have shape ({self.W},)"
        assert np.all((v >= -1.0) & (v < 1.0)), "valence must lie in [-1, 1)"
        self.valence = v.copy()
        self.gain = G_MAX

    def decay_gain(self) -> None:
        """One step of the integer gain recurrence.

        G <- G - floor(G / 2^K) while G >= 2^K, else 0. Applied once per
        tick by step(). Nominal time constant 2^K * T_cell (~20.97 ms
        for K = 21, T_cell = 10 ns); exact zero after 17,199,980 updates.
        """
        if self.gain >= (1 << K_DECAY):
            self.gain -= self.gain >> K_DECAY
        else:
            self.gain = 0

    # ------------------------------------------------------------------
    # Objective (direct evaluation, for validation and reporting)
    # ------------------------------------------------------------------
    def objective(
        self,
        state: np.ndarray,
        buffer: List[np.ndarray],
        valence_hat: np.ndarray,
        event_map: np.ndarray,
    ) -> float:
        """F(s') = Xi/W + lambda*Gamma + mu*Theta + nu*Psi (paper Eq. 2.3)."""
        W = self.W
        xi = compute_xi(state) / W
        gamma = 1.0 - sum(hamming(state, s) for s in buffer) / (self.T * W)
        theta = 1.0 - float(
            np.mean(np.abs(state.astype(np.float64) - valence_hat))
        )
        psi = 1.0 - hamming(state, event_map) / W
        return xi + self.lambda_ * gamma + self.mu * theta + self.nu * psi

    # ------------------------------------------------------------------
    # Incremental candidate deltas (paper Section 6.3) — O(1) each
    # ------------------------------------------------------------------
    def candidate_delta(
        self, k: int, valence_hat: np.ndarray, event_map: np.ndarray
    ) -> float:
        """Delta F for flipping bit k, from the current state.

        dXi_k in {-2, 0, 2} (three-bit neighbourhood);
        dGamma_k = (1 - 2*s_k)*(2*c_k - T) / (T*W) (column counter);
        dTheta_k = (1 - 2*s_k)*(2*Vhat_k - 1) / W;
        dPsi_k   = (2*1(s_k != E_k) - 1) / W.
        """
        W = self.W
        s_k = int(self.state[k])
        d_xi = xi_delta_after_flip(self.state, k) / W
        d_gamma = (
            (1 - 2 * s_k)
            * (2 * int(self.col_counts[k]) - self.T)
            / (self.T * W)
        )
        d_theta = (1 - 2 * s_k) * (2.0 * valence_hat[k] - 1.0) / W
        d_psi = (2 * int(s_k != int(event_map[k])) - 1) / W
        return d_xi + self.lambda_ * d_gamma + self.mu * d_theta + self.nu * d_psi

    # ------------------------------------------------------------------
    # Per-tick update (paper Section 2.3)
    # ------------------------------------------------------------------
    def step(self, event_map: np.ndarray, tick: int) -> np.ndarray:
        """One tick: select the best candidate in the Hamming ball.

        Tie-break: retain the current state if it is among the maximisers;
        otherwise take the maximising single-bit flip with the smallest
        rotating priority index (r(k) - tick) mod W, r(k) = k here.

        The self-loop gives non-decrease of the current tick's objective
        only; it does not establish monotonicity across ticks, convergence
        or task success.
        """
        event_map = np.asarray(event_map, dtype=np.uint8)
        assert event_map.shape == (self.W,)
        valence_hat = self.effective_valence()

        f_self = self.objective(self.state, self.buffer, valence_hat, event_map)
        deltas = np.array(
            [self.candidate_delta(k, valence_hat, event_map) for k in range(self.W)]
        )
        scores = f_self + np.concatenate(([0.0], deltas))
        best = float(np.max(scores))

        if scores[0] >= best - _TIE_EPS:
            # Self-retention: the current state is a maximiser.
            chosen = -1
        else:
            maximisers = [k for k in range(self.W) if scores[k + 1] >= best - _TIE_EPS]
            chosen = min(maximisers, key=lambda k: (k - tick) % self.W)

        if chosen >= 0:
            self.state[chosen] ^= 1

        # Advance the temporal buffer and column counters.
        outgoing = self.buffer.pop(0)
        self.col_counts -= outgoing.astype(np.int64)
        self.buffer.append(self.state.copy())
        self.col_counts += self.state.astype(np.int64)

        # One gain-decay update per tick.
        self.decay_gain()
        return self.state.copy()


class Grid:
    """Rectangular grid of independent Arche-Cells.

    There is no lateral coupling: each cell reads only its own buffer,
    valence vector and event map. Neighbour buffers do not exist.
    """

    def __init__(
        self,
        rows: int = 8,
        cols: int = 8,
        W: int = 64,
        T: int = 8,
        lambda_: float = 1.0,
        mu: float = 1.0,
        nu: float = 1.0,
        seed: Optional[int] = None,
    ) -> None:
        self.rows = rows
        self.cols = cols
        self.W = W
        self.T = T
        self.tick = 0
        rng = np.random.default_rng(seed)
        self.cells = [
            [
                ArcheCell(
                    W=W,
                    T=T,
                    lambda_=lambda_,
                    mu=mu,
                    nu=nu,
                    seed=int(rng.integers(0, 2**31)),
                )
                for _ in range(cols)
            ]
            for _ in range(rows)
        ]

    def step(self, valence_field: np.ndarray, event_field: np.ndarray) -> np.ndarray:
        """Advance every cell one tick.

        valence_field: (rows, cols, W) per-bit targets in [-1, 1).
        event_field:   (rows, cols, W) binary event maps.
        """
        valence_field = np.asarray(valence_field, dtype=np.float64)
        event_field = np.asarray(event_field, dtype=np.uint8)
        assert valence_field.shape == (self.rows, self.cols, self.W)
        assert event_field.shape == (self.rows, self.cols, self.W)
        for i in range(self.rows):
            for j in range(self.cols):
                cell = self.cells[i][j]
                cell.set_valence(valence_field[i, j])
                cell.step(event_field[i, j], self.tick)
        self.tick += 1
        return self.states

    @property
    def states(self) -> np.ndarray:
        """Current grid state, shape (rows, cols, W)."""
        return np.stack(
            [np.stack([cell.state for cell in row]) for row in self.cells]
        )
