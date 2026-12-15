"""Data for the netlist power simulation, and a check of its outputs. Run from the project root:
  .venv\\Scripts\\python.exe vivado\\power_io.py hex                      -> vivado/x_float.hex, vivado/x_fx12.hex
  .venv\\Scripts\\python.exe vivado\\power_io.py check <project> <e5|float>
The check compares the post-route netlist's ap_return values (vivado/<project>/sim/ret_out.txt) with
the C model's logits (vivado/ref_<kind>.txt, made by the C testbench) and with Python (py_logit.txt).
"""
import sys
import numpy as np

x = np.loadtxt("test_x.txt").astype(np.float32).ravel()   # 114 x 30, row by row, as the testbench reads it

if sys.argv[1] == "hex":
    with open("vivado/x_float.hex", "w") as f:
        f.writelines(f"{v:08x}\n" for v in x.view(np.uint32))
    # ap_fixed<12,5,AP_RND,AP_SAT>: 7 fractional bits, round half up, saturate to 12-bit two's complement
    q = np.clip(np.floor(x.astype(np.float64) * 128 + 0.5), -2048, 2047).astype(np.int64) & 0xFFF
    with open("vivado/x_fx12.hex", "w") as f:
        f.writelines(f"{v:03x}\n" for v in q)
    print("wrote vivado/x_float.hex, vivado/x_fx12.hex", len(x), "values")
else:
    proj, kind = sys.argv[2], sys.argv[3]
    raw = [int(l, 16) for l in open(f"vivado/{proj}/sim/ret_out.txt") if l.strip()]
    if kind == "e5":   # ap_fixed<20,8>: 12 fractional bits, two's complement
        out = np.array([(v - (1 << 20) if v >> 19 else v) / 4096 for v in raw])
    else:
        out = np.array(raw, dtype=np.uint32).view(np.float32).astype(np.float64)
    ref, py = np.loadtxt(f"vivado/ref_{kind}.txt"), np.loadtxt("py_logit.txt")
    y = np.loadtxt("test_y.txt")
    cyc = int(open(f"vivado/{proj}/sim/cycles.txt").read())
    print(f"{proj}: {len(out)} outputs, max |netlist - C model| = {np.abs(out - ref).max():.3g}, "
          f"max |netlist - Python| = {np.abs(out - py).max():.3g}, "
          f"accuracy {((out > 0) == (y > 0.5)).mean():.4f}, classes equal to Python: {((out > 0) == (py > 0)).all()}, "
          f"{cyc} cycles for {len(out)} inferences ({cyc / len(out):.1f} per inference)")
