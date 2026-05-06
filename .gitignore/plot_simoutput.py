"""
plot_sim_output_kaiser26.py  —  run after vvp produces save_k26.data
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def bin32_to_signed(b):
    v = int(b, 2)
    return v - (1 << 32) if b[0] == '1' else v

try:
    with open("save_k26.data") as f:
        lines = [l.strip() for l in f if l.strip()]
    sim_out = np.array([bin32_to_signed(b) for b in lines])
    print(f"Loaded {len(sim_out)} samples from save_k26.data")
except FileNotFoundError:
    print("ERROR: save_k26.data not found. Run the Verilog simulation first.")
    exit(1)

# ── Rebuild Python Q15 reference ──────────────────────────────────────────────
FS_HZ, Ts, N_SAMPLES, Q_SHIFT = 15.9155, 1.0/15.9155, 159, 15
t = np.arange(N_SAMPLES) * Ts
x_scaled = np.clip(
    np.round((np.sin(2*np.pi*1.0*t) + np.sin(2*np.pi*2.5*t) +
              np.sin(2*np.pi*4.0*t) + np.sin(2*np.pi*6.0*t)) * 8000/4),
    -32768, 32767).astype(np.int16)

h = np.array([
     0.002255645781061745794998651959417657054,
    -0.000000767692313275608043791095429220217,
    -0.006550912213692028362999053570092655718,
     0.000001545161744056041156039930581367337,
     0.014118069345191094909885975994257023558,
    -0.000002469494514164635711877008802939137,
    -0.02682085195801061123749694352227379568,
     0.000003416277231468914372367095058646846,
     0.049047801188386051796097575561361736618,
    -0.000004238471759382207414428196667888216,
    -0.096733218011988628126651690308790421113,
     0.000004797850338696118252035990175974334,
     0.314874454570128303743103970191441476345,
     0.499613455336393230687974664760986343026,
     0.314874454570128303743103970191441476345,
     0.000004797850338696118252035990175974334,
    -0.096733218011988628126651690308790421113,
    -0.000004238471759382207414428196667888216,
     0.049047801188386051796097575561361736618,
     0.000003416277231468914372367095058646846,
    -0.02682085195801061123749694352227379568,
    -0.000002469494514164635711877008802939137,
     0.014118069345191094909885975994257023558,
     0.000001545161744056041156039930581367337,
    -0.006550912213692028362999053570092655718,
    -0.000000767692313275608043791095429220217,
     0.002255645781061745794998651959417657054,
])
h_q15  = np.round(h * 32768).astype(np.int64)
N_TAPS = len(h_q15)
delay, y_ref = np.zeros(N_TAPS-1, dtype=np.int64), []
for xn in x_scaled.astype(np.int64):
    acc = int(np.dot(h_q15, np.concatenate(([xn], delay))))
    y_ref.append(acc >> Q_SHIFT)
    delay = np.roll(delay, 1); delay[0] = xn
y_ref = np.array(y_ref)

n  = min(len(sim_out), len(y_ref))
diff = sim_out[:n] - y_ref[:n]
max_err = int(np.max(np.abs(diff)))
print(f"\nVerification:")
print(f"  Max error (Verilog − Python): {max_err} counts")
print(f"  Mean error                  : {np.mean(np.abs(diff)):.4f} counts")
if max_err <= 1:
    print("  PASS — Verilog matches Python Q15 reference within ±1 count")
else:
    print("  FAIL — check RTL for bugs")

# ── Style ─────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 9,
    'axes.facecolor': 'white', 'figure.facecolor': 'white',
    'axes.edgecolor': '#555555', 'axes.linewidth': 0.8,
    'axes.grid': True, 'grid.color': '#dddddd',
    'grid.linewidth': 0.6, 'grid.linestyle': '--',
    'xtick.color': '#333333', 'ytick.color': '#333333',
    'xtick.direction': 'out', 'ytick.direction': 'out',
    'legend.framealpha': 1.0, 'legend.edgecolor': '#bbbbbb',
})

BLUE  = '#1f6fad'
GREEN = '#2a7d4f'
RED   = '#b83232'
GREY  = '#444444'

fig, axes = plt.subplots(4, 1, figsize=(14, 11), facecolor='white')
fig.subplots_adjust(hspace=0.52, left=0.08, right=0.97, top=0.93, bottom=0.06)

def fmt(ax, title, xl, yl):
    ax.set_title(title, fontsize=9, fontweight='bold', color='#111111', pad=5)
    ax.set_xlabel(xl, fontsize=8); ax.set_ylabel(yl, fontsize=8)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

# Panel 1 — Input
axes[0].plot(x_scaled, color=BLUE, lw=0.9)
axes[0].axhline(0, color='#aaaaaa', lw=0.5)
fmt(axes[0],
    'Input Signal:  x(t) = sin(2π·1t) + sin(2π·2.5t) + sin(2π·4t) + sin(2π·6t)',
    'Sample index', 'Amplitude  [ADC counts]')

# Panel 2 — Python Q15 reference
axes[1].plot(y_ref, color=GREEN, lw=0.9, label='Python Q15 fixed-point (expected Verilog output)')
axes[1].axhline(0, color='#aaaaaa', lw=0.5)
axes[1].annotate('13-sample startup transient\n(group delay)', xy=(13, y_ref[13]),
                 xytext=(25, y_ref[13]*0.55), fontsize=7.5, color=GREY,
                 arrowprops=dict(arrowstyle='->', color='#888888', lw=0.8))
fmt(axes[1],
    'Filtered Output — Python Q15 Reference  (1 Hz + 2.5 Hz pass | 4 Hz at −6.4 dB | 6 Hz removed)',
    'Sample index', 'Amplitude  [ADC counts]')
axes[1].legend(loc='upper right')

# Panel 3 — Verilog vs Python overlay
axes[2].plot(y_ref[:n],    color=GREEN, lw=1.0, alpha=0.9, label='Python Q15 reference')
axes[2].plot(sim_out[:n],  color=BLUE,  lw=0.9, ls='--',   label='Verilog simulation output')
axes[2].axhline(0, color='#aaaaaa', lw=0.5)
fmt(axes[2], 'Verilog vs Python Overlay  (lines should be identical)',
    'Sample index', 'Amplitude  [ADC counts]')
axes[2].legend(loc='upper right')

# Panel 4 — Error
axes[3].plot(diff, color=RED, lw=0.85)
axes[3].axhline(0, color='#555555', lw=0.7, ls='--')
axes[3].fill_between(range(len(diff)), diff, 0, color=RED, alpha=0.15)
result_txt = 'PASS  ✓ — within ±1 count (Q15 rounding)' if max_err <= 1 \
             else f'FAIL  ✗ — max error = {max_err} counts, check RTL'
result_col = GREEN if max_err <= 1 else RED
axes[3].text(0.98, 0.92, result_txt, transform=axes[3].transAxes,
             ha='right', va='top', fontsize=8.5, color=result_col, fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.4', fc='white', ec=result_col, lw=1.2))
fmt(axes[3], f'Error: Verilog − Python  (max = {max_err} count, should be ≤ 1)',
    'Sample index', 'Error  [counts]')

fig.suptitle('Kaiser Order-26 FIR — Post-Simulation Verification',
             fontsize=11, fontweight='bold', color='#111111')

plt.savefig("sim_output_kaiser26.png", dpi=150, bbox_inches='tight', facecolor='white')
print("sim_output_kaiser26.png saved.")