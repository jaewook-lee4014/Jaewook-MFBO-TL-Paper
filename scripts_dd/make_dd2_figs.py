#!/usr/bin/env python
"""Main figures of the two-claim manuscript (main_DD.tex). Reads out/dd2_*.csv and trajectories; writes out/dd2_figs/fig{1,2}_*.{pdf,png}
and out/dd2_figs/fig2c_hopv15_trajectories.csv (per-seed cost and regret points behind Fig. 2c).
Fig. 1: effect of the input scaling of one multi-fidelity GP. Fig. 2: multi-fidelity search against HF-only search over a common cost window.
Artwork is drawn at 171 mm width with 8 pt text and 9.5 pt panel letters. In paired panels, filled markers mean Holm-adjusted p < 0.05."""
from __future__ import annotations
import glob, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings; warnings.filterwarnings('ignore', category=RuntimeWarning)   # nan means before a protocol's first cost
HERE = Path(__file__).resolve().parent; OUT = HERE / 'out'; FIG = OUT / 'dd2_figs'; FIG.mkdir(exist_ok=True); EXP = HERE.parent
SYN = ['Branin-Fav', 'Branin-Unfav', 'Park-Fav', 'Park-Unfav']
CHEM = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
NICE = {'Matbench-Gap': 'Matbench-gap', 'JARVIS-MBJ': 'JARVIS-gap', 'HOPV15-far': 'HOPV15, optimum removed', 'Matbench-Gap-far': 'Matbench-gap, two optima removed'}
C = dict(tl='#2a78d6', gp='#d9622b', sf='#6250d6', rnd='#7d7b75', mute='#5a5955', grid='#e6e5e1', zero='#b9b7b1')
MK = dict(tl='D', gp_std='s', gp_uc='o', sf='|', rnd='x')   # one marker shape per method in both figures
W = 171 / 25.4
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.titlesize': 8, 'axes.labelsize': 8, 'xtick.labelsize': 8, 'ytick.labelsize': 8,
                     'legend.fontsize': 8, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6, 'xtick.major.size': 2.5, 'ytick.major.size': 2.5,
                     'axes.spines.top': False, 'axes.spines.right': False, 'pdf.fonttype': 42, 'savefig.dpi': 300, 'axes.edgecolor': C['mute'], 'hatch.linewidth': 0.6})
def letter(fig, ax, s, dx=-0.0, y=None):
    """Panel letter at the top-left corner of the axes, in figure coordinates so letters of one row share a baseline."""
    bb = ax.get_position(); fig.text(bb.x0 + dx, (bb.y1 + 0.012) if y is None else y, s, fontsize=9.5, fontweight='bold', va='bottom', ha='left')
def save(fig, stem):
    for ext in ('pdf', 'png'): fig.savefig(FIG / f'{stem}.{ext}')
    plt.close(fig)
lab = lambda p: NICE.get(p, p)  # noqa: E731
M = pd.read_csv(OUT / 'dd2_means.csv').pivot(index='pool', columns='arm', values='att_common')
T = pd.read_csv(OUT / 'dd2_paired.csv'); T = T[T.metric == 'att_common']
def row(p, a, b): return T[(T.pool == p) & (T.a == a) & (T.b == b)].iloc[0]
PX = 300 / 72   # PNG pixels per point (savefig.dpi = 300)
MS = 14 / PX    # marker height, edge included, capped at 14 px
def px_per_unit(ax):
    lo, hi = ax.get_ylim(); return ax.get_position().height * ax.figure.get_figheight() * 300 / (hi - lo)
def ci(ax, r, y, col, mk, xr, ms=MS):
    """Mean paired difference with a capped bootstrap interval (caps 8 px high); the interval is drawn 13 px below the marker
    centre when it would hide behind the marker."""
    per_pt = xr / (ax.get_position().width * W * 72)   # data units per point at print size
    sig = r.p_holm < 0.05; yb = y - 13 / px_per_unit(ax) if (r.hi - r.lo) < (ms + 2.5) * per_pt else y
    ax.errorbar([r['diff']], [yb], xerr=[[r['diff'] - r.lo], [r.hi - r['diff']]], fmt='none', ecolor=col, elinewidth=1.0, capsize=4 / PX, capthick=1.0, zorder=3)
    ax.plot(r['diff'], y, mk, ms=ms - 0.8, mec=col, mfc=col if sig else 'white', mew=0.8, zorder=4)
