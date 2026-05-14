"""Gera conv_animation.gif com duas visões da convolução discreta."""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.lines as mlines
from pathlib import Path

# ── Paleta ────────────────────────────────────────────────────────────────────
BG     = '#0d0d1a'
C_X    = '#4fc3f7'   # azul   — sinal de entrada x
C_H    = '#ff9800'   # laranja — kernel h
C_PROD = '#fff176'   # amarelo — produto / overlap
C_COPY = '#ff7043'   # vermelho-laranja — cópias anteriores de h
C_Y    = '#69f0ae'   # verde  — saída y
C_TXT  = '#ccccdd'

plt.rcParams.update({
    'figure.facecolor':  BG,
    'axes.facecolor':    BG,
    'savefig.facecolor': BG,
    'axes.edgecolor':    '#2a2a3e',
    'text.color':        C_TXT,
    'axes.labelcolor':   C_TXT,
    'xtick.color':       '#666688',
    'ytick.color':       '#666688',
    'axes.grid':         True,
    'grid.color':        '#1a1a2e',
    'grid.linewidth':    0.6,
    'axes.spines.top':   False,
    'axes.spines.right': False,
})

# ── Sinais ────────────────────────────────────────────────────────────────────
x = np.array([0.0, 1.0, 0.0, 2.0, 0.0, 1.0, 0.0])
h = np.array([1.0, 0.6, 0.3, 0.1])

Nx, Nh = len(x), len(h)
Ny     = Nx + Nh - 1
ny_ax  = np.arange(Ny)
y_full = np.convolve(x, h, 'full')
Y_MAX  = y_full.max() * 1.35

# ── Helpers ───────────────────────────────────────────────────────────────────
def stems(ax, pos, val, color, alpha=1.0, lw=2, ms=6, ls='-', zorder=2):
    for p, v in zip(pos, val):
        ax.plot([p, p], [0, v], color=color, lw=lw, alpha=alpha,
                ls=ls, solid_capstyle='round', zorder=zorder)
        ax.plot(p, v, 'o', color=color, ms=ms, alpha=alpha, zorder=zorder + 1)

def reset(ax, title, ylim=Y_MAX):
    ax.cla()
    ax.set_facecolor(BG)
    ax.set_title(title, color=C_TXT, fontsize=10, pad=5)
    ax.set_xlim(-0.8, Ny - 0.2)
    ax.set_ylim(-0.25, ylim)
    ax.set_xticks(range(Ny))
    ax.axhline(0, color='#2a2a3e', lw=1.2)

# ── Layout ────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(14, 8))
fig.suptitle('Convolução discreta — duas formas de ver', fontsize=14,
             fontweight='bold', color=C_TXT, y=0.98)

gs = fig.add_gridspec(3, 2, hspace=0.55, wspace=0.38,
                       left=0.07, right=0.97, top=0.91, bottom=0.07)

# Coluna esquerda — Inversão e deslizamento
ax_flip   = fig.add_subplot(gs[0, 0])   # x[k] + h[n-k]
ax_prod   = fig.add_subplot(gs[1, 0])   # produto x[k]·h[n-k]
ax_y1     = fig.add_subplot(gs[2, 0])   # y[n] acumulado

# Coluna direita — Soma de impulsos
ax_xdec   = fig.add_subplot(gs[0, 1])   # x[n] com impulso destacado
ax_copies = fig.add_subplot(gs[1, 1])   # cópias escaladas de h
ax_y2     = fig.add_subplot(gs[2, 1])   # y[n] acumulado

fig.text(0.27, 0.94, '① Inversão e deslizamento',
         ha='center', fontsize=11, color=C_X, fontweight='bold')
fig.text(0.73, 0.94, '② Soma de impulsos escalados',
         ha='center', fontsize=11, color=C_H, fontweight='bold')

# ── Frames ────────────────────────────────────────────────────────────────────
# Parte 1: Ny frames (n = 0 … Ny-1) — flip-and-slide
# Pausa:   3 frames com resultado completo
# Parte 2: Nx frames (k = 0 … Nx-1) — impulse sum
# Pausa:   3 frames com resultado completo

PAUSE  = 3
TOTAL  = Ny + PAUSE + Nx + PAUSE

