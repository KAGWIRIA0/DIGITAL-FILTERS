"""
generate_input_kaiser26.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

FS_HZ, Ts = 15.9155, 1.0/15.9155
N_SAMPLES, AMPLITUDE, Q_SHIFT = 159, 8000, 15
F1, F2, F3, F4 = 1.0, 2.5, 4.0, 6.0
F_PASS, F_STOP = 3.1831, 4.7746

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
h_q15, N_TAPS = np.round(h * 32768).astype(np.int64), len(h)

t     = np.arange(N_SAMPLES) * Ts
x_1hz = np.sin(2*np.pi*F1*t); x_2p5 = np.sin(2*np.pi*F2*t)
x_4hz = np.sin(2*np.pi*F3*t); x_6hz = np.sin(2*np.pi*F4*t)
x_scaled = np.clip(np.round((x_1hz+x_2p5+x_4hz+x_6hz)*AMPLITUDE/4),
                   -32768, 32767).astype(np.int16)

with open("input_kaiser26.data", "w") as f:
    for v in x_scaled:
        f.write(format(int(v)&0xFFFF,'016b') + "\n")
print(f"input_kaiser26.data written ({N_SAMPLES} samples).")

delay, y_fixed, y_float = np.zeros(N_TAPS-1, dtype=np.int64), [], []
for xn in x_scaled.astype(np.int64):
    tap = np.concatenate(([xn], delay))
    y_fixed.append(int(np.dot(h_q15, tap)) >> Q_SHIFT)
    y_float.append(float(np.dot(h, tap.astype(float))))
    delay = np.roll(delay, 1); delay[0] = xn
y_fixed, y_float = np.array(y_fixed), np.array(y_float)

NFFT    = 4096
h_pad   = np.zeros(NFFT); h_pad[:N_TAPS] = h
H_db    = 20*np.log10(np.abs(np.fft.rfft(h_pad)) + 1e-12)
freq_hz = np.fft.rfftfreq(NFFT, d=Ts)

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
    'legend.fontsize': 8,
})

BLUE   = '#1f6fad'
GREEN  = '#2a7d4f'
AMBER  = '#c47d0e'
RED    = '#b83232'
GREY   = '#444444'
LGREY  = '#888888'

fig = plt.figure(figsize=(14, 11))
gs  = GridSpec(3, 2, figure=fig, hspace=0.55, wspace=0.30,
               left=0.07, right=0.97, top=0.93, bottom=0.06)

def fmt(ax, title, xl, yl):
    ax.set_title(title, fontsize=9, fontweight='bold', color='#111111', pad=5)
    ax.set_xlabel(xl, fontsize=8); ax.set_ylabel(yl, fontsize=8)
    ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)

# Panel 1 — Input signal
ax1 = fig.add_subplot(gs[0, :])
ax1.plot(t, x_scaled,          color=BLUE,  lw=1.0, label='x(t) composite', zorder=4)
ax1.plot(t, x_1hz*AMPLITUDE/4, color=GREEN, lw=0.8, ls='--', alpha=0.75, label='1.0 Hz (passband)')
ax1.plot(t, x_2p5*AMPLITUDE/4, color=GREY,  lw=0.8, ls='--', alpha=0.75, label='2.5 Hz (passband)')
ax1.plot(t, x_4hz*AMPLITUDE/4, color=AMBER, lw=0.8, ls='--', alpha=0.75, label='4.0 Hz (transition)')
ax1.plot(t, x_6hz*AMPLITUDE/4, color=RED,   lw=0.8, ls='--', alpha=0.75, label='6.0 Hz (stopband)')
ax1.axhline(0, color=LGREY, lw=0.5)
fmt(ax1,'Input Signal:  x(t) = sin(2π·1t) + sin(2π·2.5t) + sin(2π·4t) + sin(2π·6t)',
    'Time  [s]','Amplitude  [ADC counts]')
ax1.legend(ncol=3, loc='upper right')
ax1.set_xlim(t[0], t[-1])

# Panel 2 — Frequency response
ax2 = fig.add_subplot(gs[1, 0])
mask = freq_hz <= FS_HZ/2
ax2.plot(freq_hz[mask], H_db[mask], color=BLUE, lw=1.4)
ax2.axvline(F_PASS, color=GREEN, lw=1.2, ls='--', label=f'Fp = {F_PASS} Hz')
ax2.axvline(F_STOP, color=RED,   lw=1.2, ls='--', label=f'Fst = {F_STOP} Hz')
ax2.axhline(-0.1,    color=GREEN, lw=0.8, ls=':', alpha=0.9, label='Ap = −0.1 dB')
ax2.axhline(-44.797, color=RED,   lw=0.8, ls=':', alpha=0.9, label='As = −44.8 dB')
for f, col, lbl in [(F1,GREEN,'1 Hz'),(F2,GREY,'2.5 Hz'),(F3,AMBER,'4 Hz'),(F4,RED,'6 Hz')]:
    idx = np.argmin(np.abs(freq_hz - f))
    ax2.plot(f, H_db[idx], 'o', color=col, ms=6, zorder=5)
    ax2.annotate(f'  {lbl}', xy=(f, H_db[idx]), fontsize=7.5, color=col, va='center')
ax2.set_ylim(-80, 5); ax2.set_xlim(0, FS_HZ/2)
fmt(ax2,'Filter Frequency Response (Kaiser, Order 26)','Frequency  [Hz]','Magnitude  [dB]')
ax2.legend(fontsize=7.5, loc='lower left')

# Panel 3 — Float vs Q15
ax3 = fig.add_subplot(gs[1, 1])
ax3.plot(t, y_float, color=GREY,  lw=1.1, alpha=0.9, label='Float — ideal reference')
ax3.plot(t, y_fixed, color=GREEN, lw=0.9, ls='--',   label='Q15 fixed-point (Verilog)')
ax3.axhline(0, color=LGREY, lw=0.5)
fmt(ax3,'Filtered Output: Float vs Q15 Fixed-Point','Time  [s]','Amplitude  [ADC counts]')
ax3.legend(); ax3.set_xlim(t[0], t[-1])
ax3.text(0.03, 0.06, '4 Hz remains at −6.4 dB (transition band)',
         transform=ax3.transAxes, fontsize=7.5, color=AMBER,
         bbox=dict(boxstyle='round,pad=0.3', fc='#fffbf0', ec=AMBER, alpha=0.9))

# Panel 4 — Spectrum
ax4 = fig.add_subplot(gs[2, :])
win  = np.hanning(N_SAMPLES)
X_in = np.abs(np.fft.rfft(x_scaled.astype(float)*win, n=512))
X_ou = np.abs(np.fft.rfft(y_fixed.astype(float) *win, n=512))
fax  = np.fft.rfftfreq(512, d=Ts)
X_in /= X_in.max(); X_ou /= X_in.max()
m2   = fax <= FS_HZ/2
ax4.plot(fax[m2], 20*np.log10(X_in[m2]+1e-9), color=BLUE,  lw=1.1, label='Input spectrum')
ax4.plot(fax[m2], 20*np.log10(X_ou[m2]+1e-9), color=GREEN, lw=1.1, ls='--', label='Output spectrum')
ax4.axvline(F_PASS, color=GREEN, lw=1.0, ls='--', alpha=0.7, label=f'Fp = {F_PASS} Hz')
ax4.axvline(F_STOP, color=RED,   lw=1.0, ls='--', alpha=0.7, label=f'Fst = {F_STOP} Hz')
for f, lbl, dy, col in [(F1,'1 Hz\nPASS',11,GREEN),(F2,'2.5 Hz\nPASS',11,GREEN),
                         (F3,'4 Hz\n−6.4 dB',-19,AMBER),(F4,'6 Hz\n−59 dB',-19,RED)]:
    idx = np.argmin(np.abs(fax-f))
    val = 20*np.log10(X_ou[idx]+1e-9)
    ax4.annotate(lbl, xy=(f,val), xytext=(f+0.1, val+dy), fontsize=7.5, color=col,
                 arrowprops=dict(arrowstyle='->', color=LGREY, lw=0.8))
ax4.set_ylim(-80, 10); ax4.set_xlim(0, FS_HZ/2)
fmt(ax4,'Spectrum: Input vs Filtered Output  (Hanning window, normalised)',
    'Frequency  [Hz]','Magnitude  [dB, normalised]')
ax4.legend()

fig.suptitle(
    'Kaiser Order-26 FIR Low-Pass Filter  —  '
    'Fp = 3.183 Hz    Fst = 4.775 Hz    Ap = 0.1 dB    As = 44.797 dB    Fs = 15.9155 Hz',
    fontsize=10, fontweight='bold', color='#111111')

plt.savefig("kaiser26_analysis.png", dpi=150, bbox_inches='tight', facecolor='white')
print("kaiser26_analysis.png saved.")