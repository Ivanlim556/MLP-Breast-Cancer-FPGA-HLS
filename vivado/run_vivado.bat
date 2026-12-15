@echo off
rem Export one HLS design and implement it in Vivado. Usage: vivado\run_vivado.bat <HLS project>
rem Example: vivado\run_vivado.bat e5_w12a12   (reports in vivado\e5_w12a12\, about 5-10 min)
setlocal
set PATH=C:\Xilinx\Vitis\2024.2\tps\win64\msys64\usr\bin;%PATH%
set PROJ=%1
cd /d "%~dp0.."
call C:\Xilinx\Vitis_HLS\2024.2\bin\vitis_hls.bat -f vivado\export_hls.tcl
call C:\Xilinx\Vivado\2024.2\bin\vivado.bat -mode batch -nojournal -log vivado\%PROJ%\vivado.log -source vivado\run_vivado.tcl
echo Finished. See vivado\%PROJ%\utilization.rpt, timing.rpt, power_vectorless.rpt
