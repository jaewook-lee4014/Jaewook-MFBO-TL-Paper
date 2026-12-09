#!/usr/bin/env python3
"""Generate the 5 manuscript-outline figures for Digital Discovery directly from verified results."""
import csv
import json
import sys
import warnings
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor

warnings.filterwarnings('ignore')

REPO = Path('/mnt/data/claude-9001/mfbo-dd-paper')
OUT = REPO / 'outline_dd_figures'
OUT.mkdir(exist_ok=True)
DD = REPO / 'results_dd'
CENS = Path('/mnt/data/jaewook_mfbo/MFBO-TL-Paper/experiments/censor_20261203')
sys.path.insert(0, str(CENS))
import run_cens as RC  # noqa: E402

# Unified publication palette
TEAL = '#087D76'       # NN-BLR (300 steps)
RUST = '#AE4829'       # MFGP
OCHRE = '#C68422'      # NN-BLR (30 steps) / highlight
SLATE_B = '#3E658C'    # NN-BLR (100 steps) / held-out secondary
INK = '#203542'
TICK = '#243B48'
ZERO = '#526873'
SPINE = '#A5B1B7'
GRID = '#E0E6E9'
LIGHT = '#9AA9B2'

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'axes.edgecolor': SPINE,
    'axes.linewidth': 0.9,
})


def style_ax(ax, grid_axis='x'):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.spines['left'].set_color(SPINE)
    ax.spines['bottom'].set_color(SPINE)
    if grid_axis in ('x', 'both'):
        ax.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    if grid_axis in ('y', 'both'):
        ax.yaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    ax.set_axisbelow(True)


