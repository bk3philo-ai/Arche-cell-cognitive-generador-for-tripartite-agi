# Falsifiable Benchmark Protocol

Follows Section 10 of the revised paper (November 2026). This protocol is a
proposal for preregistration, not a reported experiment.

## Task

Reflexive avoidance of a looming object by a quadrotor equipped with an event
camera, evaluated in still air and in a wind tunnel with gusts up to 10 m/s.
The task is intended to test reactive control rather than strategic planning.

## Experimental arms

The four confirmatory arms form a 2×2 factorial:

| Reactive layer | Valence source: analytic predictor | Valence source: learned predictor |
|---|---|---|
| Arche-Cell grid | Arm 1 | Arm 2 |
| Quantised neural policy | Arm 3 | Arm 4 |

A fifth arm — a classical looming detector — is exploratory and excluded from
confirmatory factorial inference.

The neural reactive policy must be specified before benchmarking: architecture,
parameter count, training data, training procedure, quantisation, synthesis
flow, resource budget, optimisation settings, throughput and latency. A
recurrent baseline (RNN, GRU or LSTM with persistent hidden state) must also
be evaluated. The feedforward reference in the paper is a 1,736→16→3 MLP
(27,843 parameters); note the open input-contract discrepancy — eight
64-bit windows across three patches contain 1,536 binary values, not 1,736,
so the remaining 200 input features must be identified and justified.

All confirmatory arms share the sensor, event front-end, input data and
target hardware fabric where feasible.

## Success criteria (preregistered, intersection-union)

Each comparison is made separately for each valence source. Each component
test is one-sided at α = 0.025.

1. **Task performance:** the lower confidence bound of the avoidance success
   rate ratio (Arche-Cell / neural) must exceed 0.85.
2. **Energy and power:** report total dynamic power, static power
   separately, energy per valid command, command throughput and energy per
   equal number of valid commands.
3. **Latency:** report internal event-window-close-to-command latency and
   end-to-end sensor-event-to-command latency. The proposed internal target
   is a 99th percentile below 10 μs. This threshold is not an end-to-end
   reflex latency claim.
4. **Novelty degradation:** at the highest novelty tier, the
   difference-in-logit between Arche-Cell and neural success probabilities
   must exceed a preregistered non-inferiority margin δ_NI.

If a confidence bound lies entirely beyond the unfavourable margin, the
corresponding criterion is refuted for the evaluated task and configuration.
If the bound overlaps the margin, the result is inconclusive.

## Metrics to record (per arm)

- Information available at decision time, input preprocessing, action space
- State and memory bits, parameter count where applicable
- FPGA resource use, clock and update schedule, throughput
- p50/p95/p99 latency, energy per valid command, task success
- Resource utilisation (LUTs, BRAM, DSP, registers) as measured, not projected

## Pre-registration

Register the protocol on OSF (or another suitable repository) before any data
collection: decoder D, neural baselines, novelty tiers, margins, latency
percentiles, power boundaries, statistical models, sampling structure, sample
size, hardware configuration, weights λ₀, μ and ν, coefficient profile,
indexing convention, exclusions and analysis plan.
