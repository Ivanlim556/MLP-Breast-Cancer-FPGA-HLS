"""Collect HLS results of every design folder into one table (results.md).
Run after run_hls.bat: .venv\\Scripts\\python.exe collect_results.py [design ...]
"""
import re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

CLOCK_NS = 10.0
LAPTOP_NS = 279  # C++ -O2 per inference, Task 2


def grab(path, pattern):
    try:
        m = re.search(pattern, Path(path).read_text(errors="ignore"))
        return m.groups() if m else None
    except FileNotFoundError:
        return None


def row(d):
    s = Path(d) / "solution1"
    r = {"design": d}
    csim = grab(s / "csim/report/mlp_csim.log",
                r"Test set:\s+(\d+)/(\d+).*?max \|err\| (\S+)[\s\S]*?accuracy (\S+)[\s\S]*?\*\*\* (PASS|FAIL)")
    r["csim"] = f"{csim[4]} (acc {float(csim[3])*100:.2f}%, err {float(csim[2]):.1e})" if csim else "-"
    x = s / "syn/report/csynth.xml"
    if x.exists():
        t = ET.parse(x).getroot()
        g = lambda p: t.findtext(p)
        r["lat_est"] = g(".//SummaryOfOverallLatency/Best-caseLatency")
        r["est_ns"] = float(g(".//SummaryOfTimingAnalysis/EstimatedClockPeriod"))
        res = t.find(".//AreaEstimates/Resources")
        for k in ("DSP", "LUT", "FF", "BRAM_18K"):
            r[k] = res.findtext(k)
    co = grab(s / "sim/report/mlp_cosim.rpt", r"Verilog\|\s*(\w+)\|\s*(\d+)\|\s*\d+\|\s*\d+\|\s*(\d+)")
    r["cosim"], r["lat"], r["ii"] = co if co else ("-", None, None)
    return r


designs = sys.argv[1:] or sorted(p.parent.name for p in Path(".").glob("*/solution1"))
rows = [row(d) for d in designs]
hdr = ("| Design | C sim | Co-sim | Latency (cycles, co-sim) | Interval | Latency at 100 MHz "
       "| FPGA time / laptop 279 ns | Est. clock (ns) / Fmax | DSP | LUT | FF | BRAM_18K |")
lines = [hdr, "|" + "---|" * (hdr.count("|") - 1)]
for r in rows:
    lat = r.get("lat") or r.get("lat_est")
    ns = int(lat) * CLOCK_NS if lat else None
    lines.append(
        f"| {r['design']} | {r['csim']} | {r['cosim']} | {r.get('lat') or '(est ' + str(r.get('lat_est')) + ')'} | {r.get('ii') or '-'} "
        f"| {f'{ns/1000:.2f} us' if ns else '-'} | {f'{ns/LAPTOP_NS:.2f}x' if ns else '-'} "
        f"| {r.get('est_ns', 0):.3f} / {1000/r['est_ns']:.1f} MHz | {r.get('DSP')} | {r.get('LUT')} | {r.get('FF')} | {r.get('BRAM_18K')} |"
        if "est_ns" in r else f"| {r['design']} | {r['csim']} | not synthesized |")
Path("results.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
