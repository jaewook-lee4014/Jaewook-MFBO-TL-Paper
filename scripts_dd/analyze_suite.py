#!/usr/bin/env python
"""Paired contrasts for both experiments, the acquisition-rule comparison, the adaptive searches and the cost-ratio sweep.

Reads results_dd/suite_scores.csv.gz (one row per search) and results_dd/dd2_seed.csv (HOPV15 candidate-set
checks and fingerprint searches on Polarizability and HOPV15) and writes
  results_dd/suite_first.csv     first experiment, seeds 42-81: paired bootstrap (20,000 draws), Wilcoxon, Holm
  results_dd/suite_second.csv    second experiment, seeds 122-161: bootstrap within group pairs (4,000 draws)
  results_dd/suite_rho.csv       cost-ratio sweep, seeds 122-161: paired bootstrap (20,000 draws)
  results_dd/suite_benchmarks.csv  agreement measures of the ten benchmarks
  results_dd/candidate_mask_ranks.csv  rank of the optimum for every replaced pair
No experiment checkout is needed.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon

DATA = Path(__file__).resolve().parents[1] / 'results_dd'
PRIMARY = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'ExptGap-PBE',
           'Elastic-CHGNet', 'Elastic-SevenNet', 'Elastic-MatterSim']
TASKS10 = PRIMARY[:6] + ['JARVIS-MBJ'] + PRIMARY[6:]
TASKS7 = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'JARVIS-MBJ', 'Elastic-MatterSim']
RHO = {'COFs': 0.065, 'FreeSolv': 0.10, 'Polarizability': 0.167, 'HOPV15': 0.10, 'Matbench-Gap': 0.05,
       'ExptGap-PBE': 0.05, 'JARVIS-MBJ': 0.05, 'Elastic-CHGNet': 0.05, 'Elastic-SevenNet': 0.05,
       'Elastic-MatterSim': 0.05}
METRICS = ['attainment', 'log_regret_area']
HF_ONLY = ['SFGP-UC', 'SFGP-MES', 'RandomHF']
MF_FIRST = ['GPb-UC', 'GPb-UC-HFEI', 'TLb', 'TLb-EI', 'TLb-HFEI', 'TLb-EI-HFEI', 'AR1', 'SV-fix', 'DKL-fix',
            'NARGP', 'MFGP-MFMES', 'MFGP-MFEI']
PAIRS_FIRST = ([(a, b) for a in MF_FIRST + ['SFGP-MES', 'RandomHF'] for b in HF_ONLY if a != b]
               + [('TLb', 'GPb-UC'), ('TLb-EI', 'GPb-UC'), ('TLb-HFEI', 'GPb-UC-HFEI'), ('TLb-EI-HFEI', 'GPb-UC-HFEI'),
                  ('GPb-UC-HFEI', 'GPb-UC'), ('TLb-EI-HFEI', 'TLb-EI'), ('TLb-HFEI', 'TLb'), ('TLb-EI-HFEI', 'TLb'),
                  ('TLb-EI', 'TLb'), ('AR1', 'GPb-UC'), ('SV-fix', 'GPb-UC'), ('DKL-fix', 'GPb-UC'), ('NARGP', 'GPb-UC'),
                  ('MFGP-MFMES', 'GPb-UC-HFEI'), ('MFGP-MFEI', 'GPb-UC-HFEI')])
NN2 = {rule: [f'TLcv-f{n}-{rule}' for n in (30, 100, 300, 500)] for rule in ('EI', 'HFEI')}
MF_SECOND = ['GPb-UC', 'GPb-UC-HFEI', 'AR1', 'MFGP-MFMES', 'MFGP-MFEI', *NN2['EI'], *NN2['HFEI']]


def holm(p):
    p = np.asarray(p, float)
    order, adjusted, running = np.argsort(p), np.empty(len(p)), 0.0
    for position, index in enumerate(order):
        running = max(running, min(1.0, (len(p) - position) * p[index]))
        adjusted[index] = running
    return adjusted


def first_experiment(scores, rng):
    rows = []
    block = scores[scores.experiment == 'first']
    for task in TASKS10 + ['FreeSolv-FPi']:
        runs = block[block.task == task]
        hits = runs.assign(hit=runs.regret_at_30 <= 1e-12).groupby('arm').hit.sum()
        counts = runs.groupby('arm')[['n_lf', 'n_hf']].mean()
        pairs = PAIRS_FIRST if task != 'FreeSolv-FPi' else [
            (a, b) for a in ('TLb', 'Tani-AR1', 'Tani-ICM', 'SFGP-Tani') for b in ('SFGP-Tani', 'RandomHF') if a != b]
        for metric in METRICS:
            wide = runs.pivot(index='seed', columns='arm', values=metric).sort_index()
            assert list(wide.index) == list(range(42, 82)), task
            draws = rng.integers(40, size=(20_000, 40))
            for a, b in pairs:
                if a not in wide or b not in wide:
                    continue
                d = (wide[a] - wide[b]).to_numpy()
                assert np.isfinite(d).all(), (task, a, b)
                lo, hi = np.quantile(d[draws].mean(axis=1), [0.025, 0.975])
                rows.append(dict(task=task, metric=metric, a=a, b=b, n=40, mean_a=wide[a].mean(), mean_b=wide[b].mean(),
                                 diff=d.mean(), lo=lo, hi=hi, p=wilcoxon(d).pvalue if np.any(d != 0) else 1.0,
                                 found_a=int(hits[a]), found_b=int(hits[b]),
                                 n_lf_a=counts.n_lf[a], n_hf_a=counts.n_hf[a]))
    table = pd.DataFrame(rows)
    table['p_holm'] = np.nan
    primary = table.task.isin(PRIMARY)
    for _, index in table[primary].groupby(['metric', 'a', 'b']).groups.items():
        table.loc[index, 'p_holm'] = holm(table.loc[index, 'p'])
    return table


def stratified(frame, rng, draws=4000):
    """Mean of group-pair means of column delta, with seeds resampled within each pair."""
    estimate, sample = 0.0, np.zeros(draws)
    cells = frame.groupby(['task', 'mask']).ngroups
    for _, same in frame.groupby('mask'):
        by_seed = same.groupby('seed').delta.sum()
        estimate += by_seed.mean()
        sample += rng.choice(by_seed.to_numpy(), size=(draws, len(by_seed))).mean(axis=1)
    lo, hi = np.quantile(sample / cells, [0.025, 0.975])
    return estimate / cells, lo, hi


def second_experiment(scores, rng):
    block = scores[scores.experiment == 'second']
    wide = block.pivot(index=['task', 'seed', 'mask', 'optimum_group'], columns=['arm', 'cond'],
                       values='log_regret_area').sort_index()
    found = block.assign(hit=block.regret_at_30 <= 1e-12).pivot(
        index=['task', 'seed', 'mask', 'optimum_group'], columns=['arm', 'cond'], values='hit')
    counts = block.groupby(['task', 'arm', 'cond'])[['n_lf', 'n_hf']].mean()
    sides = []
    for cond in ('clean', 'mixed'):
        for a in MF_SECOND:
            sides += [((a, cond), (b, 'clean')) for b in ('SFGP-UC', 'SFGP-MES')]
        sides += [((a, cond), ('GPb-UC-HFEI', cond)) for a in NN2['HFEI'] + ['MFGP-MFMES', 'MFGP-MFEI', 'GPb-UC']]
        sides += [((a, cond), ('GPb-UC', cond)) for a in NN2['EI'] + ['AR1']]
        sides += [((f'TLcv-f500-{r}', cond), (f'TLcv-f300-{r}', cond)) for r in ('EI', 'HFEI')]
        sides += [((a.replace('-EI', '-HFEI'), cond), (a, cond)) for a in NN2['EI']]
    sides += [((a, 'mixed'), (a, 'clean')) for a in MF_SECOND]
    sides += [(('SFGP-MES', 'clean'), ('SFGP-UC', 'clean'))]
    rows = []
    for a, b in sides:
        delta = (wide[a] - wide[b]).rename('delta').reset_index()
        assert len(delta) == 280 and delta.delta.notna().all(), (a, b)
        for group in ('all', 'retained', 'withheld'):
            part = delta if group == 'all' else delta[delta.optimum_group == group]
            for task in TASKS7 + ['Seven-benchmark mean']:
                sub = part if task.startswith('Seven') else part[part.task == task]
                keys = sub.set_index(['task', 'seed', 'mask', 'optimum_group']).index
                estimate, lo, hi = stratified(sub, rng)
                one = not task.startswith('Seven')
                rows.append(dict(task=task, optimum_group=group, a=a[0], a_cond=a[1], b=b[0], b_cond=b[1],
                                 n=len(sub), mean_a=wide[a].loc[keys].mean(), mean_b=wide[b].loc[keys].mean(),
                                 diff=estimate, lo=lo, hi=hi,
                                 found_a=int(found[a].loc[keys].sum()), found_b=int(found[b].loc[keys].sum()),
                                 n_lf_a=counts.n_lf[(task, *a)] if one else np.nan,
                                 n_hf_a=counts.n_hf[(task, *a)] if one else np.nan))
    return pd.DataFrame(rows)


def sweep(scores, rng):
    block = scores[scores.experiment == 'rho']
    rows = []
    draws = rng.integers(40, size=(20_000, 40))
    for task, runs in block.groupby('task'):
        control = {arm: runs[runs.arm == arm].set_index('seed').sort_index() for arm in ('SFGP-UC', 'RandomHF')}
        for (rho, arm), part in runs[runs.rho > 0].groupby(['rho', 'arm']):
            part = part.set_index('seed').sort_index()
            for metric in METRICS:
                for reference, ref in control.items():
                    d = (part[metric] - ref[metric]).to_numpy()
                    assert len(d) == 40 and np.isfinite(d).all()
                    lo, hi = np.quantile(d[draws].mean(axis=1), [0.025, 0.975])
                    rows.append(dict(task=task, rho=rho, base_rho=RHO[task], metric=metric, a=arm, b=reference, n=40,
                                     mean_a=part[metric].mean(), mean_b=ref[metric].mean(), diff=d.mean(), lo=lo, hi=hi,
                                     found_a=int((part.regret_at_30 <= 1e-12).sum()),
                                     found_b=int((ref.regret_at_30 <= 1e-12).sum()),
                                     n_lf_a=part.n_lf.mean(), n_hf_a=part.n_hf.mean(),
                                     window_start=part.window_start.iloc[0]))
    return pd.DataFrame(rows)


def top_ten(values):
    return values <= np.sort(values)[9]


def benchmarks():
    rows, masks = [], pd.read_csv(DATA / 'candidate_mask_ranks.csv')
    with np.load(DATA / 'benchmark_objectives.npz') as stored:
        for task in TASKS10:
            low, high = stored[task].T
            optima = high == high.min()
            decile = low <= np.quantile(low, 0.10)
            ordered = np.sort(high)
            rows.append(dict(task=task, n=len(high), rho=RHO[task], r2=np.corrcoef(low, high)[0, 1] ** 2,
                             spearman=spearmanr(low, high).statistic,
                             top10_overlap_ties=int((top_ten(low) & top_ten(high)).sum()),
                             spearman_best_lf_decile=spearmanr(low[decile], high[decile]).statistic,
                             n_optima=int(optima.sum()), best_lf_rank_among_hf_optima=int(1 + (low < low[optima].min()).sum()),
                             hf_best=ordered[0], hf_second=ordered[ordered > ordered[0]][0]))
        low, high = stored['FreeSolv'].T
        groups, reference = stored['freesolv_groups'], int(high.argmin())
        assert np.array_equal(stored['freesolv_h03_mask'], np.isin(groups, (0, 3)))
        pred03 = stored['freesolv_h03_lf']
    # FreeSolv rows of the rank table: the forest predictions for the replaced pairs are stored per pair.
    fs = pd.read_csv(DATA / 'freesolv_replaced_lf.csv.gz')
    new = []
    for mask in ('h01', 'h02', 'h03', 'h12', 'h13', 'h23'):
        held = np.isin(groups, [int(mask[1]), int(mask[2])])
        replaced = fs[mask].to_numpy()
        assert np.allclose(replaced[~held], low[~held], rtol=0, atol=1e-12)
        if mask == 'h03':
            assert np.allclose(replaced, pred03, rtol=0, atol=1e-12)
        rank = int(1 + (replaced < replaced[reference]).sum())
        new.append(dict(task='FreeSolv', mask=mask, candidates=len(high), withheld=int(held.sum()),
                        reference_withheld=int(held[reference]), optima=1,
                        reference_recorded_rank=int(1 + (low < low[reference]).sum()), reference_holdout_rank=rank,
                        best_optimum_holdout_rank=rank, holdout_r2=np.corrcoef(replaced[held], high[held])[0, 1] ** 2))
    masks = pd.concat([masks[masks.task != 'FreeSolv'], pd.DataFrame(new)]).sort_values(['task', 'mask'])
    return pd.DataFrame(rows), masks


if __name__ == '__main__':
    scores = pd.read_csv(DATA / 'suite_scores.csv.gz', keep_default_na=False, na_values=[''])
    rng = np.random.default_rng(20261211)
    first_experiment(scores, rng).to_csv(DATA / 'suite_first.csv', index=False, float_format='%.6g')
    second_experiment(scores, rng).to_csv(DATA / 'suite_second.csv', index=False, float_format='%.6g')
    sweep(scores, rng).to_csv(DATA / 'suite_rho.csv', index=False, float_format='%.6g')
    pools, masks = benchmarks()
    pools.to_csv(DATA / 'suite_benchmarks.csv', index=False, float_format='%.6g')
    masks.to_csv(DATA / 'candidate_mask_ranks.csv', index=False)
    print(pools.round(3).to_string(index=False))
