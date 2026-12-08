# Hardware constraints and resource notes

Reference specification (paper Section 9). Nothing here is a measured
result: candidate evaluations, resource use, latency and power are
determined only by synthesis and measurement.

| Resource / Parameter       | Reference specification |
|----------------------------|--------------------------|
| Clock frequency            | 100 MHz reference (10 ns tick; not measured) |
| Grid size                  | 64 × 64 = 4096 cells |
| State width & buffer       | W = 64 bits, T = 8 states |
| Search radius              | r = 1 (65 candidates/cell) |
| Total evaluations / tick   | 266 240 (if fully parallel) |
| Memory capacity            | Approximately 5.9 Mbit for the listed state-related structures |
| Score arithmetic           | Exact integer numerator S62 in the recommended C = 16, B = 16 profile |
| Valence decay              | One Q0.32 gain per cell; K = 21 reference; integer recurrence with explicit zero threshold |
| Similarity update          | Incremental O(1) per candidate (column counters) |
| Ξ computation              | O(1) per candidate from the circular three-bit neighbourhood; full popcount only for initialisation or verification |
| Event window               | 5–10 ms initial calibration range (not an established optimum) |
| End-to-end latency         | Dominated by the event window; the 640 ns figure in the paper is a lower bound on the time for 64 single-bit transitions, not a latency target |

## Combinatorial wall

For r = 3 the candidate set size is 43 745 per cell.
With 4096 cells this yields ~1.79 × 10^8 evaluations per tick – infeasible on mid-range FPGAs.

Restriction to r = 1 reduces the set to 65 candidates and makes the design practical.

## Abstract per-tick cost (paper Section 5)

Under the paper's abstract operation-count convention, each column-counter
update, candidate score and comparison costs κ, giving 192κ per cell per
tick. This is an abstract estimate, not an exact hardware-operation count
or a demonstrated lower bound.

## Open synthesis tasks

- Full place-and-route on a mid-range Xilinx / Intel / Lattice device
- Accurate dynamic power measurement under the looming-avoidance benchmark
- Comparison against a quantised neural policy (feedforward and recurrent baselines) on the same fabric