# =============================================================================
# Figure 1: [EXTENDED EXISTING] (a) Global R2 vs MFBO gain regime map;
#           (b) 10-benchmark forest plot (NN-BLR & MFGP minus HF-only GP)
# =============================================================================
def make_fig1():
    pools_meta = {r['pool']: r for r in csv.DictReader(open(DD / 'dd2_pools.csv'))}
    paired = {}
    for r in csv.DictReader(open(DD / 'dd2_paired.csv')):
        if r['metric'] == 'att_common' and r['b'] == 'SFGP-UC' and r['a'] in ('TLb', 'GPb-UC'):
            paired[(r['pool'], r['a'])] = (float(r['diff']), float(r['lo']), float(r['hi']))

    POOLS = [
        'COFs', 'Elastic-CHGNet', 'Elastic-MatterSim', 'Elastic-SevenNet',
        'ExptGap-PBE', 'FreeSolv', 'HOPV15', 'JARVIS-MBJ',
        'Matbench-Gap', 'Polarizability',
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.3), gridspec_kw={'width_ratios': [1.02, 1.15]})

    # --- Panel a: Global R2 vs MFBO gain over HF-only GP ---
    style_ax(ax1, 'both')
    ax1.axhline(0.0, color=ZERO, linewidth=1.1, zorder=2)
    ax1.axvline(0.8, color=OCHRE, linewidth=1.15, linestyle='--', zorder=2)
    ax1.text(0.815, 0.375, 'Sabanza-Gil\n$R^2 = 0.8$', fontsize=7.6, color='#8C590E', va='top', ha='left')

    # Plot both MFGP and NN-BLR connected by thin vertical segment for each pool
    # Label placement carefully tuned for zero overlap
    label_pos = {
        'Polarizability': (0.945, 0.055, 'right', 'center'),
        'COFs': (0.942, 0.135, 'right', 'bottom'),
        'FreeSolv': (0.822, 0.224, 'left', 'bottom'),
        'Elastic-MatterSim': (0.765, 0.340, 'right', 'center'),
        'JARVIS-MBJ': (0.780, -0.205, 'right', 'center'),
        'Matbench-Gap': (0.478, 0.275, 'left', 'center'),
        'ExptGap-PBE': (0.432, 0.060, 'left', 'center'),
        'Elastic-SevenNet': (0.432, 0.175, 'left', 'center'),
        'Elastic-CHGNet': (0.270, 0.220, 'right', 'bottom'),
        'HOPV15': (0.045, -0.252, 'left', 'center'),
    }

    for p in POOLS:
        r2 = float(pools_meta[p]['r2'])
        opt_rank = int(pools_meta[p]['best_lf_rank_among_hf_optima'])
        n_pool = int(pools_meta[p]['n'])
        top1pct = (opt_rank / n_pool) <= 0.01  # optimum inside top 1% of LF
        d_nn = paired[(p, 'TLb')][0]
        d_gp = paired[(p, 'GPb-UC')][0]

        ax1.plot([r2, r2], [d_gp, d_nn], color='#B5C2C9', linewidth=1.0, zorder=2)
        if top1pct:
            ax1.scatter(r2, d_nn, marker='o', s=42, color=TEAL, edgecolor='white', linewidth=0.5, zorder=4)
            ax1.scatter(r2, d_gp, marker='^', s=46, color=RUST, edgecolor='white', linewidth=0.5, zorder=4)
        else:
            ax1.scatter(r2, d_nn, marker='o', s=44, facecolor='white', edgecolor=TEAL, linewidth=1.4, zorder=4)
            ax1.scatter(r2, d_gp, marker='^', s=48, facecolor='white', edgecolor=RUST, linewidth=1.4, zorder=4)

        lx, ly, ha, va = label_pos[p]
        short_lbl = p
        if p == 'JARVIS-MBJ':
            short_lbl = 'JARVIS-MBJ\n(LF rank 1,481)'
        elif p == 'Elastic-CHGNet':
            short_lbl = 'Elastic-CHGNet\n(LF rank 8)'
        elif p == 'Elastic-SevenNet':
            short_lbl = 'Elastic-SevenNet\n(LF rank 4)'
        elif p == 'HOPV15':
            short_lbl = 'HOPV15\n($R^2=0.02$)'
        ax1.text(lx, ly, short_lbl, fontsize=7.3, color=INK, ha=ha, va=va, linespacing=1.12)

    ax1.set_xlim(-0.04, 1.05)
    ax1.set_ylim(-0.31, 0.39)
    ax1.set_xlabel('Global LF–HF squared correlation ($R^2$)', fontsize=8.8, color=INK, labelpad=6)
    ax1.set_ylabel('Attainment gain over HF-only GP', fontsize=8.8, color=INK, labelpad=6)
    ax1.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax1.set_title('a   Global $R^2$ vs multi-fidelity gain', loc='left', fontsize=9.8, fontweight='bold', color=INK, pad=26)

    # Legend cleanly above panel a (no overlap with HOPV15!)
    h_a = [
        Line2D([0], [0], marker='o', color='none', markerfacecolor=INK, markeredgecolor=INK, markersize=5.0, label='Opt in LF top 1%'),
        Line2D([0], [0], marker='o', color='none', markerfacecolor='white', markeredgecolor=INK, markeredgewidth=1.3, markersize=5.0, label='LF rank > 1%'),
    ]
    ax1.legend(handles=h_a, loc='lower left', bbox_to_anchor=(-0.02, 1.005), ncol=2, frameon=False,
               fontsize=7.8, handletextpad=0.3, columnspacing=1.0, labelcolor=INK)

    # --- Panel b: 10-benchmark forest plot ---
    y = np.arange(len(POOLS))
    off = 0.15
    for idx, p in enumerate(POOLS):
        d_nn, lo_nn, hi_nn = paired[(p, 'TLb')]
        d_gp, lo_gp, hi_gp = paired[(p, 'GPb-UC')]
        ax2.errorbar(d_nn, idx - off, xerr=[[d_nn - lo_nn], [hi_nn - d_nn]],
                     fmt='o', color=TEAL, ecolor=TEAL, elinewidth=1.2, capsize=2.5, capthick=1.0, markersize=5.2, zorder=3)
        ax2.errorbar(d_gp, idx + off, xerr=[[d_gp - lo_gp], [hi_gp - d_gp]],
                     fmt='^', color=RUST, ecolor=RUST, elinewidth=1.2, capsize=2.5, capthick=1.0, markersize=5.4, zorder=3)

    ax2.axvline(0.0, color=ZERO, linewidth=1.15, zorder=2)
    ax2.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    ax2.set_axisbelow(True)
    ax2.set_yticks(y)
    ax2.set_yticklabels(POOLS, fontsize=8.4, color=INK)
    ax2.invert_yaxis()
    ax2.set_ylim(len(POOLS) - 0.35, -0.65)
    ax2.set_xlim(-0.36, 0.45)
    ax2.set_xticks([-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4])
    ax2.tick_params(axis='x', labelsize=8.0, colors=TICK, length=0, pad=5)
    ax2.tick_params(axis='y', length=0, pad=5)
    ax2.set_xlabel('Paired difference in mean attainment (MF minus HF-only GP)', fontsize=8.8, color=INK, labelpad=6)
    for s in ('top', 'right', 'left'):
        ax2.spines[s].set_visible(False)
    ax2.spines['bottom'].set_color(SPINE)
    ax2.set_title('b   Paired gain across ten benchmarks', loc='left', fontsize=9.8, fontweight='bold', color=INK, pad=26)

    h_b = [
        Line2D([0], [0], marker='o', color='none', markerfacecolor=TEAL, markeredgecolor=TEAL, markersize=5.5, label='NN-BLR'),
        Line2D([0], [0], marker='^', color='none', markerfacecolor=RUST, markeredgecolor=RUST, markersize=5.8, label='MFGP'),
    ]
    ax2.legend(handles=h_b, loc='lower left', bbox_to_anchor=(0.0, 1.005), ncol=2, frameon=False,
               fontsize=8.2, handletextpad=0.35, columnspacing=1.2, labelcolor=INK)

    fig.subplots_adjust(left=0.075, right=0.985, top=0.84, bottom=0.14, wspace=0.36)
    fig.savefig(OUT / 'fig1_regime_hf.pdf')
    plt.close(fig)
    print('Saved fig1_regime_hf.pdf')


