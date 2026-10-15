// Register-to-register chain of N_STAGES buffer stages, the timed equivalent of one
// half-period of a buffer-chain ring oscillator. A closed ring is a combinational loop
// that Vivado cannot time, so the chain is opened between two flip-flops. The delay
// per stage (logic vs. net) is obtained by differencing chains of different length,
// which removes the flip-flop clock-to-Q, setup and the first/last nets.
//
// STYLE 0: one LUT1 per stage (INIT = 2'b10, non-inverting buffer, AMD UG953 "LUT1").
// STYLE 1: one LUT6 per stage, pass-through of logical input I0 (INIT = AAAA...), the
//          other inputs tied to 0; the physical pin is chosen in Tcl with LOCK_PINS, so
//          the pin-dependent part of the LUT delay can be measured.
// STYLE 2: two stages per LUT6_2 (O5 = I0, O6 = I1, I5 tied to 1 so that O6 is the
//          upper LUT5), which is how Coutet's oscillators were packed (thesis Fig. 111,
//          p.154: two stages per LUT6, one LUT5 each). N_STAGES must be even.
// DONT_TOUCH keeps the primitives through synthesis and opt_design.

module ro_chain #(
    parameter integer N_STAGES = 8,
    parameter integer STYLE = 0
) (
    input  wire clk,
    input  wire d,
    output wire q
);
    (* DONT_TOUCH = "TRUE" *) wire [N_STAGES:0] n;
    (* DONT_TOUCH = "TRUE" *) reg launch_ff;
    (* DONT_TOUCH = "TRUE" *) reg capture_ff;

    always @(posedge clk) launch_ff <= d;
    assign n[0] = launch_ff;

    genvar i;
    generate
        if (STYLE == 2) begin : g_dual
            for (i = 0; i < N_STAGES / 2; i = i + 1) begin : g_stage
                (* DONT_TOUCH = "TRUE" *)
                LUT6_2 #(.INIT(64'hCCCCCCCC_AAAAAAAA)) u_lut (
                    .O5(n[2 * i + 1]), .O6(n[2 * i + 2]),
                    .I0(n[2 * i]), .I1(n[2 * i + 1]),
                    .I2(1'b0), .I3(1'b0), .I4(1'b0), .I5(1'b1));
            end
        end else if (STYLE == 1) begin : g_lut6
            for (i = 0; i < N_STAGES; i = i + 1) begin : g_stage
                (* DONT_TOUCH = "TRUE" *)
                LUT6 #(.INIT(64'hAAAAAAAA_AAAAAAAA)) u_lut (
                    .O(n[i + 1]), .I0(n[i]),
                    .I1(1'b0), .I2(1'b0), .I3(1'b0), .I4(1'b0), .I5(1'b0));
            end
        end else begin : g_lut1
            for (i = 0; i < N_STAGES; i = i + 1) begin : g_stage
                (* DONT_TOUCH = "TRUE" *)
                LUT1 #(.INIT(2'b10)) u_lut (.O(n[i + 1]), .I0(n[i]));
            end
        end
    endgenerate

    always @(posedge clk) capture_ff <= n[N_STAGES];
    assign q = capture_ff;
endmodule
