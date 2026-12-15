# MLP designs in Vitis HLS 2024.2. Run via run_hls.bat. Each design gets its own project folder.
# Env vars:
#   ONLY   design names to run, space separated, or "all" (default "baseline")
#   STEPS  "csim" | "syn" = csim + csynth | "all" = csim + csynth + cosim (default "all")
# A failing step is reported ("STEP FAILED") and the script moves on, so sweeps keep going.
# open_project -reset wipes the design's folder before running.
proc env_or {name def} { expr {[info exists ::env($name)] && $::env($name) ne "" ? $::env($name) : $def} }
set only  [env_or ONLY baseline]
set steps [env_or STEPS all]

# name      compiler flags                      HLS auto-pipelining (1 = tool default)
set designs {
	baseline  {}                                0
	ref_auto  {}                                1
	e1_pipe   {-DVARIANT=1}                     0
	e2_tree   {-DVARIANT=2}                     0
	e3_fx16   {-DVARIANT=2 -DFIXED -DDW=16}     0
}
# E4 bit-width sweep on the E3 structure
foreach w {6 8 10 12 14} { lappend designs e4_w$w "-DVARIANT=2 -DFIXED -DDW=$w" 0 }
# E5: 12-bit inputs/weights with a 12-fractional-bit accumulator
lappend designs e5_w12a12 {-DVARIANT=2 -DFIXED -DDW=12 -DAF=12} 0

proc step {name cmd} {
	if {[catch {uplevel #0 $cmd} err]} { puts "STEP FAILED: $name $cmd: $err"; return 0 }
	return 1
}

foreach {name cf auto} $designs {
	if {$only ne "all" && [lsearch -exact $only $name] < 0} continue
	puts "=== DESIGN $name ($cf, auto-pipelining $auto)"
	open_project -reset $name
	set_top mlp
	add_files mlp.cpp -cflags $cf
	add_files mlp.h
	add_files mlp_params.h
	add_files -tb mlp_tb.cpp -cflags $cf
	foreach f {test_x.txt test_y.txt py_logit.txt bound_x.txt bound_logit.txt} { add_files -tb $f }
	open_solution -reset solution1 -flow_target vivado
	set_part {xcku5p-ffvb676-2-e}
	create_clock -period 10 -name default
	if {!$auto} { config_compile -pipeline_loops 0 }

	step $name csim_design
	if {$steps eq "syn" || $steps eq "all"} { step $name csynth_design }
	if {$steps eq "all"} { step $name cosim_design }
	close_project
}
exit
