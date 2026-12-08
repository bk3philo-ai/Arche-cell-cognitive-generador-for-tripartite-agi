// Arche-Cell core – RTL sketch (not synthesised)
// Implements one cell update for W=64, r=1, following Sections 2 and 6
// of the revised paper (November 2026).
// This is a structural outline; timing, reset and AXI interfaces are omitted.
// No synthesis, timing-closure or power claim is made for this sketch.
//
// Corrected model notes:
//   - Valence is a PER-BIT target vector V (signed 8-bit components),
//     written by AI-2: Valence, plus a scalar Q0.32 gain with the integer
//     decay recurrence of paper Section 2.4. A scalar valence input is
//     not a valid substitute: it would cancel in the argmax.
//   - The objective has FOUR terms: Ξ/W + λ·Γ + μ·Θ + ν·Ψ (transition
//     density, temporal similarity, valence alignment, sensor fidelity).
//   - Incremental candidate-score updates are O(1) per candidate via
//     column counters (paper Section 6.3), not O(T).
//   - Tie-break: self-retention first, then smallest rotating priority
//     index (r(k) - t) mod W. Not lexicographic.
//   - The self-loop gives non-decrease of the current tick's objective
//     only; it does not establish monotonicity across ticks.
//   - No lateral coupling: the cell reads only its own buffer, valence
//     vector and event map.

`timescale 1ns / 1ps

module arche_cell_core #(
    parameter W = 64,
    parameter T = 8
)(
    input  wire             clk,
    input  wire             rst_n,
    input  wire [W-1:0]     state_in,
    input  wire [T*W-1:0]   buffer_flat,   // T consecutive states
    input  wire [W*8-1:0]   valence_vec,   // per-bit target, signed 8-bit each
    input  wire [31:0]      gain_q0_32,    // Q0.32 valence gain
    input  wire [W-1:0]     event_map,     // binary event map E_i
    input  wire [15:0]      lambda_q,      // fixed-point coefficient
    input  wire [15:0]      mu_q,
    input  wire [15:0]      nu_q,
    output reg  [W-1:0]     state_out,
    output reg              done
);

    // ------------------------------------------------------------------
    // Ξ = popcount(s XOR rotate_right(s,1))
    // ------------------------------------------------------------------
    function automatic [6:0] popcount64;
        input [63:0] x;
        integer i;
        begin
            popcount64 = 0;
            for (i = 0; i < 64; i = i + 1)
                popcount64 = popcount64 + x[i];
        end
    endfunction

    function automatic [6:0] compute_xi;
        input [W-1:0] s;
        reg [W-1:0] rotated;
        begin
            rotated = {s[0], s[W-1:1]};   // rotate right by 1
            compute_xi = popcount64(s ^ rotated);
        end
    endfunction

    // ------------------------------------------------------------------
    // Candidate generation (self + 64 single-bit flips)
    // ------------------------------------------------------------------
    // In a real design this would be unrolled or sequenced over a few cycles.
    // Here we show the combinatorial idea only.

    // ------------------------------------------------------------------
    // Incremental similarity sketch (O(1) per candidate)
    // ------------------------------------------------------------------
    // Column counters c_k hold the number of ones in column k of the
    // temporal buffer. For a flip of bit k:
    //   ΔΓ_k = (1 - 2*s_k) * (2*c_k - T) / (T*W)
    // Each candidate obtains its Γ change from one column counter.
    // The old O(T) per-candidate scan is superseded by paper Section 6.3.

    // ------------------------------------------------------------------
    // Valence gain decay (paper Section 2.4)
    // ------------------------------------------------------------------
    // The gain G is an unsigned 32-bit integer (Q0.32). With decay
    // exponent K = 21: G <- G - floor(G / 2^K) while G >= 2^K, else 0.
    // A new valence write resets G to 2^32 - 1. The old shift model
    // (V <- V - (V >> 19)) does not describe the revised paper.

    // ------------------------------------------------------------------
    // Selector: argmax of F over the 65 candidates
    // ------------------------------------------------------------------
    // F = Ξ/W + λ·Γ + μ·Θ + ν·Ψ. Tie-break: retain the current state if
    // it is among the maximisers; otherwise take the maximising flip
    // with the smallest rotating priority index (r(k) - t) mod W.
    // Real implementation would use a tree of comparators or a sequential
    // scan. The self-state is always present, giving non-decrease of the
    // current tick's objective only.

    // Placeholder sequential logic
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_out <= {W{1'b0}};
            done      <= 1'b0;
        end else begin
            // TODO: full evaluation pipeline
            state_out <= state_in;   // temporary identity
            done      <= 1'b1;
        end
    end

endmodule
