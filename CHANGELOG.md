# Changelog

## [0.2.0] - 2026-11-10

- Updated to the revised November 2026 paper (32 pages): decoder-state
  separation and adaptive valence hypotheses.
- Objective now has four terms (transition density, temporal similarity,
  valence alignment, sensor fidelity); incremental candidate scoring is
  O(1) per candidate.
- AI-2 is Valence (per-bit target vector) and AI-3 is Arbiter (sets goals
  and arbitrates commands).
- Reference Python simulation, pseudocode, and Verilog rewritten for the
  revised model.
- Benchmark protocol rewritten following Section 10 of the revised paper.
- License changed from Apache 2.0 to GNU General Public License v2.0.

## [0.1.0] - 2026-08-20

- Initial release: paper, reference simulation, pseudocode, hardware
  sketches, benchmarks, and open problems.
