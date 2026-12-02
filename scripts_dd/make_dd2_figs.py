#!/usr/bin/env python
"""Main figures of the two-claim manuscript (main_DD.tex). Reads out/dd2_*.csv and trajectories; writes out/dd2_figs/fig{1,2}_*.{pdf,png}.
Fig. 1: effect of the input scaling of one multi-fidelity GP. Fig. 2: multi-fidelity search against HF-only search over a common cost window."""
from __future__ import annotations
import glob, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = Path(__file__).resolve().parent; OUT = HERE / 'out'; FIG = OUT / 'dd2_figs'; FIG.mkdir(exist_ok=True); EXP = HERE.parent
SYN = ['Branin-Fav', 'Branin-Unfav', 'Park-Fav', 'Park-Unfav']
CHEM = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
NICE = {'Matbench-Gap': 'Matbench-gap', 'JARVIS-MBJ': 'JARVIS-gap', 'HOPV15-far': 'HOPV15, optimum removed', 'Matbench-Gap-far': 'Matbench-gap, near-optima removed'}
C = dict(tl='#2a78d6', gp='#eb6834', sf='#6250d6', rnd='#8c8a84', mute='#5a5955', grid='#e3e2de')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7, 'axes.titlesize': 7.5, 'axes.labelsize': 7, 'xtick.labelsize': 6.5, 'ytick.labelsize': 6.5,
                     'legend.fontsize': 6.5, 'axes.linewidth': 0.5, 'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.major.size': 2, 'ytick.major.size': 2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'pdf.fonttype': 42, 'savefig.dpi': 300, 'axes.edgecolor': C['mute']})
def letter(ax, s, x, y=1.04): ax.text(x, y, s, transform=ax.transAxes, fontsize=8.5, fontweight='bold', va='bottom', ha='left')
def save(fig, stem):
    for ext in ('pdf', 'png'): fig.savefig(FIG / f'{stem}.{ext}', bbox_inches='tight')
    plt.close(fig)
lab = lambda p: NICE.get(p, p)  # noqa: E731
M = pd.read_csv(OUT / 'dd2_means.csv').pivot(index='pool', columns='arm', values='att_common')
T = pd.read_csv(OUT / 'dd2_paired.csv'); T = T[T.metric == 'att_common']
def row(p, a, b): return T[(T.pool == p) & (T.a == a) & (T.b == b)].iloc[0]
def ci(ax, r, y, col, horizontal=True, ms=3.6):
    sig = r.p_holm < 0.05
    if horizontal: ax.plot([r.lo, r.hi], [y, y], color=col, lw=1.1, solid_capstyle='round'); ax.plot(r['diff'], y, 'o', ms=ms, color=col, mfc=col if sig else 'white', mew=0.9)

# ------------------------------------------------ Fig. 1
order = (SYN + CHEM)[::-1]
fig, axes = plt.subplots(1, 3, figsize=(7.2, 3.6), gridspec_kw=dict(width_ratios=[1.15, 0.8, 0.8], wspace=0.07))
ax = axes[0]
for i, p in enumerate(order):
    a, b = M.loc[p, 'GPb-paper'], M.loc[p, 'GPb-UC']
    ax.plot([M.loc[p, 'RandomHF']] * 2, [i - 0.28, i + 0.28], color=C['rnd'], lw=1.3, zorder=2)
    ax.plot([M.loc[p, 'SFGP-UC']] * 2, [i - 0.28, i + 0.28], color=C['sf'], lw=1.3, zorder=2)
    ax.annotate('', xy=(b, i), xytext=(a, i), arrowprops=dict(arrowstyle='-|>', color=C['gp'], lw=1.0, mutation_scale=6, shrinkA=2.5, shrinkB=2.5))
    ax.plot(a, i, 'o', ms=4.2, mfc='white', mec=C['gp'], mew=0.9, zorder=3); ax.plot(b, i, 'o', ms=4.2, color=C['gp'], zorder=3)
    ax.plot(M.loc[p, 'TLb'], i, 'D', ms=3.4, color=C['tl'], zorder=4)
