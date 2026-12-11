#!/usr/bin/env python3
"""Draw the four main figures and Fig. S1 from the data tables in results_dd/.

MFBO searches in Figs 1, 3 and 4 select every evaluation by expected improvement. Fig. S1 keeps the searches
that selected high-fidelity evaluations by the lowest predicted mean (see Fig. S2 for the two rules).
"""
import csv
import warnings
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

warnings.filterwarnings('ignore')

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / 'outline_dd_figures'
OUT.mkdir(exist_ok=True)
DD = REPO / 'results_dd'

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

# Display names for the two subgroups of the replacement experiment (data files keep 'withheld').
GROUP_LABEL = {'retained': 'retained', 'withheld': 'replaced'}
# Labels of the searches as run: expected improvement at both fidelities.
NN1, GP1, NN2, GP2 = 'TLb-EI-HFEI', 'GPb-UC-HFEI', 'TLcv-f300-HFEI', 'GPb-UC-HFEI'


def first_contrasts():
    """Attainment differences from the HF-only GP in the first experiment."""
    table = pd.read_csv(DD / 'suite_first.csv')
    table = table[(table.metric == 'attainment') & (table.b == 'SFGP-UC')]
    return {(r.task, r.a): (r['diff'], r.lo, r.hi) for _, r in table.iterrows()}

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
# Figure 1: [EXTENDED EXISTING] (a) Overall R2 vs MFBO gain regime map;
#           (b) 10-benchmark forest plot (NN-BLR & MFGP minus HF-only GP)
# =============================================================================
def make_fig1():
    pools_meta = {r['task']: r for r in csv.DictReader(open(DD / 'suite_benchmarks.csv'))}
    paired = first_contrasts()

    POOLS = [
        'COFs', 'Elastic-CHGNet', 'Elastic-MatterSim', 'Elastic-SevenNet',
        'ExptGap-PBE', 'FreeSolv', 'HOPV15', 'JARVIS-MBJ',
        'Matbench-Gap', 'Polarizability',
    ]
    POOLS.sort(key=lambda name: (-int(pools_meta[name]['top10_overlap_ties']), name))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.35), gridspec_kw={'width_ratios': [1.02, 1.15]})

    # --- Panel a: Overall R2 vs MFBO gain over HF-only GP ---
    style_ax(ax1, 'both')
    ax1.axhline(0.0, color=ZERO, linewidth=1.1, zorder=2)
    ax1.axvline(0.8, color=OCHRE, linewidth=1.15, linestyle='--', zorder=2)
    ax1.text(0.815, 0.375, 'Sabanza-Gil\n$R^2 = 0.8$', fontsize=7.6, color='#8C590E', va='top', ha='left')

    # Plot both MFGP and NN-BLR connected by thin vertical segment for each pool
    # Label placement carefully tuned for zero overlap
    label_pos = {
        'Polarizability': (0.945, 0.048, 'right', 'center'),
        'COFs': (0.935, 0.118, 'right', 'center'),
        'FreeSolv': (0.850, 0.200, 'right', 'bottom'),
        'Elastic-MatterSim': (0.765, 0.340, 'right', 'center'),
        'JARVIS-MBJ': (0.835, -0.270, 'right', 'center'),
        'Matbench-Gap': (0.482, 0.180, 'left', 'center'),
        'ExptGap-PBE': (0.430, 0.062, 'left', 'center'),
        'Elastic-SevenNet': (0.420, 0.243, 'left', 'bottom'),
        'Elastic-CHGNet': (0.270, 0.190, 'right', 'center'),
        'HOPV15': (0.045, -0.060, 'left', 'center'),
    }

    for p in POOLS:
        r2 = float(pools_meta[p]['r2'])
        overlap = int(pools_meta[p]['top10_overlap_ties'])
        d_nn = paired[(p, NN1)][0]
        d_gp = paired[(p, GP1)][0]

        ax1.plot([r2, r2], [d_gp, d_nn], color='#B5C2C9', linewidth=1.0, zorder=2)
        if overlap:
            ax1.scatter(r2, d_nn, marker='o', s=42, color=TEAL, edgecolor='white', linewidth=0.5, zorder=4)
            ax1.scatter(r2, d_gp, marker='^', s=46, color=RUST, edgecolor='white', linewidth=0.5, zorder=4)
        else:
            ax1.scatter(r2, d_nn, marker='o', s=44, facecolor='white', edgecolor=TEAL, linewidth=1.4, zorder=4)
            ax1.scatter(r2, d_gp, marker='^', s=48, facecolor='white', edgecolor=RUST, linewidth=1.4, zorder=4)

        lx, ly, ha, va = label_pos[p]
        short_lbl = p
        if p == 'JARVIS-MBJ':
            short_lbl = 'JARVIS-MBJ\n(LF rank 1,481)'
        elif p == 'HOPV15':
            short_lbl = 'HOPV15\n($R^2=0.02$)'
        ax1.text(lx, ly, short_lbl, fontsize=7.3, color=INK, ha=ha, va=va, linespacing=1.12)

    ax1.set_xlim(-0.04, 1.05)
    ax1.set_ylim(-0.33, 0.39)
    ax1.set_xlabel('Overall LF–HF squared correlation ($R^2$)', fontsize=8.8, color=INK, labelpad=6)
    ax1.set_ylabel('Attainment gain over HF-only GP', fontsize=8.8, color=INK, labelpad=6)
    ax1.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax1.set_title('a   Overall $R^2$ and MFBO gain', loc='left', fontsize=9.8, fontweight='bold', color=INK, pad=26)

    # Legend cleanly above panel a (no overlap with HOPV15!)
    h_a = [
        Line2D([0], [0], marker='o', color='none', markerfacecolor=INK, markeredgecolor=INK, markersize=5.0, label='Top-ten lists overlap'),
        Line2D([0], [0], marker='o', color='none', markerfacecolor='white', markeredgecolor=INK, markeredgewidth=1.3, markersize=5.0, label='No top-ten overlap'),
    ]
    ax1.legend(handles=h_a, loc='lower left', bbox_to_anchor=(-0.02, 1.005), ncol=2, frameon=False,
               fontsize=7.8, handletextpad=0.3, columnspacing=1.0, labelcolor=INK)

    # --- Panel b: 10-benchmark forest plot ---
    y = np.arange(len(POOLS))
    off = 0.24
    for idx, p in enumerate(POOLS):
        d_nn, lo_nn, hi_nn = paired[(p, NN1)]
        d_gp, lo_gp, hi_gp = paired[(p, GP1)]
        ax2.errorbar(d_nn, idx - off, xerr=[[d_nn - lo_nn], [hi_nn - d_nn]],
                     fmt='o', color=TEAL, ecolor=TEAL, elinewidth=1.2, capsize=2.5, capthick=1.0, markersize=5.2, zorder=3)
        ax2.errorbar(d_gp, idx, xerr=[[d_gp - lo_gp], [hi_gp - d_gp]],
                     fmt='^', color=RUST, ecolor=RUST, elinewidth=1.2, capsize=2.5, capthick=1.0, markersize=5.4, zorder=3)

        delta, low, high = paired[(p, 'RandomHF')]
        ax2.errorbar(delta, idx + off, xerr=[[delta - low], [high - delta]],
                     fmt='s', color=SLATE_B, markerfacecolor='white', ecolor=SLATE_B,
                     elinewidth=1.0, capsize=2, markersize=4.1, zorder=3)

    ax2.axvline(0.0, color=ZERO, linewidth=1.15, zorder=2)
    ax2.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    ax2.set_axisbelow(True)
    ax2.set_yticks(y)
    cost_labels = [f"{name}  ({float(pools_meta[name]['rho']):g}, {int(pools_meta[name]['top10_overlap_ties'])})" for name in POOLS]
    ax2.set_yticklabels(cost_labels, fontsize=8.4, color=INK)
    ax2.invert_yaxis()
    ax2.set_ylim(len(POOLS) - 0.35, -0.65)
    ax2.set_xlim(-0.58, 0.46)
    ax2.set_xticks([-0.5, -0.3, -0.1, 0, 0.1, 0.3])
    ax2.tick_params(axis='x', labelsize=8.0, colors=TICK, length=0, pad=5)
    ax2.tick_params(axis='y', length=0, pad=5)
    ax2.set_xlabel('Paired attainment difference from HF-only GP', fontsize=8.8, color=INK, labelpad=6)
    for s in ('top', 'right', 'left'):
        ax2.spines[s].set_visible(False)
    ax2.spines['bottom'].set_color(SPINE)
    ax2.set_title('b   Outcomes by benchmark (cost ratio, top-ten overlap)', loc='left', fontsize=9.8, fontweight='bold', color=INK, pad=26)

    h_b = [
        Line2D([0], [0], marker='o', color='none', markerfacecolor=TEAL, markeredgecolor=TEAL, markersize=5.5, label='NN-BLR'),
        Line2D([0], [0], marker='^', color='none', markerfacecolor=RUST, markeredgecolor=RUST, markersize=5.8, label='MFGP'),
    ]
    h_b.append(Line2D([0], [0], marker='s', color='none', markerfacecolor='white',
                      markeredgecolor=SLATE_B, markersize=4.8, label='Random HF'))
    ax2.legend(handles=h_b, loc='lower left', bbox_to_anchor=(0.0, 1.005), ncol=3, frameon=False,
               fontsize=8.2, handletextpad=0.35, columnspacing=1.2, labelcolor=INK)

    fig.subplots_adjust(left=0.075, right=0.985, top=0.84, bottom=0.14, wspace=0.48)
    fig.savefig(OUT / 'fig1_regime_hf.pdf')
    plt.close(fig)
    print('Saved fig1_regime_hf.pdf')


