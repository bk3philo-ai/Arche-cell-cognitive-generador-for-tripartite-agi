# Arche-Cell – Language-Agnostic Pseudocode

Follows Sections 2 and 6 of the revised paper (November 2026, SSRN abstract
7212581). All indices are 0-based unless noted. Bit vectors are of width `W`.

## Constants (fixed by the paper)

```
W          := 64
T          := 8
r          := 1
K          := 21           # valence decay exponent
G_max      := 2^32 - 1     # Q0.32 gain maximum (g_max = 1 - 2^-32)
T_cell     := 10 ns        # reference tick; not a measured value
T_decay    := 2^K * T_cell # ≈ 20.97 ms nominal time constant
```

## Data structures

```
State          : bit-vector[W]
Buffer         : array[T] of State          # last T states, including current
ColumnCounters : array[W] of integers      # c_k = ones in column k of Buffer
ValenceVector  : array[W] of reals in [-1, 1)   # V_i, written by AI-2: Valence
Gain           : unsigned 32-bit integer G  # g = G / 2^32, Q0.32
EventMap       : bit-vector[W]              # E_i, from the sensor front-end
```

There is no lateral coupling: a cell reads only its own buffer, valence
vector and event map. Π is the pixel-to-bit bijection shared by the
front-end and AI-2; it is not a neighbour list.

## Structural complexity Ξ (circular 1-D chain)

```
function Ξ(s : State) → integer
    return popcount( s XOR rotate_right(s, 1) )
end
```

Locality: flipping bit k changes exactly two transitions
(k-1, k) and (k, k+1) modulo W. ΔΞ ∈ {-2, 0, 2} depends only on the
three-bit neighbourhood of k. The update is O(1) per candidate. A full
popcount is required only for initialisation or verification.

## Temporal similarity Γ (column counters)

```
Γ(s', M) = 1 - (1 / (T*W)) * Σ_j d_H(s', M_j)
```

With column counters c_k, flipping bit k changes Γ by

```
ΔΓ_k = (1 - 2*s_k) * (2*c_k - T) / (T*W)
```

Each candidate obtains its Γ change from one column counter, in O(1).
When the buffer advances, each counter is updated by adding the incoming
bit and subtracting the outgoing bit. For T = 8 each counter needs
⌈log₂(T+1)⌉ = 4 unsigned bits.

## Valence alignment Θ and sensor fidelity Ψ

The valence input is a per-bit target vector V ∈ [-1,1)^W, written by
AI-2: Valence. A scalar valence identical for all candidates would cancel
in the argmax, so a scalar input is not a valid substitute. The effective
target is V̂_k = (1/2)·(1 + g·V_k), where g is the scalar gain.

```
Θ(s', V) = 1 - (1/W) * Σ_k |s'_k - V̂_k|
Ψ(s', E) = 1 - d_H(s', E) / W
```

Incremental changes for a flip of bit k:

```
ΔΘ_k = (1 - 2*s_k) * (2*V̂_k - 1) / W
ΔΨ_k = (2*1(s_k ≠ E_k) - 1) / W
```

## Objective functional

```
function F(t, s') → real
    return Ξ(s')/W + λ_i(t)*Γ(s', M) + μ*Θ(s', V) + ν*Ψ(s', E)
end
```

All four terms lie in [0,1]. The weights λ_i, μ, ν are nonnegative and
dimensionless; the structural term has fixed weight 1, providing the
reference scale. Only relative weights are identifiable.

## Selector and deterministic update

```
function update_cell(i, t)
    s      := current state of cell i
    candidates := { s } ∪ { s with bit k flipped | k = 0 … W-1 }

    # Scores via O(1) incremental deltas; self candidate has ΔF = 0.
    best := arg max over candidates of F(t, s')
    if s is among the maximisers then
        return s
    else
        return the maximising flip with the smallest rotating
        priority index (r(k) - t) mod W
    end
end
```

Because the Hamming ball of radius 1 always contains the self-state,
the selected state satisfies F^(t)(s^(t+1)) ≥ F^(t)(s^(t)) for the
objective held fixed during that selection. This is intra-tick only;
it does not establish global monotonic ascent across ticks, convergence,
or task success.

## Valence decay (gain recurrence, paper Section 2.4)

Decay applies to the gain, not to the valence vector: the effective
target approaches 1/2 rather than expressing a preference for bit 0.
The gain is stored as an unsigned integer G ∈ {0, …, 2^32 − 1}
representing g = G / 2^32 (format Q0.32).

```
# With decay exponent K:
if G ≥ 2^K then
    G ← G - floor(G / 2^K)
else
    G ← 0
end
# A new valence write resets G to G_max = 2^32 - 1.
```

Nominal time constant T_decay ≈ 2^K * T_cell (≈ 20.97 ms for K = 21 and
T_cell = 10 ns). The exact recurrence reaches G = 0 after 17,199,980
updates (≈ 172.0 ms at 10 ns). The ideal exponential estimate understates
the exact hitting time by about 7%.

## Sensor Dynamic Activity (relaxation trigger)

The label "Sensor Dynamic Variance" (SDV) is misleading because the
defined quantities are not statistical variances. The paper uses Sensor
Dynamic Activity (SDA).

```
# Raw sensors: normalised change
SDA(t) = Σ_m min(|x_m(t) - x_m(t-T)| / R_m, 1) / M

# Event maps: active-bit fraction in one window
SDA_i(m) = popcount(E_i(m)) / W
```

SDA is an activity indicator, not a measure of temporal variation between
windows. The relaxation rule (paper Section 7) lowers λ_i when SDA stays
at or below a calibrated threshold for q consecutive windows; the
threshold remains an empirical calibration parameter.