# =============================================================================
# Figure 2: [NEW PROPOSAL] Why high global correlation fails near the optimum
#           (a) JARVIS-MBJ recorded DFT ($R^2=0.86$, opt LF rank 1,481/3,672)
#           (b) FreeSolv structural-holdout RF emulator (Spearman 0.81, held R2 0.20, opt 4->605)
# =============================================================================
def make_fig2():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0))

    # --- Panel a: JARVIS-MBJ ---
    bj, _ = RC.make_bench('JARVIS-MBJ')
    yl_j, yh_j = np.asarray(bj.y_lf, float), np.asarray(bj.y_hf, float)
    io_j = int(yh_j.argmin())
    r2_j = np.corrcoef(yl_j, yh_j)[0, 1] ** 2
    rank_j = int((yl_j < yl_j[io_j]).sum()) + 1

    style_ax(ax1, 'both')
    ax1.scatter(yl_j, yh_j, s=8, color='#7D94A2', alpha=0.32, edgecolor='none', rasterized=True, zorder=2)
    # Highlight top-10 HF candidates
    top10_hf = np.argsort(yh_j)[:10]
    ax1.scatter(yl_j[top10_hf], yh_j[top10_hf], s=26, color=OCHRE, edgecolor='white', linewidth=0.4, zorder=4, label='HF top-10')
    ax1.scatter(yl_j[io_j], yh_j[io_j], marker='*', s=140, color=RUST, edgecolor='white', linewidth=0.6, zorder=5, label='HF optimum')
    # Ideal diagonal & zoomed view (captures >99.9% of materials cleanly)
    ax1.plot([0, 10.5], [0, 10.5], color=SPINE, linestyle=':', linewidth=1.0, zorder=1)
    ax1.set_xlim(-0.35, 8.8)
    ax1.set_ylim(-0.45, 11.2)
    ax1.annotate(
        f'HF optimum (0.002 eV)\nLF rank {rank_j:,} / {len(yh_j):,}',
        xy=(yl_j[io_j], yh_j[io_j]), xytext=(2.4, 1.25),
        fontsize=7.8, color=RUST, fontweight='bold',
        arrowprops=dict(arrowstyle='->', color=RUST, lw=1.15, connectionstyle='arc3,rad=-0.12'),
        bbox=dict(boxstyle='round,pad=0.32', facecolor='white', edgecolor=RUST, alpha=0.95, lw=0.8),
        zorder=6,
    )
    ax1.text(0.04, 0.94, f'All {len(yh_j):,} materials\n$R^2 = {r2_j:.2f}$', transform=ax1.transAxes,
             fontsize=8.1, color=INK, va='top', bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=GRID, alpha=0.92))
    ax1.set_xlabel('Low-fidelity objective $|E_g^{\\mathrm{OptB88vdW}} - 1.4\\,\\mathrm{eV}|$ (eV)', fontsize=8.4, color=INK, labelpad=6)
    ax1.set_ylabel('High-fidelity objective $|E_g^{\\mathrm{TBmBJ}} - 1.4\\,\\mathrm{eV}|$ (eV)', fontsize=8.4, color=INK, labelpad=6)
    ax1.set_title('a   JARVIS-MBJ: recorded calculations', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=10)
    ax1.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax1.legend(loc='upper right', frameon=True, facecolor='white', edgecolor=GRID, fontsize=7.6, labelcolor=INK)

    # --- Panel b: FreeSolv structural holdout (group containing optimum withheld) ---
    bf, _ = RC.make_bench('FreeSolv')
    Xf, yl_f, yh_f = np.asarray(bf.X, float), np.asarray(bf.y_lf, float), np.asarray(bf.y_hf, float)
    lab_f = np.load(CENS / 'lfcache_ward/FreeSolv.npz')['lab']
    io_f = int(yh_f.argmin())
    m_held = (lab_f == int(lab_f[io_f]))
    rf = RandomForestRegressor(300, random_state=0, n_jobs=16, oob_score=True).fit(Xf[~m_held], yl_f[~m_held])
    pred = np.empty_like(yl_f)
    pred[m_held] = rf.predict(Xf[m_held])
    pred[~m_held] = rf.oob_prediction_
    # Convert back to physical hydration free energy (+Delta G_hyd = -y) so higher = better (intuitive!)
    # Wait: keep minimized objective y = -Delta G_hyd OR physical Delta G_hyd (kcal/mol); physical is super readable!
    hf_dg = -yh_f
    lf_dg = -pred
    sp_all = spearmanr(pred, yh_f).statistic
    r2_held = np.corrcoef(pred[m_held], yh_f[m_held])[0, 1] ** 2
    new_rank = int((pred < pred[io_f]).sum()) + 1

    style_ax(ax2, 'both')
    ax2.scatter(lf_dg[~m_held], hf_dg[~m_held], s=14, color='#7D94A2', alpha=0.45, edgecolor='none', label=f'Kept groups (OOB, $n={(~m_held).sum()}$)', zorder=2)
    ax2.scatter(lf_dg[m_held], hf_dg[m_held], s=20, color=RUST, alpha=0.68, edgecolor='white', linewidth=0.3, label=f'Held-out group ($n={m_held.sum()}$, $R^2={r2_held:.2f}$)', zorder=3)
    ax2.scatter(lf_dg[io_f], hf_dg[io_f], marker='*', s=150, color='#9E1F14', edgecolor='white', linewidth=0.6, zorder=5, label='HF optimum')
    lo_v, hi_v = min(lf_dg.min(), hf_dg.min()) - 1, max(lf_dg.max(), hf_dg.max()) + 1
    ax2.plot([lo_v, hi_v], [lo_v, hi_v], color=SPINE, linestyle=':', linewidth=1.0, zorder=1)
    ax2.set_xlim(-27.0, 5.2)
    ax2.set_ylim(-27.0, 5.5)
    ax2.annotate(
        f'HF optimum (+3.43 kcal mol$^{{-1}}$)\nLF rank 4 $\\rightarrow$ {new_rank} / {len(yh_f)}',
        xy=(lf_dg[io_f], hf_dg[io_f]), xytext=(-25.5, -7.2),
        fontsize=7.7, color='#9E1F14', fontweight='bold',
        arrowprops=dict(arrowstyle='->', color='#9E1F14', lw=1.15, connectionstyle='arc3,rad=-0.18'),
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='#9E1F14', alpha=0.95, lw=0.8),
        zorder=6,
    )
    ax2.text(0.04, 0.94, f'All {len(yh_f)} molecules\nSpearman $\\rho_s = {sp_all:.2f}$\nHeld-out $R^2$: $0.79 \\rightarrow {r2_held:.2f}$',
             transform=ax2.transAxes, fontsize=7.9, color=INK, va='top',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=GRID, alpha=0.9))
    ax2.set_xlabel('Emulator low-fidelity $\\Delta G_{\\mathrm{hyd}}$ (kcal mol$^{-1}$)', fontsize=8.4, color=INK, labelpad=6)
    ax2.set_ylabel('Experimental high-fidelity $\\Delta G_{\\mathrm{hyd}}$ (kcal mol$^{-1}$)', fontsize=8.4, color=INK, labelpad=6)
    ax2.set_title('b   FreeSolv: extrapolated structural holdout', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=10)
    ax2.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax2.legend(loc='lower right', frameon=True, facecolor='white', edgecolor=GRID, fontsize=7.2, labelcolor=INK)

    fig.subplots_adjust(left=0.075, right=0.985, top=0.89, bottom=0.15, wspace=0.26)
    fig.savefig(OUT / 'fig2_misranking.pdf')
    plt.close(fig)
    print('Saved fig2_misranking.pdf')