ax.set_yticks(range(len(order))); ax.set_yticklabels([lab(p) for p in order]); ax.axhline(8.5, color=C['grid'], lw=0.6)
ax.set_xlim(0, 1.0); ax.set_xlabel('Attainment'); ax.grid(axis='x', color=C['grid'], lw=0.5); ax.set_axisbelow(True); ax.tick_params(axis='y', length=0)
h = [plt.Line2D([], [], marker='o', ls='', mfc='white', mec=C['gp'], ms=4.2, label='MFGP, standardized inputs'),
     plt.Line2D([], [], marker='o', ls='', color=C['gp'], ms=4.2, label='MFGP, unit-cube inputs'),
     plt.Line2D([], [], marker='D', ls='', color=C['tl'], ms=3.4, label='Neural surrogate'),
     plt.Line2D([], [], marker='|', ls='', color=C['sf'], ms=7, mew=1.3, label='HF-only GP'),
     plt.Line2D([], [], marker='|', ls='', color=C['rnd'], ms=7, mew=1.3, label='Random HF')]
fig.legend(handles=h, loc='upper left', bbox_to_anchor=(0.06, 1.02), ncol=5, frameon=False, handletextpad=0.2, columnspacing=1.0)
letter(ax, 'a', x=-0.52, y=1.0)
for k, (ax, a, b, col, xl, lt) in enumerate(((axes[1], 'GPb-UC', 'GPb-paper', C['gp'], 'Unit cube − standardized\n(same MFGP, paired)', 'b'),
                                             (axes[2], None, None, None, 'Neural surrogate − MFGP\n(paired)', 'c'))):
    for i, p in enumerate(order):
        if a: ci(ax, row(p, a, b), i, col)
        else:
            r1, r2 = row(p, 'TLb', 'GPb-paper'), row(p, 'TLb', 'GPb-UC')
            ax.plot([r1.lo, r1.hi], [i + 0.18] * 2, color=C['gp'], lw=1.1, alpha=0.45); ax.plot(r1['diff'], i + 0.18, 'o', ms=3.6, mec=C['gp'], mfc=C['gp'] if r1.p_holm < 0.05 else 'white', mew=0.9, alpha=0.6)
            ci(ax, r2, i - 0.18, C['gp'])
    ax.axvline(0, color=C['mute'], lw=0.6); ax.axhline(8.5, color=C['grid'], lw=0.6); ax.set_yticks(range(len(order))); ax.set_yticklabels([]); ax.tick_params(axis='y', length=0)
    ax.set_xlabel(xl); ax.grid(axis='x', color=C['grid'], lw=0.5); ax.set_axisbelow(True); letter(ax, lt, x=-0.02, y=1.0)
axes[2].text(0.98, 0.985, 'pale: vs standardized\nsolid: vs unit cube', transform=axes[2].transAxes, ha='right', va='top', fontsize=5.8, color=C['mute'])
save(fig, 'fig1_configuration')

# ------------------------------------------------ Fig. 2
P2 = CHEM + ['JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far']; order = P2[::-1]
fig = plt.figure(figsize=(7.2, 5.8)); gt = fig.add_gridspec(1, 2, left=0.33, right=0.98, top=0.95, bottom=0.55, wspace=0.08); gb = fig.add_gridspec(1, 2, left=0.08, right=0.98, top=0.40, bottom=0.07, wspace=0.3)
ax = fig.add_subplot(gt[0, 0])
for i, p in enumerate(order):
    ci(ax, row(p, 'TLb', 'SFGP-UC'), i + 0.17, C['tl']); ci(ax, row(p, 'GPb-UC', 'SFGP-UC'), i - 0.17, C['gp'])
ax.axvline(0, color=C['mute'], lw=0.6); ax.axhline(2.5, color=C['grid'], lw=0.6); ax.set_yticks(range(len(order))); ax.set_yticklabels([lab(p) for p in order]); ax.tick_params(axis='y', length=0)
ax.set_xlabel('Multi-fidelity − HF-only GP\n(attainment, paired)'); ax.grid(axis='x', color=C['grid'], lw=0.5); ax.set_axisbelow(True); ax.set_xlim(-0.45, 0.45)
h = [plt.Line2D([], [], marker='o', color=C['tl'], ms=3.6, label='Neural surrogate'), plt.Line2D([], [], marker='o', color=C['gp'], ms=3.6, label='MFGP, unit cube')]
ax.legend(handles=h, loc='lower left', bbox_to_anchor=(-0.75, 1.0), ncol=2, frameon=False, borderaxespad=0.2); letter(ax, 'a', x=-0.98, y=1.02)
ax = fig.add_subplot(gt[0, 1])
for i, p in enumerate(order):
    ci(ax, row(p, 'TLb', 'RandomHF'), i + 0.17, C['tl']); ci(ax, row(p, 'GPb-UC', 'RandomHF'), i - 0.17, C['gp'])
