# Review log for main_DD.tex

## Round 1 (2026-12-02): three independent reviews, 23 items

Accepted and applied
- HOPV15 advantage is new after rescaling, not "remaining"; none of the three original advantages persisted (2 reviewers).
- Claim 2 counted against both controls: 7 (NN-BLR) and 6 (MFGP, unit cube) of 9 pools; abstract rewritten (2 reviewers).
- Synthetic functions: 3 of 4 changed significantly; dimension effect no longer claimed.
- Kernel paragraph: states what the diagnostic measures, why the standardized MFGP still beats random, and what it does not explain (Polarizability, synthetic).
- Matbench-gap removed as a pool where LF data helped; ExptGap-PBE used instead; JARVIS-gap loss stated as against the HF-only GP only.
- Attainment threshold rule, tie rule, top-ten sets with ties, LF rank of the optimum and objectives added (Methods, Table 1).
- Protocol-level wording for MF vs HF-only; HF-only GP acquisition and prior disclosed as limits.
- Second loss regime (accurate proxy, LF spending not repaid; Park functions).
- Fingerprint HOPV15: one-molecule caveat, random control added to Fig. 2d and Supplementary Table 4.
- Terminal regret on HOPV15 with and without the best molecule.
- "Correctly scaled" and "performed alike" removed; NARGP below random stated; n = 39 noted.
- Novelty statement credits Sabanza-Gil et al.; concentration of gains in the elastic-modulus pools stated.
- Paired table for the two simpler neural corrections (new Supplementary Table); unadjusted CI vs Holm explained.
- Methods: LF acquisition target, NN and BLR settings, priors, provenance of runs, diagnostic definitions.
- Own-window sensitivity: 2 of 236 comparisons (count corrected).

Not applied
- Band-gap target transformation as the cause of JARVIS-gap misranking: not tested, would be speculation.
- HF candidate overlap among the three elastic pools: not computed; the shared HF source is stated.
- Full configurations of the six extra surrogates: to be added to the SI before submission.
- Frozen archive with DOI: needs the author's account.

Open (needs agreement of all three reviewers before running)
- HF-only GP with a dimension-scaled lengthscale prior on the nine molecular and materials pools.

## Round 2 (2026-12-02): 22 items, all text or tables

Experiment vote (HF-only GP with a dimension-scaled prior): 2 against, 1 for. Not run. The limit is stated in the Discussion instead.

Accepted and applied
- "None remained significant" in place of "removed"; Matbench-gap contrast stated.
- Protocol wording throughout; subsection renamed; Park and Branin-Unfav placed in the two loss regimes without causal claims.
- Kernel paragraph: explanation marked as a suggestion; link to selected queries and the role of the prior stated as open.
- LF-policy difference between the two surrogates added to the limits.
- Early regret against the HF-only GP (8 of 9 pools at 15 cost units).
- Standardized MFGP counted against both controls (4 of 9); column added to the supplementary table.
- Final-regret table with standard errors; MFGP value added.
- Matbench-gap with optima removed described with both controls.
- Methods: farthest-point sampling on standardized inputs shared by all arms (520 of 520 initial states identical), PCA followed by standardization, sources of the two band-gap pools, auxiliary network detached, BoTorch version of the prior, "five GPs and two neural corrections".
- Further GP variants: similar means only, no paired tests.

Not applied
- Citation of a preprint of the earlier version: none is public; the repository is cited under Code availability.
- Per-pool number of initial LF points in Table 1: the initial cost range is given in Methods.

## Round 3 (2026-12-02): 10 items, one reviewer with no further recommendations

Applied: COFs reversal stated in Abstract and Results; rank of the best remaining HOPV15 molecule (87th of 239); ExptGap-PBE gain stated for NN-BLR only; count of assumed cost ratios; Matbench-gap as the only pool where the two controls disagree; HF-only controls do not follow the fidelity schedule; provenance of earlier runs (package versions not recorded per run) and softened "nothing but the scaling differed".

## Round 4 (2026-12-02): 8 minor items, one reviewer with no further recommendations

Applied: the public preprint of the earlier version (arXiv:2607.23404) is now cited where the earlier claim is mentioned; remaining "LF data" attributions changed to protocol wording; HOPV15 deficits of the standardized MFGP stated; scope of the loop description limited to multi-fidelity methods; BoTorch prior change limited to the single-fidelity GP.
Not applied: statement that the COF study included random search (source not read in this round; to check before submission); kernel-component sentence proposed by a reviewer (not verified against the library source).

## Round 5 (2026-12-02): two reviewers with no further recommendations, one with 4 minor items

Applied: "significantly" added to three count statements; HOPV15 LF objective and inclusion rule stated.
Left for the authors: whether to cite Fare et al. for HOPV15 controls in the Discussion; whether descriptor preprocessing was refitted for the reduced HOPV15 pool.
Loop closed: no major item in the last two rounds.
