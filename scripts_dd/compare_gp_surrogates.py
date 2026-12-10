"""Reproduce the recorded-data attainment comparisons in DD Table S3.

Run from any directory. The CSV is written to standard output. Search seeds are
paired within each benchmark. Positive differences favour the named surrogate.
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd


DATA = Path(__file__).resolve().parents[1] / 'results_dd'
SURROGATES = ['TLb', 'TLb-EI', 'GPb-UC', 'AR1', 'SV-fix', 'DKL-fix', 'NARGP']
CONTROLS = ['SFGP-UC', 'RandomHF']
BUDGET = 30.0


def neural_ei_scores(trajectories, high_fidelity, starts):
    """Score the archived, acquisition-matched NN runs on the primary cost window."""
    regrets = np.sort(high_fidelity - high_fidelity.min())
    ranks = np.ceil(len(regrets) * np.array([0.05, 0.02, 0.01, 0.005])).astype(int)
    thresholds = regrets[ranks - 1]
    scores = {}
    for seed, path in trajectories.groupby('seed'):
        cost = path.budget.to_numpy()
        best = path.regret.to_numpy()
        start = starts.loc[seed]
        if cost[0] > start + 1e-8 or cost[-1] < BUDGET - 1e-8:
            raise ValueError(f'Incomplete cost window for seed {seed}')
        reached = best[:, None] <= thresholds + 1e-12
        first = np.where(reached, cost[:, None], BUDGET).min(axis=0)
        scores[seed] = ((BUDGET - np.clip(first, start, BUDGET)) / (BUDGET - start)).mean()
    return pd.Series(scores)


def comparisons():
    recorded = pd.read_csv(DATA / 'dd2_seed.csv')
    tasks = pd.read_csv(DATA / 'recorded_task_checks.csv').task
    recorded = recorded[recorded.pool.isin(tasks) & recorded.arm.isin(SURROGATES + CONTROLS)]
    neural_ei = pd.read_csv(DATA / 'recorded_nn_ei_regret.csv.gz')
    rng = np.random.default_rng(20261210)
    rows = []
    with np.load(DATA / 'benchmark_objectives.npz') as objectives:
        for task, group in recorded.groupby('pool', sort=True):
            scores = group.pivot(index='seed', columns='arm', values='att_common').sort_index()
            starts = group[group.arm == 'GPb-UC'].set_index('seed').t0_common
            if group.family.iloc[0] == 'molmat':
                paths = neural_ei[neural_ei.task == task]
                scores['TLb-EI'] = neural_ei_scores(paths, objectives[task][:, 1], starts)
            models = [name for name in SURROGATES if name != 'TLb-EI' or 'TLb-EI' in scores]
            scores = scores[models + CONTROLS]
            if list(scores.index) != list(range(42, 82)) or scores.isna().any().any():
                raise ValueError(f'Incomplete paired comparisons for {task}')
            draws = rng.integers(len(scores), size=(20_000, len(scores)))
            references = [*CONTROLS, 'GPb-UC']
            if 'TLb-EI' in models:
                references.append('TLb-EI')
            for model in models:
                for reference in references:
                    if model == reference:
                        continue
                    difference = (scores[model] - scores[reference]).to_numpy()
                    lo, hi = np.quantile(difference[draws].mean(axis=1), [0.025, 0.975])
                    rows.append((task, model, reference, len(scores), scores[model].mean(),
                                 scores[reference].mean(), difference.mean(), lo, hi))
    return pd.DataFrame(rows, columns=['task', 'model', 'reference', 'seeds', 'attainment',
                                      'reference_attainment', 'difference', 'ci_low', 'ci_high'])


if __name__ == '__main__':
    comparisons().to_csv(sys.stdout, index=False, float_format='%.9f')
