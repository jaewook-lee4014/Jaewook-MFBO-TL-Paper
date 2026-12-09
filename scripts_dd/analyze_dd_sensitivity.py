"""Report the recorded-data and coverage checks used in the DD manuscript."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

DATA = Path(__file__).resolve().parents[1] / 'results_dd'
MODELS = {'TLb': 'NN-BLR', 'GPb-UC': 'MFGP'}
ARMS = [*MODELS, 'SFGP-UC', 'RandomHF']
CONFIRMATION_ARMS = {'GPb-UC': 'MFGP', 'TLcv-f300-EI': 'NN-BLR (300 steps)'}


def recorded_checks():
    primary = pd.read_csv(DATA / 'dd2_seed.csv')
    auc = pd.read_csv(DATA / 'recorded_log_regret.csv.gz')
    rng = np.random.default_rng(20261209)
    rows = []
    with np.load(DATA / 'benchmark_objectives.npz') as targets:
        for task, scores in auc.groupby('task', sort=True):
            low, high = targets[task].T
            decile = low <= np.quantile(low, 0.10)
            rank = 1 + np.sum(low < low[high == high.min()].min())
            attainment = primary[(primary.pool == task) & primary.arm.isin(ARMS)].pivot(
                index='seed', columns='arm', values='att_common').sort_index()
            logreg = scores.pivot(index='seed', columns='arm', values='log_auc').sort_index()
            assert len(attainment) == len(logreg) == 40 and logreg.index.equals(attainment.index)
            weights = rng.integers(0, len(logreg), (20000, len(logreg)))
            row = dict(task=task, lf_rank=rank, spearman_best_lf_decile=spearmanr(low[decile], high[decile]).statistic,
                       random_attainment=attainment['RandomHF'].mean(), hf_attainment=attainment['SFGP-UC'].mean())
            for arm, model in MODELS.items():
                for tag, delta in [('att_minus_random', attainment[arm] - attainment['RandomHF']),
                                   ('logreg_minus_hf', logreg[arm] - logreg['SFGP-UC'])]:
                    vals = delta.to_numpy()
                    lo, hi = np.quantile(vals[weights].mean(axis=1), (0.025, 0.975))
                    row.update({f'{model}_{tag}': vals.mean(), f'{model}_{tag}_lo': lo, f'{model}_{tag}_hi': hi})
            rows.append(row)
    return pd.DataFrame(rows)


def holdout_checks():
    paired = pd.read_csv(DATA / 'structural_hf_only_runs.csv')
    scores = pd.read_csv(DATA / 'confirmation_scores.csv.gz')
    hf_paths = pd.read_csv(DATA / 'structural_hf_only_trajectories.csv.gz')
    hf_at_end = (hf_paths[hf_paths.budget <= 30 + 1e-9].groupby(['task', 'seed']).regret.min()
                 .rename('hf_final').reset_index())
    joined = paired.merge(hf_at_end, on=['task', 'seed'], validate='one_to_one')
    baseline = joined[['task', 'seed', 'hf_only', 'hf_final']].rename(columns={'task': 'pool'})
    scores = scores.merge(baseline, on=['pool', 'seed'], validate='many_to_one')
    scores['excess'] = scores.nauc_logreg - scores.hf_only
    scores['found'] = scores.regret_at_30 <= 1e-12
    scores['hf_found'] = scores.hf_final <= 1e-12
    cof = scores[(scores.pool == 'COFs') & (scores.optimum_group == 'withheld')]
    counts = cof.groupby(['arm','cond']).agg(seeds=('seed','size'), mf_found=('found','sum'),
                                            hf_found=('hf_found','sum'))
    effects = scores[(scores.cond == 'mixed') & scores.arm.isin(CONFIRMATION_ARMS)]
    by_task = effects.groupby(['pool', 'arm', 'optimum_group', 'mask']).excess.mean().groupby(
        ['pool', 'arm', 'optimum_group']).mean().rename('mf_minus_hf').reset_index()
    omit = []
    for excluded in [None, *sorted(by_task.pool.unique())]:
        included = by_task if excluded is None else by_task[by_task.pool != excluded]
        out = included.groupby(['arm','optimum_group']).mf_minus_hf.mean().reset_index()
        out['omitted'] = excluded or 'None'
        omit.append(out)
    return counts, pd.concat(omit, ignore_index=True)


def check_metric_and_rank():
    original = pd.read_csv(DATA / 'dd2_seed.csv')
    regret = pd.read_csv(DATA / 'recorded_log_regret.csv.gz')
    runs = original.merge(regret, left_on=['pool', 'seed', 'arm'], right_on=['task', 'seed', 'arm'],
                          validate='one_to_one')
    means = runs.groupby(['task', 'arm'])[['att_common', 'log_auc']].mean().unstack('arm')
    att = means['att_common'].sub(means['att_common']['SFGP-UC'], axis=0)[list(MODELS)]
    auc = means['log_auc'].sub(means['log_auc']['SFGP-UC'], axis=0)[list(MODELS)]
    print('Original task/model contrasts retaining direction under log-regret scoring:',
          int((att * auc < 0).sum().sum()), 'of', att.size)
    joined = pd.read_csv(DATA / 'structural_hf_only_runs.csv')
    masks = pd.read_csv(DATA / 'candidate_mask_ranks.csv')
    pools = pd.read_csv(DATA / 'dd2_pools.csv').set_index('pool')
    masks['rank_ratio'] = (masks.best_optimum_holdout_rank
                           / masks.task.map(pools.best_lf_rank_among_hf_optima))
    for name, arm in [('mfgp', 'GPb-UC'), ('nn', 'TLb')]:
        change = joined[name + '_holdout'] - joined[name + '_recorded']
        by_mask = joined.assign(change=change).groupby(['task', 'mask']).change.mean().reset_index()
        paired = masks.merge(by_mask, on=['task', 'mask'], validate='one_to_one')
        corr = spearmanr(paired.rank_ratio, paired.change).statistic
        print(f'{name}: descriptive rank-change/regret correlation for {len(paired)} masks = {corr:.3f}')
        effect = (joined[name + '_recorded'] - joined.hf_only).groupby(joined.task).mean()
        original_sign = att.loc[effect.index, arm]
        print('Direction changed with fresh seeds and harmonised LF selection:',
              ', '.join(effect.index[effect * original_sign >= 0]) or 'none')



if __name__ == '__main__':
    print(recorded_checks().round(3).to_string(index=False))
    check_metric_and_rank()
    counts, omit = holdout_checks()
    print('\nCOFs reference optimum withheld, by the budget limit')
    print(counts.to_string())
    print('\nEqual-task MF-minus-HF log-regret area; masks weighted equally within task and subgroup')
    print(omit.round(3).to_string(index=False))