ax.axvline(0, color=C['mute'], lw=0.6); ax.axhline(2.5, color=C['grid'], lw=0.6); ax.set_yticks(range(len(order))); ax.set_yticklabels([]); ax.tick_params(axis='y', length=0)
ax.set_xlabel('Multi-fidelity − random HF sampling\n(attainment, paired)'); ax.grid(axis='x', color=C['grid'], lw=0.5); ax.set_axisbelow(True); ax.set_xlim(-0.45, 0.75); letter(ax, 'b', x=-0.06, y=1.02)
# c: HOPV15 trajectories
ax = fig.add_subplot(gb[0, 0]); grid = np.linspace(0, 30, 301); D = json.load(open(EXP / 'refig_20260908/figcand2_20260914_exact/explorer_data.json'))
def curve(pts, g):
    xs = np.array([q[0] for q in pts]); ys = np.minimum.accumulate(np.array([q[1] for q in pts])); i = np.searchsorted(xs, g + 1e-9, side='right') - 1
    return np.where(i >= 0, ys[np.clip(i, 0, len(ys) - 1)], np.nan)
def trajs(arm):
    if arm == 'TLb': return [curve(r['pts'], grid) for r in D['pools']['HOPV15']['series']['Stop-Gradient Joint'].values()]
    return [curve(list(zip(t.budget.values, t.regret.values)), grid) for t in (pd.read_csv(f) for f in glob.glob(str(HERE / 'results' / arm / 'traj_HOPV15_s*.csv')))]
for arm, col, name in (('TLb', C['tl'], 'Neural surrogate'), ('GPb-UC', C['gp'], 'MFGP, unit cube'), ('SFGP-UC', C['sf'], 'HF-only GP'), ('RandomHF', C['rnd'], 'Random HF')):
    A = np.vstack(trajs(arm)); m = np.nanmean(A, 0); s = np.nanstd(A, 0, ddof=1) / np.sqrt(np.sum(~np.isnan(A), 0).clip(1)); ok = ~np.isnan(m)
    ax.plot(grid[ok], m[ok], color=col, lw=1.3, label=name); ax.fill_between(grid[ok], (m - s)[ok], (m + s)[ok], color=col, alpha=0.15, lw=0)
ax.set_xlim(0, 30); ax.set_ylim(0, 6.3); ax.set_xlabel('Cumulative cost (HF-equivalent units)'); ax.set_ylabel('Simple regret (PCE, %)'); ax.set_title('HOPV15', loc='left')
ax.legend(frameon=False, loc='lower left', ncol=2, columnspacing=0.8, handlelength=1.2); ax.grid(color=C['grid'], lw=0.5); ax.set_axisbelow(True); letter(ax, 'c', x=-0.14)
# d: fingerprints
ax = fig.add_subplot(gb[0, 1]); pools = ['FreeSolv-FPi', 'Polarizability-FPi', 'HOPV15-FPi']; arms = [('TLb', 'Neural surrogate', C['tl']), ('Tani-AR1', 'Tanimoto MFGP', C['gp']), ('SFGP-Tani', 'Tanimoto HF-only GP', C['sf'])]
Sd = pd.read_csv(OUT / 'dd2_seed.csv')
for j, p in enumerate(pools):
    for k, (a, n, col) in enumerate(arms):
        v = Sd[(Sd.pool == p) & (Sd.arm == a)].att_common; ax.bar(j + (k - 1) * 0.26, v.mean(), width=0.24, color=col, yerr=v.std(ddof=1) / np.sqrt(len(v)), error_kw=dict(lw=0.6, ecolor=C['mute']), label=n if j == 0 else None)
    v = Sd[(Sd.pool == p) & (Sd.arm == 'RandomHF')].att_common.mean(); ax.plot([j - 0.42, j + 0.42], [v, v], color=C['rnd'], lw=1.2, ls=(0, (3, 2)), label='Random HF' if j == 0 else None)
ax.set_xticks(range(3)); ax.set_xticklabels(['FreeSolv', 'Polarizability', 'HOPV15']); ax.set_ylim(0, 1.0); ax.set_ylabel('Attainment'); ax.set_title('Fingerprint inputs', loc='left', pad=24)
ax.legend(frameon=False, loc='lower left', bbox_to_anchor=(-0.02, 0.99), ncol=2, fontsize=6.0, handlelength=1.2, columnspacing=0.8, borderaxespad=0.1); ax.grid(axis='y', color=C['grid'], lw=0.5); ax.set_axisbelow(True); ax.tick_params(axis='x', length=0); letter(ax, 'd', x=-0.16, y=1.16)
save(fig, 'fig2_hf_only')
