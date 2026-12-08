# Arche-Cell

Hardware-bound reactive component for tripartite cognitive architectures.

This repository contains the formal specification, reference Python simulation, hardware-oriented pseudocode, and open problems of the Arche-Cell: a local, memoryful, discrete-state reactive primitive designed for ultra-low-latency, ultra-low-power reactive control on FPGA.

The Arche-Cell is a per-tick, per-cell instantiation of the Arche Selector operator (Kowalski, 2026). It is not a general-purpose cognitive system. It is the low-level reactive layer (AI-1) of a tripartite architecture: AI-2: Valence supplies a per-bit target vector, and AI-3: Arbiter sets goals and arbitrates commands.

## Status

Design-stage evidence only. The paper was revised in November 2026 (32 pages):

- Kowalski, B. (2026). *The Arche-Cell: A Hardware-Bound Reactive Component for Tripartite Cognitive Architectures.* SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7212581

The Arche-Cell has **not** been implemented or tested in hardware or in closed loop. The quantitative results in the paper are analytical derivations and computer simulations. Adaptive valence modulation is a testable hypothesis, not an established result. All claims are falsifiable.

## Key properties

- State width `W = 64` bits; temporal buffer `T = 8` states
- Hamming search radius `r = 1` (65 candidates per cell per tick)
- Objective with four terms, all normalised to [0,1): transition density `Ξ`, temporal similarity `Γ`, valence alignment `Θ`, sensor fidelity `Ψ`
- Incremental candidate-score update in O(1) per candidate (column counters over the temporal buffer)
- Exact integer formulation of the candidate score (signed 62-bit accumulator in the recommended C=16, B=16 profile)
- Valence decay on a single Q0.32 gain per cell (K = 21; nominal time constant ≈ 20.97 ms at a 10 ns tick)
- Deterministic tie-breaking: self-retention first, then rotating priority
- No lateral coupling between cells: each cell reads only its own buffer, valence vector and event map

## Repository layout

```
arche-cell/
├── paper/                  # Paper (PDF)
├── src/
│   ├── python/             # Reference simulation
│   └── pseudocode/         # Language-agnostic algorithms
├── hardware/
│   ├── verilog/            # RTL sketches
│   └── constraints/        # Timing / resource notes
├── examples/               # Minimal runnable demos
├── benchmarks/             # Proposed evaluation protocol
├── open_problems/          # Explicit open questions
├── docs/                   # Additional notes
├── LICENSE
├── CITATION.cff
└── README.md
```

## Quick start (simulation)

```bash
cd src/python
python -m arche_cell.demo
```

Requirements: Python >= 3.10, numpy.

## Formal core (summary)

Each cell is the structure

```
C_i = ⟨s_i, M_i(t), L, Π, Ξ, Γ, Θ, Ψ⟩
```

- `s_i ∈ {0,1}^W`
- `L(s)` = Hamming ball of radius 1 around `s` (includes self)
- Objective:

```
F^(t)(s') = Ξ(s')/W + λ_i(t)·Γ(s', M_i(t)) + μ·Θ(s', V_i(t)) + ν·Ψ(s', E_i(t))
```

where `Θ(s', V) = 1 − (1/W)·Σ_k |s'_k − V̂_k|`, `V̂_k = (1/2)·(1 + g·V_k)`, and `Ψ(s', E) = 1 − d_H(s', E)/W`.

- Update:

```
s_i^(t+1) = τ_t( arg max_{s' ∈ L(s_i^(t))} F^(t)(s') )
```

where `τ_t` retains the current state if it is among the maximisers, and otherwise picks the maximising single-bit flip with the smallest rotating priority index `(r(k) − t) mod W`.

All terms are normalised to [0,1]. The self-loop gives non-decrease of the current tick's objective only; it does not establish monotonicity across ticks, convergence, or task success.

## Hardware target (reference specification, paper Section 9)

- Tick: 10 ns (100 MHz reference; not measured on a target implementation)
- Grid: 64 × 64 = 4096 cells; each cell serves an 8 × 8 patch of a 512 × 512 sensor
- Evaluations per tick: 266 240 (if fully parallel)
- Memory capacity: approximately 5.9 Mbit for the listed state-related structures
- Candidate evaluations, resource use, latency and power are determined only by synthesis and measurement — no figures are claimed here
- End-to-end latency is dominated by the event window (5–10 ms initial calibration range); the 640 ns figure in the paper is a lower bound on the time for 64 single-bit transitions, not a latency target

## Citation

If you use this software, the pseudocode, the formal specification or any part of this repository, please cite its creator:

```
Kowalski, B. (2026). The Arche-Cell: A Hardware-Bound Reactive Component for Tripartite Cognitive Architectures. SSRN. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7212581
```

Also cite this repository (see `CITATION.cff`).

Note on attribution: the GNU GPL version 2 requires that copyright notices be preserved in every copy and derivative work. It does not legally require academic citation. The citation above is a request from the author, not a condition of the license. Keeping the copyright notice intact is what the license requires — and it keeps the author's name attached to the work.

## License

GNU General Public License version 2 (GPL-2.0) — the same license as the Linux kernel. See `LICENSE`.

Copyright (C) 2026 Bob Kowalski.

## What changed in the November 2026 revision

- Decoder-state separation: the same stored grid state can feed multiple decoders.
- Adaptive valence modulation framed as a testable hypothesis (Appendix D), with AI-3 Stop/Counteract as architectural proposals.
- Exact integer formulation of the candidate score and derived accumulator widths (Appendix A).
- Sensor Dynamic Activity (SDA) replaces the misleading "Sensor Dynamic Variance" label.
- Benchmark redesigned as a preregistered 2×2 factorial (reactive layer × valence source) for reflexive looming avoidance, with feedforward and recurrent neural baselines (Section 10).
- Objective corrected to four terms; incremental updates are O(1) per candidate.

## Open problems

See `open_problems/` and Section 11 of the paper. Contributions that close any of them are welcome.
