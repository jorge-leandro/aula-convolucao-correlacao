"""Gera corr_animation.gif com duas visões da correlação discreta:
  - esquerda: correlação cruzada (deslizamento sem inversão, encontrando atraso)
  - direita:  autocorrelação (deslizamento do sinal sobre si mesmo, revelando período)
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.lines as mlines
from pathlib import Path

# ── Paleta ────────────────────────────────────────────────────────────────────
BG     = '#0d0d1a'
C_X    = '#4fc3f7'   # azul   — sinal x
C_Y    = '#ff9800'   # laranja — sinal y (deslizante)
C_PROD = '#fff176'   # amarelo — produto no overlap
C_OUT  = '#69f0ae'   # verde  — saída (correlação acumulada)
C_TXT  = '#ccccdd'

plt.rcParams.update({
    'figure.facecolor':  BG, 'axes.facecolor': BG, 'savefig.facecolor': BG,
    'axes.edgecolor': '#2a2a3e', 'text.color': C_TXT, 'axes.labelcolor': C_TXT,
    'xtick.color': '#666688', 'ytick.color': '#666688',
    'axes.grid': True, 'grid.color': '#1a1a2e', 'grid.linewidth': 0.6,
    'axes.spines.top': False, 'axes.spines.right': False,
})

# ── Sinais ────────────────────────────────────────────────────────────────────
# Correlação cruzada: y = x atrasado 3 amostras
xc = np.array([0., 1., 0.5, 0., 0., 0., 0.])
yc = np.array([0., 0., 0.,  1., 0.5, 0., 0.])

# Autocorrelação: sinal periódico com período 3
xa = np.array([1., 0., 0., 1., 0., 0., 1.])

Nxc = len(xc)
Nac = len(xa)

# Correlações completas (para referência)
xcorr_full = np.correlate(xc, yc, mode='full')
acorr_full = np.correlate(xa, xa, mode='full')

# Eixos de lag
lags_xc = np.arange(-(Nxc - 1), Nxc)
lags_ac = np.arange(-(Nac - 1), Nac)

Y_XC = xcorr_full.max() * 1.4
Y_AC = acorr_full.max() * 1.4

# ── Helpers ───────────────────────────────────────────────────────────────────
def stems(ax, pos, val, color, alpha=1.0, lw=2, ms=6, zorder=2):
    for p, v in zip(pos, val):
        ax.plot([p, p], [0, v], color=color, lw=lw, alpha=alpha,
                solid_capstyle='round', zorder=zorder)
        ax.plot(p, v, 'o', color=color, ms=ms, alpha=alpha, zorder=zorder + 1)

def reset(ax, title, xlim, ylim):
    ax.cla()
    ax.set_facecolor(BG)
    ax.set_title(title, color=C_TXT, fontsize=10, pad=5)
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.axhline(0, color='#2a2a3e', lw=1.2)

# ── Layout ────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(14, 8))
fig.suptitle('Correlação discreta — duas formas de ver', fontsize=14,
             fontweight='bold', color=C_TXT, y=0.98)

gs = fig.add_gridspec(3, 2, hspace=0.55, wspace=0.38,
                       left=0.07, right=0.97, top=0.91, bottom=0.07)

ax_xc_sig = fig.add_subplot(gs[0, 0])   # xcorr: sinais
ax_xc_prd = fig.add_subplot(gs[1, 0])   # xcorr: produto
ax_xc_out = fig.add_subplot(gs[2, 0])   # xcorr: resultado acumulado

ax_ac_sig = fig.add_subplot(gs[0, 1])   # autocorr: sinais
ax_ac_prd = fig.add_subplot(gs[1, 1])   # autocorr: produto
ax_ac_out = fig.add_subplot(gs[2, 1])   # autocorr: resultado acumulado

fig.text(0.27, 0.94, '① Correlação cruzada  x ⋆ y',
         ha='center', fontsize=11, color=C_X, fontweight='bold')
fig.text(0.73, 0.94, '② Autocorrelação  x ⋆ x',
         ha='center', fontsize=11, color=C_Y, fontweight='bold')

# ── Frames ────────────────────────────────────────────────────────────────────
N_lags_xc = len(lags_xc)   # 2*Nxc - 1 = 13
N_lags_ac = len(lags_ac)   # 2*Nac - 1 = 13
PAUSE = 3
TOTAL = N_lags_xc + PAUSE + N_lags_ac + PAUSE

# Posições visuais: x fixo em 0..N-1; y desliza
# Para lag ℓ (index i → ℓ = i - (N-1)):
#   y alinhado na posição k = k_y + ℓ, onde k_y é o índice original em y

def compute_panel(x_fixed, y_sliding, lag):
    """Retorna posições/valores de y alinhado e produtos não-nulos para um dado lag."""
    N = len(x_fixed)
    y_pos = np.arange(N) + lag          # posições onde y ficaria
    prod_pos, prod_val = [], []
    for k, (yp, yv) in enumerate(zip(y_pos, y_sliding)):
        if 0 <= yp < N and x_fixed[yp] != 0 and yv != 0:
            prod_pos.append(yp)
            prod_val.append(x_fixed[yp] * yv)
    return y_pos, prod_pos, prod_val

def update(frame):
    # ── Correlação cruzada (frames 0 … N_lags_xc + PAUSE - 1) ───────────────
    if frame < N_lags_xc + PAUSE:
        i   = min(frame, N_lags_xc - 1)
        lag = lags_xc[i]

        y_pos, prod_pos, prod_val = compute_panel(xc, yc, lag)
        soma = xcorr_full[i]

        # Painel 1 — x fixo + y deslizando (sem inversão)
        reset(ax_xc_sig,
              f'x[k]  e  y[k − {lag}]  (lag = {lag:+d})',
              xlim=(-1, Nxc), ylim=(-0.2, 1.4))
        ax_xc_sig.set_xticks(range(Nxc))
        stems(ax_xc_sig, np.arange(Nxc), xc, C_X, lw=2.5, ms=7)
        for k, yv in enumerate(yc):
            yp = k + lag
            in_range = 0 <= yp < Nxc
            a  = 1.0 if in_range else 0.25
            ls = '-' if in_range else '--'
            ax_xc_sig.plot([yp, yp], [0, yv], color=C_Y, lw=2.5, alpha=a,
                           ls=ls, solid_capstyle='round', zorder=3)
            ax_xc_sig.plot(yp, yv, 'o', color=C_Y, ms=7, alpha=a, zorder=4)
        for p, v in zip(prod_pos, prod_val):
            ax_xc_sig.plot([p, p], [0, v], color=C_PROD, lw=4,
                           solid_capstyle='round', zorder=5)
            ax_xc_sig.plot(p, v, '*', color=C_PROD, ms=12, zorder=6)
        ax_xc_sig.legend(handles=[
            mlines.Line2D([], [], color=C_X,    lw=2, label='x[k]'),
            mlines.Line2D([], [], color=C_Y,    lw=2, label='y[k] deslizando'),
            mlines.Line2D([], [], color=C_PROD, lw=2, label='produto'),
        ], fontsize=8, framealpha=0.15, loc='upper right')

        # Painel 2 — produtos
        reset(ax_xc_prd,
              f'Produto  x[k]·y[k−lag]  →  soma = {soma:.2f}',
              xlim=(-1, Nxc), ylim=(-0.2, 1.4))
        ax_xc_prd.set_xticks(range(Nxc))
        for p, v in zip(prod_pos, prod_val):
            ax_xc_prd.plot([p, p], [0, v], color=C_PROD, lw=3,
                           solid_capstyle='round', zorder=3)
            ax_xc_prd.plot(p, v, '*', color=C_PROD, ms=10, zorder=4)
        ax_xc_prd.text(0.97, 0.88, f'xcorr[{lag:+d}] = {soma:.2f}',
                       transform=ax_xc_prd.transAxes, ha='right',
                       fontsize=11, color=C_OUT, fontweight='bold')

        # Painel 3 — xcorr acumulando
        reset(ax_xc_out, 'xcorr(x, y)  acumulada',
              xlim=(lags_xc[0] - 0.5, lags_xc[-1] + 0.5), ylim=(-0.2, Y_XC))
        ax_xc_out.set_xlabel('lag')
        stems(ax_xc_out, lags_xc[:i + 1], xcorr_full[:i + 1], C_OUT, lw=2.5, ms=7)
        if frame < N_lags_xc:
            ax_xc_out.plot(lag, soma, 'o', color='white', ms=11, zorder=6)
            ax_xc_out.plot(lag, soma, 'o', color=C_OUT,  ms=7,  zorder=7)

        # Painéis direitos — reservado
        for ax in (ax_ac_sig, ax_ac_prd, ax_ac_out):
            reset(ax, '', xlim=(-1, Nac), ylim=(-0.2, 1.4))
            ax.text(0.5, 0.5, 'parte ②\na seguir',
                    transform=ax.transAxes, ha='center', va='center',
                    color='#33334a', fontsize=11, fontstyle='italic')

    # ── Autocorrelação (frames N_lags_xc+PAUSE … fim) ────────────────────────
    else:
        j   = frame - N_lags_xc - PAUSE
        j   = min(j, N_lags_ac - 1)
        lag = lags_ac[j]
        soma = acorr_full[j]

        y_pos, prod_pos, prod_val = compute_panel(xa, xa, lag)

        # Painel 4 — xa fixo + xa deslizando
        reset(ax_ac_sig,
              f'x[k]  e  x[k − {lag}]  (lag = {lag:+d})',
              xlim=(-1, Nac), ylim=(-0.2, 1.4))
        ax_ac_sig.set_xticks(range(Nac))
        stems(ax_ac_sig, np.arange(Nac), xa, C_X, lw=2.5, ms=7)
        for k, xv in enumerate(xa):
            yp = k + lag
            in_range = 0 <= yp < Nac
            a  = 1.0 if in_range else 0.25
            ls = '-' if in_range else '--'
            ax_ac_sig.plot([yp, yp], [0, xv], color=C_Y, lw=2.5, alpha=a,
                           ls=ls, solid_capstyle='round', zorder=3)
            ax_ac_sig.plot(yp, xv, 'o', color=C_Y, ms=7, alpha=a, zorder=4)
        for p, v in zip(prod_pos, prod_val):
            ax_ac_sig.plot([p, p], [0, v], color=C_PROD, lw=4,
                           solid_capstyle='round', zorder=5)
            ax_ac_sig.plot(p, v, '*', color=C_PROD, ms=12, zorder=6)
        ax_ac_sig.legend(handles=[
            mlines.Line2D([], [], color=C_X,    lw=2, label='x[k]  (fixo)'),
            mlines.Line2D([], [], color=C_Y,    lw=2, label='x[k]  (deslizando)'),
            mlines.Line2D([], [], color=C_PROD, lw=2, label='produto'),
        ], fontsize=8, framealpha=0.15, loc='upper right')

        # Painel 5 — produtos
        reset(ax_ac_prd,
              f'Produto  x[k]·x[k−lag]  →  soma = {soma:.2f}',
              xlim=(-1, Nac), ylim=(-0.2, 1.4))
        ax_ac_prd.set_xticks(range(Nac))
        for p, v in zip(prod_pos, prod_val):
            ax_ac_prd.plot([p, p], [0, v], color=C_PROD, lw=3,
                           solid_capstyle='round', zorder=3)
            ax_ac_prd.plot(p, v, '*', color=C_PROD, ms=10, zorder=4)
        ax_ac_prd.text(0.97, 0.88, f'acorr[{lag:+d}] = {soma:.2f}',
                       transform=ax_ac_prd.transAxes, ha='right',
                       fontsize=11, color=C_OUT, fontweight='bold')

        # Painel 6 — autocorr acumulando
        reset(ax_ac_out, 'autocorr(x)  acumulada',
              xlim=(lags_ac[0] - 0.5, lags_ac[-1] + 0.5), ylim=(-0.2, Y_AC))
        ax_ac_out.set_xlabel('lag')
        stems(ax_ac_out, lags_ac[:j + 1], acorr_full[:j + 1], C_OUT, lw=2.5, ms=7)
        if j < N_lags_ac - 1:
            ax_ac_out.plot(lag, soma, 'o', color='white', ms=11, zorder=6)
            ax_ac_out.plot(lag, soma, 'o', color=C_OUT,  ms=7,  zorder=7)

        # Painéis esquerdos — resultado final da xcorr
        reset(ax_xc_sig, 'x[k]  e  y[k]', xlim=(-1, Nxc), ylim=(-0.2, 1.4))
        ax_xc_sig.set_xticks(range(Nxc))
        stems(ax_xc_sig, np.arange(Nxc), xc, C_X, lw=2.5, ms=7)
        stems(ax_xc_sig, np.arange(Nxc), yc, C_Y, lw=2.5, ms=7, alpha=0.7)

        reset(ax_xc_prd, '', xlim=(-1, Nxc), ylim=(-0.2, 1.4))
        reset(ax_xc_out, 'xcorr(x, y)  completa',
              xlim=(lags_xc[0] - 0.5, lags_xc[-1] + 0.5), ylim=(-0.2, Y_XC))
        ax_xc_out.set_xlabel('lag')
        stems(ax_xc_out, lags_xc, xcorr_full, C_OUT, lw=2.5, ms=7)
        i_peak = np.argmax(xcorr_full)
        ax_xc_out.annotate(f'pico\nlag={lags_xc[i_peak]:+d}',
                           xy=(lags_xc[i_peak], xcorr_full[i_peak]),
                           xytext=(lags_xc[i_peak] + 1.5, xcorr_full[i_peak] * 0.85),
                           color=C_PROD, fontsize=8,
                           arrowprops=dict(arrowstyle='->', color=C_PROD, lw=1.2))

anim = animation.FuncAnimation(fig, update, frames=TOTAL, interval=600, blit=False)

out = Path(__file__).parent / 'corr_animation.gif'
print(f'Gerando {TOTAL} frames → {out}')
anim.save(str(out), writer='pillow', fps=1.5, dpi=110)
print('Pronto.')
plt.close(fig)
