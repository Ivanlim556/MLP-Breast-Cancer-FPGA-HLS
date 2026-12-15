# Report figures from the recorded results (PROJECT_NOTES.md / results.md). Run from the project root:
#   .venv\Scripts\python.exe report\make_figures.py      -> report\fig_*.png
# If your rerun gives different numbers, edit the lists below and rerun.
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans"})
BLUE, ORANGE, GREY, GREEN, RED = "#2b6cb0", "#dd6b20", "#718096", "#2f855a", "#c53030"

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight")
    plt.close(fig)

# 1. System block diagram: host / FPGA boundary
def box(ax, x, y, w, h, text, fc, ec="#2d3748", fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight="bold" if bold else "normal")

def arrow(ax, x0, y0, x1, y1, label=None, dy=0.12):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="-|>", lw=1.3, color="#2d3748"))
    if label:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 + dy, label, ha="center", va="bottom", fontsize=8)

fig, ax = plt.subplots(figsize=(10, 3.2))
ax.set_xlim(0, 10.4); ax.set_ylim(0, 3.2); ax.axis("off")
ax.add_patch(FancyBboxPatch((0.1, 0.25), 3.3, 2.7, boxstyle="round,pad=0.02", fc="#ebf4ff", ec=BLUE, lw=1.5, ls="--"))
ax.text(1.75, 2.75, "HOST (Python / CPU)", ha="center", fontsize=9, weight="bold", color=BLUE)
ax.add_patch(FancyBboxPatch((3.85, 0.25), 4.6, 2.7, boxstyle="round,pad=0.02", fc="#fffaf0", ec=ORANGE, lw=1.5, ls="--"))
ax.text(6.15, 2.75, "FPGA KERNEL  mlp()  (Vitis HLS)", ha="center", fontsize=9, weight="bold", color=ORANGE)
box(ax, 0.3, 1.55, 2.9, 0.85, "30 tumour features\n(raw values)", "white")
box(ax, 0.3, 0.45, 2.9, 0.85, "StandardScaler\n(x - mean) / scale\n(train-set mean, scale)", "white", fs=8)
arrow(ax, 1.75, 1.55, 1.75, 1.3)
box(ax, 4.05, 0.9, 1.9, 1.3, "Hidden layer\n8 neurons\n30x8 MAC + bias\n+ ReLU", "white", fs=8)
box(ax, 6.4, 0.9, 1.85, 1.3, "Output layer\n8x1 MAC + bias\n-> logit z", "white", fs=8)
arrow(ax, 3.2, 0.87, 4.05, 1.4)
ax.text(3.55, 0.75, "x[30]", fontsize=8, ha="center")
arrow(ax, 5.95, 1.55, 6.4, 1.55, "h[8]")
box(ax, 8.75, 0.9, 1.55, 1.3, "class =\nmalignant\nif z > 0\nelse benign", "#f0fff4", fs=8)
arrow(ax, 8.25, 1.55, 8.75, 1.55, "z")
ax.text(9.52, 0.55, "(host)", ha="center", fontsize=8, color=BLUE)
save(fig, "fig_system.png")

# 2. Hidden-size sweep on the validation split (Task 1)
cfg = json.load(open(os.path.join(OUT, "..", "task1_config.json")))
sw = cfg["sweep"] if isinstance(cfg["sweep"], list) else eval(cfg["sweep"])
labels = ["(" + ",".join(str(h) for h in s["hidden"]) + ")" for s in sw]
acc = [100 * s["val_acc"] for s in sw]
par = [s["params"] for s in sw]
fig, ax = plt.subplots(figsize=(6.4, 2.6))
cols = [ORANGE if l == "(8)" else BLUE for l in labels]
b = ax.bar(labels, acc, color=cols)
for r, a, p in zip(b, acc, par):
    ax.text(r.get_x() + r.get_width() / 2, a + 0.15, f"{a:.1f}%\n{p} params", ha="center", fontsize=8)
ax.set_ylim(92, 100.5); ax.set_ylabel("Validation accuracy (%)"); ax.set_xlabel("Hidden layer sizes")
ax.axhline(max(acc) - 1, color=GREY, ls="--", lw=1)
ax.text(-0.45, max(acc) - 0.9, "best - 1 point", ha="left", fontsize=8, color=GREY)
ax.spines[["top", "right"]].set_visible(False)
save(fig, "fig_sweep.png")

# 3. Addition chain vs balanced adder tree (8 inputs shown)
fig, axs = plt.subplots(1, 2, figsize=(9, 3.0))
for ax in axs:
    ax.axis("off"); ax.set_xlim(-0.5, 8.5); ax.set_ylim(-0.6, 8)
ax = axs[0]; ax.set_title("Chain: acc += p[i]  (7 adders in series)", fontsize=9)
for i in range(8):
    ax.text(i, 7.3, f"p{i}", ha="center", fontsize=8)
px, py = 0, 7.0
for k in range(1, 8):
    y = 7 - k * 0.95
    ax.add_patch(plt.Circle((k, y), 0.3, fc="#ebf4ff", ec=BLUE)); ax.text(k, y, "+", ha="center", va="center")
    ax.plot([px, k - 0.2], [py, y + 0.2], color="#2d3748", lw=1); ax.plot([k, k], [7.1, y + 0.3], color="#2d3748", lw=1)
    px, py = k, y
