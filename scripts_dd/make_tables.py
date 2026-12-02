#!/usr/bin/env python3
"""LaTeX tables of main_DD.tex from results_dd/*.csv. Writes tables_dd/table_pools.tex and tables_dd/si_tables.tex.
Supplementary tables are set at 8 pt with an estimate above its confidence interval in each cell; wide tables are split
into stacked blocks within one table number. adjustbox only shrinks a block if it would exceed the text width."""
import csv
from pathlib import Path
R = Path(__file__).resolve().parent.parent / 'results_dd'; T = Path(__file__).resolve().parent.parent / 'tables_dd'
def rd(f): return list(csv.DictReader(open(R / f)))
SYN = ['Branin-Fav', 'Branin-Unfav', 'Park-Fav', 'Park-Unfav']
CHEM = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
ADD = ['JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far'] + [f'HOPV15-sub80-{k}' for k in range(1, 6)]
FPI = ['FreeSolv-FPi', 'Polarizability-FPi', 'HOPV15-FPi']
NAME = {'Matbench-Gap': 'Matbench-gap', 'JARVIS-MBJ': 'JARVIS-gap', 'HOPV15-far': 'HOPV15, optimum removed', 'Matbench-Gap-far': 'Matbench-gap, two optima removed',
        'FreeSolv-FPi': 'FreeSolv, fingerprints', 'Polarizability-FPi': 'Polarizability, fingerprints', 'HOPV15-FPi': 'HOPV15, fingerprints'}
NAME.update({f'HOPV15-sub80-{k}': f'HOPV15, 80\\% sub-pool {k}' for k in range(1, 6)})
ARM = {'TLb': 'NN-BLR', 'GPb-UC': 'MFGP|(unit cube)', 'GPb-paper': 'MFGP|(std.)', 'SFGP-UC': 'HF-only|GP', 'RandomHF': 'Random HF|sampling', 'GPb-LNU': 'MFGP,|scaled prior',
       'AR1': 'KOH-AR1', 'SV-fix': 'GP-SV', 'DKL-fix': 'GP-DKL', 'NARGP': 'NARGP', 'TL-scalar': 'NN, two-|parameter|correction', 'RG-x': 'NN, GP|residual|correction'}
ASSUMED = {'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim', 'JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far'}
DL = 'dimensionless'
OBJ = {'Branin-Fav': f'min $f$ ({DL})', 'Branin-Unfav': f'min $f$ ({DL})', 'Park-Fav': f'min $f$ ({DL})', 'Park-Unfav': f'min $f$ ({DL})', 'COFs': f'max Xe/Kr selectivity ({DL})',
       'FreeSolv': 'max $\\Delta G_{\\mathrm{hyd}}$ (kcal\\,mol$^{-1}$)', 'Polarizability': 'max polarizability (normalized)', 'HOPV15': 'max power conversion efficiency (\\%)',
       'Matbench-Gap': 'min $|E_g - 1.4|$ (eV)', 'ExptGap-PBE': 'min $|E_g - 1.4|$ (eV)', 'Elastic-CHGNet': 'max $G_{\\mathrm{VRH}}$ (GPa)', 'Elastic-SevenNet': 'max $G_{\\mathrm{VRH}}$ (GPa)',
       'Elastic-MatterSim': 'max $G_{\\mathrm{VRH}}$ (GPa)', 'JARVIS-MBJ': 'min $|E_g - 1.4|$ (eV)', 'HOPV15-far': 'max power conversion efficiency (\\%)', 'Matbench-Gap-far': 'min $|E_g - 1.4|$ (eV)'}
UNIT = {'COFs': DL, 'FreeSolv': 'kcal\\,mol$^{-1}$', 'Polarizability': 'normalized', 'HOPV15': 'PCE percentage points', 'Matbench-Gap': 'eV', 'ExptGap-PBE': 'eV',
        'Elastic-CHGNet': 'GPa', 'Elastic-SevenNet': 'GPa', 'Elastic-MatterSim': 'GPa'}