# =============================================================================
# Figure 2: [NEW PROPOSAL] Why high overall correlation fails near the optimum
#           (a) JARVIS-MBJ original values ($R^2=0.86$, opt LF rank 1,481/3,672)
#           (b) FreeSolv with two structural groups replaced by forest predictions (groups 0 and 3)
# =============================================================================
def make_fig2():
    with np.load(DD / 'benchmark_objectives.npz') as candidates:
        yl_j, yh_j = candidates['JARVIS-MBJ'].T
        yl_f, yh_f = candidates['FreeSolv'].T
        m_held = candidates['freesolv_h03_mask']
        pred = candidates['freesolv_h03_lf']

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.0))

    # --- Panel a: JARVIS-MBJ ---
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
    ax1.set_title('a   JARVIS-MBJ: original values', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=10)
    ax1.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax1.legend(loc='upper right', frameon=True, facecolor='white', edgecolor=GRID, fontsize=7.6, labelcolor=INK)

    # --- Panel b: FreeSolv with two groups replaced (pair containing the optimum) ---
    io_f = int(yh_f.argmin())
    # The objective is the hydration free energy, which is minimised.
    hf_dg = yh_f
    lf_dg = pred
    sp_all = spearmanr(pred, yh_f).statistic
    r2_recorded = np.corrcoef(yl_f[m_held], yh_f[m_held])[0, 1] ** 2
    recorded_rank = 1 + np.sum(yl_f < yl_f[io_f])
    r2_held = np.corrcoef(pred[m_held], yh_f[m_held])[0, 1] ** 2
    new_rank = int((pred < pred[io_f]).sum()) + 1

    style_ax(ax2, 'both')
    ax2.scatter(lf_dg[~m_held], hf_dg[~m_held], s=14, color='#7D94A2', alpha=0.45, edgecolor='none', label=f'Retained (original, $n={(~m_held).sum()}$)', zorder=2)
    ax2.scatter(lf_dg[m_held], hf_dg[m_held], s=20, color=RUST, alpha=0.68, edgecolor='white', linewidth=0.3, label=f'Replaced (predicted, $n={m_held.sum()}$, $R^2={r2_held:.2f}$)', zorder=3)
    ax2.scatter(lf_dg[io_f], hf_dg[io_f], marker='*', s=150, color='#9E1F14', edgecolor='white', linewidth=0.6, zorder=5, label='HF optimum')
    lo_v, hi_v = min(lf_dg.min(), hf_dg.min()) - 1, max(lf_dg.max(), hf_dg.max()) + 1
    ax2.plot([lo_v, hi_v], [lo_v, hi_v], color=SPINE, linestyle=':', linewidth=1.0, zorder=1)
    ax2.set_xlim(-27.0, 5.2)
    ax2.set_ylim(-27.0, 5.5)
    ax2.annotate(
        f'HF optimum ({hf_dg[io_f]:+.2f} kcal mol$^{{-1}}$)\nLF rank {recorded_rank} $\\rightarrow$ {new_rank} / {len(yh_f)}',
        xy=(lf_dg[io_f], hf_dg[io_f]), xytext=(-25.6, -21.6),
        fontsize=7.7, color='#9E1F14', fontweight='bold',
        arrowprops=dict(arrowstyle='->', color='#9E1F14', lw=1.15, connectionstyle='arc3,rad=0.18'),
        bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='#9E1F14', alpha=0.95, lw=0.8),
        zorder=6,
    )
    ax2.text(0.03, 0.58, f'All {len(yh_f)} molecules\nSpearman $\\rho_s = {sp_all:.2f}$\nReplaced groups $R^2$: ${r2_recorded:.2f} \\rightarrow {r2_held:.2f}$',
             transform=ax2.transAxes, fontsize=7.9, color=INK, va='center', ha='left',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor=GRID, alpha=0.9))
    ax2.set_xlabel('Low-fidelity $\\Delta G_{\\mathrm{hyd}}$ (kcal mol$^{-1}$)', fontsize=8.4, color=INK, labelpad=6)
    ax2.set_ylabel('Experimental high-fidelity $\\Delta G_{\\mathrm{hyd}}$ (kcal mol$^{-1}$)', fontsize=8.4, color=INK, labelpad=6)
    ax2.set_title('b   FreeSolv: two groups replaced', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=10)
    ax2.tick_params(labelsize=8.0, colors=TICK, length=0, pad=5)
    ax2.legend(loc='upper left', frameon=True, facecolor='white', edgecolor=GRID, fontsize=7.2, labelcolor=INK)

    fig.subplots_adjust(left=0.075, right=0.985, top=0.89, bottom=0.15, wspace=0.26)
    fig.savefig(OUT / 'fig2_misranking.pdf')
    plt.close(fig)
    print('Saved fig2_misranking.pdf')


