// Testbench for the picorv32 activity simulation (run 6). Native memory interface, 16 KiB
// word memory loaded from firmware.hex (made by make_picorv32_firmware.py), one-cycle
// memory latency. The core runs the firmware loop until the simulator stops it; the
// testbench only reports a trap. CLK_HALF_PERIOD is overridden from the implemented
// clock period so that SAIF toggle rates refer to the real clock.
`timescale 1ns / 1ps

module tb_picorv32_activity #(
    parameter CLK_HALF_PERIOD = 5.0,
    // IN_DLY (ns, timing simulation only, 2026-12-12): the DUT inputs follow the testbench registers IN_DLY later
    // (0 = all earlier runs). Changed on the rising edge, mem_rdata reached
    // mem_rdata_q 0.23 ns after the clock of the register, inside its hold window (22,226 messages, picorv32 tightb a35t).
    parameter IN_DLY = 0.0,
    parameter FIRMWARE = "firmware.hex",
    // address bits of the word memory: 12 = 16 KiB (run 6 .. activity-14); 15 = 128 KiB (Dhrystone, activity-15)
    parameter MEM_AW = 12
);
    reg clk = 1'b1;
    reg resetn = 1'b0;
    wire trap;
    wire        mem_valid;
    wire        mem_instr;
    reg         mem_ready;
    wire [31:0] mem_addr;
    wire [31:0] mem_wdata;
    wire [ 3:0] mem_wstrb;
    reg  [31:0] mem_rdata;

    always #(CLK_HALF_PERIOD) clk = ~clk;

    wire  resetn_d;
    assign #(IN_DLY) resetn_d = resetn;
    wire  mem_ready_d;
    assign #(IN_DLY) mem_ready_d = mem_ready;
    wire [31:0] mem_rdata_d;
    assign #(IN_DLY) mem_rdata_d = mem_rdata;

    initial begin
        // post-implementation netlist: glbl.v holds GSR for ROC_WIDTH = 100 ns, during which
        // every FF keeps its INIT value and ignores reset; release reset only after it
        // (run-6 full run: picorv32 reset during GSR -> TRAP at 107 ns, 0.1 us simulated)
        #200;
        repeat (10) @(posedge clk);
        resetn <= 1'b1;
    end

    reg [31:0] memory [0:(1 << MEM_AW) - 1];
    integer k;
    initial begin
        for (k = 0; k < (1 << MEM_AW); k = k + 1) memory[k] = 32'h0000_0013;   // nop
        $readmemh(FIRMWARE, memory);
    end

    integer n_stores = 0;   // declared before its first use (xvlog VRFC 10-3380)

    always @(posedge clk) begin
        mem_ready <= 1'b0;
        if (mem_valid && !mem_ready) begin
            mem_ready <= 1'b1;
            mem_rdata <= memory[mem_addr[MEM_AW + 1:2]];
            // MEM_AW = 12: the address wraps as before (bits above 13 ignored). Larger memories (Dhrystone):
            // writes above the memory are the console of the program (0x1000_0000) and are dropped.
            if (MEM_AW == 12 || mem_addr[31:MEM_AW + 2] == 0) begin
                if (mem_wstrb[0]) memory[mem_addr[MEM_AW + 1:2]][ 7: 0] <= mem_wdata[ 7: 0];
                if (mem_wstrb[1]) memory[mem_addr[MEM_AW + 1:2]][15: 8] <= mem_wdata[15: 8];
                if (mem_wstrb[2]) memory[mem_addr[MEM_AW + 1:2]][23:16] <= mem_wdata[23:16];
                if (mem_wstrb[3]) memory[mem_addr[MEM_AW + 1:2]][31:24] <= mem_wdata[31:24];
            end
            if (|mem_wstrb) n_stores = n_stores + 1;
        end
    end

    always @(posedge clk) if (resetn && trap) begin
        $display("TRAP at %t", $time);
        $finish;
    end

    picorv32 dut (
        .clk       (clk),
        .resetn    (resetn_d),
        .trap      (trap),
        .mem_valid (mem_valid),
        .mem_instr (mem_instr),
        .mem_ready (mem_ready_d),
        .mem_addr  (mem_addr),
        .mem_wdata (mem_wdata),
        .mem_wstrb (mem_wstrb),
        .mem_rdata (mem_rdata_d),
        .pcpi_wr   (1'b0),
        .pcpi_rd   (32'b0),
        .pcpi_wait (1'b0),
        .pcpi_ready(1'b0),
        .irq       (32'b0)
    );
endmodule
