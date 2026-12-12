// Testbench for the axis_xgmii_tx_64 activity simulation (activity-15, review 2026-11-18 item V13).
// designs/xgmii_tx: AXI-Stream to XGMII transmit MAC (64-bit data path, padding, CRC, deficit idle count).
// WORKLOAD as the bus testbenches (codes of run_activity.tcl WL_CODE):
//   0 random   : back-to-back frames, length 60..1514 bytes from an LFSR, LFSR payload
//   1 constant : back-to-back frames of 64 bytes with a fixed payload
//   2 idle     : transmitter enabled, no frame (the MAC sends idle characters)
// The other parameters exist only so that the driver can pass the same generics as to the bus testbenches.
`timescale 1ns / 1ps

module tb_xgmii_tx #(parameter CLK_HALF_PERIOD = 5.0, parameter integer WORKLOAD = 0, parameter integer ACTIVE_PERCENT = 100,
                     parameter integer KEEPALIVE_N = 0, parameter integer SEED = 0, parameter integer MIX_NS = 20000,
                     parameter IN_DLY = 0.0);   // IN_DLY: see tb_bus_activity.v
    reg clk = 1'b0;
    reg rst = 1'b1;
    reg  [63:0] tdata = 64'h0;
    reg  [7:0]  tkeep = 8'h0;
    reg         tvalid = 1'b0;
    reg         tlast = 1'b0;
    wire        tready;
    wire [63:0] xgmii_txd;
    wire [7:0]  xgmii_txc;
    wire [1:0]  start_packet;
    wire        error_underflow;
    // last_rise is set in the statement that raises clk, before any process waiting on the edge runs
    realtime last_rise = -1.0e9;
    always #(CLK_HALF_PERIOD) begin clk = ~clk; if (clk) last_rise = $realtime; end

    reg [63:0] lfsr = 64'hACE1_2468_1357_9BDF;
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
    task step_lfsr; begin lfsr = {lfsr[62:0], lfsr[63] ^ lfsr[62] ^ lfsr[60] ^ lfsr[59]}; end endtask

    integer frames = 0;
    integer nbytes, sent, last_bytes;
    task send_frame(input integer len, input integer fixed);
        begin
            sent = 0;
            while (sent < len) begin
                drv;
                if (fixed) tdata = 64'h0123_4567_89AB_CDEF; else begin step_lfsr; tdata = lfsr; end
                tvalid = 1'b1;
                if (len - sent <= 8) begin
                    last_bytes = len - sent;
                    tkeep = (8'hFF >> (8 - last_bytes));
                    tlast = 1'b1;
                end else begin
                    tkeep = 8'hFF;
                    tlast = 1'b0;
                end
                @(posedge clk);
                while (!tready) @(posedge clk);
                sent = sent + 8;
            end
            drv;
            tvalid = 1'b0; tlast = 1'b0; tkeep = 8'h0;
            frames = frames + 1;
        end
    endtask

    initial begin
        // GSR of the post-implementation netlist lasts 100 ns (glbl.v): release reset after it
        #200;
        repeat (10) @(posedge clk);
        if (IN_DLY > 0.0) rst <= #(IN_DLY) 1'b0; else rst = 1'b0;
        if (SEED != 0) lfsr = lfsr ^ SEED;
        repeat (4) @(posedge clk);
        if (WORKLOAD == 2) forever @(posedge clk);
        forever begin
            if (WORKLOAD == 1) send_frame(64, 1);
            else begin
                step_lfsr;
                nbytes = 60 + (lfsr[31:0] % 1455);
                send_frame(nbytes, 0);
            end
        end
    end

    axis_xgmii_tx_64 dut (
        .clk(clk), .rst(rst),
        .s_axis_tdata(tdata), .s_axis_tkeep(tkeep), .s_axis_tvalid(tvalid), .s_axis_tready(tready),
        .s_axis_tlast(tlast), .s_axis_tuser(1'b0),
        .xgmii_txd(xgmii_txd), .xgmii_txc(xgmii_txc),
        .ptp_ts(96'h0), .m_axis_ptp_ts(), .m_axis_ptp_ts_tag(), .m_axis_ptp_ts_valid(),
        .cfg_ifg(8'd12), .cfg_tx_enable(1'b1),
        .start_packet(start_packet), .error_underflow(error_underflow)
    );
endmodule
