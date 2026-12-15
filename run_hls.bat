@echo off
rem Vitis HLS flow for the MLP designs listed in run_hls.tcl.
rem Usage: run_hls.bat [csim^|syn^|all] ["design names" ^| all]
rem   run_hls.bat                          C sim + synthesis + co-sim of the baseline
rem   run_hls.bat all "e1_pipe e2_tree"    full flow for two designs
rem   run_hls.bat syn all                  C sim + synthesis of every design (no co-sim)
rem The HLS 2024.2 launcher needs tee.exe, which this install keeps under the Vitis folder.
set PATH=C:\Xilinx\Vitis\2024.2\tps\win64\msys64\usr\bin;%PATH%
set STEPS=%1
set ONLY=%~2
cd /d "%~dp0"
call C:\Xilinx\Vitis_HLS\2024.2\bin\vitis_hls.bat -f run_hls.tcl
