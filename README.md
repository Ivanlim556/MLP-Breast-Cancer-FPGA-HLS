# Breast-tumour classification with a neural network on FPGA (Vitis HLS)

SKEL4673 DSP Architectures, Individual Project, 2026/2027-1. Lim Wei Quan (A23KE5014).

A 30-8-1 ReLU network trained on the Breast Cancer Wisconsin (Diagnostic) dataset, implemented in C++ and synthesised with AMD Vitis HLS 2024.2 for a Kintex UltraScale+ xcku5p at 100 MHz. The final design (12-bit inputs and weights, 20-bit accumulator) takes 11 cycles (110 ns) per inference with 37 DSPs and the same 98.25% test accuracy as Python.

| Path | What it is |
|---|---|
| `task1.py` | Task 1: data split, training, hidden-size sweep, timing, export of `mlp_params.h` and the test files |
| `mlp.h`, `mlp.cpp`, `mlp_params.h` | The HLS kernel; every design variant is selected by compiler flags |
| `mlp_tb.cpp`, `mlp_bench.cpp` | Self-checking testbench and laptop benchmark (Task 2) |
| `run_cpp_checks.py` | Builds and runs the testbench and benchmark with the g++ bundled in Vitis |
| `run_hls.tcl`, `run_hls.bat` | Command-line HLS flow (C sim, synthesis, co-sim) for every design |
| `gui_cfg/<design>/hls_config.cfg` | The same designs as Vitis Unified IDE HLS components |
| `collect_results.py`, `results.md` | Results table of all designs |
| `<design>/solution1/syn/report`, `.../sim/report` | Synthesis and co-simulation reports of each design |
| `vivado/` | Implementation, netlist simulation and SAIF power scripts; post-route reports of the baseline and E5 |
| `report/` | Figures (`make_figures.py`) and the GUI screenshots |

Designs: `baseline` (float, sequential), `ref_auto` (tool defaults), `e1_pipe`, `e2_tree`, `e3_fx16`, `e4_w6`..`e4_w14` (bit-width sweep), `e5_w12a12` (final).

Run: `.venv\Scripts\python.exe task1.py`, then `python run_cpp_checks.py`, then in Command Prompt `run_hls.bat all "baseline e5_w12a12"` (needs Vitis HLS 2024.2 at `C:\Xilinx`).
