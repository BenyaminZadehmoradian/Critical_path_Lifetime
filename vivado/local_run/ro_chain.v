// Register-to-register chain of N_STAGES LUT1 buffers, the timed equivalent of one
// half-period of a buffer-chain ring oscillator. A closed ring is a combinational loop
// that Vivado cannot time, so the chain is opened between two flip-flops. The delay
// per stage (logic vs. net) is obtained by differencing chains of different length,
// which removes the flip-flop clock-to-Q, setup and the first/last nets.
//
// LUT1 with INIT = 2'b10 is a non-inverting buffer (O = I0), AMD UG953 "LUT1".
// DONT_TOUCH keeps the buffers through synthesis and opt_design.

module ro_chain #(
    parameter integer N_STAGES = 8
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
        for (i = 0; i < N_STAGES; i = i + 1) begin : g_stage
            (* DONT_TOUCH = "TRUE" *)
            LUT1 #(.INIT(2'b10)) u_lut (.O(n[i + 1]), .I0(n[i]));
        end
    endgenerate

    always @(posedge clk) capture_ff <= n[N_STAGES];
    assign q = capture_ff;
endmodule
