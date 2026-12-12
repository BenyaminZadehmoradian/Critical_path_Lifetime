// Testbench for the serv activity simulation (activity-15, review 2026-11-18 item V13). serv_synth_wrapper
// (designs/serv): instruction and data Wishbone buses served from one word memory with one-cycle
// acknowledge, and the external register-file RAM of the wrapper (synchronous read, as serv_rf_ram.v).
// FIRMWARE is the RV32I program of the picorv32 testbench (firmware.hex, firmware_idle.hex,
// firmware_const.hex): the same programs on a second, bit-serial RISC-V core.
`timescale 1ns / 1ps

module tb_serv_activity #(
    parameter CLK_HALF_PERIOD = 5.0,
    // IN_DLY (ns, timing simulation only, 2026-12-12): the DUT inputs follow the testbench registers IN_DLY later
    // (0 = all earlier runs). Changed on the rising edge, rf_rdata reached
    // rdata0 inside its hold window (9,152 messages, serv tightb a35t).
    parameter IN_DLY = 0.0,
    parameter FIRMWARE = "firmware.hex",
    parameter MEM_AW = 12
);
    reg clk = 1'b1;
    reg rst = 1'b1;
    wire [31:0] ibus_adr, dbus_adr, dbus_dat;
    wire        ibus_cyc, dbus_cyc, dbus_we;
    wire [3:0]  dbus_sel;
    reg  [31:0] ibus_rdt, dbus_rdt;
    reg         ibus_ack = 1'b0, dbus_ack = 1'b0;
    wire [9:0]  rf_waddr, rf_raddr;
    wire [1:0]  rf_wdata;
    wire        rf_wen;
    reg  [1:0]  rf_rdata;

    always #(CLK_HALF_PERIOD) clk = ~clk;

    wire  rst_d;
    assign #(IN_DLY) rst_d = rst;
    wire [31:0] ibus_rdt_d;
    assign #(IN_DLY) ibus_rdt_d = ibus_rdt;
    wire  ibus_ack_d;
    assign #(IN_DLY) ibus_ack_d = ibus_ack;
    wire [31:0] dbus_rdt_d;
    assign #(IN_DLY) dbus_rdt_d = dbus_rdt;
    wire  dbus_ack_d;
    assign #(IN_DLY) dbus_ack_d = dbus_ack;
    wire [1:0] rf_rdata_d;
    assign #(IN_DLY) rf_rdata_d = rf_rdata;

    initial begin
        // GSR of the post-implementation netlist lasts 100 ns (glbl.v): release reset after it
        #200;
        repeat (10) @(posedge clk);
        rst <= 1'b0;
    end

    reg [31:0] memory [0:(1 << MEM_AW) - 1];
    reg [1:0]  rf [0:1023];
    integer k;
    integer n_stores = 0;
    integer n_fetch = 0;
    initial begin
        for (k = 0; k < (1 << MEM_AW); k = k + 1) memory[k] = 32'h0000_0013;   // nop
        for (k = 0; k < 1024; k = k + 1) rf[k] = 2'b00;
        $readmemh(FIRMWARE, memory);
    end

    always @(posedge clk) begin
        ibus_ack <= ibus_cyc & ~ibus_ack;
        if (ibus_cyc & ~ibus_ack) begin
            ibus_rdt <= memory[ibus_adr[MEM_AW + 1:2]];
            n_fetch = n_fetch + 1;
        end
        dbus_ack <= dbus_cyc & ~dbus_ack;
        if (dbus_cyc & ~dbus_ack) begin
            dbus_rdt <= memory[dbus_adr[MEM_AW + 1:2]];
            if (dbus_we) begin
                if (dbus_sel[0]) memory[dbus_adr[MEM_AW + 1:2]][ 7: 0] <= dbus_dat[ 7: 0];
                if (dbus_sel[1]) memory[dbus_adr[MEM_AW + 1:2]][15: 8] <= dbus_dat[15: 8];
                if (dbus_sel[2]) memory[dbus_adr[MEM_AW + 1:2]][23:16] <= dbus_dat[23:16];
                if (dbus_sel[3]) memory[dbus_adr[MEM_AW + 1:2]][31:24] <= dbus_dat[31:24];
                n_stores = n_stores + 1;
            end
        end
        if (rf_wen) rf[rf_waddr] <= rf_wdata;
        rf_rdata <= rf[rf_raddr];
    end

    serv_synth_wrapper dut (
        .clk         (clk),
        .i_rst       (rst_d),
        .i_timer_irq (1'b0),
        .o_ibus_adr  (ibus_adr),
        .o_ibus_cyc  (ibus_cyc),
        .i_ibus_rdt  (ibus_rdt_d),
        .i_ibus_ack  (ibus_ack_d),
        .o_dbus_adr  (dbus_adr),
        .o_dbus_dat  (dbus_dat),
        .o_dbus_sel  (dbus_sel),
        .o_dbus_we   (dbus_we),
        .o_dbus_cyc  (dbus_cyc),
        .i_dbus_rdt  (dbus_rdt_d),
        .i_dbus_ack  (dbus_ack_d),
        .o_waddr     (rf_waddr),
        .o_wdata     (rf_wdata),
        .o_wen       (rf_wen),
        .o_raddr     (rf_raddr),
        .i_rdata     (rf_rdata_d)
    );
endmodule