def zero(ax): ax.axvline(0, color=C['zero'], lw=0.6, zorder=1)
def rows_axis(ax, labels, sep):
    ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels); ax.set_ylim(-0.6, len(labels) - 0.4); ax.tick_params(axis='y', length=0)
    ax.axhline(sep, color=C['mute'], lw=0.5, zorder=1); ax.grid(axis='x', color=C['grid'], lw=0.5); ax.set_axisbelow(True)

# ------------------------------------------------ Fig. 1
order = (SYN + CHEM)[::-1]; sep = len(CHEM) - 0.5
fig = plt.figure(figsize=(W, 4.9)); gs = fig.add_gridspec(1, 3, left=0.155, right=0.985, top=0.83, bottom=0.12, width_ratios=[1.25, 0.8, 0.8], wspace=0.08)
axes = [fig.add_subplot(gs[0, 0])]; axes += [fig.add_subplot(gs[0, k], sharey=axes[0]) for k in (1, 2)]
ax = axes[0]; rows_axis(ax, [lab(p) for p in order], sep); u = 16 / px_per_unit(ax); OFF = dict(std=2 * u, uc=u, tl=0.0, sf=-u, rnd=-2 * u)
for i, p in enumerate(order):
    a, b = M.loc[p, 'GPb-paper'], M.loc[p, 'GPb-UC']
    if abs(b - a) >= 0.02:
        ax.annotate('', xy=(b, i + OFF['uc']), xytext=(a, i + OFF['std']), zorder=2,
                    arrowprops=dict(arrowstyle='-|>', color=C['gp'], lw=0.8, mutation_scale=6, shrinkA=3, shrinkB=3, alpha=0.8))
    ax.plot(a, i + OFF['std'], MK['gp_std'], ms=MS * 0.85, mew=0, color=C['gp'], zorder=4); ax.plot(b, i + OFF['uc'], MK['gp_uc'], ms=MS, mew=0, color=C['gp'], zorder=4)
    ax.plot(M.loc[p, 'TLb'], i + OFF['tl'], MK['tl'], ms=MS * 0.8, mew=0, color=C['tl'], zorder=4)
    ax.plot(M.loc[p, 'SFGP-UC'], i + OFF['sf'], MK['sf'], ms=MS, mew=1.4, color=C['sf'], zorder=4)
    ax.plot(M.loc[p, 'RandomHF'], i + OFF['rnd'], MK['rnd'], ms=MS - 1.1, mew=1.1, color=C['rnd'], zorder=4)
rows_axis(ax, [lab(p) for p in order], sep); ax.set_xlim(0, 1.0); ax.set_xlabel('Mean attainment')
h = [plt.Line2D([], [], marker=MK['gp_std'], ls='', color=C['gp'], ms=4.0, label='MFGP (std.)'),
     plt.Line2D([], [], marker=MK['gp_uc'], ls='', color=C['gp'], ms=4.2, label='MFGP (unit cube)'),
     plt.Line2D([], [], marker=MK['tl'], ls='', color=C['tl'], ms=3.8, label='NN-BLR'),
     plt.Line2D([], [], marker=MK['sf'], ls='', color=C['sf'], ms=6.0, mew=1.4, label='HF-only GP'),
     plt.Line2D([], [], marker=MK['rnd'], ls='', color=C['rnd'], ms=4.0, mew=1.1, label='Random HF sampling')]
fig.legend(handles=h, loc='lower left', bbox_to_anchor=(0.005, 0.865), ncol=3, frameon=False, handletextpad=0.25, columnspacing=1.1)
ax = axes[1]; xr = 0.68; rows_axis(ax, [lab(p) for p in order], sep)
for i, p in enumerate(order): ci(ax, row(p, 'GPb-UC', 'GPb-paper'), i, C['gp'], MK['gp_uc'], xr)
zero(ax); rows_axis(ax, [lab(p) for p in order], sep); plt.setp(ax.get_yticklabels(), visible=False); ax.set_xlim(-0.38, 0.30)
ax.set_xlabel('MFGP (unit cube) − MFGP (std.)\n(attainment, paired)')
ax = axes[2]; xr = 1.0; rows_axis(ax, [lab(p) for p in order], sep)
for i, p in enumerate(order):
    ci(ax, row(p, 'TLb', 'GPb-paper'), i + 0.25, C['gp'], MK['gp_std'], xr, ms=MS * 0.9); ci(ax, row(p, 'TLb', 'GPb-UC'), i - 0.25, C['gp'], MK['gp_uc'], xr)
