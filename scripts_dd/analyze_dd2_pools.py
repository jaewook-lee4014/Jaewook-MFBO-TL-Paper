#!/usr/bin/env python
"""Pool statistics for main_DD.tex (top-ten sets include all candidates tied with the tenth best value): size, input dimension, cost ratio, squared Pearson correlation of LF and HF objectives,
overlap of the ten best candidates under LF and HF (top-10 agreement), LF rank of the HF optimum. Output out/dd2_pools.csv."""
import sys, warnings, numpy as np, pandas as pd
from pathlib import Path
warnings.filterwarnings('ignore'); HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import models_s1, run_s1  # noqa
P = ['Branin-Fav', 'Branin-Unfav', 'Park-Fav', 'Park-Unfav', 'COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim',
     'JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far'] + [f'HOPV15-sub80-{k}' for k in range(1, 6)] + ['FreeSolv-FPi', 'Polarizability-FPi', 'HOPV15-FPi']
full, _ = run_s1.make_bench('HOPV15'); rows = []
for p in P:
    b, _ = run_s1.make_bench(p); h = np.asarray(b.y_hf); l = np.asarray(b.y_lf)
    h10 = np.sort(h)[9]; l10 = np.sort(l)[9]; Hset = set(np.where(h <= h10)[0]); Lset = set(np.where(l <= l10)[0])   # tie-inclusive top-ten sets
    rows.append(dict(pool=p, n=len(h), d_in=b.X.shape[1], rho=b.cost_ratio, r2=float(np.corrcoef(h, l)[0, 1] ** 2), top10_agreement=len(set(np.argsort(h)[:10]) & set(np.argsort(l)[:10])) / 10,
                     top10_overlap_ties=len(Hset & Lset), n_hf_top10_ties=len(Hset), n_lf_top10_ties=len(Lset), best_lf_rank_among_hf_optima=int((np.argsort(np.argsort(l, kind='stable'), kind='stable')[h == h.min()]).min()) + 1,
                     lf_rank_of_hf_best=int(np.argsort(np.argsort(l))[np.argmin(h)]) + 1, hf_best=float(h.min()), n_at_hf_best=int((h == h.min()).sum()),
                     contains_hopv15_optimum=bool(np.isclose(h.min(), full.y_hf.min())) if p.startswith('HOPV15') else None))
pd.DataFrame(rows).to_csv(HERE / 'out' / 'dd2_pools.csv', index=False); print(pd.DataFrame(rows).to_string())
