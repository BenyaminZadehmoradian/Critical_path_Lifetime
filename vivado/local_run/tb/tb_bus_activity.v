// Testbenches for the bus-interface cores of the activity simulations (run 6, S3-S6). They use only the top-level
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
//   3 idle_toggle : no operation is started, but the bus master keeps writing LFSR data into the
//                input registers (key/block/data): input-vector toggling during standby (S4)
//   4 keepalive: workload 0, followed after every operation by KEEPALIVE_N idle cycles (S4)
//   5 mix      : workload 0 during the first ACTIVE_PERCENT % of every MIX_NS window, idle in the
//                rest (an operation started in the active part runs to its end) (S3)
// SEED (S6): XORed into the LFSR start value (0 = the run-6 sequence).
// Tiers quick/full/workload/timing pass only WORKLOAD (0..2): their behaviour is unchanged.
// Testbenches: tb_aes, tb_sha256 (run 6), tb_sha512, tb_chacha, tb_blake2s (S5, register maps
// from the cores' own top-level files).
`timescale 1ns / 1ps

// IN_DLY (ns, timing simulation only, 2026-12-12): 0 = the stimulus of all earlier runs (bus signals change on the
// falling clock edge). > 0: they change IN_DLY after the rising edge (the read is taken at that instant of the
// following cycle, before cs is released) and reset is released IN_DLY after a rising edge. Same cycle-level behaviour; used by tier tightx (timing variant) because
// the out-of-context implementations leave the top-level input paths unconstrained, and a change on the falling
// edge reached the input registers inside their setup window at the shortest periods (xczu3eg, 3334 messages for
// aes in 20261209T070612Z_activity_tightx_zu3eg).
module bus_master #(parameter CLK_HALF_PERIOD = 5.0, parameter IN_DLY = 0.0) (
    output reg clk, output reg reset_n, output reg cs, output reg we,
    output reg [7:0] address, output reg [31:0] write_data, input [31:0] read_data
);
    initial begin clk = 1'b0; reset_n = 1'b0; cs = 1'b0; we = 1'b0; address = 8'h0; write_data = 32'h0; end
    // last_rise is set in the statement that raises clk, before any process waiting on the edge runs
    realtime last_rise = -1.0e9;
    always #(CLK_HALF_PERIOD) begin clk = ~clk; if (clk) last_rise = $realtime; end
    reg [31:0] lfsr = 32'hACE1_2468;
    task step_lfsr; begin lfsr = {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]}; end endtask
    // drv: the next stimulus instant. IN_DLY = 0: the next falling edge. IN_DLY > 0: IN_DLY after the rising edge of
    // the same cycle (the cycle the falling edge would have been in), so the DUT sees the change at the same rising edge.
    task drv;
        begin
            if (IN_DLY > 0.0) begin
                if ($realtime - last_rise < IN_DLY) #(IN_DLY - ($realtime - last_rise));
                else begin @(posedge clk); #(IN_DLY); end
            end else @(negedge clk);
        end
    endtask
    task wr(input [7:0] a, input [31:0] d);
        begin
            drv; cs = 1'b1; we = 1'b1; address = a; write_data = d;
            drv; cs = 1'b0; we = 1'b0;
        end
    endtask
    task rd(input [7:0] a, output [31:0] d);
        begin
            drv; cs = 1'b1; we = 1'b0; address = a;
            @(posedge clk);
            if (IN_DLY > 0.0) begin
                // read_data is combinational from cs/address: read while cs is still high, then release cs
                #(IN_DLY); d = read_data; cs = 1'b0;
            end else begin
                #(CLK_HALF_PERIOD / 2.0); d = read_data;
                @(negedge clk); cs = 1'b0;
            end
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

module tb_aes #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0, parameter integer ACTIVE_PERCENT = 100,
                 parameter integer KEEPALIVE_N = 0, parameter integer SEED = 0, parameter integer MIX_NS = 20000,
                 parameter IN_DLY = 0.0);
    wire clk, reset_n, cs, we; wire [7:0] address; wire [31:0] write_data, read_data;
    bus_master #(.CLK_HALF_PERIOD(CLK_HALF_PERIOD), .IN_DLY(IN_DLY)) m (clk, reset_n, cs, we, address, write_data, read_data);
    aes dut (.clk(clk), .reset_n(reset_n), .cs(cs), .we(we), .address(address),
             .write_data(write_data), .read_data(read_data));
    reg [31:0] r [0:3];
    integer i, op, k;
    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        if (IN_DLY > 0.0) m.reset_n <= #(IN_DLY) 1'b1; else m.reset_n = 1'b1;
        if (SEED != 0) m.lfsr = m.lfsr ^ SEED;
        if (WORKLOAD == 2) forever @(posedge clk);                     // idle
        if (WORKLOAD == 3) for (k = 0; k >= 0; k = k + 1) begin        // idle_toggle
            m.step_lfsr; m.wr(8'h10 + (k % 8), m.lfsr); m.step_lfsr; m.wr(8'h20 + (k % 4), m.lfsr);
        end
        for (i = 0; i < 4; i = i + 1) r[i] = 32'h0;
        for (op = 0; op >= 0; op = op + 1) begin
            if (WORKLOAD == 5) while ((($time % MIX_NS) * 100) >= (ACTIVE_PERCENT * MIX_NS)) @(posedge clk);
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
            if (WORKLOAD == 4) repeat (KEEPALIVE_N) @(posedge clk);
        end
    end
endmodule

module tb_sha256 #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0, parameter integer ACTIVE_PERCENT = 100,
                 parameter integer KEEPALIVE_N = 0, parameter integer SEED = 0, parameter integer MIX_NS = 20000,
                 parameter IN_DLY = 0.0);
    wire clk, reset_n, cs, we; wire [7:0] address; wire [31:0] write_data, read_data; wire error;
    bus_master #(.CLK_HALF_PERIOD(CLK_HALF_PERIOD), .IN_DLY(IN_DLY)) m (clk, reset_n, cs, we, address, write_data, read_data);
    sha256 dut (.clk(clk), .reset_n(reset_n), .cs(cs), .we(we), .address(address),
                .write_data(write_data), .read_data(read_data), .error(error));
    reg [31:0] d [0:7];
    integer i, op, k;
    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        if (IN_DLY > 0.0) m.reset_n <= #(IN_DLY) 1'b1; else m.reset_n = 1'b1;
        if (SEED != 0) m.lfsr = m.lfsr ^ SEED;
        if (WORKLOAD == 2) forever @(posedge clk);                     // idle
        if (WORKLOAD == 3) for (k = 0; k >= 0; k = k + 1) begin        // idle_toggle
            m.step_lfsr; m.wr(8'h10 + (k % 16), m.lfsr);
        end
        for (i = 0; i < 8; i = i + 1) d[i] = 32'h0;
        for (op = 0; op >= 0; op = op + 1) begin
            if (WORKLOAD == 5) while ((($time % MIX_NS) * 100) >= (ACTIVE_PERCENT * MIX_NS)) @(posedge clk);
            for (i = 0; i < 16; i = i + 1) begin
                if (WORKLOAD == 1) m.wr(8'h10 + i, 32'h0123_4567 + i);
                else begin m.step_lfsr; m.wr(8'h10 + i, m.lfsr ^ d[i % 8]); end
            end
            m.wr(8'h08, (WORKLOAD == 1 || op % 8 == 0) ? 32'h5 : 32'h6);                // mode SHA-256 + init / next
            m.wait_ready(8'h09);
            for (i = 0; i < 8; i = i + 1) m.rd(8'h20 + i, d[i]);
            if (op % 32 == 0) $display("sha256 op %0d digest %h at %t", op, d[0], $time);
            if (WORKLOAD == 4) repeat (KEEPALIVE_N) @(posedge clk);
        end
    end
endmodule

// sha512 (secworks): block 0x10-0x2f (32 words), ctrl 0x08 = init/next | mode << 2 (mode 3 = SHA-512),
// status 0x09 bit 0 ready, digest 0x40-0x4f (16 words)
module tb_sha512 #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0, parameter integer ACTIVE_PERCENT = 100,
                 parameter integer KEEPALIVE_N = 0, parameter integer SEED = 0, parameter integer MIX_NS = 20000,
                 parameter IN_DLY = 0.0);
    wire clk, reset_n, cs, we; wire [7:0] address; wire [31:0] write_data, read_data; wire error;
    bus_master #(.CLK_HALF_PERIOD(CLK_HALF_PERIOD), .IN_DLY(IN_DLY)) m (clk, reset_n, cs, we, address, write_data, read_data);
    sha512 dut (.clk(clk), .reset_n(reset_n), .cs(cs), .we(we), .address(address),
                .write_data(write_data), .read_data(read_data), .error(error));
    reg [31:0] d [0:15];
    integer i, op, k;
    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        if (IN_DLY > 0.0) m.reset_n <= #(IN_DLY) 1'b1; else m.reset_n = 1'b1;
        if (SEED != 0) m.lfsr = m.lfsr ^ SEED;
        if (WORKLOAD == 2) forever @(posedge clk);                     // idle
        if (WORKLOAD == 3) for (k = 0; k >= 0; k = k + 1) begin        // idle_toggle
            m.step_lfsr; m.wr(8'h10 + (k % 32), m.lfsr);
        end
        for (i = 0; i < 16; i = i + 1) d[i] = 32'h0;
        for (op = 0; op >= 0; op = op + 1) begin
            if (WORKLOAD == 5) while ((($time % MIX_NS) * 100) >= (ACTIVE_PERCENT * MIX_NS)) @(posedge clk);
            for (i = 0; i < 32; i = i + 1) begin
                if (WORKLOAD == 1) m.wr(8'h10 + i, 32'h0123_4567 + i);
                else begin m.step_lfsr; m.wr(8'h10 + i, m.lfsr ^ d[i % 16]); end
            end
            m.wr(8'h08, (WORKLOAD == 1 || op % 8 == 0) ? 32'h0d : 32'h0e);              // SHA-512 init / next
            m.wait_ready(8'h09);
            for (i = 0; i < 16; i = i + 1) m.rd(8'h40 + i, d[i]);
            if (op % 32 == 0) $display("sha512 op %0d digest %h at %t", op, d[0], $time);
            if (WORKLOAD == 4) repeat (KEEPALIVE_N) @(posedge clk);
        end
    end
endmodule

// chacha (secworks): keylen 0x0a (1 = 256 bit), rounds 0x0b, key 0x10-0x17, iv 0x20-0x21,
// data_in 0x40-0x4f, ctrl 0x08 bit 0 init / bit 1 next, status 0x09 bit 0 ready, data_out 0x80-0x8f
module tb_chacha #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0, parameter integer ACTIVE_PERCENT = 100,
                 parameter integer KEEPALIVE_N = 0, parameter integer SEED = 0, parameter integer MIX_NS = 20000,
                 parameter IN_DLY = 0.0);
    wire clk, reset_n, cs, we; wire [7:0] address; wire [31:0] write_data, read_data;
    bus_master #(.CLK_HALF_PERIOD(CLK_HALF_PERIOD), .IN_DLY(IN_DLY)) m (clk, reset_n, cs, we, address, write_data, read_data);
    chacha dut (.clk(clk), .reset_n(reset_n), .cs(cs), .we(we), .addr(address),
                .write_data(write_data), .read_data(read_data));
    reg [31:0] d [0:15];
    integer i, op, k;
    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        if (IN_DLY > 0.0) m.reset_n <= #(IN_DLY) 1'b1; else m.reset_n = 1'b1;
        if (SEED != 0) m.lfsr = m.lfsr ^ SEED;
        if (WORKLOAD == 2) forever @(posedge clk);                     // idle
        if (WORKLOAD == 3) for (k = 0; k >= 0; k = k + 1) begin        // idle_toggle
            m.step_lfsr; m.wr(8'h10 + (k % 8), m.lfsr); m.step_lfsr; m.wr(8'h40 + (k % 16), m.lfsr);
        end
        for (i = 0; i < 16; i = i + 1) d[i] = 32'h0;
        for (op = 0; op >= 0; op = op + 1) begin
            if (WORKLOAD == 5) while ((($time % MIX_NS) * 100) >= (ACTIVE_PERCENT * MIX_NS)) @(posedge clk);
            if (WORKLOAD == 1 || op % 8 == 0) begin
                m.wr(8'h0a, 32'h1);                                      // 256-bit key
                m.wr(8'h0b, 32'd20);                                     // 20 rounds
                for (i = 0; i < 8; i = i + 1) begin
                    if (WORKLOAD == 1) m.wr(8'h10 + i, 32'h0123_4567 + i);
                    else begin m.step_lfsr; m.wr(8'h10 + i, m.lfsr ^ d[i]); end
                end
                for (i = 0; i < 2; i = i + 1) begin
                    if (WORKLOAD == 1) m.wr(8'h20 + i, 32'h89AB_CDEF + i);
                    else begin m.step_lfsr; m.wr(8'h20 + i, m.lfsr); end
                end
            end
            for (i = 0; i < 16; i = i + 1) begin
                if (WORKLOAD == 1) m.wr(8'h40 + i, 32'h0F1E_2D3C + i);
                else begin m.step_lfsr; m.wr(8'h40 + i, m.lfsr ^ d[i]); end
            end
            m.wr(8'h08, (WORKLOAD == 1 || op % 8 == 0) ? 32'h1 : 32'h2);              // init / next
            m.wait_ready(8'h09);
            for (i = 0; i < 16; i = i + 1) m.rd(8'h80 + i, d[i]);
            if (op % 32 == 0) $display("chacha op %0d data %h at %t", op, d[0], $time);
            if (WORKLOAD == 4) repeat (KEEPALIVE_N) @(posedge clk);
        end
    end
endmodule

// blake2s (secworks): ctrl 0x08 bit 0 init / bit 1 update / bit 2 finish, status 0x09 bit 0 ready,
// blocklen 0x0a, block 0x10-0x1f, digest 0x40-0x47. One operation = init, one full block (update),
// one final block of 64 bytes (finish), digest read back.
module tb_blake2s #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0, parameter integer ACTIVE_PERCENT = 100,
                 parameter integer KEEPALIVE_N = 0, parameter integer SEED = 0, parameter integer MIX_NS = 20000,
                 parameter IN_DLY = 0.0);
    wire clk, reset_n, cs, we; wire [7:0] address; wire [31:0] write_data, read_data;
    bus_master #(.CLK_HALF_PERIOD(CLK_HALF_PERIOD), .IN_DLY(IN_DLY)) m (clk, reset_n, cs, we, address, write_data, read_data);
    blake2s dut (.clk(clk), .reset_n(reset_n), .cs(cs), .we(we), .address(address),
                 .write_data(write_data), .read_data(read_data));
    reg [31:0] d [0:7];
    integer i, op, k, blk;
    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        if (IN_DLY > 0.0) m.reset_n <= #(IN_DLY) 1'b1; else m.reset_n = 1'b1;
        if (SEED != 0) m.lfsr = m.lfsr ^ SEED;
        if (WORKLOAD == 2) forever @(posedge clk);                     // idle
        if (WORKLOAD == 3) for (k = 0; k >= 0; k = k + 1) begin        // idle_toggle
            m.step_lfsr; m.wr(8'h10 + (k % 16), m.lfsr);
        end
        for (i = 0; i < 8; i = i + 1) d[i] = 32'h0;
        for (op = 0; op >= 0; op = op + 1) begin
            if (WORKLOAD == 5) while ((($time % MIX_NS) * 100) >= (ACTIVE_PERCENT * MIX_NS)) @(posedge clk);
            m.wr(8'h08, 32'h1);                                          // init
            m.wait_ready(8'h09);
            for (blk = 0; blk < 2; blk = blk + 1) begin
                for (i = 0; i < 16; i = i + 1) begin
                    if (WORKLOAD == 1) m.wr(8'h10 + i, 32'h0123_4567 + i + 16 * blk);
                    else begin m.step_lfsr; m.wr(8'h10 + i, m.lfsr ^ d[i % 8]); end
                end
                m.wr(8'h0a, 32'd64);                                     // block length in bytes
                m.wr(8'h08, (blk == 0) ? 32'h2 : 32'h4);                 // update / finish
                m.wait_ready(8'h09);
            end
            for (i = 0; i < 8; i = i + 1) m.rd(8'h40 + i, d[i]);
            if (op % 32 == 0) $display("blake2s op %0d digest %h at %t", op, d[0], $time);
            if (WORKLOAD == 4) repeat (KEEPALIVE_N) @(posedge clk);
        end
    end
endmodule