zero(ax); rows_axis(ax, [lab(p) for p in order], sep); plt.setp(ax.get_yticklabels(), visible=False); ax.set_xlim(-0.6, 0.4)
ax.set_xlabel('NN-BLR − MFGP\n(attainment, paired)')
hc = [plt.Line2D([], [], marker=MK['gp_std'], ls='', mec=C['gp'], mfc='white', mew=1.0, ms=4.2, label='vs MFGP (std.)'),
      plt.Line2D([], [], marker=MK['gp_uc'], ls='', mec=C['gp'], mfc='white', mew=1.0, ms=4.6, label='vs MFGP (unit cube)')]
ax.legend(handles=hc, loc='lower left', bbox_to_anchor=(-0.04, 1.065), ncol=1, frameon=False, handletextpad=0.2, borderaxespad=0.1, labelspacing=0.2)
for a_, s in zip(axes, 'abc'): letter(fig, a_, s, dx=(-0.145 if s == 'a' else -0.012))
save(fig, 'fig1_configuration')

# ------------------------------------------------ Fig. 2
P2 = CHEM + ['JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far']; order = P2[::-1]; sep = 2.5
fig = plt.figure(figsize=(W, 6.6))
gt = fig.add_gridspec(1, 2, left=0.335, right=0.985, top=0.925, bottom=0.555, wspace=0.08)
gb = fig.add_gridspec(1, 2, left=0.085, right=0.985, top=0.405, bottom=0.075, wspace=0.28)
axa = fig.add_subplot(gt[0, 0]); axb = fig.add_subplot(gt[0, 1], sharey=axa)
for ax, ref, xl, lim in ((axa, 'SFGP-UC', 'Multi-fidelity − HF-only GP\n(attainment, paired)', (-0.45, 0.45)),
                         (axb, 'RandomHF', 'Multi-fidelity − random HF sampling\n(attainment, paired)', (-0.45, 0.75))):
    xr = lim[1] - lim[0]; rows_axis(ax, [lab(p) for p in order], sep); o = 15 / px_per_unit(ax)
    for i, p in enumerate(order):
        ci(ax, row(p, 'TLb', ref), i + o, C['tl'], MK['tl'], xr, ms=MS * 0.9); ci(ax, row(p, 'GPb-UC', ref), i - o, C['gp'], MK['gp_uc'], xr)
    zero(ax); rows_axis(ax, [lab(p) for p in order], sep); ax.set_xlim(*lim); ax.set_xlabel(xl)
plt.setp(axb.get_yticklabels(), visible=False)
h = [plt.Line2D([], [], marker=MK['tl'], ls='', mec=C['tl'], mfc=C['tl'], ms=4.2, label='NN-BLR'),
     plt.Line2D([], [], marker=MK['gp_uc'], ls='', mec=C['gp'], mfc=C['gp'], ms=4.6, label='MFGP (unit cube)'),
     plt.Line2D([], [], marker='o', ls='', mec=C['mute'], mfc=C['mute'], ms=4.6, label='Holm-adjusted p < 0.05'),
     plt.Line2D([], [], marker='o', ls='', mec=C['mute'], mfc='white', ms=4.6, label='not significant')]
fig.legend(handles=h, loc='lower left', bbox_to_anchor=(0.005, 0.955), ncol=4, frameon=False, handletextpad=0.25, columnspacing=1.2)
# c: HOPV15 trajectories, right-continuous steps; per-seed points are exported for reproduction
axc = fig.add_subplot(gb[0, 0]); grid = np.round(np.arange(0, 30.0001, 0.05), 6); D = json.load(open(EXP / 'refig_20260908/figcand2_20260914_exact/explorer_data.json'))
def curve(pts, g):
    xs = np.array([q[0] for q in pts]); ys = np.minimum.accumulate(np.array([q[1] for q in pts])); i = np.searchsorted(xs, g + 1e-9, side='right') - 1
    return np.where(i >= 0, ys[np.clip(i, 0, len(ys) - 1)], np.nan)
def seeds(arm):
    if arm == 'TLb': return {int(s): r['pts'] for s, r in D['pools']['HOPV15']['series']['Stop-Gradient Joint'].items()}
    return {int(t.seed.iloc[0]): list(zip(t.budget.values, t.regret.values)) for t in (pd.read_csv(f) for f in glob.glob(str(HERE / 'results' / arm / 'traj_HOPV15_s*.csv')))}
