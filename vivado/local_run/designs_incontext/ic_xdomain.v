// Review 2026-10-28 (SYNTHESIS item 4, R6): a free-running and a gated clock domain from ONE clock input,
// with register-to-register paths crossing between them (vivado/local_run/run_xdomain.tcl).
// The clock port feeds an IBUF (inserted by Vivado) and from it a BUFG (free-running domain, registers
// fa*) and a BUFGCE whose enable is the port clk_en (gated domain, registers gb*). If clk_en is held low
// for most of the mission, the gated clock tree sits at a static level while the free-running tree
// toggles: the asymmetric clock ageing of Arasu et al. (ISQED 2014) that the S21 single-domain designs
// could not show. Paths: fa -> fa, fa -> gb (crossing), gb -> gb, gb -> fa (crossing back).
// Each stage has an adder (carry chain) and a rotate-xor (LUT logic) so that the paths have both.
module ic_xdomain #(parameter W = 32) (
    input  wire         clk,
    input  wire         clk_en,
    input  wire [W-1:0] din,
    output wire [W-1:0] dout
);
  wire fclk, gclk;
  BUFG   u_bufg   (.O(fclk), .I(clk));
  BUFGCE u_bufgce (.O(gclk), .CE(clk_en), .I(clk));

  function [W-1:0] mix(input [W-1:0] x, input [W-1:0] y);
    mix = (x + y) ^ {x[W/2-1:0], x[W-1:W/2]} ^ {y[2:0], y[W-1:3]};
  endfunction

  // free-running domain
  reg [W-1:0] fa0, fa1, fa2, fa_ret;
  // gated domain
  reg [W-1:0] gb0, gb1, gb2;

  always @(posedge fclk) begin
    fa0    <= din;
    fa1    <= mix(fa0, fa_ret);       // fa -> fa
    fa2    <= mix(fa1, fa0);          // fa -> fa
    fa_ret <= mix(gb2, fa2);          // gb -> fa (crossing back) and fa -> fa
  end

  always @(posedge gclk) begin
    gb0 <= mix(fa2, fa1);             // fa -> gb (crossing)
    gb1 <= mix(gb0, gb2);             // gb -> gb
    gb2 <= mix(gb1, gb0);             // gb -> gb
  end

  assign dout = fa_ret;
endmodule
