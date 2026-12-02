#!/usr/bin/env python
"""Statistics for the two-claim manuscript (main_DD.tex, 2026-12-02). No new runs: re-reads existing trajectories.
Attainment is computed twice: (own) over each run's own window, as in the rejected manuscript, and (common) over a window that
starts at the largest initial cost among the arms of that pool and seed and ends at the full budget, so that multi-fidelity and
HF-only arms are scored over the same total-cost window. A threshold reached before the window starts counts in full.
Paired differences over seeds 42-81: bootstrap 95% CI (20,000 resamples), Wilcoxon signed-rank, Holm within pool family.
Outputs: out/dd2_seed.csv, out/dd2_means.csv, out/dd2_paired.csv."""
from __future__ import annotations
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
HERE = Path(__file__).resolve().parent; OUT = HERE / 'out'; EXP = HERE.parent
sys.path.insert(0, str(HERE)); import models_s1  # noqa: E402,F401
import run_s1  # noqa: E402
rng = np.random.default_rng(20261202); NBOOT = 20000
SYN = ['Branin-Fav', 'Branin-Unfav', 'Park-Fav', 'Park-Unfav']
CHEM = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE', 'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
ROB = ['JARVIS-MBJ', 'HOPV15-far', 'Matbench-Gap-far'] + [f'HOPV15-sub80-{k}' for k in range(1, 6)]
FPI = ['FreeSolv-FPi', 'Polarizability-FPi', 'HOPV15-FPi']
FAM = {**{p: 'synthetic' for p in SYN}, **{p: 'molmat' for p in CHEM}, **{p: 'robustness' for p in ROB}, **{p: 'fingerprint' for p in FPI}}
D = json.load(open(EXP / 'refig_20260908/figcand2_20260914_exact/explorer_data.json'))
PUB = {'Stop-Gradient Joint': 'TLb', 'MFGP': 'GPb-paper'}
ARMS = ['GPb-UC', 'GPb-LNU', 'AR1', 'SV-fix', 'DKL-fix', 'NARGP', 'SFGP-UC', 'RandomHF', 'TLb-ref', 'TL-scalar', 'RG-x', 'Tani-AR1', 'Tani-ICM', 'RG-tani', 'SFGP-Tani']

def thresholds(p):
    if p in D['pools']: return [D['pools'][p]['thr'][t] for t in ('5', '2', '1', '0.5')]
    b, _ = run_s1.make_bench(p); r = np.sort(b.y_hf - b.f_star); N = len(r)
    return [float(r[int(np.ceil(q / 100 * N)) - 1]) for q in (5, 2, 1, 0.5)]

def attain(pts, b, thrs, t0):
    tot = 0.0
    for thr in thrs:
        c = next((x for x, y in pts if y <= thr + 1e-12), None)
        if c is not None and c <= b + 1e-9: tot += (b - max(c, t0)) / (b - t0)
    return tot / len(thrs)

def bsf(pts, b):
    v = pts[0][1]
    for x, y in pts:
        if x <= b + 1e-9: v = min(v, y)
        else: break
    return v

def series(p):
    out = {}
    if p in D['pools']:
        for m, lab in PUB.items():
            out[lab] = {int(s): (r['pts'], r['hz']) for s, r in D['pools'][p]['series'].get(m, {}).items()}
    for a in ARMS:
        for f in glob.glob(str(HERE / 'results' / a / f'traj_{p}_s*.csv')):
            t = pd.read_csv(f); lab = 'TLb' if a == 'TLb-ref' else a
            if lab == 'TLb' and p in D['pools']: continue
            out.setdefault(lab, {})[int(t.seed.iloc[0])] = (list(zip(t.budget.values, t.regret.values)), float(t.budget.values[-1]))
    if p in FPI:   # random HF sampling does not use the representation and the fingerprint pools reuse the descriptor initial design: same runs
        base = p[:-4]
        for f in glob.glob(str(HERE / 'results' / 'RandomHF' / f'traj_{base}_s*.csv')):
            t = pd.read_csv(f); out.setdefault('RandomHF', {})[int(t.seed.iloc[0])] = (list(zip(t.budget.values, t.regret.values)), float(t.budget.values[-1]))
    return out

