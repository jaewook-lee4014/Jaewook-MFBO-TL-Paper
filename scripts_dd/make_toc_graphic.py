#!/usr/bin/env python3
"""Draw the table of contents graphic (8 cm x 4 cm) from the contrast tables in results_dd/ (run analyze_suite.py first).

The graphic shows the searches that were compared, the two sets of low-fidelity values they were run on and the
outcome of each. Every count and direction on it is read from results_dd/ and the script stops if one of them changes.
Writes outline_dd_figures/toc_graphic.pdf, .png and .tif (600 dpi, RGB).
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Circle, Rectangle
from PIL import Image

REPO = Path(__file__).resolve().parents[1]
DATA, OUT = REPO / 'results_dd', REPO / 'outline_dd_figures'
INK, SOFT, RULE = '#203542', '#5A6C78', '#A5B1B7'
LOW, LOW_EDGE, HIGH = '#C3D3E2', '#8FA8C0', '#3E658C'   # low- and high-fidelity evaluations
OCHRE, STAR = '#C68422', '#9E1F14'             # random-forest predictions, reference optimum
GOOD, BAD, FLAT = '#0F4A96', '#C8312F', '#5F6F7A'
NN, GP, GP_ONLY, RANDOM = 'TLb-EI-HFEI', 'GPb-UC-HFEI', 'SFGP-UC', 'RandomHF'
NN2, GP2 = 'TLcv-f300-HFEI', 'GPb-UC-HFEI'
W, H = 8.0 / 2.54 * 72, 4.0 / 2.54 * 72        # points
LIFT = 1.0                                     # the drawing sits this far above its coordinates, for equal top and bottom margins
plt.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'ps.fonttype': 42})


def facts():
    """Counts and directions shown on the graphic."""
    pools = pd.read_csv(DATA / 'suite_benchmarks.csv').set_index('task')
    first = pd.read_csv(DATA / 'suite_first.csv')
    first = first[first.metric == 'attainment']
    second = pd.read_csv(DATA / 'suite_second.csv')

    def ahead_of_both(arm, task):
        rows = first[(first.a == arm) & (first.task == task)].set_index('b')
        return rows.loc[GP_ONLY, 'lo'] > 0 and rows.loc[RANDOM, 'lo'] > 0

    out = {'seeds': int(first[(first.a == NN) & (first.b == GP_ONLY)].n.iloc[0])}
    for key, tasks in [('overlap', pools.index[pools.top10_overlap_ties > 0]), ('none', pools.index[pools.top10_overlap_ties == 0])]:
        out[key] = (int(sum(ahead_of_both(arm, t) for arm in (NN, GP) for t in tasks)), 2 * len(tasks), len(tasks))
    mean = second[(second.task == 'Seven-benchmark mean') & (second.b == GP_ONLY) & (second.a_cond == 'mixed') & second.a.isin([NN2, GP2])]
    kept, replaced = mean[mean.optimum_group == 'retained'], mean[mean.optimum_group == 'withheld']
    assert len(kept) == len(replaced) == 2 and (kept.hi < 0).all() and (replaced.lo > 0).all(), mean
    out['benchmarks'] = (len(pools), second.task.nunique() - 1)
    assert out['overlap'][2] + out['none'][2] == out['benchmarks'][0]
    return out


def draw(path_stem):
    f = facts()
    fig = plt.figure(figsize=(W / 72, H / 72), dpi=600)     # text is measured at this resolution, so that the gaps in run() are exact
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(-LIFT, H - LIFT); ax.axis('off')

    def text(x, y, s, size=5.6, color=INK, weight='normal', ha='left'):
        return ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va='center_baseline')

    def run(x, y, parts, gaps):
        """Texts of different weight or colour on one line, each followed by its gap; returns the right edge."""
        renderer = fig.canvas.get_renderer()
        for (s, kw), gap in zip(parts, gaps):
            t = text(x, y, s, **kw)
            x = ax.transData.inverted().transform_bbox(t.get_window_extent(renderer)).x1 + gap
        return x

    # ---- searches compared at equal cost ----
    bar_x, bar_w, bar_h = 3.0, 34.5, 7.0
    for y, halves in [(105.2, [(LOW, 'low', INK), (HIGH, 'high', 'white')]), (95.6, [(HIGH, 'high', 'white')])]:
        w = bar_w / len(halves)
        for i, (fill, label, ink) in enumerate(halves):
            ax.add_patch(Rectangle((bar_x + i * w, y - bar_h / 2), w, bar_h, facecolor=fill, edgecolor='none'))
            text(bar_x + (i + 0.5) * w, y, label, size=5.0, color=ink, ha='center')
    ends = [run(42.5, 105.2, [('MFBO', dict(size=6.3, weight='bold')), ('with neural (NN-BLR) · GP (MFGP) ·', {}), ('4 additional GPs', dict(color=SOFT))], [3.0, 2.0, 0]),
            run(42.5, 95.6, [('Controls', dict(size=6.3, weight='bold')), ('high-fidelity-only GP · random high-fidelity sampling', {})], [3.0, 0])]
    assert max(ends) < W - 3, ends
    text(bar_x, 87.2, f'equal cost · {f["seeds"]} paired seeds · {f["benchmarks"][0]} benchmarks of molecules and materials', size=5.5, color=SOFT)
    split = 98.5                                             # x of the rule between the two experiments
    ax.plot([3, W - 3], [82.6, 82.6], color=RULE, lw=0.4)
    ax.plot([split, split], [3, 79.4], color=RULE, lw=0.4)

    # ---- the two experiments ----
    def panel(x0, x1, title, sub, labels, shared, outcomes, footer, glyph):
        w = x1 - x0
        text(x0, 76.6, title, size=6.3, weight='bold')
        for k, t in enumerate(sub):
            text(x0, 69.6 - 6.2 * k, t, size=5.5, color=SOFT)
        for k in range(2):
            cx = x0 + w * (0.25 + 0.5 * k)
            glyph(cx, 52.4, k)
            for j, t in enumerate(labels[k]):
                text(cx, 41.6 - 6.1 * j, t, size=5.5, ha='center')
            text(cx, 19.6, outcomes[k][0], size=8.0, weight='bold', color=outcomes[k][1], ha='center')
        text(x0 + w / 2, 28.4, shared, size=5.5, color=SOFT, ha='center')
        for k, t in enumerate(footer):
            text(x0 + w / 2, 11.4 - 5.9 * k, t, size=5.5, color=SOFT, ha='center')

    def venn(cx, cy, k):
        d = (4.3, 8.6)[k]
        ax.add_patch(Circle((cx - d, cy), 7.4, facecolor=LOW, edgecolor=LOW_EDGE, lw=0.4))
        ax.add_patch(Circle((cx + d, cy), 7.4, facecolor=HIGH, edgecolor='none', alpha=0.78))

    def hatched(left, bottom, w, h):
        box = Rectangle((left, bottom), w, h, facecolor='white', edgecolor=OCHRE, lw=0.5)
        ax.add_patch(box)
        for s in range(-4, 5):
            line, = ax.plot([left + w / 2 + s * 3.2 - h / 2, left + w / 2 + s * 3.2 + h / 2], [bottom, bottom + h], color=OCHRE, lw=0.5)
            line.set_clip_path(box)

    def groups(cx, cy, k):
        w, h, gap, mid = 10.4, 10.4, 1.6, 9.0
        x = cx - (4 * w + 2 * gap + mid) / 2
        lefts = [x, x + w + gap, x + 2 * w + gap + mid, x + 3 * w + 2 * gap + mid]
        for i, left in enumerate(lefts):
            if i < 2:
                ax.add_patch(Rectangle((left, cy - h / 2), w, h, facecolor=LOW, edgecolor=LOW_EDGE, lw=0.4))
            else:
                hatched(left, cy - h / 2, w, h)
            if i == 1 + k:
                ax.plot([left + w / 2], [cy - 0.2], marker='*', ms=7.4, color=STAR, mec='white', mew=0.4, zorder=5)
        ax.annotate('', xy=(lefts[2] - 1.2, cy), xytext=(lefts[1] + w + 1.2, cy),
                    arrowprops=dict(arrowstyle='-|>,head_length=0.28,head_width=0.16', color=SOFT, lw=0.6, shrinkA=0, shrinkB=0, mutation_scale=7))

    o, n = f['overlap'], f['none']
    panel(3.0, split - 3.5, 'Original values', ['low- and high-fidelity', 'top-ten lists'],
          [['lists overlap', f'{o[2]} benchmarks'], ['no overlap', f'{n[2]} benchmarks']], 'each with NN-BLR and MFGP',
          [(f'{o[0]} of {o[1]}', GOOD), (f'{n[0]} of {n[1]}', FLAT)],
          ['MFBO found top candidates', 'earlier than both controls'], venn)
    x1 = split + 3.5
    panel(x1, W - 3.0, 'Structural groups replaced', ['low-fidelity values of 2 of 4 groups', '     predicted by a random forest'],
          [["optimum's group", 'retained'], ["optimum's group", 'replaced']], 'MFBO regret (NN-BLR, MFGP)',
          [('lower', GOOD), ('higher', BAD)],
          ['than the high-fidelity-only GP', f'mean of {f["benchmarks"][1]} benchmarks'], groups)
    hatched(x1, 63.4 - 2.6, 7.0, 5.2)

    # every label must lie inside the graphic and clear of every other label
    renderer = fig.canvas.get_renderer()
    boxes = [(t.get_text(), ax.transData.inverted().transform_bbox(t.get_window_extent(renderer))) for t in ax.texts]
    for label, box in boxes:
        assert box.x0 > 2 and box.x1 < W - 2 and box.y0 > 2 - LIFT and box.y1 < H - 2 - LIFT, (label, box)
    for k, (a, box_a) in enumerate(boxes):
        for b, box_b in boxes[k + 1:]:
            apart = box_a.x1 < box_b.x0 or box_b.x1 < box_a.x0 or box_a.y1 - 1.2 < box_b.y0 or box_b.y1 - 1.2 < box_a.y0
            inside_bar = a in ('low', 'high') or b in ('low', 'high')
            assert apart or inside_bar, (a, b)

    path_stem = Path(path_stem)
    fig.savefig(path_stem.with_suffix('.pdf'))
    fig.savefig(path_stem.with_suffix('.png'), dpi=600, facecolor='white')
    plt.close(fig)
    image = Image.open(path_stem.with_suffix('.png')).convert('RGB')
    image.save(path_stem.with_suffix('.png'), dpi=(600, 600), optimize=True)
    image.save(path_stem.with_suffix('.tif'), dpi=(600, 600), compression='tiff_lzw')
    return f


if __name__ == '__main__':
    print(draw(OUT / 'toc_graphic'))