ax.annotate("", (7, -0.5), (7, py - 0.3), arrowprops=dict(arrowstyle="-|>"))
ax.text(1.5, 0.3, "depth = 7 additions\n(30 products: 29 deep)", fontsize=8, color=RED)
ax = axs[1]; ax.set_title("Balanced tree  (same 7 adders, 3 levels)", fontsize=9)
xs = [i for i in range(8)]
for i in xs:
    ax.text(i, 7.3, f"p{i}", ha="center", fontsize=8)
level, ys = xs, 7.0
for lv in range(3):
    nxt, y = [], 6.9 - (lv + 1) * 2.0
    for a, c in zip(level[0::2], level[1::2]):
        m = (a + c) / 2
        ax.add_patch(plt.Circle((m, y), 0.3, fc="#fffaf0", ec=ORANGE)); ax.text(m, y, "+", ha="center", va="center")
        ax.plot([a, m - 0.2], [ys, y + 0.2], color="#2d3748", lw=1); ax.plot([c, m + 0.2], [ys, y + 0.2], color="#2d3748", lw=1)
        nxt.append(m)
    level, ys = nxt, y - 0.3
ax.annotate("", (level[0], -0.5), (level[0], ys), arrowprops=dict(arrowstyle="-|>"))
ax.text(5.3, 0.3, "depth = 3 levels\n(30 products: 5 levels)", fontsize=8, color=GREEN)
save(fig, "fig_tree.png")

# 4. Latency and DSP per design (HLS co-sim / synthesis, 10 ns clock)
names = ["baseline", "ref_auto", "E1", "E2", "E3 (16b)", "E5 (12b)"]
lat = [2266, 181, 169, 57, 11, 11]
dsp = [5, 150, 150, 150, 37, 37]
fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.0))
ax = axs[0]
cl = [GREY, GREY, BLUE, BLUE, GREEN, ORANGE]
b = ax.bar(names, lat, color=cl); ax.set_yscale("log"); ax.set_ylim(5, 6000)
for r, v in zip(b, lat):
    ax.text(r.get_x() + r.get_width() / 2, v * 1.15, str(v), ha="center", fontsize=8)
ax.axhline(27.9, color=RED, ls="--", lw=1.2); ax.text(-0.4, 20, "laptop C++ 279 ns = 27.9 cycles", ha="left", fontsize=8, color=RED)
ax.set_ylabel("Latency (cycles, log scale)"); ax.set_title("Latency per inference (C/RTL co-sim)", fontsize=9)
ax.tick_params(axis="x", labelsize=8)
ax = axs[1]
b = ax.bar(names, dsp, color=cl); ax.set_ylim(0, 175)
for r, v in zip(b, dsp):
    ax.text(r.get_x() + r.get_width() / 2, v + 3, str(v), ha="center", fontsize=8)
ax.axhline(150, color=GREY, ls=":", lw=1)
ax.set_ylabel("DSP slices (HLS estimate)"); ax.set_title("DSP use", fontsize=9); ax.tick_params(axis="x", labelsize=8)
for a in axs:
    a.spines[["top", "right"]].set_visible(False)
save(fig, "fig_latency_dsp.png")

# 5. E4 bit-width sweep (C sim quality, HLS synthesis resources) + E3/E5
w = [6, 8, 10, 12, 14, 16]
accw = [40.35, 93.86, 95.61, 98.25, 98.25, 98.25]
errw = [13, 6.2, 1.7, 0.42, 0.10, 0.026]
dspw = [0, 6, 7, 37, 37, 37]
lutw = [1659, 2066, 2778, 1116, 1182, 1275]
fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.0)); fig.subplots_adjust(wspace=0.45)
ax = axs[0]
ax.plot(w, errw, "o-", color=BLUE, label="E4: accumulator frac. bits = DW - 5")
for x_, e_, a_ in zip(w, errw, accw):
    ax.text(x_, e_ * 1.6, f"acc {a_:.2f}%", ha="center", fontsize=7, color=GREEN if a_ >= 97 else RED)
ax.set_yscale("log"); ax.set_ylim(0.01, 60); ax.axhline(0.05, color=RED, ls="--", lw=1); ax.text(15.9, 0.058, "tolerance 0.05", fontsize=8, color=RED, ha="right")
ax.plot([12], [0.036], "*", ms=13, color=ORANGE, ls="none", label="E5: DW 12, 12 frac. bits (0.036)")
ax.set_xlabel("Input/weight width DW (bits)"); ax.set_ylabel("Max |logit error| vs Python")
ax.legend(loc="upper right", fontsize=7); ax.set_title("Quality vs width (C simulation)", fontsize=9)
ax = axs[1]
ax.plot(w, lutw, "o-", color=BLUE, label="LUT"); ax.set_xlabel("Input/weight width DW (bits)"); ax.set_ylabel("LUT", color=BLUE)
ax3 = ax.twinx(); ax3.plot(w, dspw, "s--", color=ORANGE, label="DSP"); ax3.set_ylabel("DSP", color=ORANGE); ax3.set_ylim(-2, 45)
ax.set_title("Resources vs width (HLS estimate)", fontsize=9)
save(fig, "fig_bitwidth.png")
print("figures written to", OUT)
