#!/usr/bin/env python3
"""Draw the five main figures and Fig. S1 from the data tables in results_dd/.

Figs 1 (fig_structural_replacement.pdf), 2 (fig1_regime_hf.pdf) and 4 (fig3_structural_epochs.pdf) are drawn at
their printed width of 6.3 in.

MFBO searches in Figs 2, 4 and 5 select every evaluation by expected improvement. Fig. S1 keeps the searches
that selected high-fidelity evaluations by greedy acquisition (see Fig. S2 for the two acquisition functions).
"""
import csv
import warnings
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, leaves_list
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


# Tile colours of Fig. 1c: one blue in two steps, a neutral grey, and a red that also carries a cross.
BOTH, ONE, NEITHER, TRAIL = '#0F4A96', '#84B9F3', '#EFEFEF', '#DC3C3D'
BAR, BAND = '#8D9BA5', '#F3F5F6'
# Figs 1 and 3 are drawn at their printed width, so the point sizes below are the printed sizes.
WIDTH, SMALL, LABEL, TITLE = 6.3, 7.0, 7.4, 8.0
# Columns of Fig. 1c, and the rule that selected their high-fidelity evaluations (first column, last column, label).
FIG1_COLUMNS = [(NN1, 'NN-BLR'), (GP1, 'MFGP'), ('TLb-EI', 'NN-BLR'), ('GPb-UC', 'MFGP'),
                ('AR1', 'Linear AR'), ('SV-fix', 'Sparse'), ('DKL-fix', 'Deep kernel'), ('NARGP', 'Nonlinear AR')]
FIG1_GROUPS = [(0, 1, 'EI'), (2, 7, 'greedy')]


def inch_axes(fig, x0, x1, top, bottom):
    """Axes placed in inches from the left and from the top of the figure."""
    w, h = fig.get_size_inches()
    return fig.add_axes([x0 / w, 1 - bottom / h, (x1 - x0) / w, (bottom - top) / h])


def inch_text(fig, x, y, s, **kw):
    """Figure text placed in inches from the left and from the top of the figure."""
    w, h = fig.get_size_inches()
    kw.setdefault('color', INK)
    kw.setdefault('fontsize', SMALL)
    return fig.text(x / w, 1 - y / h, s, **kw)


