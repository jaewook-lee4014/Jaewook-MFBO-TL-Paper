#!/usr/bin/env python
"""Write the bodies of Supplementary Tables S1-S7 to tables_dd/generated/ from the contrast tables in results_dd/.

Run analyze_suite.py first. Each file holds the rows of one tabular environment, which dd_support.tex reads with
\\input, so that no number in the Supplementary Information is typed by hand.
"""
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
DATA, OUT = REPO / 'results_dd', REPO / 'tables_dd' / 'generated'
TASKS10 = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'JARVIS-MBJ',
           'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
PRIMARY = [t for t in TASKS10 if t != 'JARVIS-MBJ']
TASKS7 = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'JARVIS-MBJ', 'Elastic-MatterSim']
MEAN7 = 'Seven-benchmark mean'
first = pd.read_csv(DATA / 'suite_first.csv')
second = pd.read_csv(DATA / 'suite_second.csv')
rho = pd.read_csv(DATA / 'suite_rho.csv')
pools = pd.read_csv(DATA / 'suite_benchmarks.csv').set_index('task')


def signed(value, digits=3):
    text = f'{abs(value):.{digits}f}'
    if float(text) == 0:
        return text
    return ('$-$' if value < 0 else '+') + text


def star(row):
    return signed(row['diff']) + ('*' if row.lo * row.hi > 0 else '')


def interval(row):
    return f"{signed(row['diff'])} ({signed(row.lo)} to {signed(row.hi)})"


def f1(task, a, b, metric):
    rows = first[(first.task == task) & (first.a == a) & (first.b == b) & (first.metric == metric)]
    assert len(rows) == 1, (task, a, b, metric)
    return rows.iloc[0]


def f2(task, a, a_cond, b, b_cond, group):
    rows = second[(second.task == task) & (second.a == a) & (second.a_cond == a_cond) & (second.b == b)
                  & (second.b_cond == b_cond) & (second.optimum_group == group)]
    assert len(rows) == 1, (task, a, a_cond, b, b_cond, group)
    return rows.iloc[0]


def write(name, lines):
    OUT.mkdir(exist_ok=True)
    (OUT / f'{name}.tex').write_text('\n'.join(lines) + '\n')


def attainment_table(name, arms, skip=()):
    """Mean attainment per benchmark; bold when the paired intervals against both controls lie above zero."""
    lines, means = [], {a: [] for a in arms + ['SFGP-UC', 'RandomHF']}
    for task in PRIMARY + ['JARVIS-MBJ']:
        cells = []
        for arm in arms:
            if (task, arm) in skip:
                cells.append('---')
                continue
            gp, rnd = f1(task, arm, 'SFGP-UC', 'attainment'), f1(task, arm, 'RandomHF', 'attainment')
            text = f'{gp.mean_a:.3f}'
            cells.append(f'\\textbf{{{text}}}' if gp.lo > 0 and rnd.lo > 0 else text)
            if task in PRIMARY:
                means[arm].append(gp.mean_a)
        control = f1(task, 'RandomHF', 'SFGP-UC', 'attainment')
        cells += [f'{control.mean_b:.3f}', f'{control.mean_a:.3f}']
        if task in PRIMARY:
            means['SFGP-UC'].append(control.mean_b)
            means['RandomHF'].append(control.mean_a)
        if task == 'JARVIS-MBJ':
            lines += ['\\midrule', 'Mean, nine & ' + ' & '.join(f'{np.mean(v):.3f}' for v in means.values()) + ' \\\\',
                      '\\midrule']
        lines.append(f'{task} & ' + ' & '.join(cells) + ' \\\\')
    write(name, lines)


# Table S1: agreement among the leading candidates and both scorings of the first experiment.
NN, GP = 'TLb-EI-HFEI', 'GPb-UC-HFEI'
write('table_s1', [
    f"{t} & {pools.top10_overlap_ties[t]} & {signed(pools.spearman_best_lf_decile[t], 2).lstrip('+')} & "
    + ' & '.join(star(f1(t, a, b, m)) for b, m in (('RandomHF', 'attainment'), ('SFGP-UC', 'log_regret_area'))
                 for a in (NN, GP)) + ' \\\\' for t in TASKS10])

# Table S2: searches that found the optimum when its group was replaced.
NN2, GP2 = 'TLcv-f300-HFEI', 'GPb-UC-HFEI'
lines = []
for t in TASKS7:
    cells = []
    for arm in (NN2, GP2):
        clean, mixed = f2(t, arm, 'clean', 'SFGP-UC', 'clean', 'withheld'), f2(t, arm, 'mixed', 'SFGP-UC', 'clean', 'withheld')
        cells += [f'{clean.found_a}', f'{mixed.found_a}']
    mixed = [f2(t, arm, 'mixed', 'SFGP-UC', 'clean', 'withheld') for arm in (NN2, GP2)]
    lines.append(f'{t} & {mixed[0].n} & ' + ' & '.join(cells) + f' & {mixed[0].found_b} & '
                 + ' & '.join(star(m) for m in mixed) + ' \\\\')
