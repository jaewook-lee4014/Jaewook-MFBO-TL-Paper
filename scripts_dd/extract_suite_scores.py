#!/usr/bin/env python
"""Score every search used in the manuscript from its query log and write results_dd/suite_scores.csv.gz.

This is an extraction script. It needs the experiment checkout (query logs named picks_<benchmark>_s<seed>.csv),
whose location is given by the environment variable MFBO_EXPERIMENTS. Everything downstream
(analyze_suite.py and the figure scripts) reads only results_dd/.

Each row is one search. Columns
  experiment  first (seeds 42-81), second (seeds 122-161) or rho (cost-ratio sweep, seeds 122-161)
  task        benchmark; FreeSolv is searched for the lowest experimental hydration free energy
  cond        clean (original low-fidelity values) or mixed (two structural groups replaced)
  mask        replaced pair of groups assigned to the seed (second experiment and sweep only)
  optimum_group  withheld if the pair contains the reference optimum's group, else retained
  rho         cost ratio of the search (0 for the high-fidelity-only controls of the sweep)
  arm         label of the search as run (see results_dd/README.md)
  window_start  cost at which the scoring window opens
  attainment, log_regret_area, regret_at_30, n_lf, n_hf   scores over the common cost window up to 30 units
"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import os
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / 'results_dd'
EXP = Path(os.environ.get('MFBO_EXPERIMENTS', '/mnt/data/jaewook_mfbo/MFBO-TL-Paper/experiments'))
ROOTS = [EXP / d for d in ('full_suite_20261210', 'defense_20261210', 'rho_sweep_20261210',
                           'censor_20261203', 'stage1_fairness_20261124')]
BUDGET = 30.0
START = {'COFs': 3.495, 'FreeSolv': 4.5, 'Polarizability': 3.336, 'HOPV15': 3.5, 'Matbench-Gap': 3.0,
         'ExptGap-PBE': 3.0, 'JARVIS-MBJ': 3.0, 'Elastic-CHGNet': 3.0, 'Elastic-SevenNet': 3.0,
         'Elastic-MatterSim': 3.0}
BASE_RHO = {'COFs': 0.065, 'FreeSolv': 0.10, 'Polarizability': 0.167, 'HOPV15': 0.10, 'Matbench-Gap': 0.05,
            'ExptGap-PBE': 0.05, 'JARVIS-MBJ': 0.05, 'Elastic-CHGNet': 0.05, 'Elastic-SevenNet': 0.05,
            'Elastic-MatterSim': 0.05}
TASKS10 = list(START)
TASKS7 = ['COFs', 'FreeSolv', 'Polarizability', 'HOPV15', 'Matbench-Gap', 'JARVIS-MBJ', 'Elastic-MatterSim']
EXTRA3 = ['Elastic-CHGNet', 'Elastic-SevenNet', 'ExptGap-PBE']
SEEDS1, SEEDS2 = range(42, 82), range(122, 162)
RHO_TAGS = {'r005': 0.05, 'r007': 0.07, 'r010': 0.10, 'r011': 0.11, 'r012': 0.12,
            'r017': 0.17, 'r020': 0.20, 'r025': 0.25, 'r033': 0.33, 'r050': 0.50}
FIRST_ARMS = ['SFGP-UC', 'RandomHF', 'SFGP-MES', 'GPb-UC', 'GPb-UC-HFEI', 'TLb', 'TLb-EI', 'TLb-HFEI',
              'TLb-EI-HFEI', 'AR1', 'SV-fix', 'DKL-fix', 'NARGP']
SECOND_ARMS = ['GPb-UC', 'GPb-UC-HFEI', 'AR1', 'MFGP-MFMES', 'MFGP-MFEI',
               *[f'TLcv-f{n}-{rule}' for n in (30, 100, 300, 500) for rule in ('EI', 'HFEI')]]
ALLOC = {int(k): v for k, v in json.load(open(EXP / 'censor_20261203/lfcache_conf/alloc.json')).items()}
OBJ = {}


def run_name(task):
    """Name of the benchmark in the query logs."""
    return {'FreeSolv': 'FreeSolv-min', 'FreeSolv-FPi': 'FreeSolv-min-FPi'}.get(task, task)


def locate(name, arm, seed):
    for root in ROOTS:
        for folder in ([arm, 'TLb-ref'] if arm == 'TLb' else [arm]):
            path = root / 'results' / folder / f'picks_{name}_s{seed}.csv'
            if path.exists():
                return path
    return None


def score(job):
    key, task, path, start = job
    high = OBJ[task]
    regret_all = high - high.min()
    ordered = np.sort(regret_all)
    thresholds = ordered[np.ceil(len(ordered) * np.array([0.05, 0.02, 0.01, 0.005])).astype(int) - 1]
    median = float(np.median(ordered))
    eps = max(0.01 * median, 1e-9)
    log = pd.read_csv(path)
    best, steps, n_lf, n_hf = np.inf, {}, 0, 0
    for fid, idx, cost in zip(log.fid.astype(str), log.idx.astype(int), log.budget.astype(float)):
        is_hf = fid in ('H0', 'H')
        if is_hf:
            best = min(best, float(regret_all[idx]))
        if cost <= BUDGET + 1e-9:
            n_hf += is_hf
            n_lf += not is_hf
        steps[round(cost, 8)] = best
    costs = np.array(sorted(steps))
    values = np.array([steps[c] for c in costs])
    if costs[0] > start + 1e-6 or costs[-1] < BUDGET - 0.26:
        raise ValueError(f'{path}: cost window {costs[0]}..{costs[-1]} does not cover {start}..{BUDGET}')

    def at(t):
        return float(values[max(0, np.searchsorted(costs, t + 1e-9, side='right') - 1)])

    knots = sorted({start, BUDGET, *[float(c) for c in costs if start < c < BUDGET]})
    width = np.diff(knots)
    held = np.array([at(t) for t in knots[:-1]])
    area = float(np.log1p(held / eps) / math.log1p(median / eps) @ width / (BUDGET - start))
    attained = float(np.mean([(held <= t + 1e-12) @ width / (BUDGET - start) for t in thresholds]))
    return key, dict(attainment=attained, log_regret_area=area, regret_at_30=at(BUDGET), n_lf=n_lf, n_hf=n_hf)


def main():
    with np.load(DATA / 'benchmark_objectives.npz') as stored:
        for task in TASKS10:
            OBJ[task] = stored[task][:, 1].astype(float)
    OBJ['FreeSolv-FPi'] = OBJ['FreeSolv']
    optimum_group = {}
    for task in TASKS7:
        cache = (EXP / 'defense_20261210/FreeSolv_min_ward2.npz' if task == 'FreeSolv'
                 else EXP / f'censor_20261203/lfcache_ward2/{task}.npz')
        with np.load(cache) as groups:
            reference = int(OBJ[task].argmin())
            optimum_group[task] = {m: 'withheld' if groups[m + '_mask'][reference] else 'retained'
                                   for m in sorted(set(ALLOC.values()))}

    jobs, meta, missing = [], {}, []

    def add(experiment, task, cond, arm, seed, name, rho=None, start=None):
        path = locate(name, arm, seed)
        key = (experiment, task, cond, arm, seed, rho if rho is not None else BASE_RHO[task.replace('-FPi', '')])
        if path is None:
            missing.append(key)
            return
        mask = ALLOC[seed] if experiment != 'first' else ''
        meta[key] = dict(mask=mask, optimum_group=optimum_group[task][mask] if mask else '')
        start = start or START[task.replace('-FPi', '')]
        meta[key]['window_start'] = start
        jobs.append((key, task, str(path), start))

    archived = [t for t in TASKS10 if t not in ('FreeSolv', 'JARVIS-MBJ')]
    for task in TASKS10:
        for seed in SEEDS1:
            for arm in FIRST_ARMS:
                if (arm == 'TLb' and task in archived) or (arm == 'TLb-EI' and task == 'JARVIS-MBJ'):
                    continue
                add('first', task, 'clean', arm, seed, run_name(task))
            if task in EXTRA3:
                for arm in ('MFGP-MFMES', 'MFGP-MFEI'):
                    add('first', task, 'clean', arm, seed, task)
    for seed in SEEDS1:
        for arm in ('TLb', 'Tani-AR1', 'Tani-ICM', 'SFGP-Tani', 'RandomHF'):
            add('first', 'FreeSolv-FPi', 'clean', arm, seed, 'FreeSolv-min-FPi')
    for task in TASKS7:
        for seed in SEEDS2:
            for arm in ('SFGP-UC', 'SFGP-MES', 'RandomHF'):
                if arm == 'RandomHF' and task not in ('COFs', 'FreeSolv', 'Polarizability'):
                    continue
                add('second', task, 'clean', arm, seed, run_name(task))
            for arm in SECOND_ARMS:
                add('second', task, 'clean', arm, seed, run_name(task))
                add('second', task, 'mixed', arm, seed, f'{run_name(task)}@{ALLOC[seed]}')
    # The sweep is scored from the largest initial cost over the ten ratios, with controls rescored on that window.
    for task in ('COFs', 'FreeSolv', 'Polarizability'):
        firsts = [pd.read_csv(locate(f'{run_name(task)}@{tag}', 'GPb-UC', 122), nrows=1).budget.iloc[0] for tag in RHO_TAGS]
        start = round(max(firsts), 6)
        for seed in SEEDS2:
            for arm in ('SFGP-UC', 'RandomHF'):
                add('rho', task, 'clean', arm, seed, run_name(task), rho=0.0, start=start)
            for tag, rho in RHO_TAGS.items():
                for arm in ('GPb-UC', 'TLcv-f300-EI'):
                    add('rho', task, 'clean', arm, seed, f'{run_name(task)}@{tag}', rho=rho, start=start)
    if missing:
        raise FileNotFoundError(f'{len(missing)} query logs missing, e.g. {missing[:5]}')

    with mp.Pool(min(24, os.cpu_count() or 1), initializer=OBJ.update, initargs=(OBJ,)) as pool:
        scored = dict(pool.map(score, jobs, chunksize=64))
    rows = [dict(zip(('experiment', 'task', 'cond', 'arm', 'seed', 'rho'), key), **meta[key], **scored[key])
            for key in scored]

    # NN-BLR with the lowest-mean rule on the eight benchmarks whose searches come from the original export.
    seeds = pd.read_csv(DATA / 'dd2_seed.csv')
    areas = pd.read_csv(DATA / 'recorded_log_regret.csv.gz')
    old = seeds[(seeds.arm == 'TLb') & seeds.pool.isin(archived)].merge(
        areas[areas.arm == 'TLb'], left_on=['pool', 'seed'], right_on=['task', 'seed'], validate='one_to_one')
    assert len(old) == 40 * len(archived)
    rows += [dict(experiment='first', task=r.pool, cond='clean', arm='TLb', seed=int(r.seed), rho=BASE_RHO[r.pool],
                  mask='', optimum_group='', window_start=START[r.pool], attainment=r.att_common, log_regret_area=r.log_auc,
                  regret_at_30=r.regret_at_30, n_lf=np.nan, n_hf=np.nan) for r in old.itertuples()]

    table = pd.DataFrame(rows).sort_values(['experiment', 'task', 'cond', 'rho', 'arm', 'seed'])
    cols = ['experiment', 'task', 'cond', 'mask', 'optimum_group', 'rho', 'arm', 'seed', 'window_start',
            'attainment', 'log_regret_area', 'regret_at_30', 'n_lf', 'n_hf']
    table[cols].to_csv(DATA / 'suite_scores.csv.gz', index=False, float_format='%.9g')
    print(table.groupby(['experiment', 'cond']).size().to_string())
    print(f'{len(table)} searches written')


if __name__ == '__main__':
    main()
