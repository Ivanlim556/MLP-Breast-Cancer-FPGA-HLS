# Task 2 from PyCharm: build and run the C++ testbench and the laptop benchmark with the g++ bundled in Vitis.
# Right-click > Run 'run_cpp_checks'. Same commands as step 2 of PROJECT_EXPLAINED.html.
# Order: 10-bit (expected FAIL) first, so the last run (float) leaves cpp_logit.txt as the float output.
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GPP_DIR = r"C:\Xilinx\Vitis\2024.2\tps\mingw\10.0.0\win64.o\nt\bin"
AP_INC = r"-IC:\Xilinx\Vitis\2024.2\include"
env = dict(os.environ, PATH=GPP_DIR + os.pathsep + os.environ["PATH"])

def run(title, args, show=True):
    print(f"\n===== {title}\n> {' '.join(args)}", flush=True)
    r = subprocess.run(args, cwd=HERE, env=env, capture_output=True, text=True)
    if show:
        out = r.stdout.strip().splitlines()
        print("\n".join(out if len(out) <= 12 else out[:3] + ["   ..."] + out[-6:]))
    if r.returncode and r.stderr.strip() and "warning" not in r.stderr:
        print(r.stderr.strip())
    return r.returncode

def build(exe, files, flags=()):
    return run(f"build {exe}", [os.path.join(GPP_DIR, "g++.exe"), "-O2", *flags, *files, "-o", exe], show=False)

FX = "-DVARIANT=2 -DFIXED".split()
results = {}
assert build("mlp_tb_w10.exe", ["mlp.cpp", "mlp_tb.cpp"], [AP_INC, *FX, "-DDW=10"]) == 0
results["10-bit fixed (too narrow, expect FAIL)"] = run("testbench, 10-bit fixed point", [os.path.join(HERE, "mlp_tb_w10.exe")])
assert build("mlp_tb_e5.exe", ["mlp.cpp", "mlp_tb.cpp"], [AP_INC, *FX, "-DDW=12", "-DAF=12"]) == 0
results["E5 12-bit fixed (expect PASS)"] = run("testbench, E5 (12-bit, 12-fraction-bit accumulator)", [os.path.join(HERE, "mlp_tb_e5.exe")])
assert build("mlp_tb.exe", ["mlp.cpp", "mlp_tb.cpp"]) == 0
results["float (expect PASS)"] = run("testbench, float (the C++ baseline)", [os.path.join(HERE, "mlp_tb.exe")])
assert build("mlp_bench.exe", ["mlp.cpp", "mlp_bench.cpp"]) == 0
for i in range(3):
    run(f"laptop benchmark, run {i + 1} of 3 (quote the best)", [os.path.join(HERE, "mlp_bench.exe")])

print("\n===== summary (testbench exit code 0 = PASS, 1 = FAIL)")
for k, v in results.items():
    print(f"  {k:42s} {'PASS' if v == 0 else 'FAIL'}")
ok = [results[k] for k in results] == [1, 0, 0]
print("All as expected." if ok else "Something is NOT as expected: check the output above.")
sys.exit(0 if ok else 1)