# =============================================================================
# Figure 3: regret against the matched HF-only GP (a, b) and within-surrogate regret change after replacement (c, d).
# =============================================================================
def make_fig3():
    table = pd.read_csv(DD / 'suite_second.csv')
    table = table[table.a.isin([GP2, NN2]) & (table.a_cond == 'mixed')]
    table['model'] = table.a.map({GP2: 'MFGP', NN2: 'NN-BLR (300 steps)'})
    table = table.rename(columns={'lo': 'ci_lo', 'hi': 'ci_hi'})
    tasks = ['COFs', 'Polarizability', 'FreeSolv', 'Matbench-Gap', 'Elastic-MatterSim', 'JARVIS-MBJ', 'HOPV15']
    positions = np.arange(len(tasks))
    models = [('MFGP', RUST, '^', -0.14), ('NN-BLR (300 steps)', TEAL, 'o', 0.14)]
    fig, axes = plt.subplots(2, 2, figsize=(9.3, 6.45), sharex='row', sharey=True)
    datasets = [(table[table.b == 'SFGP-UC'], 'diff', 'Regret, MFBO minus HF-only GP'),
                (table[(table.b == table.a) & (table.b_cond == 'clean')], 'diff', 'Regret, replaced minus original')]
    for row, (data, metric, xlabel) in enumerate(datasets):
        data = data[data.task.isin(tasks) & data.optimum_group.isin(['retained', 'withheld'])]
        lo = min(0, np.floor(data.ci_lo.min() * 5) / 5)
        hi = max(0, np.ceil(data.ci_hi.max() * 5) / 5)
        for col, group in enumerate(['retained', 'withheld']):
            ax = axes[row, col]
            style_ax(ax)
            ax.axvline(0, color=ZERO, ls='--' if row == 0 else '-', linewidth=1.3)
            subset = data[data.optimum_group == group]
            for model, colour, marker, offset in models:
                rows = subset[subset.model == model].set_index('task').loc[tasks]
                value = rows[metric].to_numpy()
                ax.errorbar(value, positions + offset, xerr=[value - rows.ci_lo, rows.ci_hi - value],
                            fmt=marker, color=colour, markersize=5.3, capsize=2,
                            linewidth=1.2, label=model, zorder=3)
            letter = 'abcd'[row * 2 + col]
            ax.set_title(f"{letter}   Optimum's group {GROUP_LABEL[group]}", loc='left', fontsize=10.5,
                         color=INK, fontweight='bold', pad=6)
            ax.set_xlabel(xlabel, fontsize=9, color=INK)
            ax.set_xlim(lo - 0.025, hi + 0.025)
            ax.set_xticks(np.arange(lo, hi + 0.02, 0.2))
            ax.tick_params(axis='x', labelsize=8)
    axes[0, 0].set_yticks(positions, tasks, fontsize=9)
    axes[0, 0].set_ylim(len(tasks) - 0.5, -0.55)
    axes[1, 0].tick_params(axis='y', labelsize=9)
    handles, names = axes[0, 0].get_legend_handles_labels()
    handles.append(Line2D([], [], color=ZERO, linestyle='--', lw=1.3))
    fig.legend(handles, [*names, 'HF-only GP (a, b)'], loc='upper center', ncol=3,
               frameon=False, bbox_to_anchor=(0.56, 1), fontsize=9)
    fig.subplots_adjust(left=0.155, right=0.98, top=0.885, bottom=0.082, wspace=0.15, hspace=0.49)
    fig.savefig(OUT / 'fig3_structural_epochs.pdf')
    plt.close(fig)


