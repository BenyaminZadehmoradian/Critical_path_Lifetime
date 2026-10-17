// Four-LUT ring oscillator of one slice, functionally identical to the RO of Herkle, Mandry,
// Becker, Ortmanns, HOST 2019 (github.com/IFM-Ulm/ro-pr-fw @ b091f03, src/hdl/ro4.v), whose
// silicon frequencies on 21 Zybo boards (XC7Z010) are public (OPARU 10.18725/OPARU-14107).
// Written here from the published INIT values and connections (no code copied):
//   D: INIT BBBBBBBBAAAAAAAA, I0 = c[0], I1 = enable, I5 = c[1]  -> buffer of I0 when enabled
//   C: INIT 0000FFFF0000FFFF, I4 = c[3]                           -> inverter
//   B: INIT 00000000FFFFFFFF, I5 = c[2]                           -> inverter
//   A: INIT 00FF00FF00FF00FF, I3 = c[1]                           -> inverter
// Loop c[0] -> D.I0 -> c[3] -> C.I4 -> c[2] -> B.I5 -> c[1] -> A.I3 -> c[0]; c[1] also feeds
// D.I5 (second feedback of the paper). With LOCK_PINS I0:A1 .. I5:A6 (as in the paper's Tcl)
// the loop enters the LUTs on physical pins A1 (D), A5 (C), A6 (B), A4 (A).
`timescale 1ns / 1ps
module ulm_ro4 (input wire enable, output wire out);
    (* dont_touch = "yes" *) wire [3:0] c;
    assign out = c[0];
    (* dont_touch = "yes" *) LUT6 #(.INIT(64'hBBBBBBBBAAAAAAAA)) lut_D (.O(c[3]), .I5(c[1]), .I4(1'b0), .I3(1'b0), .I2(1'b0), .I1(enable), .I0(c[0]));
    (* dont_touch = "yes" *) LUT6 #(.INIT(64'h0000FFFF0000FFFF)) lut_C (.O(c[2]), .I5(1'b0), .I4(c[3]), .I3(1'b0), .I2(1'b0), .I1(1'b0), .I0(1'b0));
    (* dont_touch = "yes" *) LUT6 #(.INIT(64'h00000000FFFFFFFF)) lut_B (.O(c[1]), .I5(c[2]), .I4(1'b0), .I3(1'b0), .I2(1'b0), .I1(1'b0), .I0(1'b0));
    (* dont_touch = "yes" *) LUT6 #(.INIT(64'h00FF00FF00FF00FF)) lut_A (.O(c[0]), .I5(1'b0), .I4(1'b0), .I3(c[1]), .I2(1'b0), .I1(1'b0), .I0(1'b0));
endmodule