def row_ax(ax, grid=True):
    """Axes of a row-aligned panel: bottom spine only, no y ticks."""
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(SPINE)
    ax.spines['bottom'].set_linewidth(0.7)
    ax.tick_params(axis='y', length=0)
    ax.tick_params(axis='x', labelsize=SMALL, colors=INK, width=0.6, length=2.5, pad=2)
    if grid:
        ax.xaxis.grid(True, color=GRID, linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    ax.set_facecolor('none')


def panel_title(fig, x, y, letter, title):
    inch_text(fig, x, y, letter, fontsize=9.5, fontweight='bold', va='top', ha='left')
    inch_text(fig, x + 0.16, y + 0.012, title, fontsize=TITLE, fontweight='bold', va='top', ha='left')


def outcome(contrasts, arm, task):
    """Outcome of one surrogate on one benchmark from the 95% intervals of its two paired attainment differences."""
    rows = contrasts[(contrasts.a == arm) & (contrasts.task == task)].set_index('b')
    gp, rnd = rows.loc['SFGP-UC'], rows.loc['RandomHF']
    if gp.hi < 0 or rnd.hi < 0:
        return 'trailed'
    return ('neither', 'one', 'both')[int(gp.lo > 0) + int(rnd.lo > 0)]


# =============================================================================
# Figure 1 (Methods Section 2.3): structural-group partitioning and two-group LF replacement on COFs (N=608)
# =============================================================================
def make_fig_structural_replacement():
    df = pd.read_csv(DD / 'cofs_structural_groups.csv.gz')
    desc_cols = ['pore_diameter_A', 'void_fraction', 'surface_area_m2g', 'crystal_density',
                 'B', 'O', 'C', 'H', 'Si', 'N', 'S', 'P', 'halogens', 'metals']
    X = df[desc_cols].to_numpy(float)
    Z = (X - X.mean(0)) / X.std(0)
    L = linkage(Z, 'ward')
    n = len(Z)
    lab = df['group'].to_numpy(int)
    yl = df['lf_original'].to_numpy(float)
    yh = df['hf_original'].to_numpy(float)
    io = int(yh.argmax())

    leaf_ord = leaves_list(L)
    leaf_pos = np.empty(n, dtype=float)
    leaf_pos[leaf_ord] = np.arange(n) + 0.5

    node_x = np.zeros(2 * n - 1)
    node_y = np.zeros(2 * n - 1)
    node_grp = [None] * (2 * n - 1)
    for i in range(n):
        node_x[i] = leaf_pos[i]
        node_y[i] = 0.0
        node_grp[i] = {int(lab[i])}
    for idx, (c1, c2, dist, _) in enumerate(L):
        c1, c2 = int(c1), int(c2)
        nid = n + idx
        node_x[nid] = 0.5 * (node_x[c1] + node_x[c2])
        node_y[nid] = dist
        node_grp[nid] = node_grp[c1] | node_grp[c2]

    cut_h = 0.5 * (L[-80, 2] + L[-79, 2])
    group_col = [SLATE_B, TEAL, OCHRE, RUST]
    opt_red = '#9E1F14'
    retained_col = '#7D94A2'
    f_small, f_label = 6.8, 7.3

    def style_panel_ax(ax, grid='both'):
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
        for s in ('left', 'bottom'):
            ax.spines[s].set_color(SPINE)
            ax.spines[s].set_linewidth(0.75)
        if grid in ('x', 'both'):
            ax.xaxis.grid(True, color=GRID, linewidth=0.6, zorder=0)
        if grid in ('y', 'both'):
            ax.yaxis.grid(True, color=GRID, linewidth=0.6, zorder=0)
        ax.set_axisbelow(True)
        ax.tick_params(labelsize=f_small, colors=TICK, width=0.6, length=2.5, pad=2)

    def head(fig_obj, x, y, letter, title, subtitle):
        inch_text(fig_obj, x, y, letter, fontsize=9.5, fontweight='bold', va='top', ha='left')
        inch_text(fig_obj, x + 0.15, y + 0.012, title, fontsize=TITLE, fontweight='bold', va='top', ha='left')
        inch_text(fig_obj, x + 0.15, y + 0.178, subtitle, fontsize=f_small, color=ZERO, va='top', ha='left')

    fig = plt.figure(figsize=(WIDTH, 5.30))
    y_t1, y_t2 = 0.05, 2.58
    ax_a = inch_axes(fig, 0.50, 3.04, 0.46, 2.08)
    ax_b = inch_axes(fig, 3.70, 6.23, 0.46, 2.08)
    ax_c = inch_axes(fig, 0.08, 3.08, 3.00, 4.92)
    ax_d = inch_axes(fig, 3.70, 6.23, 3.00, 4.92)

    # --- Panel a: Ward dendrogram (80 fine clusters -> 4 equal-size groups) ---
    head(fig, 0.08, y_t1, 'a', 'Ward clustering of descriptors', '80 fine clusters combined into four groups')
    style_panel_ax(ax_a, grid='y')
    ax_a.spines['bottom'].set_visible(False)
    ax_a.spines['left'].set_bounds(0, 42.5)
    for idx in range(len(L) - 79, len(L)):
        c1, c2, dist, _ = L[idx]
        c1, c2 = int(c1), int(c2)
        x1, x2 = node_x[c1], node_x[c2]
        y1, y2 = max(node_y[c1], cut_h), max(node_y[c2], cut_h)
        g_union = node_grp[n + idx]
        col = group_col[next(iter(g_union))] if len(g_union) == 1 else BAR
        ax_a.plot([x1, x1, x2, x2], [y1, dist, dist, y2], color=col,
                  lw=0.85 if len(g_union) == 1 else 0.72, zorder=3)
    ax_a.axhline(cut_h, color=ZERO, ls=':', lw=0.8, zorder=2)

    ordered_labs = lab[leaf_ord]
    bounds = [0] + [int(i + 1) for i in np.where(np.diff(ordered_labs) != 0)[0]] + [n]
    ax_a.text(0.5 * bounds[1], 1.9, '80 fine clusters', fontsize=5.8, color=ZERO, va='center', ha='center', zorder=4)
    bar_y0, bar_h = -8.4, 7.6
    for k in range(4):
        x0, x1 = bounds[k], bounds[k + 1]
        ax_a.add_patch(Rectangle((x0 + 2.0, bar_y0), (x1 - x0) - 4.0, bar_h,
                                 facecolor=group_col[k], edgecolor='none', alpha=0.92, zorder=4))
        ax_a.text(0.5 * (x0 + x1), bar_y0 + 0.5 * bar_h, f'G{k}\n({x1 - x0})',
                  fontsize=6.1, fontweight='bold', color='white', ha='center', va='center', linespacing=1.12, zorder=5)
        if k > 0:
            ax_a.plot([x0, x0], [0, 42.5], color=INK, ls='--', lw=0.68, alpha=0.50, zorder=2)
    opt_x = leaf_pos[io]
    star_y = bar_y0 - 3.3
    ax_a.scatter([opt_x], [star_y], marker='*', s=56, color=opt_red, edgecolor='white', lw=0.4, zorder=6, clip_on=False)
    ax_a.annotate('HF optimum (G3)', xy=(opt_x - 7, star_y), xytext=(opt_x - 125, star_y),
                  fontsize=6.2, color=opt_red, fontweight='bold', va='center', ha='right',
                  arrowprops=dict(arrowstyle='->', color=opt_red, lw=0.75, shrinkA=2, shrinkB=2), annotation_clip=False)
    ax_a.set_xlim(0, n)
    ax_a.set_ylim(star_y - 2.6, 43.2)
    ax_a.set_yticks([0, 10, 20, 30, 40])
    ax_a.set_xticks([])
    ax_a.set_ylabel('Ward linkage distance', fontsize=f_label, color=INK, labelpad=3)
    ax_a.yaxis.set_label_coords(-0.155, 0.62)
    ax_a.text(0.5, -0.055, '608 COFs in dendrogram order (14 descriptors)',
              transform=ax_a.transAxes, fontsize=f_label, color=INK, ha='center', va='top')

    # --- Panel b: Physical descriptor space (Pore diameter vs Crystal density) ---
    head(fig, 3.26, y_t1, 'b', 'Groups in physical descriptor space', 'narrow-pore, dense frameworks cluster in G3')
    style_panel_ax(ax_b, grid='both')
    pore = df['pore_diameter_A'].to_numpy(float)
    dens = df['crystal_density'].to_numpy(float)
    for k in range(4):
        m = lab == k
        ax_b.scatter(pore[m], dens[m], s=10.5, color=group_col[k], alpha=0.68, edgecolors='none', zorder=2 + k * 0.15)
    ax_b.scatter([pore[io]], [dens[io]], marker='*', s=92, color=opt_red, edgecolor='white', lw=0.55, zorder=6)
    ax_b.annotate(f'HF optimum (G3)\n{pore[io]:.1f} Å, {dens[io]:,.0f} kg m$^{{-3}}$\nHF selectivity = {yh[io]:.1f}',
                  xy=(pore[io] + 0.5, dens[io] + 15), xytext=(14.0, 1170),
                  fontsize=6.1, color=opt_red, fontweight='bold', linespacing=1.18,
                  arrowprops=dict(arrowstyle='->', color=opt_red, lw=0.85, connectionstyle='arc3,rad=0.14'),
                  bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor=opt_red, alpha=0.96, lw=0.65),
                  zorder=7)
    handles_b = [Line2D([], [], marker='o', ls='none', markersize=4.2, color=group_col[k],
                        label=f'Group {k} ({(lab == k).sum()})') for k in range(4)]
    ax_b.legend(handles=handles_b, loc='upper right', bbox_to_anchor=(1.01, 1.01), frameon=True,
                facecolor='white', edgecolor=GRID, fontsize=6.0, handletextpad=0.35,
                labelspacing=0.26, borderpad=0.35, labelcolor=INK)
    ax_b.set_xlim(1.5, 59)
    ax_b.set_ylim(50, 1690)
    ax_b.set_xticks([10, 20, 30, 40, 50])
    ax_b.set_yticks([400, 800, 1200, 1600])
    ax_b.set_xlabel('Pore diameter (Å)', fontsize=f_label, color=INK, labelpad=2)
    ax_b.set_ylabel('Crystal density (kg m$^{-3}$)', fontsize=f_label, color=INK, labelpad=2)

    # --- Panel c: Pairwise two-group replacement matrix (all 6 pairs) ---
    head(fig, 0.08, y_t2, 'c', 'Six replaced group pairs', 'RF trained on two retained groups predicts the other two')
    ax_c.set_axis_off()
    ax_c.set_xlim(0, 10.0)
    ax_c.set_ylim(-0.35, 8.65)
    ax_c.add_patch(Rectangle((0.0, 0.92), 9.95, 3.42, facecolor=BAND, edgecolor='none', zorder=0))

    col_x = [2.94, 3.86, 4.78, 5.70]
    for k, cx in enumerate(col_x):
        ax_c.text(cx, 8.22, f'G{k}', fontsize=f_label, fontweight='bold', color=group_col[k], ha='center', va='center')
    ax_c.text(col_x[3] + 0.34, 8.26, '★', fontsize=6.6, color=opt_red, ha='center', va='center')
    ax_c.text(6.92, 8.22, 'Opt. LF', fontsize=f_small, fontweight='bold', color=INK, ha='center', va='center')
    ax_c.text(8.38, 8.22, 'LF rank', fontsize=f_small, fontweight='bold', color=INK, ha='center', va='center')
    ax_c.plot([0.05, 9.95], [7.84, 7.84], color=SPINE, lw=0.65)

    ax_c.text(0.08, 7.46, "Optimum's group retained (3 pairs)", fontsize=6.4, fontweight='bold', color=TEAL, ha='left', va='center')
    ax_c.text(0.08, 4.02, "Optimum's group replaced (3 pairs)", fontsize=6.4, fontweight='bold', color=RUST, ha='left', va='center')

    pairs_info = [
        ('h01', 'Groups 0 & 1', {0, 1}, 6.76, False),
        ('h02', 'Groups 0 & 2', {0, 2}, 5.92, False),
        ('h12', 'Groups 1 & 2', {1, 2}, 5.08, False),
        ('h03', 'Groups 0 & 3', {0, 3}, 3.16, True),
        ('h13', 'Groups 1 & 3', {1, 3}, 2.26, True),
        ('h23', 'Groups 2 & 3', {2, 3}, 1.38, True),
    ]
    cell_w, cell_h = 0.76, 0.56
    for pkey, plab, rset, yy, opt_rep in pairs_info:
        pred = df[pkey].to_numpy(float)
        rk = int((pred > pred[io]).sum()) + 1
        opt_lf = pred[io]
        is_ex = (pkey == 'h03')
        if is_ex:
            ax_c.add_patch(Rectangle((0.02, yy - 0.37), 9.91, 0.74, facecolor='white', edgecolor=RUST, lw=0.8, zorder=1))
            ax_c.add_patch(Rectangle((0.02, yy - 0.37), 0.10, 0.74, facecolor=RUST, edgecolor='none', zorder=1.5))
        ax_c.text(0.22 if is_ex else 0.14, yy, plab, fontsize=6.6, fontweight='bold' if is_ex else 'normal',
                  color=RUST if is_ex else INK, ha='left', va='center', zorder=3)
        for k, cx in enumerate(col_x):
            rep = k in rset
            ax_c.add_patch(Rectangle((cx - cell_w / 2, yy - cell_h / 2), cell_w, cell_h,
                                     facecolor=RUST if rep else '#EAEEF1', edgecolor=RUST if rep else SPINE,
                                     lw=0.55, alpha=0.92 if rep else 1.0, zorder=2))
            ax_c.text(cx, yy, 'RF' if rep else 'orig', fontsize=6.0, fontweight='bold' if rep else 'normal',
                      color='white' if rep else INK, ha='center', va='center', zorder=3)
        ax_c.text(6.92, yy, f'{opt_lf:.1f}', fontsize=6.6, fontweight='bold' if opt_rep else 'normal',
                  color=RUST if opt_rep else INK, ha='center', va='center', zorder=3)
        ax_c.text(8.38, yy, f'2 → {rk}' if opt_rep else '2 → 2', fontsize=6.6,
                  fontweight='bold' if opt_rep else 'normal', color=RUST if opt_rep else ZERO,
                  ha='center', va='center', zorder=3)
        if is_ex:
            ax_c.text(9.50, yy, '(d)', fontsize=6.4, fontweight='bold', color=RUST, ha='center', va='center', zorder=3)

    ax_c.add_patch(Rectangle((0.08, 0.22), 0.68, 0.42, facecolor='#EAEEF1', edgecolor=SPINE, lw=0.55))
    ax_c.text(0.42, 0.43, 'orig', fontsize=5.8, color=INK, ha='center', va='center')
    ax_c.text(0.90, 0.43, 'retained (RF training)', fontsize=6.1, color=INK, ha='left', va='center')
    ax_c.add_patch(Rectangle((4.75, 0.22), 0.68, 0.42, facecolor=RUST, edgecolor=RUST, lw=0.55, alpha=0.92))
    ax_c.text(5.09, 0.43, 'RF', fontsize=5.8, fontweight='bold', color='white', ha='center', va='center')
    ax_c.text(5.57, 0.43, 'replaced (RF prediction)', fontsize=6.1, color=INK, ha='left', va='center')
    ax_c.text(0.08, -0.22, 'All 608 COFs remain unchanged and available at high fidelity.',
              fontsize=6.2, style='italic', color=ZERO, ha='left', va='center')

    # --- Panel d: Effect of replacing groups 0 & 3 on LF selectivity ---
    head(fig, 3.26, y_t2, 'd', 'Effect on low-fidelity values', 'groups 0 & 3 replaced: extreme COFs flattened')
    style_panel_ax(ax_d, grid='both')
    pred03 = df['h03'].to_numpy(float)
    m03 = np.isin(lab, [0, 3])
    rk03 = int((pred03 > pred03[io]).sum()) + 1

    ax_d.plot([0, 21.2], [0, 21.2], color=SPINE, ls=':', lw=0.9, zorder=1)
    ax_d.scatter(yl[~m03], pred03[~m03], s=11, color=retained_col, alpha=0.58, edgecolors='none',
                 zorder=2, label=f'Retained G1 & G2 (original, n={(~m03).sum()})')
    ax_d.scatter(yl[m03], pred03[m03], s=13, color=RUST, alpha=0.68, edgecolor='white', lw=0.25,
                 zorder=3, label=f'Replaced G0 & G3 (RF, n={m03.sum()})')
    ax_d.scatter([yl[io]], [yl[io]], marker='*', s=96, facecolor='white', edgecolor=opt_red, lw=0.95, zorder=5)
    ax_d.scatter([yl[io]], [pred03[io]], marker='*', s=108, facecolor=opt_red, edgecolor='white', lw=0.5, zorder=6)
    ax_d.annotate('', xy=(yl[io], pred03[io] + 0.8), xytext=(yl[io], yl[io] - 0.8),
                  arrowprops=dict(arrowstyle='-|>', color=opt_red, lw=1.05, mutation_scale=8), zorder=5)
    ax_d.text(18.95, 10.95, f'HF optimum\n{yl[io]:.1f} → {pred03[io]:.1f}\n(LF rank 2 → {rk03})',
              fontsize=6.1, color=opt_red, fontweight='bold', ha='right', va='center', linespacing=1.18,
              bbox=dict(boxstyle='round,pad=0.25', facecolor='white', edgecolor=opt_red, alpha=0.96, lw=0.65), zorder=7)
    ax_d.annotate('High-selectivity tail\nflattened near 6.4',
                  xy=(14.8, 6.35), xytext=(13.2, 2.35),
                  fontsize=6.0, color=ZERO, ha='center', va='center', linespacing=1.15,
                  arrowprops=dict(arrowstyle='->', color=ZERO, lw=0.7, shrinkA=2, shrinkB=4), zorder=6)
    ax_d.legend(loc='upper left', frameon=True, facecolor='white', edgecolor=GRID,
                fontsize=6.0, handletextpad=0.32, labelspacing=0.26, borderpad=0.35, labelcolor=INK)
    ax_d.set_xlim(-0.5, 21.6)
    ax_d.set_ylim(-0.5, 21.6)
    ax_d.set_xticks([0, 5, 10, 15, 20])
    ax_d.set_yticks([0, 5, 10, 15, 20])
    ax_d.set_xlabel("Original LF selectivity (Henry's law)", fontsize=f_label, color=INK, labelpad=2)
    ax_d.set_ylabel('LF selectivity seen by search', fontsize=f_label, color=INK, labelpad=2)

    fig.savefig(OUT / 'fig_structural_replacement.pdf')
    plt.close(fig)
    print('Saved fig_structural_replacement.pdf')


