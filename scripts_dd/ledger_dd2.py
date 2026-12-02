#!/usr/bin/env python
"""Numbers quoted in main_DD.tex, computed from out/dd2_*.csv. Writes out/dd2_ledger.txt."""
import sys, io
from pathlib import Path
import numpy as np, pandas as pd
O = Path(__file__).resolve().parent / 'out'
T = pd.read_csv(O / 'dd2_paired.csv'); M = pd.read_csv(O / 'dd2_means.csv'); K = pd.read_csv(O / 'dd2_kernel_diag_pool.csv')
buf = io.StringIO()
def P(*a): print(*a, file=buf)
def cmp(a, b, fam, metric='att_common'):
    q = T[(T.a == a) & (T.b == b) & (T.family == fam) & (T.metric == metric)]
    pos = q[(q.p_holm < 0.05) & (q['diff'] > 0)]; neg = q[(q.p_holm < 0.05) & (q['diff'] < 0)]
    cpos = q[(q.lo > 0)]; cneg = q[(q.hi < 0)]
    P(f"[{metric}] {a} - {b} | {fam} | n_pools={len(q)} | Holm+ {len(pos)}: {', '.join(f'{r.pool} {r['diff']:+.3f}' for r in pos.itertuples() if True) if False else ', '.join(f'{p} {d:+.3f}' for p, d in zip(pos.pool, pos['diff']))}"
      f" | Holm- {len(neg)}: {', '.join(f'{p} {d:+.3f}' for p, d in zip(neg.pool, neg['diff']))} | CI>0 {len(cpos)} CI<0 {len(cneg)} | range {q['diff'].min():+.3f}..{q['diff'].max():+.3f}"
      f" | ns: {', '.join(f'{p} {d:+.3f}[{l:+.3f},{h:+.3f}]' for p, d, l, h in zip(q.pool, q['diff'], q.lo, q.hi) if p not in set(pos.pool) | set(neg.pool))}")
for fam in ('molmat', 'synthetic'):
    for a, b in (('GPb-UC', 'GPb-paper'), ('TLb', 'GPb-paper'), ('TLb', 'GPb-UC'), ('TLb', 'SFGP-UC'), ('GPb-UC', 'SFGP-UC'), ('GPb-paper', 'SFGP-UC'), ('TLb', 'RandomHF'), ('GPb-UC', 'RandomHF'), ('GPb-paper', 'RandomHF'), ('SFGP-UC', 'RandomHF'), ('TL-scalar', 'TLb'), ('RG-x', 'TLb')):
        cmp(a, b, fam)
for a, b in (('TLb', 'GPb-UC'), ('TLb', 'SFGP-UC'), ('GPb-UC', 'SFGP-UC'), ('TLb', 'RandomHF'), ('GPb-UC', 'RandomHF'), ('SFGP-UC', 'RandomHF')): cmp(a, b, 'robustness')
for a, b in (('TLb', 'SFGP-Tani'), ('Tani-AR1', 'SFGP-Tani'), ('Tani-ICM', 'SFGP-Tani'), ('RG-tani', 'SFGP-Tani')): cmp(a, b, 'fingerprint')
for a, b in (('TLb', 'GPb-UC'), ('TLb', 'SFGP-UC'), ('GPb-UC', 'SFGP-UC')):
    cmp(a, b, 'molmat', 'reg15'); cmp(a, b, 'molmat', 'att_own')
mm = M[M.family == 'molmat'].pivot(index='pool', columns='arm', values='att_common')
P('mean attainment over 9 molmat pools:', mm.mean().round(3).to_dict())
P('per-pool means (common window):'); P(M[M.family.isin(['molmat', 'robustness', 'fingerprint', 'synthetic'])].pivot(index='pool', columns='arm', values='att_common').round(3).to_string())
P('t0:', M.groupby('family')[['t0', 't0_common']].agg(['min', 'max']).round(2).to_string())
k = K[~K.pool.str.contains('Branin|Park')]
for name, g in k.groupby('inputs'): P(f"kernel {name}: lengthscale {g.lengthscale_median.min():.2f}-{g.lengthscale_median.max():.2f}; distance {g.pair_distance_median.min():.2f}-{g.pair_distance_median.max():.2f}; corr median {g.pair_corr_median.min():.2g}-{g.pair_corr_median.max():.2g}; pools with corr<0.001: {(g.pair_corr_median < 1e-3).sum()} of {len(g)}; second largest corr {sorted(g.pair_corr_median)[-2]:.2g}")
(O / 'dd2_ledger.txt').write_text(buf.getvalue()); print(buf.getvalue())
