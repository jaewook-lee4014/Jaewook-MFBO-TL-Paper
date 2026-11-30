# Digital Discovery resubmission: benchmark paper plan (2026-11-30)

Target: Digital Discovery (RSC). Decision (Jaewook, 2026-11-30): reframe as a benchmark paper; the pre-specified comparator is GP-base with unit-cube inputs (BoTorch `SingleTaskMultiFidelityGP`, library priors, inputs min-max scaled over the candidate pool). Post hoc "best GP per pool" appears only as a labelled secondary line.

Canonical result set: `/mnt/data/jaewook_mfbo/MFBO-TL-Paper/experiments/stage1_fairness_20261124/` (`results/`, `out/`). Published TL-base / TL variant / GP rows come from `refig_20260908/figcand2_20260914_exact/explorer_data.json` (the rejected manuscript's Fig. 1 source). All arms: seeds 42-81, budgets 50 (synthetic) and 30 (molecular and materials), attainment as in the rejected manuscript.

## Message (one sentence, draft)

In pool-based multi-fidelity Bayesian optimization of molecules and materials, how the Gaussian-process baseline is configured changed the comparison more than which surrogate family was used, and where the low-fidelity proxy misranked the candidates near the optimum no multi-fidelity surrogate reliably beat search with high-fidelity data alone.

## Claims, evidence and display items

| # | Claim | Evidence (file) | Display |
|---|---|---|---|
| C1 | Scaling the inputs of the same multi-fidelity GP to the unit cube, as the library requires, changed its attainment by −0.22 to +0.16 per pool and removed most of the advantage previously reported for the neural surrogate. | `out/dd_main.csv` (lines "configuration effect", "as published", "primary"); grid `out/s1b_grid.csv` rows p1, d | Fig. 2 |
| C2 | Against the pre-specified comparator, the neural low-fidelity-baseline surrogate (TL-base) differed on two of nine molecular and materials pools (HOPV15 +0.280, COFs −0.014) and on none of the other seven; GPs led on smooth synthetic functions. | `out/dd_main.csv` (primary); `out/cells.csv` | Fig. 3 |
| C3 | On pools whose low-fidelity proxy misranks the region near the optimum, high-fidelity-only search matched or beat every multi-fidelity surrogate on HOPV15-far and JARVIS-MBJ, the HOPV15 advantage depended on a single molecule, and with fingerprint inputs a high-fidelity-only Tanimoto GP beat all multi-fidelity surrogates on HOPV15. | `out/dd_robust.csv`, `out/s2_rep_summary.csv`, `out/s2_fp_summary.csv`, `out/s1b_hfonly.csv` | Fig. 4 |
| C4 | In the controlled grid, the advantage of TL-base over the comparator was confined to conditions with no agreement among the top-ranked candidates (Spearman −0.49 with top-10 agreement, −0.04 with global R²), and other corrected GPs closed it. | `out/s1b_grid.csv` (d, a, b), `out/s2_grid_agree0.csv` | Fig. 5 |
| C5 | Which model supplies the low-fidelity prediction mattered more than how the high-fidelity correction was fitted. | `out/s2_mech_summary.csv`, `out/s2_mech_paired.csv` | SI (or Fig. 5 panel) |
| C6 | Acquisition policy, early-budget metrics and compute did not change the picture. | `out/dd_early.csv`, `out/s1b_acq.csv`, `out/s1b_flops.json` | SI |

Floors in every comparison: SFGP with unit-cube inputs and random HF sampling.

## Pools

13 original pools, plus robustness pools: JARVIS-MBJ (matminer JARVIS-DFT, |gap − 1.4 eV|, TBmBJ vs OptB88vdW, N 3672, R² 0.86, top-10 agreement 0), HOPV15-far (HF optimum removed), Matbench-Gap-far (two zero-gap optima at LF rank ≤ 100 removed), HOPV15 random 80% sub-pools ×5, and fingerprint versions of FreeSolv, Polarizability and HOPV15 (Morgan r2 2048, PCA-pool initial design).

## Order of work

1. Target-journal guide (article type, limits, data policy).
2. Figures 2–5 from the canonical result set; figure manifest.
3. Results → Methods → Discussion → Introduction (literature pool via `verify_candidates.py`) → Abstract and title.
4. SI: all paired tables, robustness pools, fingerprints, mechanism, acquisition, early budget, compute, calibration decision.
5. Claim ledger, lint, reference check, mock review from a clean build.
6. Code and data release matching this manuscript (public repository refresh, archive DOI).

## Open decisions (author)

- D1 Title and emphasis.
- D2 Name of TL-base in the new framing.
- D3 Main-text surrogate set.
- D4 Co-author agreement on the reframing.
- D5 Archive DOI for code and data (needs the author's account).
