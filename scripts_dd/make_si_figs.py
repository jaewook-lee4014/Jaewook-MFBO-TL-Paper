#!/usr/bin/env python3
"""Draw Supplementary Figs S2-S5 from the contrast tables in results_dd/ (run analyze_suite.py first).

  figS2_acquisition_rules.pdf  high-fidelity evaluations chosen by expected improvement or by the lowest predicted mean
  figS3_adaptive.pdf           searches that choose the fidelity of each evaluation
  figS4_cost_ratio.pdf         sweep over ten cost ratios on COFs, FreeSolv and Polarizability
  figS5_replacement_increase.pdf  regret with two groups replaced minus regret on original values
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

REPO = Path(__file__).resolve().parents[1]
DATA, OUT = REPO / 'results_dd', REPO / 'outline_dd_figures'
TEAL, RUST, OCHRE, SLATE = '#087D76', '#AE4829', '#C68422', '#3E658C'
INK, ZERO, SPINE, GRID = '#203542', '#526873', '#A5B1B7', '#E0E6E9'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'axes.edgecolor': SPINE, 'axes.linewidth': 0.9})
TASKS10 = ['Polarizability', 'COFs', 'Elastic-MatterSim', 'FreeSolv', 'Elastic-CHGNet', 'Elastic-SevenNet',
           'ExptGap-PBE', 'HOPV15', 'JARVIS-MBJ', 'Matbench-Gap']
TASKS7 = ['COFs', 'Polarizability', 'FreeSolv', 'Matbench-Gap', 'Elastic-MatterSim', 'JARVIS-MBJ', 'HOPV15']
MEAN7 = 'Seven-benchmark mean'
first = pd.read_csv(DATA / 'suite_first.csv')
second = pd.read_csv(DATA / 'suite_second.csv')
sweep = pd.read_csv(DATA / 'suite_rho.csv')


def style(ax):
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    ax.set_axisbelow(True)
    ax.axvline(0, color=ZERO, linewidth=1.1, zorder=2)
    ax.tick_params(axis='x', labelsize=7.8, length=0, pad=4)
    ax.tick_params(axis='y', length=0, pad=5)


def first_row(task, a, metric, b='SFGP-UC'):
    rows = first[(first.task == task) & (first.a == a) & (first.b == b) & (first.metric == metric)]
    return rows.iloc[0] if len(rows) else None


def second_row(task, a, cond, group, b='SFGP-UC'):
    rows = second[(second.task == task) & (second.a == a) & (second.a_cond == cond) & (second.b == b)
                  & (second.b_cond == 'clean') & (second.optimum_group == group)]
    return rows.iloc[0]


def forest(ax, labels, series, title, xlabel, gap_before_last=False):
    """series: list of (rows, colour, marker, filled), each rows a list aligned with labels (None to skip)."""
    y = np.arange(len(labels), dtype=float)
    if gap_before_last:
        y[-1] += 0.5
        ax.axhline(y[-1] - 0.75, color=SPINE, linewidth=0.8)
    style(ax)
    offsets = np.linspace(-0.3, 0.3, len(series)) if len(series) > 1 else [0]
    for (rows, colour, marker, filled), offset in zip(series, offsets):
        for position, row in zip(y, rows):
            if row is None:
                continue
            ax.errorbar(row['diff'], position + offset, xerr=[[row['diff'] - row.lo], [row.hi - row['diff']]],
                        fmt=marker, color=colour, markerfacecolor=colour if filled else 'white', markersize=4.6,
                        elinewidth=1.0, capsize=1.8, zorder=3)
    ax.set_yticks(y, labels, fontsize=7.9, color=INK)
    ax.set_ylim(y[-1] + 0.6, -0.6)
    ax.set_xlabel(xlabel, fontsize=8.2, color=INK)
    ax.set_title(title, loc='left', fontsize=9.2, fontweight='bold', color=INK, pad=8)


def handle(label, colour, marker, filled):
    return Line2D([0], [0], marker=marker, color='none', markerfacecolor=colour if filled else 'white',
                  markeredgecolor=colour, markersize=5.2, label=label)


def fig_s2():
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.6), gridspec_kw={'width_ratios': [1.12, 1, 1]})
    styles = [('MFGP, EI', RUST, '^', True), ('MFGP, lowest mean', RUST, '^', False),
              ('NN-BLR, EI', TEAL, 'o', True), ('NN-BLR, lowest mean', TEAL, 'o', False)]
    arms1 = ['GPb-UC-HFEI', 'GPb-UC', 'TLb-EI-HFEI', 'TLb-EI']
    forest(axes[0], TASKS10, [([first_row(t, a, 'attainment') for t in TASKS10], *s[1:]) for a, s in zip(arms1, styles)],
           'a   First experiment', 'Attainment, MFBO minus HF-only GP')
    arms2 = ['GPb-UC-HFEI', 'GPb-UC', 'TLcv-f300-HFEI', 'TLcv-f300-EI']
    for ax, group, letter in [(axes[1], 'retained', 'b'), (axes[2], 'withheld', 'c')]:
        forest(ax, TASKS7 + [MEAN7],
               [([second_row(t, a, 'mixed', group) for t in TASKS7 + [MEAN7]], *s[1:]) for a, s in zip(arms2, styles)],
               f"{letter}   Optimum's group {'retained' if group == 'retained' else 'replaced'}",
               'Regret, MFBO minus HF-only GP', gap_before_last=True)
    axes[2].set_xlim(axes[1].get_xlim()[0], max(axes[1].get_xlim()[1], axes[2].get_xlim()[1]))
    axes[1].set_xlim(axes[2].get_xlim())
    fig.legend(handles=[handle(*s) for s in styles], loc='upper center', ncol=4, frameon=False, fontsize=8.2,
               title='Surrogate and rule for high-fidelity evaluations', title_fontsize=8.2)
    fig.subplots_adjust(left=0.105, right=0.99, top=0.80, bottom=0.11, wspace=0.62)
    fig.savefig(OUT / 'figS2_acquisition_rules.pdf')
    plt.close(fig)


def fig_s3():
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.6), gridspec_kw={'width_ratios': [1.1, 1, 0.72]})
    styles = [('Preset schedule, EI', RUST, '^', True), ('MF-MES', SLATE, 's', True), ('MF-EI', OCHRE, 'D', True)]
    arms = ['GPb-UC-HFEI', 'MFGP-MFMES', 'MFGP-MFEI']

    def clean(task, arm):
        if task in TASKS7:
            return second_row(task, arm, 'clean', 'all')
        return first_row(task, arm, 'log_regret_area')

    forest(axes[0], TASKS10, [([clean(t, a) for t in TASKS10], *s[1:]) for a, s in zip(arms, styles)],
           'a   Original values', 'Regret, MFGP search minus HF-only GP')
    forest(axes[1], TASKS7 + [MEAN7],
           [([second_row(t, a, 'mixed', 'withheld') for t in TASKS7 + [MEAN7]], *s[1:]) for a, s in zip(arms, styles)],
           "b   Optimum's group replaced", 'Regret, MFGP search minus HF-only GP', gap_before_last=True)
    ax = axes[2]
    for side in ('top', 'right', 'left'):
        ax.spines[side].set_visible(False)
    ax.xaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
    ax.set_axisbelow(True)
    y = np.arange(len(TASKS10))
    for (label, colour, marker, filled), arm, offset in zip(styles, arms, (-0.25, 0, 0.25)):
        ax.plot([clean(t, arm).n_hf_a for t in TASKS10], y + offset, marker, color=colour, markersize=4.6, linestyle='none')
    ax.set_yticks(y, [''] * len(y))
    ax.set_ylim(len(y) - 0.4, -0.6)
    ax.set_xlim(0, 25)
    ax.tick_params(axis='x', labelsize=7.8, length=0, pad=4)
    ax.tick_params(axis='y', length=0)
    ax.set_xlabel('Mean HF evaluations by cost 30', fontsize=8.2, color=INK)
    ax.set_title('c   HF evaluations made', loc='left', fontsize=9.2, fontweight='bold', color=INK, pad=8)
    for position, task in zip(y, TASKS10):
        ax.text(-0.6, position, task, ha='right', va='center', fontsize=7.9, color=INK)
    fig.legend(handles=[handle(*s) for s in styles], loc='upper center', ncol=3, frameon=False, fontsize=8.2)
    fig.subplots_adjust(left=0.105, right=0.985, top=0.83, bottom=0.11, wspace=0.62)
    fig.savefig(OUT / 'figS3_adaptive.pdf')
    plt.close(fig)


def fig_s4():
    table = sweep[(sweep.metric == 'log_regret_area') & (sweep.b == 'SFGP-UC')]
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.7), sharey=True)
    for ax, (task, letter) in zip(axes, [('COFs', 'a'), ('FreeSolv', 'b'), ('Polarizability', 'c')]):
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
        ax.yaxis.grid(True, color=GRID, linewidth=0.75, zorder=1)
        ax.set_axisbelow(True)
        ax.axhline(0, color=ZERO, linewidth=1.1, zorder=2)
        part = table[table.task == task]
        ax.axvline(part.base_rho.iloc[0], color=OCHRE, linestyle='--', linewidth=1.1, zorder=2)
        for arm, colour, marker, shift in [('GPb-UC', RUST, '^', 0.985), ('TLcv-f300-EI', TEAL, 'o', 1.015)]:
            rows = part[part.a == arm].sort_values('rho')
            ax.errorbar(rows.rho * shift, rows['diff'], yerr=[rows['diff'] - rows.lo, rows.hi - rows['diff']],
                        fmt=marker + '-', color=colour, markersize=4.6, linewidth=1.1, elinewidth=0.9, capsize=1.8, zorder=3)
        ax.set_xscale('log')
        ax.set_xticks([0.05, 0.07, 0.1, 0.17, 0.25, 0.33, 0.5], ['0.05', '0.07', '0.1', '0.17', '0.25', '0.33', '0.5'])
        ax.minorticks_off()
        ax.tick_params(labelsize=7.8, length=0, pad=4)
        ax.set_xlabel(r'Cost ratio $\rho$', fontsize=8.4, color=INK)
        ax.set_title(f'{letter}   {task}', loc='left', fontsize=9.4, fontweight='bold', color=INK, pad=8)
    axes[0].set_ylabel('Regret, MFBO minus HF-only GP', fontsize=8.4, color=INK)
    handles = [handle('MFGP', RUST, '^', True), handle('NN-BLR (300 steps)', TEAL, 'o', True),
               Line2D([0], [0], color=OCHRE, linestyle='--', linewidth=1.1, label='Ratio of the main experiments')]
    fig.legend(handles=handles, loc='upper center', ncol=3, frameon=False, fontsize=8.2)
    fig.subplots_adjust(left=0.07, right=0.99, top=0.83, bottom=0.14, wspace=0.08)
    fig.savefig(OUT / 'figS4_cost_ratio.pdf')
    plt.close(fig)


def fig_s5():
    fig, axes = plt.subplots(1, 2, figsize=(6.9, 4.0), sharex=True)
    styles = [('MFGP', RUST, '^', True), ('NN-BLR (300 steps)', TEAL, 'o', True)]
    arms = ['GPb-UC-HFEI', 'TLcv-f300-HFEI']
    for ax, group, letter in [(axes[0], 'retained', 'a'), (axes[1], 'withheld', 'b')]:
        forest(ax, TASKS7 + [MEAN7],
               [([second_row(t, a, 'mixed', group, b=a) for t in TASKS7 + [MEAN7]], *s[1:]) for a, s in zip(arms, styles)],
               f"{letter}   Optimum's group {'retained' if group == 'retained' else 'replaced'}",
               '', gap_before_last=True)
    axes[1].set_yticklabels([])
    fig.legend(handles=[handle(*s) for s in styles], loc='upper center', ncol=2, frameon=False, fontsize=8.2)
    fig.subplots_adjust(left=0.215, right=0.985, top=0.82, bottom=0.15, wspace=0.08)
    fig.text(0.6, 0.035, 'Regret, two groups replaced minus original values', ha='center', fontsize=8.2, color=INK)
    fig.savefig(OUT / 'figS5_replacement_increase.pdf')
    plt.close(fig)


if __name__ == '__main__':
    fig_s2()
    fig_s3()
    fig_s4()
    fig_s5()
    print('Saved figS2_acquisition_rules.pdf, figS3_adaptive.pdf, figS4_cost_ratio.pdf and figS5_replacement_increase.pdf')
