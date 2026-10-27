// Study S21: in-context wrapper of sha256 (vivado/local_run/run_incontext.tcl).
// GATED = 0: the clock port drives the design through the buffer Vivado inserts (IBUF + BUFG).
// GATED = 1: the clock goes through a BUFGCE whose enable is the port clk_en (a gated clock).
// The data ports are the ports of sha256; they are top-level I/O (not constrained, so only register-to-
// register paths are timed, as in the out-of-context studies).
module ic_sha256 #(parameter GATED = 0) (
    input  wire          clk,
    input  wire          clk_en,
    input  wire          reset_n,
    input  wire          cs,
    input  wire          we,
    input  wire  [7 : 0] address,
    input  wire [31 : 0] write_data,
    output wire [31 : 0] read_data,
    output wire          error
);
  wire gclk;
  generate
    if (GATED) begin : g_gated
      BUFGCE u_bufgce (.O(gclk), .CE(clk_en), .I(clk));
    end else begin : g_plain
      assign gclk = clk;
    end
  endgenerate
  sha256 u_dut (
        .clk(gclk),
        .reset_n(reset_n),
        .cs(cs),
        .we(we),
        .address(address),
        .write_data(write_data),
        .read_data(read_data),
        .error(error)
  );
endmodule