# =============================================================================
# Figure 4: paired training-length comparison and its interaction with the optimum's group.
# =============================================================================
def make_fig4():
    table = pd.read_csv(DD / 'suite_second.csv').rename(columns={'diff': 'difference', 'lo': 'ci_lo', 'hi': 'ci_hi'})
    tasks = ['COFs', 'Polarizability', 'FreeSolv', 'Matbench-Gap', 'Elastic-MatterSim',
             'JARVIS-MBJ', 'HOPV15', 'Seven-benchmark mean']
    positions = np.array([0, 1, 2, 3, 4, 5, 6, 7.5])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.9),
                                    gridspec_kw={'width_ratios': [1.0, 1.08]})
    style_ax(ax1)
    ax1.axvline(0, color=ZERO, linewidth=1.1)
    ax1.axhline(6.75, color=SPINE, linewidth=0.9)
    direct = table[(table.a == 'TLcv-f500-HFEI') & (table.b == 'TLcv-f300-HFEI') & (table.optimum_group == 'all')]
    for condition, label, colour, marker, offset in [
        ('clean', 'Original values', SLATE_B, 's', -0.15),
        ('mixed', 'Two groups replaced', TEAL, 'o', 0.15),
    ]:
        data = direct[direct.a_cond == condition].set_index('task').loc[tasks]
        value = data.difference.to_numpy()
        ax1.errorbar(value, positions + offset, xerr=[value - data.ci_lo, data.ci_hi - value],
                     fmt=marker, color=colour, capsize=2.5, linewidth=1.25, markersize=5, label=label)
    ax1.set_yticks(positions, [*tasks[:-1], 'Seven-benchmark mean'], fontsize=8.6)
    ax1.set_ylim(8.1, -0.6)
    ax1.set_xlabel('Regret, 500 minus 300 steps', fontsize=9)
    ax1.set_title('a   Effect of extending neural training', loc='left', fontsize=10,
                  color=INK, fontweight='bold', pad=63)
    ax1.legend(loc='lower left', bbox_to_anchor=(0, 1.015), ncol=2, fontsize=7.9,
               handlelength=1.3, frameon=False)

    style_ax(ax2, 'both')
    ax2.axhline(0, color=ZERO, linewidth=1.1)
    curves = [('COFs', 'withheld', TEAL, 'o', '-'), ('COFs', 'retained', TEAL, 'o', '--'),
              ('FreeSolv', 'withheld', SLATE_B, 's', '-'),
              ('Matbench-Gap', 'withheld', OCHRE, 'D', '-'), ('HOPV15', 'withheld', RUST, '^', '-')]
    subgroup = table[(table.a_cond == 'mixed') & (table.b == GP2) & (table.b_cond == 'mixed') & table.a.str.startswith('TLcv')]
    subgroup = subgroup.assign(steps=subgroup.a.str.extract(r'f(\d+)-')[0].astype(int))
    steps = [30, 100, 300, 500]
    for task, group, colour, marker, line in curves:
        data = subgroup[(subgroup.task == task) & (subgroup.optimum_group == group)].set_index('steps').loc[steps]
        value = data.difference.to_numpy()
        ax2.errorbar(steps, value, yerr=[value - data.ci_lo, data.ci_hi - value],
                     fmt=marker + line, color=colour, markerfacecolor='white' if group == 'retained' else colour,
                     markersize=4.8, capsize=2, linewidth=1.3, elinewidth=0.9, label=f'{task}, {GROUP_LABEL[group]}')
    ax2.set_xticks(steps)
    ax2.set_xlim(3, 527)
    ax2.set_xlabel('Neural training steps', fontsize=9)
    ax2.set_ylabel('Regret, NN-BLR minus MFGP', fontsize=8.8)
    ax2.set_title("b   Training length and the optimum's group", loc='left',
                  fontsize=10, color=INK, fontweight='bold', pad=63)
    ax2.legend(loc='lower left', bbox_to_anchor=(-0.025, 1.015), ncol=2, frameon=False,
               fontsize=7.7, handlelength=1.6, columnspacing=0.9, handletextpad=0.45)
    fig.subplots_adjust(left=0.16, right=0.98, top=0.76, bottom=0.13, wspace=0.25)
    fig.savefig(OUT / 'fig4_opt_holdout_tradeoff.pdf')
    plt.close(fig)


