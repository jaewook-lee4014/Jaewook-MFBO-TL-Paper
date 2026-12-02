#!/usr/bin/env python
"""Kernel diagnostic for the two input scalings of GP-base (no BO runs). For each pool and seeds 42-46, both configurations are
refitted once to the same data: the LF and HF observations held at the end of the saved unit-cube GP-base run (results/GPb-UC/picks_*).
Reported per fit: ARD lengthscales of the fidelity-independent Matern-5/2 kernel, the Euclidean distance between 2,000 random
candidate pairs in the same input scaling, and the kernel correlation of those pairs under the fitted ARD lengthscales.
Output out/dd2_kernel_diag.csv (per fit) and out/dd2_kernel_diag_pool.csv (median over seeds)."""
import sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import models_s1 as M, run_s1  # noqa
POOLS = ['Branin-Fav', 'Branin-Unfav', 'Park-Fav', 'Park-Unfav', 'COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
def m52(r): a = np.sqrt(5) * r; return (1 + a + a * a / 3) * np.exp(-a)
rows = []; rng = np.random.default_rng(0)
for p in POOLS:
    b, _ = run_s1.make_bench(p); X = np.asarray(b.X, float); bounds = (X.min(0), X.max(0)); U = M.unit(X, bounds)
    i, j = rng.integers(0, len(X), 2000), rng.integers(0, len(X), 2000); k = i != j
    for seed in range(42, 47):
        pk = pd.read_csv(HERE / 'results' / 'GPb-UC' / f'picks_{p}_s{seed}.csv')
        L = pk[pk.fid.str.startswith('L')].idx.values; H = pk[pk.fid.str.startswith('H')].idx.values
        for name, model, Z in (('as submitted', M.MFGP_ref(X.shape[1]), X), ('unit cube', M.MFGP_UC(X.shape[1], bounds=bounds), np.asarray(U, float))):
            try:
                model.fit(X[L], b.y_lf[L], X[H], b.y_hf[H]); g = model.inner.model
                ls = g.covar_module.base_kernel.kernels[0].covar_module_unbiased.lengthscale.detach().cpu().numpy().ravel()
            except Exception as e:
                print('fail', p, seed, name, repr(e)[:100]); continue
            dz = Z[i[k]] - Z[j[k]]; r = np.sqrt(((dz / ls) ** 2).sum(1)); c = m52(r)
            rows.append(dict(pool=p, seed=seed, inputs=name, n_lf=len(L), n_hf=len(H), d_in=X.shape[1], input_min=float(Z.min()), input_max=float(Z.max()),
                             lengthscale_median=float(np.median(ls)), lengthscale_min=float(ls.min()), lengthscale_max=float(ls.max()),
                             pair_distance_median=float(np.median(np.linalg.norm(dz, axis=1))), pair_corr_median=float(np.median(c)), pair_corr_q90=float(np.percentile(c, 90))))
T = pd.DataFrame(rows); T.to_csv(HERE / 'out' / 'dd2_kernel_diag.csv', index=False)
G = T.groupby(['pool', 'inputs'], sort=False).agg(n_fits=('seed', 'size'), d_in=('d_in', 'first'), input_min=('input_min', 'first'), input_max=('input_max', 'first'),
        lengthscale_median=('lengthscale_median', 'median'), pair_distance_median=('pair_distance_median', 'median'), pair_corr_median=('pair_corr_median', 'median'), pair_corr_q90=('pair_corr_q90', 'median')).reset_index()
G.to_csv(HERE / 'out' / 'dd2_kernel_diag_pool.csv', index=False)
pd.set_option('display.width', 220); print(G.to_string(float_format=lambda v: f'{v:.3g}'))
