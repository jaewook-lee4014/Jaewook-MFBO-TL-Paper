# Digital Discovery figure data

From the repository root, run the following commands with NumPy, pandas, SciPy and Matplotlib installed. The plotting script writes the four main manuscript figures (`fig1` through `fig4`) and Supplementary Information Fig. S1 (`fig5_robustness.pdf`) to `outline_dd_figures/`. The sensitivity script prints the paired metric, rank and discovery checks. Neither command requires the experiment checkout.

```sh
python scripts_dd/make_outline_5figs.py
python scripts_dd/analyze_dd_sensitivity.py
```

The file and column names keep the labels used when the searches were run. In the manuscript a `task` is a benchmark, `recorded` or `clean` is a search on original low-fidelity values, `holdout` or `mixed` is a search with two structural groups replaced by forest predictions, a `mask` is the replaced pair of groups, and `withheld` and `retained` say whether that pair contained the reference optimum's group (the manuscript writes replaced and retained). The integrated normalised log-regret area is called regret in the manuscript.

| File | Contents and provenance |
| --- | --- |
| `benchmark_objectives.npz` | One two-column array per task, in original candidate order. Columns are the low- and high-fidelity objectives on the minimisation scale. `freesolv_h01_lf` and `freesolv_h01_mask` are the actual low-fidelity vector and mask from the confirmation experiment, with Ward groups 0 and 1 withheld. |
| `dd2_pools.csv`, `dd2_seed.csv`, `dd2_paired.csv` | Benchmark metadata, original per-seed attainment and paired contrasts. The overlap count includes all ties at tenth place. For the neural comparison of the first experiment the original arm is `TLb`, the multi-fidelity GP is `GPb-UC` and the single-fidelity GP is `SFGP-UC`. |
| `recorded_log_regret.csv.gz`, `recorded_task_checks.csv` | Alternative scoring of the same 1,200 ten-task trajectories, their final regret at cost 30, and ten-task summary. For the nine primary tasks, neural trajectories were read from the original first-experiment export. JARVIS-MBJ used the corresponding neural runs from the later experiment runner. Each path reproduces the original attainment score on seeds 42 through 81. |
| `gp_surrogate_contrasts.csv`, `recorded_nn_ei_regret.csv.gz` | Table S3. Paired attainment contrasts for the original NN-BLR, five multi-fidelity GPs and the neural control with matched low-fidelity EI. `AR1`, `SV-fix`, `DKL-fix` and `NARGP` denote linear autoregressive, sparse variational, deep-kernel and posterior-mean nonlinear autoregressive GPs. The four additional GPs cover all ten recorded benchmarks. The matched neural archive contains the initial incumbent, its changes and its value at cost 30 for the 360 primary-benchmark `TLb-EI` searches (seeds 42–81) from `stage1_fairness_20261124/results/TLb-EI`. Regenerate the contrasts from the repository root with `python scripts_dd/compare_gp_surrogates.py`. |
| `confirmation_scores.csv.gz` | Integrated normalised log-regret area and final regret at cost 30 for each of seven multi-fidelity model variants, seven tasks, 40 seeds and two conditions. The source is the confirmation search archive. `clean` uses original values and `mixed` replaces both named groups. `TLcv-f{steps}-EI` identifies a fixed-length network, `TLb-EI` the earlier implementation with EI, and `AR1` the autoregressive GP. |
| `candidate_mask_ranks.csv` | Rank of the reference optimum for the original and replacement low-fidelity vectors, best replacement rank among tied high-fidelity optima, mask size and squared correlation for each of 42 realised mask and task combinations. Rank counts candidates with a strictly better objective. |
| `structural_hf_only_runs.csv`, `structural_hf_only_trajectories.csv.gz`, `structural_hf_only_contrasts.csv` | The 280 paired confirmation controls, including their starting candidates, queried candidates, cumulative costs, regret histories and contrasts. |
| `outline_coverage_effects.csv`, `outline_training_effects.csv`, `outline_500_runs.csv`, `outline_fingerprint_diagnostics.csv` | Inputs for the structural-group replacement, neural training-length and supplementary fingerprint comparisons in Fig. 3, 4 and S1. |

For Supplementary Information Fig. S1 (`outline_dd_figures/fig5_robustness.pdf`), all three fingerprint comparisons and the six modified HOPV15 candidate sets (one optimum removal and five subsets) used neural runs from the later runner. The full descriptor-based HOPV15 comparison used the original export. The source selection is implemented in [the recorded-data analysis](../scripts_dd/analyze_dd2.py).

HOPV15 uses 240 of 350 source entries. The molecular and electronic-input filters in [the loader](../reproducibility/snapshot/benchmarks/hopv15.py) reproduce every archived objective pair from [the source CSV mirror](https://deepchemdata.s3-us-west-1.amazonaws.com/datasets/hopv.tar.gz). Of the retained rows, 194 use the optical gap and 46 use the electrochemical gap. The source study describes the original 350 compounds. [Lopez et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5037972/)

## Sources of the benchmark values

`benchmark_objectives.npz` holds objective values derived from the datasets below. The licence column gives what each source showed on 2026-12-10. "Not stated" means that the record carries no licence.

| Benchmark | Values taken from | Licence shown by the source |
| --- | --- | --- |
| COFs, FreeSolv, Polarizability | chem-MFBO, the code and data of Sabanza-Gil et al. ([archive](https://doi.org/10.5281/zenodo.15269205), [repository](https://github.com/atinary-technologies/chem-MFBO)) | Archive CC BY 4.0, repository MIT |
| COFs, upstream | [Gantzler et al.](https://github.com/SimonEnsemble/multi-fidelity-BO-of-COFs-for-Xe-Kr-seps) | Not stated |
| FreeSolv, upstream | [FreeSolv database](https://github.com/MobleyLab/FreeSolv) | CC BY 4.0 |
| Polarizability, upstream | [Alexandria library](https://doi.org/10.5281/zenodo.1004711) | CC BY 4.0 |
| HOPV15 | [HOPV15 dataset](https://doi.org/10.6084/m9.figshare.1610063) of Lopez et al., read from the CSV mirror named above | Not stated in the dataset record |
| Matbench-Gap | matminer datasets `matbench_expt_gap` (Supporting Information of Zhuo et al.) and `matbench_mp_gap` (Materials Project) | Publisher's terms for the Supporting Information, Materials Project terms of use |
| ExptGap-PBE | matminer datasets `expt_gap` (Supporting Information of Zhuo et al.) and `mp_nostruct_20181018` (Materials Project) | As for Matbench-Gap |
| JARVIS-MBJ | matminer dataset `jarvis_dft_3d` (JARVIS-DFT, NIST) | NIST terms of use: work of US Government employees, not subject to copyright in the United States |
| Elastic-CHGNet, Elastic-SevenNet, Elastic-MatterSim | High fidelity from the matminer dataset `matbench_log_gvrh` (Materials Project, de Jong et al.). Low fidelity computed for this study with CHGNet, SevenNet and MatterSim | Materials Project terms of use. Model code: CHGNet modified BSD, SevenNet MIT, MatterSim MIT |

Supplementary Note S1, Tables S1–S3 and Fig. S1 are distributed as [source](../tables_dd/dd_support.tex) and [PDF](../tables_dd/dd_support.pdf). The historical extraction scripts read the original search archive. The files above support figure regeneration and analysis of the saved scores. The full experiment runners and all raw multi-fidelity query logs are outside this snapshot.
