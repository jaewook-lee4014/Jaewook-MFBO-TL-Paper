#!/usr/bin/env python3
"""LaTeX tables of main_DD.tex from results_dd/*.csv. Writes tables_dd/table_pools.tex and tables_dd/si_tables.tex."""
import csv
from pathlib import Path
R = Path(__file__).resolve().parent.parent / 'results_dd'; T = Path(__file__).resolve().parent.parent / 'tables_dd'
def rd(f): return list(csv.DictReader(open(R / f)))
SYN = ['Branin-Fav', 'Branin-Unfav', 'Park-Fav', 'Park-Unfav']
CHEM = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
ADD = ['JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far'] + [f'HOPV15-sub80-{k}' for k in range(1, 6)]
FPI = ['FreeSolv-FPi', 'Polarizability-FPi', 'HOPV15-FPi']
NAME = {'Matbench-Gap': 'Matbench-gap', 'JARVIS-MBJ': 'JARVIS-gap', 'HOPV15-far': 'HOPV15, optimum removed', 'Matbench-Gap-far': 'Matbench-gap, near-optima removed',
        'FreeSolv-FPi': 'FreeSolv, fingerprints', 'Polarizability-FPi': 'Polarizability, fingerprints', 'HOPV15-FPi': 'HOPV15, fingerprints'}
NAME.update({f'HOPV15-sub80-{k}': f'HOPV15, 80\\% sub-pool {k}' for k in range(1, 6)})
ARM = {'TLb': 'NN-BLR', 'GPb-UC': 'MFGP (unit cube)', 'GPb-paper': 'MFGP (standardized)', 'SFGP-UC': 'HF-only GP', 'RandomHF': 'Random HF', 'GPb-LNU': 'MFGP, scaled prior', 'AR1': 'KOH-AR1',
       'SV-fix': 'GP-SV', 'DKL-fix': 'GP-DKL', 'NARGP': 'NARGP', 'TL-scalar': 'NN + 2-parameter', 'RG-x': 'NN + residual GP', 'SFGP-Tani': 'Tanimoto HF-only GP', 'Tani-AR1': 'Tanimoto MFGP',
       'Tani-ICM': 'Tanimoto ICM GP', 'RG-tani': 'NN + Tanimoto residual GP'}
ASSUMED = {'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim', 'JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far'}
OBJ = {'Branin-Fav': 'min $f$ (--)', 'Branin-Unfav': 'min $f$ (--)', 'Park-Fav': 'min $f$ (--)', 'Park-Unfav': 'min $f$ (--)', 'COFs': 'max Xe/Kr selectivity (--)',
       'FreeSolv': 'max $\\Delta G_{\\mathrm{hyd}}$ (kcal\\,mol$^{-1}$)', 'Polarizability': 'max polarizability (normalized)', 'HOPV15': 'max PCE (\\%)', 'Matbench-Gap': 'min $|E_g - 1.4|$ (eV)',
       'ExptGap-PBE': 'min $|E_g - 1.4|$ (eV)', 'Elastic-CHGNet': 'max $G_{\\mathrm{VRH}}$ (GPa)', 'Elastic-SevenNet': 'max $G_{\\mathrm{VRH}}$ (GPa)', 'Elastic-MatterSim': 'max $G_{\\mathrm{VRH}}$ (GPa)',
       'JARVIS-MBJ': 'min $|E_g - 1.4|$ (eV)', 'HOPV15-far': 'max PCE (\\%)', 'Matbench-Gap-far': 'min $|E_g - 1.4|$ (eV)'}
nm = lambda p: NAME.get(p, p)  # noqa: E731
P = {(r['pool'], r['a'], r['b'], r['metric']): r for r in rd('dd2_paired.csv')}
M = {(r['pool'], r['arm']): r for r in rd('dd2_means.csv')}
def d(p, a, b, metric='att_common', prec=3):
    r = P.get((p, a, b, metric))
    if r is None: return '--'
    s = f"${float(r['diff']):+.{prec}f}$ [${float(r['lo']):+.{prec}f}$, ${float(r['hi']):+.{prec}f}$]"
    return s + ('*' if float(r['p_holm']) < 0.05 else '')
