`timescale 1ns/1ps
`include "defs.vh"   // written by run_power.bat: PERIOD_NS, HEXFILE, and `define E5 for the E5 design
// Drives the post-route netlist (funcsim.v) with the 114 real test inputs, one inference at a time,
// so Vivado gets realistic switching activity (SAIF). Writes each ap_return to ret_out.txt and the
// number of clock cycles from the first ap_start to the last ap_done to cycles.txt.
// Handshake (ap_ctrl_hs): hold ap_start until ap_ready, take ap_return in the ap_done cycle.
module tb;
  localparam N = 114, F = 30;
`ifdef E5
  localparam W = 12, RW = 20;     // ap_fixed<12,5> inputs, ap_fixed<20,8> result
`else
  localparam W = 32, RW = 32;     // float
`endif
  reg clk = 0, rst = 1, start = 0;
  wire done, idle, ready;
  wire [RW-1:0] ret;
  reg [W-1:0] mem [0:N*F-1];
  integer s, k, fo, cyc = 0, t0, got;
  always #(`PERIOD_NS / 2.0) clk = ~clk;
  always @(posedge clk) cyc = cyc + 1;

`ifdef E5
  reg [F*W-1:0] xv = 0;           // 30 separate input ports
  mlp dut (.ap_clk(clk), .ap_rst(rst), .ap_start(start), .ap_done(done), .ap_idle(idle),
    .ap_ready(ready), .ap_return(ret),
    .x_0(xv[0*W +: W]),   .x_1(xv[1*W +: W]),   .x_2(xv[2*W +: W]),   .x_3(xv[3*W +: W]),
    .x_4(xv[4*W +: W]),   .x_5(xv[5*W +: W]),   .x_6(xv[6*W +: W]),   .x_7(xv[7*W +: W]),
    .x_8(xv[8*W +: W]),   .x_9(xv[9*W +: W]),   .x_10(xv[10*W +: W]), .x_11(xv[11*W +: W]),
    .x_12(xv[12*W +: W]), .x_13(xv[13*W +: W]), .x_14(xv[14*W +: W]), .x_15(xv[15*W +: W]),
    .x_16(xv[16*W +: W]), .x_17(xv[17*W +: W]), .x_18(xv[18*W +: W]), .x_19(xv[19*W +: W]),
    .x_20(xv[20*W +: W]), .x_21(xv[21*W +: W]), .x_22(xv[22*W +: W]), .x_23(xv[23*W +: W]),
    .x_24(xv[24*W +: W]), .x_25(xv[25*W +: W]), .x_26(xv[26*W +: W]), .x_27(xv[27*W +: W]),
    .x_28(xv[28*W +: W]), .x_29(xv[29*W +: W]));
`else
  wire [4:0] addr;                // baseline: x is a RAM with one read port, 1-cycle read latency
  wire ce;
  reg [W-1:0] q = 0;
  always @(posedge clk) if (ce) q <= mem[s*F + addr];
  mlp dut (.ap_clk(clk), .ap_rst(rst), .ap_start(start), .ap_done(done), .ap_idle(idle),
    .ap_ready(ready), .ap_return(ret), .x_address0(addr), .x_ce0(ce), .x_q0(q));
`endif

  initial begin
    $readmemh(`HEXFILE, mem);
    fo = $fopen("ret_out.txt", "w");
    s = 0;
    repeat (5) @(negedge clk);
    rst = 0;
    @(negedge clk);
    t0 = cyc;
    for (s = 0; s < N; s = s + 1) begin
`ifdef E5
      for (k = 0; k < F; k = k + 1) xv[k*W +: W] = mem[s*F + k];
`endif
      start = 1;
      got = 0;
      while (!got) begin
        @(negedge clk);                     // mid-cycle: DUT outputs are stable
        if (ready) start = 0;               // inputs taken at the next edge; no new transaction
        if (done) begin $fdisplay(fo, "%h", ret); got = 1; end
      end
    end
    $fclose(fo);
    fo = $fopen("cycles.txt", "w");
    $fdisplay(fo, "%0d", cyc - t0);
    $fclose(fo);
    repeat (2) @(negedge clk);
    $finish;
  end
endmodule
