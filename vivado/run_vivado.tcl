# Out-of-context synthesis + place + route of the HLS RTL of env(PROJ), then reports (same part and
# 10 ns clock as HLS). Outputs in vivado/<PROJ>/. Run from the project root via vivado\run_vivado.bat.
set part xcku5p-ffvb676-2-e
set proj $::env(PROJ)
# RTL from the Tcl flow by default; set env(RTL) to use a Vitis GUI component instead (after its PACKAGE step)
set rtl  [expr {[info exists ::env(RTL)] && $::env(RTL) ne "" ? $::env(RTL) : "$proj/solution1/impl/verilog"}]
set out  vivado/$proj
file mkdir $out
read_verilog [glob $rtl/*.v]
foreach f [glob -nocomplain $rtl/*.tcl] { source $f }   ;# HLS float operators (fadd/fmul) as Vivado IP
synth_design -top mlp -part $part -mode out_of_context
create_clock -period 10 -name ap_clk [get_ports ap_clk]
opt_design
place_design
route_design
report_utilization    -file $out/utilization.rpt
report_timing_summary -file $out/timing.rpt
report_power          -file $out/power_vectorless.rpt
write_checkpoint -force $out/routed.dcp
write_verilog -force -mode funcsim $out/funcsim.v
# no exit: batch mode (the .bat files) ends by itself, and in the Vivado GUI the window stays open