ARMS_C = (('TLb', C['tl'], 'NN-BLR', '-'), ('GPb-UC', C['gp'], 'MFGP (unit cube)', (0, (1, 1.3))), ('SFGP-UC', C['sf'], 'HF-only GP', (0, (5, 1.5, 1, 1.5))), ('RandomHF', C['rnd'], 'Random HF sampling', (0, (4, 2))))
exp_rows = []
for arm, col, name, ls in ARMS_C:
    S_ = seeds(arm); exp_rows += [dict(arm=name, seed=s, cost=float(x), regret=float(y)) for s, pts in sorted(S_.items()) for x, y in pts if x <= 30 + 1e-9]
    A = np.vstack([curve(pts, grid) for pts in S_.values()]); m = np.nanmean(A, 0); s = np.nanstd(A, 0, ddof=1) / np.sqrt(np.sum(~np.isnan(A), 0).clip(1)); ok = ~np.isnan(m)
    axc.plot(grid[ok], m[ok], color=col, lw=1.3, ls=ls, label=name, drawstyle='steps-post')
    axc.fill_between(grid[ok], (m - s)[ok], (m + s)[ok], color=col, alpha=0.14, lw=0, step='post')
pd.DataFrame(exp_rows).to_csv(FIG / 'fig2c_hopv15_trajectories.csv', index=False)
axc.set_xlim(0, 30); axc.set_ylim(0, 6.3); axc.set_xlabel('Cumulative cost (HF cost units)'); axc.set_ylabel('Simple regret (percentage points)'); axc.set_title('HOPV15', loc='left', pad=4)
axc.legend(frameon=False, loc='upper right', ncol=1, handlelength=2.6, labelspacing=0.25, borderaxespad=0.2); axc.grid(color=C['grid'], lw=0.5); axc.set_axisbelow(True)
# d: fingerprints
axd = fig.add_subplot(gb[0, 1]); pools = ['FreeSolv-FPi', 'Polarizability-FPi', 'HOPV15-FPi']
arms = [('TLb', 'NN-BLR', C['tl'], None), ('Tani-AR1', 'Tanimoto MFGP', C['gp'], '/////'), ('SFGP-Tani', 'Tanimoto HF-only GP', C['sf'], 'xxxx')]
Sd = pd.read_csv(OUT / 'dd2_seed.csv')
for j, p in enumerate(pools):
    for k, (a, n, col, hat) in enumerate(arms):
        v = Sd[(Sd.pool == p) & (Sd.arm == a)].att_common
        axd.bar(j + (k - 1) * 0.26, v.mean(), width=0.24, color=col if hat is None else 'white', edgecolor=col, hatch=hat, lw=0.8,
                yerr=v.std(ddof=1) / np.sqrt(len(v)), error_kw=dict(lw=0.7, ecolor=C['mute'], capsize=1.8, capthick=0.7), label=n if j == 0 else None)
    v = Sd[(Sd.pool == p) & (Sd.arm == 'RandomHF')].att_common.mean()
    axd.plot([j - 0.42, j + 0.42], [v, v], color=C['rnd'], lw=1.2, ls=(0, (4, 2)), label='Random HF sampling' if j == 0 else None)
axd.set_xticks(range(3)); axd.set_xticklabels(['FreeSolv', 'Polarizability', 'HOPV15']); axd.set_ylim(0, 1.45); axd.set_yticks(np.arange(0, 1.01, 0.2)); axd.set_ylabel('Mean attainment')
axd.set_title('Fingerprint inputs', loc='left', pad=4)
axd.legend(frameon=False, loc='upper right', ncol=1, handlelength=1.6, labelspacing=0.25, borderaxespad=0.2)
axd.grid(axis='y', color=C['grid'], lw=0.5); axd.set_axisbelow(True); axd.tick_params(axis='x', length=0)
for a_, s, dx in ((axa, 'a', -0.325), (axb, 'b', -0.012)): letter(fig, a_, s, dx=dx)
ytop = axc.get_position().y1 + 0.03
for a_, s in ((axc, 'c'), (axd, 'd')): letter(fig, a_, s, dx=-0.075, y=ytop)
save(fig, 'fig2_hf_only')
