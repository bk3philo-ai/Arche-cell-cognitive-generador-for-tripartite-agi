# Open Problems

Copied from Section 11 of the revised paper (November 2026).
Each item is intentionally left open; closing any of them is a valuable contribution.

| ID | Statement | Status |
|----|-----------|--------|
| 1  | Formal and empirical sufficiency of Ξ for visual reflex tasks | Open |
| 2  | Derivation and calibration of SDA_thr | Open, empirical |
| 3  | Convergence under time-varying or time-Lipschitz valence | Open |
| 4  | Incremental updates for search radius r > 1 | Open |
| 5  | Scaling laws relating grid size to physical task complexity | Open |
| 6  | FPGA synthesis, resource use, memory bandwidth, multiplexing, power and clock-gating policy | Open, empirical |
| 7  | Optimal decay constant and buffer depth under varying dynamics | Open, empirical |
| 8  | Attractor-basin characterisation under time-varying valence | Open |
| 9  | Convergence bounds under asynchronous valence updates | Open |
| 10 | Lateral coupling between cells and its effect on selector guarantees, including edges that cross patch boundaries and are invisible to Ξ | Open |
| 11 | Event-to-bit encoding, including window length, polarity and multiplicity | Open, empirical |
| 12 | Application-specific decoder D from grid state to actuator commands | Open |
| 13 | Cycle dependence of task performance: whether the simulated geometric dependence of Ξ propagates to selector choices or task success | Open, empirical |
| 14 | Joint calibration of T_win, SDA_thr and cycle choice, including their interactions | Open, empirical |
| 15 | Necessary and sufficient condition on λ, μ, ν for the selector not to retain a state that disagrees with its event map (only the sufficient ν > 2 + λ + μ condition is established) | Open |
| 16 | Upstream quantisation and clipping contract for V, g and coefficients | Open, specification and empirical |
| 17 | Bit-exact RTL/software conformance and synthesis validation of the provisional S62 datapath | Open |
| 18 | Pilot-informed calibration of benchmark nuisance parameters, dependence, sample size and missingness | Open, empirical |
| 19 | Learning rule by which AI-2 adjusts per-bit valence; identifiability of useful valence configurations from task feedback | Open |
| 20 | Formal attractor and basin definitions for the augmented state; stability under asynchronous or rapidly changing valence | Open |
| 21 | Semantics and safety of AI-3 Stop and Counteract interventions | Open |
| 22 | Replay selection and consolidation | Open |
| 23 | Empirical cost of adding or changing decoders | Open, empirical |
| 24 | Fair neural comparison input contract, including the 1,536-versus-1,736 input discrepancy in the candidate MLP | Open |

When you solve one of these, open a pull request that:

1. Adds a short proof or experimental report under `open_problems/solved/`
2. Updates the status table above
3. Updates the corresponding section of the paper (if you have write access) or opens an issue with the patch
