# Digital Discovery figure data

From the repository root, run the following commands with NumPy, pandas, SciPy and Matplotlib installed. The first command recomputes every paired contrast quoted in the manuscript from the per-seed scores. The next two write the five main figures (`fig_structural_replacement.pdf` and `fig1` through `fig4`), Supplementary Information Fig. S1 (`fig5_robustness.pdf`) and Figs S2 to S5 (`figS2` through `figS5`) to `outline_dd_figures/`. The last writes the bodies of Tables S1 to S7 to `tables_dd/generated/`. None of these commands requires the experiment checkout. The tables and figures in the repository were produced with Python 3.12.3, NumPy 2.0.2, pandas 2.3.3, SciPy 1.13.1 and Matplotlib 3.11.0. With another SciPy version the Wilcoxon p-values in `suite_first.csv` can differ by up to about 0.01 (0.02 after Holm adjustment), whereas the differences, intervals and counts are unchanged.

```sh
python scripts_dd/analyze_suite.py
python scripts_dd/make_outline_5figs.py
python scripts_dd/make_si_figs.py
python scripts_dd/make_suite_tables.py
```

`python scripts_dd/make_toc_graphic.py` draws the table of contents graphic from `suite_benchmarks.csv` and `suite_first.csv`. It writes `outline_dd_figures/toc_graphic.pdf`, `.png` and `.tif` (8 cm × 4 cm, the image files at 600 dpi), needs Pillow in addition, and counts each benchmark–surrogate pair ahead only when both baseline contrasts have a positive lower interval bound.

`scripts_dd/extract_suite_scores.py` produced `suite_scores.csv.gz` and `freesolv_replaced_lf.csv.gz` from the raw query logs. It needs the experiment checkout (set `MFBO_EXPERIMENTS` to its path) and is kept for provenance.

The file and column names keep the labels used when the searches were run. In the manuscript a `task` is a benchmark, `clean` is a search on original low-fidelity values, `mixed` is a search with two structural groups replaced by forest predictions, a `mask` is the replaced pair of groups, and `withheld` and `retained` say whether that pair contained the reference optimum's group (the manuscript writes replaced and retained). The integrated normalised log-regret area is called regret in the manuscript. FreeSolv is searched for the lowest experimental hydration free energy (optimum −25.47 kcal mol⁻¹) in every file.

Arm labels: `SFGP-UC` single-fidelity Bayesian optimisation (SFBO in the manuscript), a GP with expected improvement (EI), `SFGP-MES` the same GP with max-value entropy search, `RandomHF` random high-fidelity sampling, `GPb-UC` the multi-fidelity GP with EI at low fidelity and greedy acquisition (the lowest predicted mean) at high fidelity, `GPb-UC-HFEI` the same GP with EI at both fidelities (main text). For NN-BLR in the first experiment, `TLb`, `TLb-EI`, `TLb-HFEI` and `TLb-EI-HFEI` use greedy acquisition or EI at low and high fidelity (greedy/greedy, EI/greedy, greedy/EI and EI/EI, the last being the main text). In the second experiment `TLcv-f{steps}-EI` and `TLcv-f{steps}-HFEI` are the fixed-length networks with greedy acquisition or EI at high fidelity. `AR1`, `SV-fix`, `DKL-fix` and `NARGP` are the linear autoregressive, sparse variational, deep-kernel and nonlinear autoregressive GPs of Table S3. `MFGP-MFMES` and `MFGP-MFEI` use the multi-fidelity acquisition functions MF-MES and MF-EI, which select the fidelity of each evaluation. `Tani-AR1`, `Tani-ICM` and `SFGP-Tani` are the fingerprint GPs of Fig. S1 (task `FreeSolv-FPi` for FreeSolv).

| File | Contents and provenance |
| --- | --- |
| `benchmark_objectives.npz` | One two-column array per task, in original candidate order. Columns are the low- and high-fidelity objectives on the minimisation scale. `freesolv_groups` holds the Ward group of each FreeSolv molecule. `freesolv_h03_lf` and `freesolv_h03_mask` are the low-fidelity vector and mask of the second experiment with groups 0 and 3 replaced (Fig. 3b). |
| `cofs_structural_groups.csv.gz` | The 14 COFs structural descriptors (from `chem-MFBO`, Sabanza-Gil et al.), Ward fine cluster, structural group (0–3), original Henry's-law and grand canonical Monte Carlo Xe/Kr selectivities, and the replaced low-fidelity selectivity vector for each of the six group pairs (`h01`–`h23`), used in Fig. 1. |
| `freesolv_replaced_lf.csv.gz` | The FreeSolv low-fidelity vector for each of the six replaced pairs. |
| `suite_scores.csv.gz` | One row per search: experiment (`first`, seeds 42–81; `second`, seeds 122–161; `rho`, the cost-ratio sweep), task, condition, mask, optimum group, cost ratio, arm, seed, start of the cost window, attainment, regret, regret at cost 30 and the numbers of low- and high-fidelity evaluations. Scores for the eight benchmarks archived earlier reproduce `dd2_seed.csv` and `recorded_log_regret.csv.gz`. |
| `suite_first.csv`, `suite_second.csv`, `suite_rho.csv` | Paired contrasts with bootstrap intervals for the first experiment (with Wilcoxon and Holm-adjusted p values), the second experiment (by optimum group, including the seven-benchmark mean) and the cost-ratio sweep. Written by `analyze_suite.py`. |
| `suite_benchmarks.csv` | Agreement measures of each benchmark: size, cost ratio, R², Spearman correlation, top-ten overlap, local Spearman correlation and the low-fidelity rank of the optimum. |
| `candidate_mask_ranks.csv` | Rank of the reference optimum for the original and replacement low-fidelity vectors, best replacement rank among tied high-fidelity optima, mask size and squared correlation for each of 42 realised mask and task combinations. Rank is one plus the number of candidates with a strictly better objective. |
| `structural_hf_only_runs.csv`, `structural_hf_only_trajectories.csv.gz` | The 280 paired SFBO searches of the second experiment, with their initial candidates, queried candidates, cumulative costs and regret histories. |
| `dd2_pools.csv`, `dd2_seed.csv`, `dd2_paired.csv`, `dd2_means.csv`, `recorded_log_regret.csv.gz`, `s1b_acq.csv`, `dd2_kernel_diag.csv`, `dd2_kernel_diag_pool.csv` | Earlier per-seed exports for the nine benchmarks other than FreeSolv, with high-fidelity evaluations selected by greedy acquisition. They supply the prior and input-scaling checks of the Methods and the HOPV15 candidate-set check of Fig. S1c. |
| `outline_fingerprint_diagnostics.csv` | Spearman correlations of Fig. S1b. |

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

Supplementary Note S1, Tables S1–S7 and Figs S1–S5 are distributed as [source](../tables_dd/dd_support.tex) and [PDF](../tables_dd/dd_support.pdf). The historical extraction scripts read the original search archive. The files above support figure regeneration and analysis of the saved scores. The full experiment runners and all raw multi-fidelity query logs are outside this snapshot.