nm = lambda p: NAME.get(p, p)  # noqa: E731
P = {(r['pool'], r['a'], r['b'], r['metric']): r for r in rd('dd2_paired.csv')}
M = {(r['pool'], r['arm']): r for r in rd('dd2_means.csv')}
def num(x, prec):
    s = f"{x:+.{prec}f}"
    return s[1:] if float(s) == 0 else s   # no sign on a value that rounds to zero
def stack(a, b): return '\\begin{tabular}[t]{@{}c@{}}' + a + '\\\\ {' + b + '}\\end{tabular}'
def H(s): return s if '|' not in s else '\\begin{tabular}[b]{@{}c@{}}' + s.replace('|', '\\\\') + '\\end{tabular}'
def d(p, a, b, metric='att_common', prec=3, mark=''):
    r = P.get((p, a, b, metric))
    if r is None: return '--'
    est = f"${num(float(r['diff']), prec)}$" + ('*' if float(r['p_holm']) < 0.05 else '') + mark
    return stack(est, f"[${num(float(r['lo']), prec)}$, ${num(float(r['hi']), prec)}$]")
def m(p, a, col='att_common'):
    r = M.get((p, a)); return '--' if r is None else f"{float(r[col]):.3f}"
def block(head, rows, spec):
    return ('\\adjustbox{max width=\\textwidth}{\\begin{tabular}{' + spec + '}\n\\toprule\n' + ' & '.join(H(h) for h in head) + ' \\\\\n\\midrule\n' +
            '\n'.join((' & '.join(r) + ' \\\\') if r else '\\midrule' for r in rows) + '\n\\bottomrule\n\\end{tabular}}\n')
def table(label, caption, blocks):
    return ('\\begin{table}[p]\n\\centering\\scriptsize\\setlength{\\tabcolsep}{3pt}\n\\caption{' + caption + '}\\label{' + label + '}\n' +
            '\n\\vspace{1.2em}\n'.join(block(*b) for b in blocks) + '\\end{table}\n')
STAR = (' Differences are means over 40 paired seeds, with unadjusted bootstrap 95\\% confidence intervals in brackets.'
        ' An asterisk marks a Holm-adjusted two-sided Wilcoxon $p < 0.05$ within the pool family, so an interval can exclude zero without an asterisk.')
MF = ' MFGP (std.) and MFGP (unit cube) denote the MFGP with standardized and with unit-cube inputs.'
# ---------------------------------------------------------------- Table 1 (main text)
pools = {r['pool']: r for r in rd('dd2_pools.csv')}
rows = []
for grp in (SYN, CHEM, ADD[:3]):
    for p in grp:
        r = pools[p]
        rho = f"{float(r['rho']):.3f}" + ('\\rlap{$^{\\dagger}$}' if p in ASSUMED else '')
        rank = f"{int(r['best_lf_rank_among_hf_optima']):,}".replace(',', '{,}') + ('\\rlap{$^{\\ddagger}$}' if int(r['n_at_hf_best']) > 1 else '')
        rows.append(f"{nm(p)} & {OBJ[p]} & " + f"{int(r['n']):,}".replace(',', '{,}') + f" & {r['d_in']} & {rho} & {float(r['r2']):.2f} & {int(r['top10_overlap_ties'])} & {rank} \\\\")
    rows.append('\\midrule')
