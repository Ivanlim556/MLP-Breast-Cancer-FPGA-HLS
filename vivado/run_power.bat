@echo off
rem Activity-based (SAIF) power at the 10 ns clock. Usage: vivado\run_power.bat <HLS project> <e5|float>
rem Needs vivado\<project>\routed.dcp and funcsim.v (vivado\run_vivado.bat) and the hex files
rem (.venv\Scripts\python.exe vivado\power_io.py hex). Then check outputs: power_io.py check <project> <e5|float>
setlocal
set PROJ=%1
set KIND=%2
set VIV=C:\Xilinx\Vivado\2024.2\bin
cd /d "%~dp0.."
set W=vivado\%PROJ%\sim
if not exist %W% mkdir %W%
pushd %W%
> defs.vh echo `define PERIOD_NS 10
if "%KIND%"=="e5" (
  >> defs.vh echo `define E5
  >> defs.vh echo `define HEXFILE "../../x_fx12.hex"
) else (
  >> defs.vh echo `define HEXFILE "../../x_float.hex"
)
call %VIV%\xvlog.bat ..\funcsim.v ..\..\power_tb.v %VIV%\..\data\verilog\src\glbl.v
call %VIV%\xelab.bat -L unisims_ver -debug typical tb glbl -s sim
call %VIV%\xsim.bat sim -tclbatch ../../saif.tcl
popd
call %VIV%\vivado.bat -mode batch -nojournal -log vivado\%PROJ%\power.log -source vivado\power_report.tcl
echo Finished. See vivado\%PROJ%\power_saif.rpt
