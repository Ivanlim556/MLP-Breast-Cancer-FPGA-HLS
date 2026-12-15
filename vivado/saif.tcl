open_saif power.saif
log_saif [get_objects -r /tb/dut/*]
run all
close_saif
quit