head = ['Pool', 'Objective (unit)', '$N$', '$d$', '$\\rho$', '$R^2$', 'Top-10|overlap', 'Best LF rank|of an HF optimum']
(T / 'table_pools.tex').write_text('\\setlength{\\tabcolsep}{3pt}\n\\begin{tabular}{>{\\raggedright\\arraybackslash}p{30mm}>{\\raggedright\\arraybackslash}p{40mm}rrrrrr}\n\\toprule\n' +
                                   ' & '.join(H(h) for h in head) + ' \\\\\n\\midrule\n' + '\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
out = []
# ---------------------------------------------------------------- S1 input scaling
cfg = lambda p: [nm(p), m(p, 'GPb-paper'), m(p, 'GPb-UC'), m(p, 'TLb'), d(p, 'GPb-UC', 'GPb-paper'), d(p, 'TLb', 'GPb-paper'), d(p, 'TLb', 'GPb-UC')]  # noqa: E731
out.append(table('tab:s_config', 'Mean attainment and paired attainment differences for the two MFGP input scalings and NN-BLR over the common cost window.' + MF + STAR,
                 [(['Pool', 'MFGP|(std.)', 'MFGP|(unit cube)', 'NN-BLR', 'MFGP (unit cube) $-$|MFGP (std.)', 'NN-BLR $-$|MFGP (std.)', 'NN-BLR $-$|MFGP (unit cube)'],
                   [cfg(p) for p in SYN] + [[]] + [cfg(p) for p in CHEM], 'lcccccc')]))
# ---------------------------------------------------------------- S2 kernel diagnostic
K = rd('dd2_kernel_diag_pool.csv')
def g(v):
    v = float(v)
    if v >= 0.01: return f"{v:.2f}"
    mant, ex = f"{v:.1e}".split('e'); return f"${mant}\\times10^{{{int(ex)}}}$"
out.append(table('tab:s_kernel', 'Kernel diagnostic for the two MFGP input scalings (Methods~\\ref{sec:kernel}). For each of seeds 42--46, both configurations were refitted to the same final observations of that seed\'s unit-cube run, and the table gives medians across those five refits for each scaling. $d$, number of model inputs; lengthscale, median over input dimensions of the fitted lengthscales of the fidelity-independent kernel component; distance, median Euclidean distance between random candidate pairs; correlation, median correlation of those pairs under that component.',
                 [(['Pool', '$d$', 'Inputs', 'Input range', 'Lengthscale', 'Distance', 'Correlation'],
                   [[nm(r['pool']), r['d_in'], 'standardized' if r['inputs'] == 'as submitted' else 'unit cube', f"${num(float(r['input_min']), 1)}$ to ${num(float(r['input_max']), 1)}$".replace('+', ''),
                     g(r['lengthscale_median']), g(r['pair_distance_median']), g(r['pair_corr_median'])] for r in K], 'lcllccc')]))
# ---------------------------------------------------------------- S3 HF-only controls, split by comparator
hfa = lambda p: [nm(p), m(p, 'SFGP-UC'), d(p, 'TLb', 'SFGP-UC'), d(p, 'GPb-UC', 'SFGP-UC'), d(p, 'GPb-paper', 'SFGP-UC')]  # noqa: E731
hfb = lambda p: [nm(p), m(p, 'RandomHF'), d(p, 'TLb', 'RandomHF'), d(p, 'GPb-UC', 'RandomHF'), d(p, 'GPb-paper', 'RandomHF'), d(p, 'SFGP-UC', 'RandomHF')]  # noqa: E731
out.append(table('tab:s_hfonly', 'Mean attainment and paired attainment differences for the multi-fidelity protocols and the HF-only controls on the thirteen main pools, over the common cost window. The upper block compares with the HF-only GP and the lower block with random HF sampling.' + MF + STAR,
                 [(['Pool', 'HF-only GP|(mean)', 'NN-BLR $-$|HF-only GP', 'MFGP (unit cube) $-$|HF-only GP', 'MFGP (std.) $-$|HF-only GP'], [hfa(p) for p in SYN] + [[]] + [hfa(p) for p in CHEM], 'lcccc'),
                  (['Pool', 'Random HF|sampling (mean)', 'NN-BLR $-$|random HF', 'MFGP (unit cube) $-$|random HF', 'MFGP (std.) $-$|random HF', 'HF-only GP $-$|random HF'], [hfb(p) for p in SYN] + [[]] + [hfb(p) for p in CHEM], 'lccccc')]))
# ---------------------------------------------------------------- S4 added and fingerprint pools, split into means and contrasts
mf = lambda p: 'Tani-AR1' if p in FPI else 'GPb-UC'  # noqa: E731
sf = lambda p: 'SFGP-Tani' if p in FPI else 'SFGP-UC'  # noqa: E731
out.append(table('tab:s_added', 'Attainment on the added pools, the HOPV15 sub-pools and the fingerprint pools over the common cost window. The added descriptor pools use the MFGP with unit-cube inputs and the unit-cube HF-only GP. The fingerprint pools use the autoregressive Tanimoto MFGP and the Tanimoto HF-only GP. Random HF sampling on a fingerprint pool reuses the runs of the descriptor pool, which share its initial design. Sub-pool 1 lacks the best HOPV15 molecule. The upper block gives means and the lower block paired differences.' + STAR,
                 [(['Pool', 'NN-BLR', 'MFGP', 'HF-only GP', 'Random HF|sampling'], [[nm(p), m(p, 'TLb'), m(p, mf(p)), m(p, sf(p)), m(p, 'RandomHF')] for p in ADD] + [[]] +
                   [[nm(p), m(p, 'TLb'), m(p, mf(p)), m(p, sf(p)), m(p, 'RandomHF')] for p in FPI], 'lcccc'),
                  (['Pool', 'NN-BLR $-$|HF-only GP', 'MFGP $-$|HF-only GP', 'NN-BLR $-$|random HF', 'MFGP $-$|random HF'],
                   [[nm(p), d(p, 'TLb', sf(p)), d(p, mf(p), sf(p)), d(p, 'TLb', 'RandomHF'), d(p, mf(p), 'RandomHF')] for p in ADD] + [[]] +
                   [[nm(p), d(p, 'TLb', sf(p)), d(p, mf(p), sf(p)), d(p, 'TLb', 'RandomHF'), d(p, mf(p), 'RandomHF')] for p in FPI], 'lcccc')]))
# ---------------------------------------------------------------- S5 all configurations, split into two blocks of columns
A = ['GPb-paper', 'GPb-UC', 'GPb-LNU', 'AR1', 'SV-fix', 'DKL-fix', 'NARGP', 'TLb', 'TL-scalar', 'RG-x', 'SFGP-UC', 'RandomHF']
mean9 = {a: f"{sum(float(M[(p, a)]['att_common']) for p in CHEM) / 9:.3f}" for a in A}
def allblock(cols): return (['Pool'] + [ARM[a] for a in cols], [[nm(p)] + [m(p, a) for a in cols] for p in SYN] + [[]] + [[nm(p)] + [m(p, a) for a in cols] for p in CHEM] +
                            [[], ['Mean, nine pools'] + [mean9[a] for a in cols]], 'l' + 'c' * len(cols))
out.append(table('tab:s_all', 'Mean attainment of the twelve configurations evaluated on the thirteen main pools, over the common cost window, with 40 seeds per configuration and pool.' + MF +
                 ' MFGP, scaled prior, MFGP with unit-cube inputs and a dimension-scaled lengthscale prior; KOH-AR1, Kennedy--O\'Hagan autoregressive GP with a learned scale; GP-SV, sparse variational GP; GP-DKL, deep-kernel GP; NARGP, nonlinear autoregressive GP; NN, the neural network of NN-BLR with a two-parameter linear correction or a GP residual correction in place of the Bayesian linear regression. All GPs except MFGP (std.) use unit-cube inputs.',
                 [allblock(A[:7]), allblock(A[7:])]))
# ---------------------------------------------------------------- S6 neural corrections
out.append(table('tab:s_neural', 'Paired attainment differences between the alternative neural corrections and NN-BLR over the common cost window. NN denotes the neural network of NN-BLR, with a two-parameter linear correction or a GP residual correction in place of the Bayesian linear regression.' + STAR,
                 [(['Pool', 'NN, two-parameter correction|$-$ NN-BLR', 'NN, GP residual correction|$-$ NN-BLR'],
                   [[nm(p), d(p, 'TL-scalar', 'TLb'), d(p, 'RG-x', 'TLb')] for p in SYN] + [[]] + [[nm(p), d(p, 'TL-scalar', 'TLb'), d(p, 'RG-x', 'TLb')] for p in CHEM], 'lcc')]))
# ---------------------------------------------------------------- S7 regret at 15 cost units
out.append(table('tab:s_early', 'Paired differences in simple regret at 15 cost units on the molecular and materials pools, in the units shown. Negative values indicate lower regret for the first-named protocol.' + STAR,
                 [(['Pool', 'Regret unit', 'NN-BLR $-$|MFGP (unit cube)', 'NN-BLR $-$|HF-only GP', 'MFGP (unit cube) $-$|HF-only GP'],
                   [[nm(p), UNIT[p], d(p, 'TLb', 'GPb-UC', 'reg15', 2), d(p, 'TLb', 'SFGP-UC', 'reg15', 2), d(p, 'GPb-UC', 'SFGP-UC', 'reg15', 2)] for p in CHEM], 'llccc')]))
# ---------------------------------------------------------------- S8 final regret on HOPV15
SEED = {}
for r in rd('dd2_seed.csv'): SEED.setdefault((r['pool'], r['arm']), []).append(float(r['reg_full']))
def ms(p, a):
    v = SEED[(p, a)]; mu = sum(v) / len(v); se = (sum((x - mu) ** 2 for x in v) / (len(v) - 1) / len(v)) ** 0.5; return f"{mu:.2f} $\\pm$ {se:.2f}"
out.append(table('tab:s_final', 'Final simple regret on HOPV15 with and without its best molecule, at the scoring horizon of 30 cost units. Values are means $\\pm$ one standard error over 40 seeds, in percentage points of power conversion efficiency. Regret is measured from the best molecule of each pool.',
                 [(['Pool', 'NN-BLR', 'MFGP|(unit cube)', 'HF-only GP', 'Random HF|sampling'], [[nm(p)] + [ms(p, a) for a in ('TLb', 'GPb-UC', 'SFGP-UC', 'RandomHF')] for p in ('HOPV15', 'HOPV15-far')], 'lcccc')]))
# ---------------------------------------------------------------- S9 LF acquisition rule
acq = {(r['surrogate'], r['pool']): r for r in rd('s1b_acq.csv')}
f = lambda r: stack(f"${num(float(r['ei_minus_greedy']), 3)}$", f"[${num(float(r['lo']), 3)}$, ${num(float(r['hi']), 3)}$]")  # noqa: E731
out.append(table('tab:s_acq', 'Effect of the LF acquisition rule. Paired attainment difference for expected improvement minus selection by the lowest predicted HF mean, within the same surrogate configuration. Each run was scored over its own window, from its own initial cost to the scoring horizon. Bootstrap 95\\% confidence intervals use 40 paired seeds, except for the MFGP with unit-cube inputs on FreeSolv, which used 39.',
                 [(['Pool', 'MFGP|(unit cube)', 'NN-BLR'], [[nm(p), f(acq[('GP-base UC', p)]), f(acq[('TL-base', p)])] for p in SYN + CHEM], 'lcc')]))
# ---------------------------------------------------------------- S10 own cost window
def flip(p, a, b):
    c, o = P[(p, a, b, 'att_common')], P[(p, a, b, 'att_own')]
    return '$^{\\dagger}$' if (float(c['p_holm']) < 0.05) != (float(o['p_holm']) < 0.05) else ''
win = lambda p: [nm(p)] + [d(p, a, b, 'att_own', mark=flip(p, a, b)) for a, b in (('TLb', 'GPb-UC'), ('TLb', 'SFGP-UC'), ('GPb-UC', 'SFGP-UC'), ('GPb-paper', 'SFGP-UC'))]  # noqa: E731
out.append(table('tab:s_window', 'Sensitivity to the cost window. Four attainment contrasts from Supplementary Tables~\\ref{tab:s_config} and~\\ref{tab:s_hfonly}, recomputed with each run scored from its own initial cost to the scoring horizon. A dagger marks the two pool-level comparisons whose significance differs from that over the common window; over all 236 paired attainment comparisons in the result files, no other significance changed.' + MF + STAR,
                 [(['Pool', 'NN-BLR $-$|MFGP (unit cube)', 'NN-BLR $-$|HF-only GP', 'MFGP (unit cube) $-$|HF-only GP', 'MFGP (std.) $-$|HF-only GP'], [win(p) for p in SYN] + [[]] + [win(p) for p in CHEM], 'lcccc')]))
(T / 'si_tables.tex').write_text('\n'.join(out)); print('tables written', len(out))