# =============================================================================
# Figure 3: [UPDATED EXISTING] Structural holdout across 7 libraries with
#           fixed 30 / 100 / 300-step NN-BLR vs MFGP (and KOH-AR1 reference)
# =============================================================================
def make_fig3():
    D = json.load(open(CENS / 'out/conf_epochs_7pools.json'))
    POOLS = ['COFs', 'Polarizability', 'FreeSolv', 'Matbench-Gap', 'Elastic-MatterSim', 'JARVIS-MBJ', 'HOPV15']
    rows = POOLS + ['Seven-library mean']
    y_pos = np.array([0, 1, 2, 3, 4, 5, 6, 7.6])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.7), sharey=True)
    arms_spec = [
        ('TLcv-f30-EI', 'NN-BLR (30 steps)', OCHRE, 'D', -0.22),
        ('TLcv-f100-EI', 'NN-BLR (100 steps)', SLATE_B, 's', 0.0),
        ('TLcv-f300-EI', 'NN-BLR (300 steps)', TEAL, 'o', +0.22),
    ]

    for ax, cond, title in [
        (ax1, 'clean', 'a   Recorded low-fidelity values'),
        (ax2, 'mixed', 'b   Structural gaps in low-fidelity coverage'),
    ]:
        ax.axvline(0.0, color=ZERO, linewidth=1.15, zorder=2)
        ax.axhline(6.8, color=SPINE, linewidth=0.8, zorder=2)
        ax.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
        ax.set_axisbelow(True)

        for arm, lbl, col, mk, off in arms_spec:
            for i, p in enumerate(POOLS):
                est, lo, hi = D['pools'][p][arm][cond]
                ax.errorbar(est, y_pos[i] + off, xerr=[[est - lo], [hi - est]],
                            fmt=mk, color=col, ecolor=col, elinewidth=1.15, capsize=2.2, capthick=0.95,
                            markersize=4.7, zorder=3)
            # Seven-library mean
            est, lo, hi = D['overall'][arm][cond]
            ax.errorbar(est, y_pos[-1] + off, xerr=[[est - lo], [hi - est]],
                        fmt=mk, color=col, ecolor=col, elinewidth=1.45, capsize=2.6, capthick=1.1,
                        markersize=5.6, zorder=4)

        for s in ('top', 'right', 'left'):
            ax.spines[s].set_visible(False)
        ax.spines['bottom'].set_color(SPINE)
        ax.tick_params(axis='x', labelsize=8.0, colors=TICK, length=0, pad=5)
        ax.tick_params(axis='y', length=0, pad=6)
        ax.set_title(title, loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=12)

    ax1.set_xlim(-0.34, 0.46)
    ax2.set_xlim(-0.20, 0.33)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(rows, fontsize=8.6, color=INK)
    ax1.get_yticklabels()[-1].set_fontweight('bold')
    ax1.invert_yaxis()
    ax1.set_ylim(8.25, -0.65)

    handles = [
        Line2D([0], [0], marker=mk, color=col, linewidth=1.2, markersize=5.2, label=lbl)
        for _, lbl, col, mk, _ in arms_spec
    ]
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.56, 0.99), ncol=3,
               frameon=False, fontsize=8.6, handletextpad=0.45, columnspacing=1.5, labelcolor=INK)
    fig.text(0.56, 0.055, 'Difference in normalised log-regret AUC (NN-BLR minus MFGP)',
             ha='center', fontsize=8.8, color=INK)
    fig.text(0.56, 0.015, '← Lower regret for NN-BLR          Lower regret for MFGP →',
             ha='center', fontsize=8.0, color=ZERO)

    fig.subplots_adjust(left=0.17, right=0.98, top=0.84, bottom=0.15, wspace=0.12)
    fig.savefig(OUT / 'fig3_structural_epochs.pdf')
    plt.close(fig)
    print('Saved fig3_structural_epochs.pdf')