# =============================================================================
# Figure 2 (formerly Fig. 1): one row per benchmark. (a) overall R2 and top-ten overlap of the source, (b) attainment gain of the two
#           primary surrogates over each baseline, (c) outcome of every surrogate against both baselines
# =============================================================================
def make_fig1():
    bench = pd.read_csv(DD / 'suite_benchmarks.csv').set_index('task')
    first = pd.read_csv(DD / 'suite_first.csv')
    first = first[first.metric == 'attainment']
    overlap = bench.top10_overlap_ties.astype(int)
    with_overlap = sorted(bench.index[overlap > 0], key=lambda t: (-overlap[t], -bench.r2[t]))
    without = sorted(bench.index[overlap == 0])
    order = with_overlap + without
    gap = 1.0                                                # blank rows between the two groups of benchmarks
    ypos = {t: i + (gap if t in without else 0.0) for i, t in enumerate(order)}
    y_low, y_high = len(order) - 1 + gap + 0.6, -0.6
    pitch = 0.196                                            # inches per row
    top, head = 0.07, 1.0                                    # title line, and where the first row starts
    bottom = head + pitch * (y_low - y_high)

    fig = plt.figure(figsize=(WIDTH, bottom + 0.62))
    w, h = fig.get_size_inches()
    x_r2, x_sq, x_gp, x_rd, x_mx = (1.36, 1.84), (2.22, 2.78), (3.08, 4.04), (4.16, 5.12), (5.27, 6.25)
    a_r2, a_ov, a_gp, a_rd, a_mx = axes = [inch_axes(fig, x0, x1, head, bottom) for x0, x1 in (x_r2, x_sq, x_gp, x_rd, x_mx)]
    for ax in axes:
        ax.set_ylim(y_low, y_high)
        ax.set_yticks([])

    # The two groups of benchmarks: a shaded band behind those without overlap, and the group names
    band_top = head + pitch * (len(with_overlap) - 0.5 + gap / 2 - y_high)
    fig.patches.append(Rectangle((0.03 / w, 1 - bottom / h), (WIDTH - 0.06) / w, (bottom - band_top) / h,
                                 transform=fig.transFigure, facecolor=BAND, edgecolor='none', zorder=-5))
    row_y = lambda y: head + pitch * (y - y_high)
    inch_text(fig, 0.13, row_y((len(with_overlap) - 1) / 2), 'Top-ten lists overlap', rotation=90, va='center', ha='center',
              fontsize=LABEL, fontweight='bold')
    inch_text(fig, 0.13, row_y(np.mean([ypos[t] for t in without])), 'No overlap', rotation=90, va='center', ha='center',
              fontsize=LABEL, fontweight='bold')

    # --- Panel a: overall R2 and the number of shared top-ten candidates ---
    row_ax(a_r2)
    for t in order:
        r2 = float(bench.r2[t])
        a_r2.barh(ypos[t], r2, height=0.56, color=BAR, zorder=2)
        a_r2.text(1.07, ypos[t] + 0.01, f'{r2:.2f}', va='center', ha='left', fontsize=SMALL, color=INK, clip_on=False)
    a_r2.axvline(0.8, color=INK, ls=(0, (3, 2)), lw=0.8, zorder=4)
    a_r2.set_xlim(0, 1.0)
    a_r2.set_xticks([0, 0.4, 0.8], ['0', '0.4', '0.8'])
    a_r2.set_yticks([ypos[t] for t in order], order, fontsize=LABEL, color=INK)
    a_r2.tick_params(axis='y', pad=3)

    row_ax(a_ov, grid=False)
    a_ov.spines['bottom'].set_visible(False)
    a_ov.set_xlim(0, 10)
    a_ov.set_xticks([])
    side_x = 0.76
    side_y = side_x * (x_sq[1] - x_sq[0]) / 10 / pitch       # squares of equal width and height on the page
    for t in order:
        for i in range(10):
            shared = i < overlap[t]
            a_ov.add_patch(Rectangle((i + (1 - side_x) / 2, ypos[t] - side_y / 2), side_x, side_y,
                                     facecolor=INK if shared else 'white', edgecolor=INK if shared else SPINE,
                                     linewidth=0.5, zorder=2))
        a_ov.text(10.35, ypos[t] + 0.01, str(overlap[t]), va='center', ha='left', fontsize=LABEL, color=INK,
                  fontweight='bold' if overlap[t] else 'normal', clip_on=False)

    # --- Panel b: attainment gain of the two primary surrogates over each control ---
    pair = first[first.a.isin([NN1, GP1]) & first.b.isin(['SFGP-UC', 'RandomHF'])]
    low = np.floor(pair.lo.min() * 10) / 10 - 0.03
    high = np.ceil(pair.hi.max() * 10) / 10 + 0.03
    for ax, control in [(a_gp, 'SFGP-UC'), (a_rd, 'RandomHF')]:
        row_ax(ax)
        ax.axvline(0, color=ZERO, lw=0.9, zorder=1)
        for arm, colour, marker, shift, size in [(NN1, TEAL, 'o', -0.17, 3.3), (GP1, RUST, '^', 0.17, 3.6)]:
            rows = pair[(pair.a == arm) & (pair.b == control)].set_index('task').loc[order]
            y = np.array([ypos[t] for t in order]) + shift
            ax.errorbar(rows['diff'], y, xerr=[rows['diff'] - rows.lo, rows.hi - rows['diff']], fmt=marker, color=colour,
                        markersize=size, elinewidth=0.9, capsize=0, zorder=3)
        ax.set_xlim(low, high)
        major = [x for x in (-0.6, -0.3, 0, 0.3, 0.6) if low <= x <= high]
        ax.set_xticks(major, [f'{x:g}'.replace('-', '−') for x in major])
        ax.set_xticks([x for x in (-0.45, -0.15, 0.15, 0.45) if low <= x <= high], minor=True)
        ax.xaxis.grid(True, which='minor', color=GRID, linewidth=0.6, zorder=0)
        ax.tick_params(axis='x', which='minor', length=0)

    # --- Panel c: outcome of every surrogate against both controls ---
    row_ax(a_mx, grid=False)
    a_mx.spines['bottom'].set_visible(False)
    a_mx.set_xticks([])
    xs, x = [], 0.0
    for i in range(len(FIG1_COLUMNS)):
        if i and i in {g[0] for g in FIG1_GROUPS}:
            x += 0.3
        xs.append(x)
        x += 1.0
    a_mx.set_xlim(0, x)
    col_w = (x_mx[1] - x_mx[0]) / x                          # inches per column
    colour_of = {'both': BOTH, 'one': ONE, 'neither': NEITHER, 'trailed': TRAIL}
    not_run = False
    for (arm, label), x0 in zip(FIG1_COLUMNS, xs):
        present = set(first[(first.a == arm) & (first.b == 'SFGP-UC')].task)
        for t in order:
            if t not in present:
                not_run = True
                a_mx.plot([x0 + 0.34, x0 + 0.66], [ypos[t], ypos[t]], color=ZERO, lw=0.9, zorder=3)
                continue
            kind = outcome(first, arm, t)
            a_mx.add_patch(Rectangle((x0 + 0.06, ypos[t] - 0.41), 0.88, 0.82, facecolor=colour_of[kind],
                                     edgecolor=SPINE if kind == 'neither' else colour_of[kind], linewidth=0.5, zorder=2))
            if kind == 'trailed':                            # the cross keeps this outcome legible without colour
                arm_x, arm_y = 0.045 / col_w, 0.045 / pitch
                for sign in (1, -1):
                    a_mx.plot([x0 + 0.5 - arm_x, x0 + 0.5 + arm_x], [ypos[t] - arm_y * sign, ypos[t] + arm_y * sign],
                              color='white', lw=0.9, zorder=3, solid_capstyle='round')
        inch_text(fig, x_mx[0] + (x0 + 0.5) * col_w, head - 0.05, label, rotation=90, ha='center', va='bottom')
    for i0, i1, label in FIG1_GROUPS:
        a_mx.plot([xs[i0] + 0.06, xs[i1] + 0.94], [y_low + 0.3, y_low + 0.3], color=INK, lw=0.7, clip_on=False)
        inch_text(fig, x_mx[0] + (xs[i0] + xs[i1] + 1) / 2 * col_w, bottom + 0.105, label, ha='center', va='top')

    # Panel titles, column headers and legends
    panel_title(fig, 0.05, top, 'a', 'Low-fidelity source')
    panel_title(fig, x_gp[0] - 0.10, top, 'b', 'Primary surrogates')
    panel_title(fig, x_mx[0] - 0.10, top, 'c', 'All surrogates')
    base = head - 0.06
    inch_text(fig, np.mean(x_r2) + 0.1, base, 'Overall $R^2$', ha='center', va='bottom', fontsize=LABEL)
    inch_text(fig, np.mean(x_sq) + 0.06, base, 'Shared top-ten\ncandidates', ha='center', va='bottom', fontsize=LABEL, linespacing=1.1)
    inch_text(fig, (x_gp[0] + x_rd[1]) / 2, base - 0.125, 'Attainment gain over', ha='center', va='bottom', fontsize=LABEL)
    inch_text(fig, np.mean(x_gp), base, 'SFBO', ha='center', va='bottom', fontsize=LABEL)
    inch_text(fig, np.mean(x_rd), base, 'random HF sampling', ha='center', va='bottom', fontsize=LABEL)
    marks = [Line2D([], [], marker='o', color=TEAL, lw=0.9, markersize=3.3, label='NN-BLR'),
             Line2D([], [], marker='^', color=RUST, lw=0.9, markersize=3.6, label='MFGP')]
    fig.legend(handles=marks, loc='center', ncol=2, frameon=False, fontsize=SMALL, handlelength=1.5, columnspacing=1.4,
               handletextpad=0.5, borderaxespad=0, bbox_to_anchor=((x_gp[0] + x_rd[1]) / 2 / w, 1 - 0.47 / h), labelcolor=INK)
    tiles = [Patch(facecolor=BOTH, label='outperformed both baselines'), Patch(facecolor=ONE, label='one baseline only'),
             Patch(facecolor=NEITHER, edgecolor=SPINE, linewidth=0.5, label='neither'),
             Line2D([], [], marker='s', color='none', markerfacecolor=TRAIL, markeredgecolor='none', markersize=6.2,
                    label='trailed a baseline (×)')]
    if not_run:
        tiles.append(Line2D([], [], color=ZERO, lw=0.9, label='not run'))
    fig.legend(handles=tiles, loc='lower right', ncol=len(tiles), frameon=False, fontsize=SMALL, handlelength=1.1,
               columnspacing=1.1, handletextpad=0.45, borderaxespad=0, bbox_to_anchor=(6.25 / w, 0.05 / h), labelcolor=INK)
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
# Figure 3: regret relative to the HF-only GP on original values and with two groups replaced, by whether the
#           optimum's group was (a) retained or (b) replaced; (c) share of searches that found the optimum
# =============================================================================
def make_fig3():
    table = pd.read_csv(DD / 'suite_second.csv')
    table = table[table.a.isin([NN2, GP2]) & (table.b == 'SFGP-UC') & table.optimum_group.isin(['retained', 'withheld'])]
    bench = pd.read_csv(DD / 'suite_benchmarks.csv').set_index('task')
    mean_row = 'Seven-benchmark mean'
    tasks = [t for t in table.task.unique() if t != mean_row]
    tasks.sort(key=lambda t: (0, -int(bench.top10_overlap_ties[t]), -bench.r2[t]) if bench.top10_overlap_ties[t] else (1, 0, t))
    ypos = {t: float(i) for i, t in enumerate(tasks)}
    ypos[mean_row] = len(tasks) + 0.5
    models = [(GP2, RUST, '^', -0.19, 4.0), (NN2, TEAL, 'o', 0.19, 3.6)]
    y_low, y_high = ypos[mean_row] + 0.65, -1.05             # the strip above the first row holds the direction labels
    pitch = 0.235                                            # inches per row
    top, head = 0.07, 0.50
    bottom = head + pitch * (y_low - y_high)

    fig = plt.figure(figsize=(WIDTH, bottom + 0.74))
    w, h = fig.get_size_inches()
    x_a, x_b, x_c = (1.08, 2.86), (3.02, 4.80), (5.12, 6.22)
    axes = [inch_axes(fig, x0, x1, head, bottom) for x0, x1 in (x_a, x_b, x_c)]
    for ax in axes:
        ax.set_ylim(y_low, y_high)
        ax.set_yticks([])

    # --- Panels a and b: MFBO minus HF-only GP, from original values (open) to two groups replaced (filled) ---
    low = np.floor(min(table.lo.min(), table['diff'].min()) * 10) / 10 - 0.04
    high = np.ceil(max(table.hi.max(), table['diff'].max()) * 10) / 10 + 0.04
    for ax, group in zip(axes[:2], ['retained', 'withheld']):
        row_ax(ax)
        ax.axvspan(0, high, color=BAND, zorder=0)
        ax.axvline(0, color=ZERO, lw=0.9, zorder=1)
        for arm, colour, marker, shift, size in models:
            rows = table[(table.optimum_group == group) & (table.a == arm)]
            for t, y in ypos.items():
                r = rows[rows.task == t].set_index('a_cond')
                x0, x1, yy = r.loc['clean', 'diff'], r.loc['mixed', 'diff'], y + shift
                ax.plot([r.loc['mixed', 'lo'], r.loc['mixed', 'hi']], [yy, yy], color=colour, lw=3.4, alpha=0.28, zorder=1.5,
                        solid_capstyle='butt')
                if abs(x1 - x0) > 0.05:
                    ax.annotate('', xy=(x1, yy), xytext=(x0, yy), zorder=2,
                                arrowprops=dict(arrowstyle='-|>', color=colour, lw=0.9, shrinkA=2.3, shrinkB=2.5, mutation_scale=5.5))
                ax.plot(x0, yy, marker=marker, markersize=size, markerfacecolor='white', markeredgecolor=colour,
                        markeredgewidth=0.9, zorder=4, ls='none')
                ax.plot(x1, yy, marker=marker, markersize=size, color=colour, zorder=5, ls='none')
        ax.set_xlim(low, high)
        ticks = [x for x in (-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6) if low <= x <= high]
        ax.set_xticks(ticks, [f'{x:g}'.replace('-', '−') for x in ticks])
        ax.set_xlabel('Regret, MFBO minus SFBO', fontsize=LABEL, color=INK, labelpad=2)
        ax.axhline(len(tasks) - 0.25, color=SPINE, lw=0.6)
        ax.text(low / 2, -0.72, '← MFBO better', fontsize=SMALL, va='center', ha='center', color=ZERO)
        ax.text(high / 2, -0.72, 'worse →', fontsize=SMALL, va='center', ha='center', color=ZERO)
    axes[0].set_yticks(list(ypos.values()), tasks + ['Mean of\nthe seven'], fontsize=LABEL, color=INK, linespacing=1.05)
    axes[0].tick_params(axis='y', pad=3)
    axes[0].get_yticklabels()[-1].set_fontweight('bold')

    # --- Panel c: share of searches that found the optimum when its group was replaced ---
    ax = axes[2]
    row_ax(ax)
    held = table[table.optimum_group == 'withheld']
    for arm, colour, marker, shift, size in models:
        for t in tasks:
            r = held[(held.a == arm) & (held.task == t)].set_index('a_cond')
            x0, x1 = 100 * r.loc['clean', 'found_a'] / r.loc['clean', 'n'], 100 * r.loc['mixed', 'found_a'] / r.loc['mixed', 'n']
            yy = ypos[t] + shift
            if abs(x1 - x0) > 9:
                ax.annotate('', xy=(x1, yy), xytext=(x0, yy), zorder=2,
                            arrowprops=dict(arrowstyle='-|>', color=colour, lw=0.9, shrinkA=2.3, shrinkB=2.5, mutation_scale=5.5))
            ax.plot(x0, yy, marker=marker, markersize=size, markerfacecolor='white', markeredgecolor=colour,
                    markeredgewidth=0.9, zorder=4, ls='none')
            ax.plot(x1, yy, marker=marker, markersize=size, color=colour, zorder=5, ls='none')
    for t in tasks:                                          # the HF-only GP on the same seeds
        r = held[(held.a == GP2) & (held.task == t) & (held.a_cond == 'mixed')].iloc[0]
        ax.plot([100 * r.found_b / r.n] * 2, [ypos[t] - 0.4, ypos[t] + 0.4], color=INK, lw=1.3, zorder=3)
    ax.set_xlim(-9, 109)
    ax.set_xticks([0, 50, 100], ['0', '50', '100'])
    ax.set_xlabel('Searches that found\nthe optimum (%)', fontsize=LABEL, color=INK, labelpad=2, linespacing=1.1)

    for (x0, _), letter, title, sub in [(x_a, 'a', "Optimum's group retained", 'two other groups replaced'),
                                        (x_b, 'b', "Optimum's group replaced", 'its group and one other replaced'),
                                        (x_c, 'c', 'Optimum found', 'its group replaced')]:
        panel_title(fig, x0 - 0.10, top, letter, title)
        inch_text(fig, x0 + 0.06, top + 0.19, sub, va='top', ha='left', color=ZERO)
    handles = [Line2D([], [], marker='^', color=RUST, lw=0, markersize=4.0, label='MFGP'),
               Line2D([], [], marker='o', color=TEAL, lw=0, markersize=3.6, label='NN-BLR (300 steps)'),
               Line2D([], [], marker='o', color=ZERO, lw=0, markersize=3.6, markerfacecolor='white', markeredgewidth=0.9,
                      label='original values'),
               Line2D([], [], marker='o', color=ZERO, lw=0, markersize=3.6, label='two groups replaced'),
               Line2D([], [], color=ZERO, lw=3.4, alpha=0.28, label='95% interval'),
               Line2D([], [], marker='|', color=INK, lw=0, markersize=7, markeredgewidth=1.3, label='SFBO (c)')]
    fig.legend(handles=handles, loc='lower center', ncol=6, frameon=False, fontsize=SMALL, handlelength=1.3, columnspacing=1.1,
               handletextpad=0.4, borderaxespad=0, bbox_to_anchor=(0.5, 0.05 / h), labelcolor=INK)
    fig.savefig(OUT / 'fig3_structural_epochs.pdf')
    plt.close(fig)
    print('Saved fig3_structural_epochs.pdf')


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
        ('SFGP-Tani', 'SFBO (Tanimoto GP)', SLATE_B),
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
    ax2.set_xlabel('Attainment difference (MFBO minus SFBO)', fontsize=8.5, color=INK, labelpad=6)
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
    make_fig_structural_replacement()
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    print('All 6 figures built cleanly!')
