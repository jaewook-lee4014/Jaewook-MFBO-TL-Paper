"""Paired coverage effects for Figure 3 and fingerprint diagnostics for Figure 5."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

PAPER_RESULTS = Path(__file__).resolve().parents[1] / 'results_dd'
EXPERIMENT = Path('/mnt/data/jaewook_mfbo/MFBO-TL-Paper')
CONFIRMATION = EXPERIMENT / 'experiments/censor_20261203'


def benchmark_targets(task):
    from rdkit import rdBase
    from run_cens import make_bench

    with rdBase.BlockLogs():
        bench, _ = make_bench(task)
    return np.asarray(bench.y_hf)


def reference_group(task, allocation):
    hf = benchmark_targets(task)
    optima = np.flatnonzero(hf == hf.min())
    with np.load(CONFIRMATION / 'lfcache_ward2' / f'{task}.npz') as masks:
        held = {mask: bool(masks[mask + '_mask'][optima[0]]) for mask in set(allocation.values())}
    return held, len(optima)


def interval(groups, rng):
    estimate = np.mean([g.mean() for g in groups])
    draws = np.mean([rng.choice(g, size=(4000, len(g))).mean(axis=1) for g in groups], axis=0)
    low, high = np.quantile(draws, [0.025, 0.975])
    return estimate, low, high


def coverage_effects(allocation):
    runs = pd.read_csv(CONFIRMATION / 'out/conf_epochs_7pools.csv')
    runs['mask'] = runs.seed.astype(str).map(allocation)
    rng = np.random.default_rng(20261209)
    records = []
    for task, task_runs in runs.groupby('pool'):
        withheld, n_optima = reference_group(task, allocation)
        for arm, model in [('GPb-UC', 'MFGP'), ('TLcv-f300-EI', 'NN-BLR (300 steps)')]:
            data = task_runs.loc[task_runs.arm == arm]
            paired = data.pivot(index=['mask', 'seed'], columns='cond', values='nauc_logreg')
            if len(paired) != 40 or paired.isna().any().any() or not data.completed.eq(1).all():
                raise ValueError(f'Incomplete confirmation block for {task} {arm}')
            difference = paired.mixed - paired.clean
            for label, status in [('retained', False), ('withheld', True)]:
                groups = [values.to_numpy() for mask, values in difference.groupby(level='mask')
                          if withheld[mask] == status]
                if len(groups) != 3:
                    raise ValueError(f'Expected three cluster pairs per stratum for {task}')
                estimate, low, high = interval(groups, rng)
                records.append(dict(task=task, model=model, optimum_group=label,
                                    n_seeds=sum(map(len, groups)), n_tied_optima=n_optima,
                                    holdout_minus_recorded=estimate, ci_lo=low, ci_hi=high))
    return pd.DataFrame(records)


def training_effects(allocation):
    measures = ['pool', 'cond', 'arm', 'seed', 'completed', 'nauc_logreg']
    previous = pd.read_csv(CONFIRMATION / 'out/conf_epochs_7pools.csv', usecols=measures)
    extra = pd.read_csv(PAPER_RESULTS / 'outline_500_runs.csv', usecols=measures)
    steps = [30, 100, 300, 500]
    arms = {step: f'TLcv-f{step}-EI' for step in steps}
    frame = pd.concat([previous[previous.arm.isin([*arms.values(), 'GPb-UC'])], extra])
    wide = frame.pivot(index=['pool', 'seed', 'cond'], columns='arm', values='nauc_logreg')
    if wide.shape != (7 * 40 * 2, 5) or wide.isna().any().any() or not frame.completed.eq(1).all():
        raise ValueError('Expected complete paired runs for four training lengths and the MFGP')
    rng = np.random.default_rng(20261209)
    records = []

    def record(task, condition, stratum, step, reference, differences, stratify):
        # For the all-seed contrast, give each group pair equal weight. For the
        # optimum split, average paired seeds as in the original subgroup analysis.
        if stratify:
            groups = [part.to_numpy() for _, part in differences.groupby(
                [allocation[str(seed)] for seed in differences.index])]
            if len(groups) != 6:
                raise ValueError(f'Missing group pair for {task} {condition}')
        else:
            groups = [differences.to_numpy()]
        value, low, high = interval(groups, rng)
        records.append(dict(task=task, condition=condition, optimum_group=stratum,
                            steps=step, reference=reference, n_seeds=len(differences),
                            difference=value, ci_lo=low, ci_hi=high))

    for condition, block in wide.groupby(level='cond'):
        block = block.droplevel('cond')
        task_blocks = list(block.groupby(level='pool'))
        for task, task_block in task_blocks:
            task_block = task_block.droplevel('pool')
            held, _ = reference_group(task, allocation)
            selected = [held[allocation[str(seed)]] for seed in task_block.index]
            for step, arm in arms.items():
                diff = task_block[arm] - task_block['GPb-UC']
                record(task, condition, 'all', step, 'MFGP', diff, True)
                if condition == 'mixed':
                    for group, select in [('withheld', selected), ('retained', np.logical_not(selected))]:
                        record(task, condition, group, step, 'MFGP', diff.loc[select], False)
            record(task, condition, 'all', 500, '300 steps',
                   task_block[arms[500]] - task_block[arms[300]], True)
        # Pair the same seed across tasks before resampling for the seven-task mean.
        across_tasks = block.groupby(level='seed').mean()
        for step, arm in arms.items():
            record('Seven-task mean', condition, 'all', step, 'MFGP',
                   across_tasks[arm] - across_tasks['GPb-UC'], True)
        record('Seven-task mean', condition, 'all', 500, '300 steps',
               across_tasks[arms[500]] - across_tasks[arms[300]], True)
    return pd.DataFrame(records)


def fixed500_runs(allocation):
    """Read the original search trajectories at the common analysis horizon of 30."""
    arm = 'TLcv-f500-EI'
    source = CONFIRMATION / 'results' / arm
    tasks = pd.read_csv(CONFIRMATION / 'out/conf_epochs_7pools.csv', usecols=['pool']).pool.unique()
    records = []
    for task in sorted(tasks):
        target = benchmark_targets(task)
        median = np.median(target - target.min())
        epsilon = max(0.01 * median, 1e-9)
        for seed, mask in sorted(allocation.items(), key=lambda item: int(item[0])):
            for condition, name in [('clean', task), ('mixed', f'{task}@{mask}')]:
                suffix = f'{name}_s{seed}.csv'
                with (source / ('summary_' + suffix)).open() as handle:
                    summary = next(csv.DictReader(handle))
                diagnostics = json.loads(summary['diag_all'])
                if not diagnostics or any(d['tstar'] != 500 for d in diagnostics) or float(summary['fit_failed_at'] or 0):
                    raise ValueError(f'Incomplete 500-step fit in {suffix}')
                trajectory = pd.read_csv(source / ('traj_' + suffix))
                if float(summary['budget_used']) < 30 or not trajectory.budget.is_monotonic_increasing:
                    raise ValueError(f'Incomplete or unordered trajectory in {suffix}')
                within = trajectory[trajectory.budget <= 30.0 + 1e-9]
                cost = np.minimum(within.budget.to_numpy(), 30.0)
                regret = np.minimum.accumulate(within.regret.to_numpy())
                transformed = np.log1p(regret / epsilon) / np.log1p(median / epsilon)
                area = np.diff(np.append(cost, 30.0)) @ transformed / (30.0 - cost[0])
                records.append(dict(pool=task, cond=condition, arm=arm, seed=int(seed),
                                    completed=1, nauc_logreg=area))
    return pd.DataFrame(records).sort_values(['pool', 'cond', 'seed'])


def fingerprint_diagnostics():
    records = []
    for task in ['FreeSolv', 'Polarizability', 'HOPV15']:
        data = pd.read_csv(EXPERIMENT / 'data/stage2' / f'{task.lower()}_fp.csv')
        bits = data.filter(regex=r'^b[0-9]+$').to_numpy(dtype=np.float32)
        intersection = bits @ bits.T
        counts = bits.sum(axis=1)
        similarity = intersection / np.maximum(counts[:, None] + counts[None, :] - intersection, 1)
        np.fill_diagonal(similarity, -1)
        nearest = similarity == similarity.max(axis=1, keepdims=True)
        observed = data.HF.to_numpy()
        predicted = (nearest @ observed) / nearest.sum(axis=1)
        records.append(dict(task=task, n=len(data), spearman_neighbour_hf=spearmanr(predicted, observed).statistic,
                            spearman_lf_hf=spearmanr(data.LF, observed).statistic))
    return pd.DataFrame(records)


if __name__ == '__main__':
    sys.path.insert(0, str(CONFIRMATION))
    allocation = json.loads((CONFIRMATION / 'lfcache_conf/alloc.json').read_text())
    coverage_effects(allocation).to_csv(PAPER_RESULTS / 'outline_coverage_effects.csv', index=False)
    fingerprint_diagnostics().to_csv(PAPER_RESULTS / 'outline_fingerprint_diagnostics.csv', index=False)
    fixed500_runs(allocation).to_csv(PAPER_RESULTS / 'outline_500_runs.csv', index=False)
    training_effects(allocation).to_csv(PAPER_RESULTS / 'outline_training_effects.csv', index=False)