# =============================================================================
# Figure 5: [NEW PROPOSAL - OPTIONAL] Robustness: (a) Morgan fingerprints +
#           Tanimoto GP; (b) HOPV15 optimum-removal & 80% sub-pools
# =============================================================================
def make_fig5():
    seed_df = pd.read_csv(DD / 'dd2_seed.csv')
    scores = pd.read_csv(DD / 'suite_scores.csv.gz', keep_default_na=False, na_values=[''])
    freesolv = scores[(scores.experiment == 'first') & (scores.task == 'FreeSolv-FPi')]
    seed_df = pd.concat([seed_df, pd.DataFrame(dict(pool='FreeSolv-FPi', family='fingerprint', arm=freesolv.arm,
                                                    seed=freesolv.seed, att_common=freesolv.attainment))])
    paired = {}
    for r in csv.DictReader(open(DD / 'dd2_paired.csv')):
        if r['metric'] != 'att_common':
            continue
        if r['b'] == 'SFGP-UC' and r['a'] in ('TLb', 'GPb-UC'):
            paired[(r['pool'], r['a'])] = (float(r['diff']), float(r['lo']), float(r['hi']))

    fig = plt.figure(figsize=(10.2, 5.5))
    grid = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.05], height_ratios=[1.15, 0.9])
    ax1 = fig.add_subplot(grid[0, 0])
    ax_signal = fig.add_subplot(grid[1, 0])
    ax2 = fig.add_subplot(grid[:, 1])

    # --- Panel a: Morgan fingerprints (FreeSolv, Polarizability, HOPV15) ---
    style_ax(ax1, 'y')
    fp_pools = [('FreeSolv-FPi', 'FreeSolv'), ('Polarizability-FPi', 'Polarizability'), ('HOPV15-FPi', 'HOPV15')]
    fp_arms = [
        ('TLb', 'NN-BLR', TEAL),
        ('Tani-AR1', 'Autoregressive Tanimoto GP', RUST),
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

    # Panel b compares two retrospective measures of information about HF ranks.
    diagnostic = pd.read_csv(DD / 'outline_fingerprint_diagnostics.csv').set_index('task')
    diagnostic = diagnostic.loc[[name for _, name in fp_pools]]
    style_ax(ax_signal, 'y')
    for offset, column, label, colour in [
        (-0.17, 'spearman_lf_hf', 'LF value', OCHRE),
        (0.17, 'spearman_neighbour_hf', 'Nearest neighbour HF', TEAL),
    ]:
        ax_signal.bar(x + offset, diagnostic[column], width=0.32, color=colour, label=label)
    ax_signal.set_xticks(x, diagnostic.index, fontsize=8.6)
    ax_signal.set_ylim(0, 1.16)
    ax_signal.set_yticks([0, 0.5, 1])
    ax_signal.set_ylabel('Spearman correlation with HF', fontsize=8.5)
    ax_signal.set_title('b   Information about HF ranks', loc='left', fontsize=9.6,
                        fontweight='bold', color=INK, pad=9)
    ax_signal.legend(loc='upper right', bbox_to_anchor=(1.03, 1.28), ncol=2, frameon=False,
                     fontsize=7.3, handlelength=1.0, columnspacing=0.8)

    # Panel c: HOPV15 optimum-removal and 80% subsets.
    h_rows = [
        ('HOPV15', 'HOPV15 (full, N=240)'),
        ('HOPV15-far', 'Optimum removed (N=239)'),
        ('HOPV15-sub80-1', '80% subset 1 (lacks opt)'),
        ('HOPV15-sub80-2', '80% subset 2 (has opt)'),
        ('HOPV15-sub80-3', '80% subset 3 (has opt)'),
        ('HOPV15-sub80-4', '80% subset 4 (has opt)'),
        ('HOPV15-sub80-5', '80% subset 5 (has opt)'),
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
    ax2.set_xlabel('Attainment difference (MFBO minus HF-only GP)', fontsize=8.5, color=INK, labelpad=6)
    for s in ('top', 'right', 'left'):
        ax2.spines[s].set_visible(False)
    ax2.spines['bottom'].set_color(SPINE)
    ax2.tick_params(axis='x', labelsize=8.0, colors=TICK, length=0, pad=5)
    ax2.tick_params(axis='y', length=0, pad=6)
    ax2.set_title('c   HOPV15 single-molecule sensitivity', loc='left', fontsize=9.6, fontweight='bold', color=INK, pad=12)

    h2 = [
        Line2D([0], [0], marker='o', color='none', markerfacecolor=TEAL, markeredgecolor=TEAL, markersize=5.4, label='NN-BLR'),
        Line2D([0], [0], marker='^', color='none', markerfacecolor=RUST, markeredgecolor=RUST, markersize=5.6, label='MFGP'),
    ]
    ax2.legend(handles=h2, loc='lower left', frameon=True, facecolor='white', edgecolor=GRID, fontsize=7.5, labelcolor=INK)

    fig.subplots_adjust(left=0.075, right=0.985, top=0.91, bottom=0.10, wspace=0.63, hspace=0.65)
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