rows = []
for p in SYN + CHEM + ROB + FPI:
    th = thresholds(p); full = 50.0 if p in SYN else 30.0; S = series(p)
    seeds = sorted(set().union(*[set(v) for v in S.values()]))
    for s in seeds:
        have = {a: S[a][s] for a in S if s in S[a] and S[a][s][1] + 0.26 >= full}
        if not have: continue
        t0c = max(pts[0][0] for pts, _ in have.values())
        for a, (pts, hz) in have.items():
            rows.append(dict(pool=p, family=FAM[p], arm=a, seed=s, t0=pts[0][0], t0_common=t0c, att_own=attain(pts, full, th, pts[0][0]),
                             att_common=attain(pts, full, th, t0c), reg15=bsf(pts, 15.0), reg_full=bsf(pts, full)))
S = pd.DataFrame(rows); S.to_csv(OUT / 'dd2_seed.csv', index=False)
M = S.groupby(['family', 'pool', 'arm']).agg(n=('seed', 'size'), att_common=('att_common', 'mean'), att_own=('att_own', 'mean'), reg15=('reg15', 'mean'),
                                              reg_full=('reg_full', 'mean'), t0=('t0', 'mean'), t0_common=('t0_common', 'mean')).reset_index()
M.to_csv(OUT / 'dd2_means.csv', index=False)

def paired(col, a, b, pools):
    P = S.pivot_table(index=['pool', 'seed'], columns='arm', values=col); out = []
    for p in pools:
        if p not in P.index.get_level_values(0) or a not in P or b not in P: continue
        d = (P.loc[p][a] - P.loc[p][b]).dropna().values
        if len(d) < 30: continue
        bm = d[rng.integers(0, len(d), size=(NBOOT, len(d)))].mean(axis=1)
        pv = float(wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
        out.append(dict(family=FAM[p], pool=p, a=a, b=b, metric=col, n=len(d), mean_a=float(P.loc[p][a].dropna().mean()), mean_b=float(P.loc[p][b].dropna().mean()),
                        diff=float(d.mean()), lo=float(np.percentile(bm, 2.5)), hi=float(np.percentile(bm, 97.5)), p=pv))
    T = pd.DataFrame(out)
    if len(T):
        o = np.argsort(T.p.values); k = len(o); adj = np.empty(k); run = 0.0
        for r_, i in enumerate(o): run = max(run, min(1.0, (k - r_) * T.p.values[i])); adj[i] = run
        T['p_holm'] = adj
    return T

CMP = [('TLb', 'GPb-UC'), ('TLb', 'GPb-paper'), ('GPb-UC', 'GPb-paper'), ('TLb', 'SFGP-UC'), ('GPb-UC', 'SFGP-UC'), ('GPb-paper', 'SFGP-UC'),
       ('TLb', 'RandomHF'), ('GPb-UC', 'RandomHF'), ('GPb-paper', 'RandomHF'), ('SFGP-UC', 'RandomHF'),
       ('TLb', 'SFGP-Tani'), ('Tani-AR1', 'SFGP-Tani'), ('Tani-AR1', 'RandomHF'), ('SFGP-Tani', 'RandomHF'), ('Tani-ICM', 'SFGP-Tani'), ('RG-tani', 'SFGP-Tani'), ('TL-scalar', 'TLb'), ('RG-x', 'TLb')]
T = pd.concat([paired(col, a, b, pools) for col in ('att_common', 'att_own', 'reg15') for a, b in CMP for pools in (SYN, CHEM, ROB, FPI)], ignore_index=True)
T.to_csv(OUT / 'dd2_paired.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 400)
fmt = lambda r: f"{r['diff']:+.3f}[{r.lo:+.3f},{r.hi:+.3f}]{'H' if r.p_holm < 0.05 else ''}"  # noqa: E731
for col in ('att_common', 'att_own'):
    q = T[T.metric == col].copy(); q['s'] = q.apply(fmt, axis=1); q['c'] = q.a + '-' + q.b
    print('==', col); print(q.pivot(index='pool', columns='c', values='s').reindex(SYN + CHEM + ROB + FPI).to_string())
print(M.pivot(index='pool', columns='arm', values='n').reindex(SYN + CHEM + ROB + FPI).fillna(0).astype(int).to_string())
