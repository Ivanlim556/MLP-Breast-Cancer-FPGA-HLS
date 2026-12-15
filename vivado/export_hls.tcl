# Export the RTL of HLS project env(PROJ) (run from the project root via vivado\run_vivado.bat)
set proj $::env(PROJ)
open_project $proj
open_solution solution1
file mkdir vivado/$proj
export_design -rtl verilog -format ip_catalog -output vivado/$proj/mlp_ip.zip
exit