# =============================================================================
# Figure 4: [NEW PROPOSAL] Optimum-region collapse (opt HELD vs KEPT) &
#           training-length LF-trust trade-off (30 -> 100 -> 300 steps)
# =============================================================================
def make_fig4():
    D = json.load(open(CENS / 'out/conf_epochs_7pools.json'))
    POOLS = ['COFs', 'Polarizability', 'Matbench-Gap', 'FreeSolv', 'Elastic-MatterSim', 'JARVIS-MBJ', 'HOPV15']

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.65), gridspec_kw={'width_ratios': [1.15, 1.0]})

    # --- Panel a: opt HELD vs opt KEPT for 300-step NN-BLR minus MFGP ---
    y = np.arange(len(POOLS))
    off = 0.16
    ax1.axvline(0.0, color=ZERO, linewidth=1.15, zorder=2)
    ax1.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    ax1.set_axisbelow(True)

    for i, p in enumerate(POOLS):
        eh, loh, hih, _ = D['opt'][p]['TLcv-f300-EI']['held']
        ek, lok, hik, _ = D['opt'][p]['TLcv-f300-EI']['kept']
        ax1.errorbar(eh, i - off, xerr=[[eh - loh], [hih - eh]],
                     fmt='o', color=TEAL, ecolor=TEAL, elinewidth=1.3, capsize=2.5, capthick=1.0, markersize=5.4, zorder=4)
        ax1.errorbar(ek, i + off, xerr=[[ek - lok], [hik - ek]],
                     fmt='o', markerfacecolor='white', markeredgecolor=SLATE_B, markeredgewidth=1.4,
                     ecolor=SLATE_B, elinewidth=1.15, capsize=2.4, capthick=0.95, markersize=5.4, zorder=3)

    ax1.set_yticks(y)
    ax1.set_yticklabels(POOLS, fontsize=8.5, color=INK)
    ax1.invert_yaxis()
    ax1.set_ylim(len(POOLS) - 0.35, -0.65)
    ax1.set_xlim(-0.42, 0.28)
    ax1.set_xlabel('300-step NN-BLR minus MFGP (log-regret AUC)', fontsize=8.5, color=INK, labelpad=6)
    for s in ('top', 'right', 'left'):
        ax1.spines[s].set_visible(False)
    ax1.spines['bottom'].set_color(SPINE)
    ax1.tick_params(axis='x', labelsize=8.0, colors=TICK, length=0, pad=5)
    ax1.tick_params(axis='y', length=0, pad=6)
    ax1.set_title('a   Optimum group withheld vs kept', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=22)

    h1 = [
        Line2D([0], [0], marker='o', color=TEAL, markersize=5.4, label='Optimum group withheld'),
        Line2D([0], [0], marker='o', markerfacecolor='white', markeredgecolor=SLATE_B, markeredgewidth=1.4, color=SLATE_B, markersize=5.4, label='Optimum group kept'),
    ]
    ax1.legend(handles=h1, loc='lower left', bbox_to_anchor=(-0.02, 1.005), ncol=2, frameon=False,
               fontsize=7.8, handletextpad=0.35, columnspacing=1.0, labelcolor=INK)

    # --- Panel b: LF-trust training-length trade-off (30 -> 100 -> 300 steps) ---
    style_ax(ax2, 'both')
    ax2.axhline(0.0, color=ZERO, linewidth=1.15, zorder=2)
    xs = np.array([0, 1, 2])
    arms = ['TLcv-f30-EI', 'TLcv-f100-EI', 'TLcv-f300-EI']

    curves = [
        ('COFs', 'held', 'COFs (opt withheld)', TEAL, 'o', '-'),
        ('COFs', 'kept', 'COFs (opt kept)', TEAL, 'o', '--'),
        ('Polarizability', 'held', 'Polarizability (opt withheld)', SLATE_B, 's', '-'),
        ('Matbench-Gap', 'held', 'Matbench-Gap (opt withheld)', OCHRE, 'D', '-'),
        ('HOPV15', 'held', 'HOPV15 (opt withheld)', RUST, '^', '-'),
    ]
    for p, mode, lbl, col, mk, ls in curves:
        ys = [D['opt'][p][a][mode][0] for a in arms]
        los = [D['opt'][p][a][mode][0] - D['opt'][p][a][mode][1] for a in arms]
        his = [D['opt'][p][a][mode][2] - D['opt'][p][a][mode][0] for a in arms]
        mfc = 'white' if mode == 'kept' else col
        ax2.errorbar(xs, ys, yerr=[los, his], fmt=mk + ls, color=col, markerfacecolor=mfc,
                     markeredgecolor=col, markeredgewidth=1.3, ecolor=col, elinewidth=1.0,
                     capsize=2.4, linewidth=1.5, markersize=5.2, label=lbl, zorder=4)

    ax2.set_xticks(xs)
    ax2.set_xticklabels(['30 steps', '100 steps', '300 steps'], fontsize=8.4, color=INK)
    ax2.set_xlim(-0.22, 2.25)
    ax2.set_ylim(-0.42, 0.44)
    ax2.set_xlabel('Fixed low-fidelity neural training length', fontsize=8.5, color=INK, labelpad=6)
    ax2.set_ylabel('NN-BLR minus MFGP (log-regret AUC)', fontsize=8.5, color=INK, labelpad=5)
    ax2.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax2.set_title('b   LF-trust training-length trade-off', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=54)
    ax2.legend(loc='lower left', bbox_to_anchor=(-0.04, 1.01), ncol=2, frameon=False,
               fontsize=7.3, handletextpad=0.35, columnspacing=0.85, labelcolor=INK)

    ax1.set_title('a   Optimum group withheld vs kept', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=54)
    fig.subplots_adjust(left=0.145, right=0.985, top=0.76, bottom=0.14, wspace=0.28)
    fig.savefig(OUT / 'fig4_opt_holdout_tradeoff.pdf')
    plt.close(fig)
    print('Saved fig4_opt_holdout_tradeoff.pdf')