write('table_s2', lines)

# Table S3: alternative multi-fidelity GPs (high-fidelity evaluations by the lowest predicted mean).
attainment_table('table_s3', ['TLb', 'TLb-EI', 'GPb-UC', 'AR1', 'SV-fix', 'DKL-fix', 'NARGP'],
                 skip={('JARVIS-MBJ', 'TLb-EI')})

# Table S4: the two rules for high-fidelity evaluations in the first experiment.
attainment_table('table_s4', ['GPb-UC', 'GPb-UC-HFEI', 'TLb', 'TLb-EI', 'TLb-HFEI', 'TLb-EI-HFEI'],
                 skip={('JARVIS-MBJ', 'TLb-EI')})

# Table S5: the two rules in the second experiment (regret minus that of the HF-only GP).
lines = []
for t in TASKS7 + [MEAN7]:
    cells = [star(f2(t, arm, cond, 'SFGP-UC', 'clean', group))
             for cond, group in (('clean', 'all'), ('mixed', 'retained'), ('mixed', 'withheld'))
             for arm in ('GPb-UC', 'GPb-UC-HFEI', 'TLcv-f300-EI', 'TLcv-f300-HFEI')]
    lines += (['\\midrule'] if t == MEAN7 else []) + [f'{t} & ' + ' & '.join(cells) + ' \\\\']
write('table_s5', lines)

# Table S6: searches that choose the fidelity of each evaluation.
lines = []
for t in TASKS10:
    if t in TASKS7:
        mes, mei = (f2(t, a, 'clean', 'SFGP-UC', 'clean', 'all') for a in ('MFGP-MFMES', 'MFGP-MFEI'))
        preset = f2(t, GP2, 'clean', 'SFGP-UC', 'clean', 'all')
        mes_mes = f2(t, 'MFGP-MFMES', 'clean', 'SFGP-MES', 'clean', 'all')
    else:
        mes, mei, preset = (f1(t, a, 'SFGP-UC', 'log_regret_area') for a in ('MFGP-MFMES', 'MFGP-MFEI', GP))
        mes_mes = f1(t, 'MFGP-MFMES', 'SFGP-MES', 'log_regret_area')
    lines.append(f'{t} & {star(preset)} & {mes.n_lf_a:.0f} & {mes.n_hf_a:.1f} & {star(mes)} & {star(mes_mes)} & '
                 f'{mes.found_a}/{mes.n} & {mei.n_lf_a:.0f} & {mei.n_hf_a:.1f} & {star(mei)} & {mei.found_a}/{mei.n} \\\\')
write('table_s6a', lines)
lines = []
for t in TASKS7 + [MEAN7]:
    mes, mei, preset = (f2(t, a, 'mixed', 'SFGP-UC', 'clean', 'withheld') for a in ('MFGP-MFMES', 'MFGP-MFEI', GP2))
    mes_mes = f2(t, 'MFGP-MFMES', 'mixed', 'SFGP-MES', 'clean', 'withheld')
    found = (lambda r: '' if t == MEAN7 else f'{r.found_a}/{r.n}')
    lines += (['\\midrule'] if t == MEAN7 else []) + [
        f'{t} & {star(preset)} & {found(preset)} & {star(mes)} & {star(mes_mes)} & {found(mes)} & {star(mei)} & {found(mei)} \\\\']
write('table_s6b', lines)

# Table S7: cost-ratio sweep (regret minus that of the HF-only GP).
lines = []
table = rho[(rho.metric == 'log_regret_area') & (rho.b == 'SFGP-UC')]
for t in ('COFs', 'FreeSolv', 'Polarizability'):
    part = table[table.task == t]
    for i, value in enumerate(sorted(part.rho.unique())):
        gp, nn = (part[(part.rho == value) & (part.a == a)].iloc[0] for a in ('GPb-UC', 'TLcv-f300-EI'))
        lines.append(f"{t if i == 0 else ''} & {value:.2f} & {gp.n_lf_a:.0f} & {gp.n_hf_a:.0f} & {interval(gp)} & {gp.found_a} & "
                     f'{interval(nn)} & {nn.found_a} \\\\')
    if t != 'Polarizability':
        lines.append('\\addlinespace')
write('table_s7', lines)
print('tables written to', OUT)