def m(p, a, col='att_common'):
    r = M.get((p, a)); return '--' if r is None else f"{float(r[col]):.3f}"
def table(label, caption, head, rows, spec, size='\\scriptsize'):
    return ('\\begin{table}[p]\n\\centering' + size + '\n\\caption{' + caption + '}\\label{' + label + '}\n\\resizebox{\\textwidth}{!}{\\begin{tabular}{' + spec + '}\n\\toprule\n' + ' & '.join(head) +
            ' \\\\\n\\midrule\n' + '\n'.join((' & '.join(r) + ' \\\\') if r else '\\midrule' for r in rows) + '\n\\bottomrule\n\\end{tabular}}\n\\end{table}\n')
STAR = ' Differences are means over 40 paired seeds with bootstrap 95\\% confidence intervals, which are not adjusted for multiple comparisons; an asterisk marks a Holm-adjusted Wilcoxon $p < 0.05$ within the pool family, so an interval can exclude zero without an asterisk.'
# main-text pool table
pools = {r['pool']: r for r in rd('dd2_pools.csv')}
rows = []
for grp in (SYN, CHEM, ADD[:3]):
    for p in grp:
        r = pools[p]; rows.append(f"{nm(p)} & {OBJ[p]} & " + f"{int(r['n']):,} & {r['d_in']} & {float(r['rho']):g}{'$^{\\dagger}$' if p in ASSUMED else ''} & {float(r['r2']):.2f} & {int(r['top10_overlap_ties'])} & {int(r['best_lf_rank_among_hf_optima']):,}{'$^{\\ddagger}$' if int(r['n_at_hf_best']) > 1 else ''} \\\\".replace(',', '{,}'))
    rows.append('\\midrule')
(T / 'table_pools.tex').write_text('\\begin{tabular}{llrrrrrr}\n\\toprule\nPool & Objective (unit) & $N$ & $d$ & $\\rho$ & $R^2$ & Top-10 overlap & LF rank of optimum \\\\\n\\midrule\n' + '\n'.join(rows[:-1]) + '\n\\bottomrule\n\\end{tabular}\n')
out = []
out.append(table('tab:s_config', 'Effect of the input scaling of the MFGP. Mean attainment over the common cost window, and paired differences.' + STAR,
                 ['Pool', 'MFGP (std.)', 'MFGP (unit cube)', 'NN-BLR', 'Unit cube $-$ std.', 'NN-BLR $-$ MFGP (std.)', 'NN-BLR $-$ MFGP (unit cube)'],
                 [[nm(p), m(p, 'GPb-paper'), m(p, 'GPb-UC'), m(p, 'TLb'), d(p, 'GPb-UC', 'GPb-paper'), d(p, 'TLb', 'GPb-paper'), d(p, 'TLb', 'GPb-UC')] for p in SYN] + [[]] +
                 [[nm(p), m(p, 'GPb-paper'), m(p, 'GPb-UC'), m(p, 'TLb'), d(p, 'GPb-UC', 'GPb-paper'), d(p, 'TLb', 'GPb-paper'), d(p, 'TLb', 'GPb-UC')] for p in CHEM], 'lcccccc'))
K = rd('dd2_kernel_diag_pool.csv'); g = lambda v: f"{float(v):.2g}" if float(v) < 0.01 else f"{float(v):.2f}"  # noqa: E731
out.append(table('tab:s_kernel', 'Kernel diagnostic for the two input scalings of the MFGP (Methods, Kernel diagnostic). Medians over five refits per pool on identical data. Lengthscale, median over input dimensions of the fitted lengthscales of the fidelity-independent kernel component; distance, median Euclidean distance between random candidate pairs; correlation, median correlation of those pairs under that component with all fitted lengthscales.',
                 ['Pool', '$d$', 'Inputs', 'Input range', 'Lengthscale', 'Distance', 'Correlation'],
                 [[nm(r['pool']), r['d_in'], 'standardized' if r['inputs'] == 'as submitted' else 'unit cube', f"${float(r['input_min']):.1f}$ to ${float(r['input_max']):.1f}$", g(r['lengthscale_median']), g(r['pair_distance_median']), g(r['pair_corr_median'])] for r in K], 'lcllccc', '\\footnotesize'))