# =============================================================================
# Figure 5: [NEW PROPOSAL - OPTIONAL] Robustness: (a) Morgan fingerprints +
#           Tanimoto GP; (b) HOPV15 optimum-removal & 80% sub-pools
# =============================================================================
def make_fig5():
    seed_df = pd.read_csv(DD / 'dd2_seed.csv')
    paired = {}
    for r in csv.DictReader(open(DD / 'dd2_paired.csv')):
        if r['metric'] == 'att_common' and r['b'] == 'SFGP-UC' and r['a'] in ('TLb', 'GPb-UC'):
            paired[(r['pool'], r['a'])] = (float(r['diff']), float(r['lo']), float(r['hi']))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.8, 4.0), gridspec_kw={'width_ratios': [1.05, 1.15]})

    # --- Panel a: Morgan fingerprints (FreeSolv, Polarizability, HOPV15) ---
    style_ax(ax1, 'y')
    fp_pools = [('FreeSolv-FPi', 'FreeSolv'), ('Polarizability-FPi', 'Polarizability'), ('HOPV15-FPi', 'HOPV15')]
    fp_arms = [
        ('TLb', 'NN-BLR', TEAL),
        ('Tani-AR1', 'Tanimoto MFGP', RUST),
        ('SFGP-Tani', 'HF-only Tanimoto GP', SLATE_B),
    ]
    x = np.arange(len(fp_pools))
    w = 0.24
    fp_sub = seed_df[seed_df['family'] == 'fingerprint']
    for j, (arm, lbl, col) in enumerate(fp_arms):
        means, ses = [], []
        for pid, _ in fp_pools:
            vals = fp_sub[(fp_sub['pool'] == pid) & (fp_sub['arm'] == arm)]['att_common'].values
            means.append(vals.mean())
            ses.append(vals.std(ddof=1) / np.sqrt(len(vals)))
        ax1.bar(x + (j - 1) * w, means, width=w * 0.9, color=col, alpha=0.88, yerr=ses,
                error_kw=dict(ecolor=INK, elinewidth=1.0, capsize=2.5), label=lbl, zorder=3)

    # Dashed random HF sampling line per pool
    for i, (pid, _) in enumerate(fp_pools):
        rnd = fp_sub[(fp_sub['pool'] == pid) & (fp_sub['arm'] == 'RandomHF')]['att_common'].mean()
        ax1.plot([i - 1.45 * w, i + 1.45 * w], [rnd, rnd], color=INK, linestyle='--', linewidth=1.2,
                 label='Random HF' if i == 0 else None, zorder=4)

    ax1.set_xticks(x)
    ax1.set_xticklabels([nm for _, nm in fp_pools], fontsize=8.6, color=INK)
    ax1.set_ylim(0, 1.18)
    ax1.set_ylabel('Mean attainment (40 seeds)', fontsize=8.5, color=INK, labelpad=6)
    ax1.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax1.set_title('a   Morgan fingerprints with Tanimoto GP', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=12)
    ax1.legend(loc='upper right', ncol=2, frameon=True, facecolor='white', edgecolor=GRID, fontsize=7.1, columnspacing=0.9, labelcolor=INK)

    # --- Panel b: HOPV15 optimum-removal & 80% sub-pools ---
    h_rows = [
        ('HOPV15', 'HOPV15 (full, N=240)'),
        ('HOPV15-far', 'Optimum removed (N=239)'),
        ('HOPV15-sub80-1', '80% sub-pool 1 (lacks opt)'),
        ('HOPV15-sub80-2', '80% sub-pool 2 (has opt)'),
        ('HOPV15-sub80-3', '80% sub-pool 3 (has opt)'),
        ('HOPV15-sub80-4', '80% sub-pool 4 (has opt)'),
        ('HOPV15-sub80-5', '80% sub-pool 5 (has opt)'),
    ]
    y = np.arange(len(h_rows))
    off = 0.16
    ax2.axvline(0.0, color=ZERO, linewidth=1.15, zorder=2)
    ax2.axhline(1.5, color=SPINE, linewidth=0.8, linestyle=':', zorder=2)
    ax2.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    ax2.set_axisbelow(True)

    for i, (pid, _) in enumerate(h_rows):
        d_nn, lo_nn, hi_nn = paired[(pid, 'TLb')]
        d_gp, lo_gp, hi_gp = paired[(pid, 'GPb-UC')]
        ax2.errorbar(d_nn, i - off, xerr=[[d_nn - lo_nn], [hi_nn - d_nn]],
                     fmt='o', color=TEAL, ecolor=TEAL, elinewidth=1.2, capsize=2.4, capthick=1.0, markersize=5.2, zorder=3)
        ax2.errorbar(d_gp, i + off, xerr=[[d_gp - lo_gp], [hi_gp - d_gp]],
                     fmt='^', color=RUST, ecolor=RUST, elinewidth=1.2, capsize=2.4, capthick=1.0, markersize=5.4, zorder=3)

    ax2.set_yticks(y)
    ax2.set_yticklabels([lbl for _, lbl in h_rows], fontsize=8.2, color=INK)
    ax2.invert_yaxis()
    ax2.set_ylim(len(h_rows) - 0.35, -0.65)
    ax2.set_xlim(-0.44, 0.28)
    ax2.set_xlabel('Attainment difference (MF minus HF-only GP)', fontsize=8.5, color=INK, labelpad=6)
    for s in ('top', 'right', 'left'):
        ax2.spines[s].set_visible(False)
    ax2.spines['bottom'].set_color(SPINE)
    ax2.tick_params(axis='x', labelsize=8.0, colors=TICK, length=0, pad=5)
    ax2.tick_params(axis='y', length=0, pad=6)
    ax2.set_title('b   HOPV15 single-molecule sensitivity', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=12)

    h2 = [
        Line2D([0], [0], marker='o', color='none', markerfacecolor=TEAL, markeredgecolor=TEAL, markersize=5.4, label='NN-BLR'),
        Line2D([0], [0], marker='^', color='none', markerfacecolor=RUST, markeredgecolor=RUST, markersize=5.6, label='MFGP'),
    ]
    ax2.legend(handles=h2, loc='lower left', frameon=True, facecolor='white', edgecolor=GRID, fontsize=7.5, labelcolor=INK)

    fig.subplots_adjust(left=0.075, right=0.985, top=0.88, bottom=0.15, wspace=0.50)
    fig.savefig(OUT / 'fig5_robustness.pdf')
    plt.close(fig)
    print('Saved fig5_robustness.pdf')


if __name__ == '__main__':
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    print('All 5 figures built cleanly!')