def update(frame):
    # ── Parte 1: flip-and-slide ───────────────────────────────────────────────
    if frame < Ny + PAUSE:
        n = min(frame, Ny - 1)
        is_pause = frame >= Ny

        # Painel 1 — x[k] fixo + h[n-k] deslizando
        reset(ax_flip, f'x[k]  e  h[n−k]  (n = {n})')
        stems(ax_flip, np.arange(Nx), x, C_X, lw=2.5, ms=7)

        prod_pos, prod_val = [], []
        for i, hv in enumerate(h):
            k = n - i
            in_range = 0 <= k < Nx
            a = 1.0 if in_range else 0.30
            ls = '-' if in_range else '--'
            ax_flip.plot([k, k], [0, hv], color=C_H, lw=2.5, alpha=a,
                         ls=ls, solid_capstyle='round', zorder=3)
            ax_flip.plot(k, hv, 'o', color=C_H, ms=7, alpha=a, zorder=4)
            if in_range and x[k] != 0 and hv != 0:
                prod_pos.append(k)
                prod_val.append(x[k] * hv)

        for p, v in zip(prod_pos, prod_val):
            ax_flip.plot([p, p], [0, v], color=C_PROD, lw=4,
                         solid_capstyle='round', zorder=5)
            ax_flip.plot(p, v, '*', color=C_PROD, ms=12, zorder=6)

        ax_flip.legend(handles=[
            mlines.Line2D([], [], color=C_X,    lw=2, label='x[k]'),
            mlines.Line2D([], [], color=C_H,    lw=2, label='h[n−k]'),
            mlines.Line2D([], [], color=C_PROD, lw=2, label='x[k]·h[n−k]'),
        ], fontsize=8, framealpha=0.15, loc='upper right')

        # Painel 2 — produto amostral
        reset(ax_prod, f'Produto  x[k]·h[n−k]  →  soma = y[{n}] = {y_full[n]:.2f}')
        for p, v in zip(prod_pos, prod_val):
            ax_prod.plot([p, p], [0, v], color=C_PROD, lw=3,
                         solid_capstyle='round', zorder=3)
            ax_prod.plot(p, v, '*', color=C_PROD, ms=10, zorder=4)
        ax_prod.text(0.97, 0.90,
                     f'y[{n}] = {y_full[n]:.2f}',
                     transform=ax_prod.transAxes, ha='right',
                     fontsize=11, color=C_Y, fontweight='bold')

        # Painel 3 — y[n] acumulando
        reset(ax_y1, 'Saída  y[n]  acumulada')
        stems(ax_y1, np.arange(n + 1), y_full[:n + 1], C_Y, lw=2.5, ms=7)
        if not is_pause:
            ax_y1.plot(n, y_full[n], 'o', color='white', ms=11, zorder=6)
            ax_y1.plot(n, y_full[n], 'o', color=C_Y,   ms=7,  zorder=7)

        # Painéis direitos: espaço reservado
        for ax in (ax_xdec, ax_copies, ax_y2):
            reset(ax, '')
            ax.text(0.5, 0.5, 'parte ②\na seguir',
                    transform=ax.transAxes, ha='center', va='center',
                    color='#33334a', fontsize=11, fontstyle='italic')

    # ── Parte 2: soma de impulsos ─────────────────────────────────────────────
    else:
        k_show = frame - Ny - PAUSE          # 0 … Nx-1 (ou Nx … durante pausa final)
        k_show = min(k_show, Nx - 1)
        is_pause2 = frame >= Ny + PAUSE + Nx

        # Painel 4 — x[n] com impulso atual destacado
        reset(ax_xdec, f'x[n]  — impulso k = {k_show}  (x[{k_show}] = {x[k_show]:.0f})')
        stems(ax_xdec, np.arange(Nx), x, C_X, lw=2.5, ms=7, alpha=0.5)
        # Destaque no impulso atual
        if x[k_show] != 0:
            ax_xdec.plot([k_show, k_show], [0, x[k_show]], color=C_X, lw=3.5,
                         solid_capstyle='round', zorder=4)
        ax_xdec.plot(k_show, x[k_show], 'o', color='white', ms=12, zorder=5)
        ax_xdec.plot(k_show, x[k_show], 'o', color=C_X,   ms=8,  zorder=6)

        # Painel 5 — cópias escaladas de h acumulando
        reset(ax_copies, 'Cópias  x[k]·h[n−k]  empilhadas')
        cum_y = np.zeros(Ny)
        for k in range(k_show + 1):
            if x[k] == 0:
                continue
            h_copy = x[k] * h
            pos    = np.arange(k, k + Nh)
            is_cur = (k == k_show)
            color  = C_H if is_cur else C_COPY
            alpha  = 1.0 if is_cur else 0.45
            lw_k   = 2.5 if is_cur else 1.5
            stems(ax_copies, pos, h_copy, color, alpha=alpha, lw=lw_k, ms=6)
            if is_cur and x[k] != 0:
                ax_copies.text(pos[0] + 0.1, h_copy[0] * 1.08,
                               f'x[{k}]·h[n−{k}]',
                               color=C_H, fontsize=8)
            for p, v in zip(pos, h_copy):
                if 0 <= p < Ny:
                    cum_y[p] += v

        # Painel 6 — soma acumulada
        reset(ax_y2, 'Soma acumulada  =  y[n]')
        nz = cum_y > 1e-9
        if nz.any():
            stems(ax_y2, ny_ax[nz], cum_y[nz], C_Y, lw=2.5, ms=7)

        # Painéis esquerdos: resultado completo da parte 1
        reset(ax_flip, 'x[k]  e  h[n−k]  — completo')
        stems(ax_flip, np.arange(Nx), x, C_X, lw=2.5, ms=7)
        reset(ax_prod, '')
        reset(ax_y1,   'y[n]  completo')
        stems(ax_y1, ny_ax, y_full, C_Y, lw=2.5, ms=7)

anim = animation.FuncAnimation(fig, update, frames=TOTAL, interval=650, blit=False)

out = Path(__file__).parent / 'conv_animation.gif'
print(f'Gerando {TOTAL} frames → {out}')
anim.save(str(out), writer='pillow', fps=1.5, dpi=110)
print('Pronto.')
plt.close(fig)