hf = lambda ps: [[nm(p), m(p, 'SFGP-UC'), m(p, 'RandomHF'), d(p, 'TLb', 'SFGP-UC'), d(p, 'GPb-UC', 'SFGP-UC'), d(p, 'GPb-paper', 'SFGP-UC'), d(p, 'TLb', 'RandomHF'), d(p, 'GPb-UC', 'RandomHF'), d(p, 'GPb-paper', 'RandomHF'), d(p, 'SFGP-UC', 'RandomHF')] for p in ps]  # noqa: E731
H = ['Pool', 'HF-only GP', 'Random HF', 'NN-BLR $-$ HF-only GP', 'MFGP (unit cube) $-$ HF-only GP', 'MFGP (std.) $-$ HF-only GP', 'NN-BLR $-$ random', 'MFGP (unit cube) $-$ random', 'MFGP (std.) $-$ random', 'HF-only GP $-$ random']
out.append(table('tab:s_hfonly', 'Multi-fidelity search against the HF-only controls on the thirteen pools, common cost window.' + STAR, H, hf(SYN) + [[]] + hf(CHEM), 'lccccccccc'))
out.append(table('tab:s_added', 'Added pools and fingerprint pools, common cost window. For the fingerprint pools the HF-only GP and the MFGP use Tanimoto kernels. Random HF sampling on a fingerprint pool is the run of the descriptor pool, which has the same initial design. Sub-pool 1 lacks the best HOPV15 molecule.' + STAR,
                 ['Pool', 'NN-BLR', 'MFGP', 'HF-only GP', 'Random HF', 'NN-BLR $-$ HF-only GP', 'MFGP $-$ HF-only GP', 'NN-BLR $-$ random', 'MFGP $-$ random'],
                 [[nm(p), m(p, 'TLb'), m(p, 'GPb-UC'), m(p, 'SFGP-UC'), m(p, 'RandomHF'), d(p, 'TLb', 'SFGP-UC'), d(p, 'GPb-UC', 'SFGP-UC'), d(p, 'TLb', 'RandomHF'), d(p, 'GPb-UC', 'RandomHF')] for p in ADD] + [[]] +
                 [[nm(p), m(p, 'TLb'), m(p, 'Tani-AR1'), m(p, 'SFGP-Tani'), m(p, 'RandomHF'), d(p, 'TLb', 'SFGP-Tani'), d(p, 'Tani-AR1', 'SFGP-Tani'), d(p, 'TLb', 'RandomHF'), d(p, 'Tani-AR1', 'RandomHF')] for p in FPI], 'lcccccccc'))
A = ['GPb-paper', 'GPb-UC', 'GPb-LNU', 'AR1', 'SV-fix', 'DKL-fix', 'NARGP', 'TLb', 'TL-scalar', 'RG-x', 'SFGP-UC', 'RandomHF']
mean9 = [f"{sum(float(M[(p, a)]['att_common']) for p in CHEM) / 9:.3f}" for a in A]
out.append(table('tab:s_all', 'Mean attainment of every surrogate and control over the common cost window (40 seeds). KOH-AR1, Kennedy--O\'Hagan autoregressive GP with a learned scale; GP-SV, sparse variational GP; GP-DKL, deep-kernel GP; NARGP, nonlinear autoregressive GP; NN + 2-parameter and NN + residual GP, NN-BLR with its correction replaced. All GPs except the first use unit-cube inputs.',
                 ['Pool'] + [ARM[a] for a in A], [[nm(p)] + [m(p, a) for a in A] for p in SYN] + [[]] + [[nm(p)] + [m(p, a) for a in A] for p in CHEM] + [[], ['Mean, nine pools'] + mean9], 'l' + 'c' * len(A)))
