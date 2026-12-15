# Power of the routed design env(PROJ) using the SAIF activity from vivado\run_power.bat (10 ns clock)
set proj $::env(PROJ)
open_checkpoint vivado/$proj/routed.dcp
create_clock -period 10 -name ap_clk [get_ports ap_clk]
read_saif -strip_path tb/dut vivado/$proj/sim/power.saif
report_power -file vivado/$proj/power_saif.rpt
# no exit: batch mode (the .bat files) ends by itself, and in the Vivado GUI the window stays open
