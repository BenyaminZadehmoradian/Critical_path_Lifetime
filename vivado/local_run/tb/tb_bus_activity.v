// Testbenches for the aes and sha256 activity simulation (run 6). They use only the top-level
// register interface of the cores (no hierarchical references), so they also run on the
// post-implementation netlist written by write_verilog -mode funcsim. The secworks testbenches
// probe internal registers (dut.init_reg ...) and fail to elaborate on a netlist (run-6 smoke
// test, VRFC 10-2991), hence these.
//
// Workload: an endless chain of operations whose data come from the previous result and a
// 32-bit LFSR, so the datapath sees data-dependent, non-repeating activity:
//   aes    : config (enc/dec, 128/256-bit key alternate) -> key -> init -> block -> next -> result
//   sha256 : block (16 words) -> init/next (SHA-256 mode) -> digest -> next block
// CLK_HALF_PERIOD is overridden from the implemented clock period.
// WORKLOAD (workload-sensitivity study, activity-9; default 0 = the run-6 workload):
//   0 random   : as above (LFSR data, chained results, aes alternates enc/dec and key length)
//   1 constant : the same operation sequence on fixed data (LFSR not stepped, no feedback,
//                aes always encrypt with a 128-bit key), so every operation repeats exactly
//   2 idle     : reset released, clock running, no bus operation at all
`timescale 1ns / 1ps

module bus_master #(parameter CLK_HALF_PERIOD = 5.0) (
    output reg clk, output reg reset_n, output reg cs, output reg we,
    output reg [7:0] address, output reg [31:0] write_data, input [31:0] read_data
);
    initial begin clk = 1'b0; reset_n = 1'b0; cs = 1'b0; we = 1'b0; address = 8'h0; write_data = 32'h0; end
    always #(CLK_HALF_PERIOD) clk = ~clk;
    reg [31:0] lfsr = 32'hACE1_2468;
    task step_lfsr; begin lfsr = {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]}; end endtask
    task wr(input [7:0] a, input [31:0] d);
        begin
            @(negedge clk); cs = 1'b1; we = 1'b1; address = a; write_data = d;
            @(negedge clk); cs = 1'b0; we = 1'b0;
        end
    endtask
    task rd(input [7:0] a, output [31:0] d);
        begin
            @(negedge clk); cs = 1'b1; we = 1'b0; address = a;
            @(posedge clk); #(CLK_HALF_PERIOD / 2.0); d = read_data;
            @(negedge clk); cs = 1'b0;
        end
    endtask
    task wait_ready(input [7:0] status_addr);
        reg [31:0] s; integer guard;
        begin
            s = 0; guard = 0;
            rd(status_addr, s);
            while (!s[0] && guard < 100000) begin rd(status_addr, s); guard = guard + 1; end
            if (guard >= 100000) begin $display("TIMEOUT waiting for ready at %t", $time); $finish; end
        end
    endtask
endmodule

module tb_aes #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0);
    wire clk, reset_n, cs, we; wire [7:0] address; wire [31:0] write_data, read_data;
    bus_master #(.CLK_HALF_PERIOD(CLK_HALF_PERIOD)) m (clk, reset_n, cs, we, address, write_data, read_data);
    aes dut (.clk(clk), .reset_n(reset_n), .cs(cs), .we(we), .address(address),
             .write_data(write_data), .read_data(read_data));
    reg [31:0] r [0:3];
    integer i, op;
    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        m.reset_n = 1'b1;
        if (WORKLOAD == 2) forever @(posedge clk);                     // idle
        for (i = 0; i < 4; i = i + 1) r[i] = 32'h0;
        for (op = 0; op >= 0; op = op + 1) begin
            m.wr(8'h0a, (WORKLOAD == 1) ? 32'h1 : {30'b0, op[1], op[0]});   // keylen, encdec
            for (i = 0; i < 8; i = i + 1) begin
                if (WORKLOAD == 1) m.wr(8'h10 + i, 32'h0123_4567 + i);
                else begin m.step_lfsr; m.wr(8'h10 + i, m.lfsr ^ r[i % 4]); end
            end
            m.wr(8'h08, 32'h1);                                          // init (key expansion)
            m.wait_ready(8'h09);
            for (i = 0; i < 4; i = i + 1) begin
                if (WORKLOAD == 1) m.wr(8'h20 + i, 32'h89AB_CDEF + i);
                else begin m.step_lfsr; m.wr(8'h20 + i, r[i] ^ m.lfsr); end
            end
            m.wr(8'h08, 32'h2);                                          // next (one block)
            m.wait_ready(8'h09);
            for (i = 0; i < 4; i = i + 1) m.rd(8'h30 + i, r[i]);
            if (op % 64 == 0) $display("aes op %0d result %h at %t", op, r[0], $time);
        end
    end
endmodule

module tb_sha256 #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0);
    wire clk, reset_n, cs, we; wire [7:0] address; wire [31:0] write_data, read_data; wire error;
    bus_master #(.CLK_HALF_PERIOD(CLK_HALF_PERIOD)) m (clk, reset_n, cs, we, address, write_data, read_data);
    sha256 dut (.clk(clk), .reset_n(reset_n), .cs(cs), .we(we), .address(address),
                .write_data(write_data), .read_data(read_data), .error(error));
    reg [31:0] d [0:7];
    integer i, op;
    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        m.reset_n = 1'b1;
        if (WORKLOAD == 2) forever @(posedge clk);                     // idle
        for (i = 0; i < 8; i = i + 1) d[i] = 32'h0;
        for (op = 0; op >= 0; op = op + 1) begin
            for (i = 0; i < 16; i = i + 1) begin
                if (WORKLOAD == 1) m.wr(8'h10 + i, 32'h0123_4567 + i);
                else begin m.step_lfsr; m.wr(8'h10 + i, m.lfsr ^ d[i % 8]); end
            end
            m.wr(8'h08, (WORKLOAD == 1 || op % 8 == 0) ? 32'h5 : 32'h6);                // mode SHA-256 + init / next
            m.wait_ready(8'h09);
            for (i = 0; i < 8; i = i + 1) m.rd(8'h20 + i, d[i]);
            if (op % 32 == 0) $display("sha256 op %0d digest %h at %t", op, d[0], $time);
        end
    end
endmodule