out.append(table('tab:s_neural', 'Simpler corrections of the neural surrogate. Paired differences in attainment between NN-BLR with its Bayesian linear correction replaced and NN-BLR, common cost window.' + STAR,
                 ['Pool', 'NN + 2-parameter $-$ NN-BLR', 'NN + residual GP $-$ NN-BLR'], [[nm(p), d(p, 'TL-scalar', 'TLb'), d(p, 'RG-x', 'TLb')] for p in SYN] + [[]] + [[nm(p), d(p, 'TL-scalar', 'TLb'), d(p, 'RG-x', 'TLb')] for p in CHEM], 'lcc', '\\footnotesize'))
out.append(table('tab:s_early', 'Early-budget comparison on the molecular and materials pools. Paired differences in the best regret found by 15 cost units, in the unit of each objective; negative values favour the first-named method.' + STAR,
                 ['Pool', 'NN-BLR $-$ MFGP (unit cube)', 'NN-BLR $-$ HF-only GP', 'MFGP (unit cube) $-$ HF-only GP'],
                 [[nm(p), d(p, 'TLb', 'GPb-UC', 'reg15', 2), d(p, 'TLb', 'SFGP-UC', 'reg15', 2), d(p, 'GPb-UC', 'SFGP-UC', 'reg15', 2)] for p in CHEM], 'lccc', '\\footnotesize'))
SEED = {}
for r in rd('dd2_seed.csv'): SEED.setdefault((r['pool'], r['arm']), []).append(float(r['reg_full']))
def ms(p, a):
    v = SEED[(p, a)]; mu = sum(v) / len(v); se = (sum((x - mu) ** 2 for x in v) / (len(v) - 1) / len(v)) ** 0.5; return f"{mu:.2f} $\\pm$ {se:.2f}"
out.append(table('tab:s_final', 'Final regret on HOPV15 with and without its best molecule. Mean $\\pm$ standard error over 40 seeds of the regret at the end of the budget, in percentage points of power conversion efficiency. Regret is measured from the best molecule of each pool.',
                 ['Pool', 'NN-BLR', 'MFGP (unit cube)', 'HF-only GP', 'Random HF'], [[nm(p)] + [ms(p, a) for a in ('TLb', 'GPb-UC', 'SFGP-UC', 'RandomHF')] for p in ('HOPV15', 'HOPV15-far')], 'lcccc', '\\footnotesize'))
acq = {(r['surrogate'], r['pool']): r for r in rd('s1b_acq.csv')}
f = lambda r: f"${float(r['ei_minus_greedy']):+.3f}$ [${float(r['lo']):+.3f}$, ${float(r['hi']):+.3f}$]"  # noqa: E731
out.append(table('tab:s_acq', 'Effect of the LF acquisition policy. Paired difference in attainment between expected improvement and greedy selection of LF queries for the same surrogate, with bootstrap 95\\% confidence intervals over 40 seeds (39 for the MFGP on FreeSolv), each run scored over its own window.',
                 ['Pool', 'MFGP (unit cube)', 'NN-BLR'], [[nm(p), f(acq[('GP-base UC', p)]), f(acq[('TL-base', p)])] for p in SYN + CHEM], 'lcc', '\\footnotesize'))
out.append(table('tab:s_window', 'Sensitivity to the cost window. The comparisons of Supplementary Tables~\\ref{tab:s_config} and~\\ref{tab:s_hfonly} with each run scored over its own window, which starts at its own initial cost.' + STAR,
                 ['Pool', 'NN-BLR $-$ MFGP (unit cube)', 'NN-BLR $-$ HF-only GP', 'MFGP (unit cube) $-$ HF-only GP', 'MFGP (std.) $-$ HF-only GP'],
                 [[nm(p), d(p, 'TLb', 'GPb-UC', 'att_own'), d(p, 'TLb', 'SFGP-UC', 'att_own'), d(p, 'GPb-UC', 'SFGP-UC', 'att_own'), d(p, 'GPb-paper', 'SFGP-UC', 'att_own')] for p in SYN + CHEM], 'lcccc', '\\footnotesize'))
(T / 'si_tables.tex').write_text('\n'.join(out)); print('tables written', len(out))
