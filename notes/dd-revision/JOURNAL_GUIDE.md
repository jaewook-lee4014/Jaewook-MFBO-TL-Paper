# Digital Discovery author guide (checked 2026-11-30)

rsc.org pages returned HTTP 403 to automated fetches. Items marked [S] are search-engine summaries of the official page, not verbatim; confirm them in a browser at https://www.rsc.org/publishing/publish-with-us/publish-a-journal-article/digital-discovery before submission.

## Article type and format
- Full paper fits a benchmark study; no page limit, length must suit content [S]. Communications are short and high-novelty [S].
- Abstract: one paragraph; word limit not confirmed.
- Table of contents entry (needed at revision): graphic up to 8 cm x 4 cm, text 1-2 sentences, at most 250 characters, not repeating title or abstract [S].
- Figure and table limits: not found.
- RSC LaTeX article template (Overleaf "Royal Society of Chemistry article template"): rsc.bst, superscript numbered references under "Notes and references"; sections Conclusions, Author contributions, Conflicts of interest, Data availability, Acknowledgements. Template use optional [S].
- ESI is peer reviewed and published as supplied; references cited only in the ESI go in a separate ESI list [S].
- Comparable Digital Discovery papers run 11-15 printed pages (e.g. 10.1039/D5DD00066A, 10.1039/D5DD00256G, 10.1039/D6DD00527F, 10.1039/D3DD00177F).

## Data and code
- A data reviewer assesses code and data in addition to the standard reviewers (blogs.rsc.org/dd/data-reviewer, 2021; still recruiting in the October 2026 newsletter).
- Code and data must be accessible to referees during review, in community or general repositories; a Data Availability Statement is required at submission; dataset URLs in full; software citation with DOI encouraged [S]. A mandatory archive DOI was not found, but a frozen release with a DOI is the safe route.

## Review and submission
- Transparent peer review is an RSC-wide opt-in option [S]; Digital Discovery's anonymity model not confirmed.
- Cover letter: state the importance; preferred and non-preferred referees go in the submission system; disclose the earlier rejection and why the paper fits Digital Discovery [S].

## Format of published articles (checked 2026-12-10)

rsc.org still refused automated fetches on 2026-12-10, so the items above remain unconfirmed. The counts below come from the full-text XML of 145 Digital Discovery research articles (2022 to 2026) in PubMed Central. They describe what the journal prints, not what the author guide requires.

- Section order: a separate Methods-type section comes before Results in 81 articles, after Results in 23 and is absent in 32. The most common order is Introduction, Methods, Results (often "Results and discussion"), Conclusions. A Conclusions section is present in 92%.
- Subsection headings are topical noun phrases (median four words). Sentence-style headings appear in 8%.
- Abstract: one paragraph, median 174 words. Fifteen of 145 exceed 250 words. No article prints keywords.
- Figures are cited as "Fig. 1" in running text and captions in all 91 recent articles checked.
- Supplementary material is called "Supplementary Information (SI)" in 62 of 96 recent articles, "ESI" in six and "Supporting Information" in three. Items are cited as "Fig. S1" and "Table S1".
- The data statement is headed "Data availability" in 134 articles and "Data and code availability" in seven. Statements usually give a GitHub address and a Zenodo DOI.
- Reference lists give all authors, abbreviated journal names and, in about half of the articles, the article title.
- Medians per article: six figures, one table, 59 references, 6,231 words of body text and 852 words of Introduction.

## Applied to 원고_dd.tex on 2026-12-10

- Order changed to Introduction, Methods, Results, Discussion, Conclusions, following Borg et al., Digital Discovery 2, 327 (2023), a benchmark study in this journal with separate Discussion and Conclusions.
- Topical subsection headings, "Fig." in text and captions, "Supplementary Information (SI)" with "Fig. S1" and "Table S1", heading "Data availability", abstract of 250 words.
- The benchmark table moved from the SI to the main text as Table 1 (objective, high- and low-fidelity source, size, cost ratio, evaluation counts). The SI now holds Note S1, Tables S1–S3 and Fig. S1. Table S3 compares the alternative GP surrogates on the ten benchmarks.
- Fig. 3 showed the comparison with the high-fidelity-only GP in panels a and b and the regret increase in panels c and d. It was redrawn on 2026-12-11 (see below).
- Decided on 2026-12-10: before submission, archive the data and plotting scripts at Zenodo and give the DOI in Data availability. The statement keeps the GitHub links until the DOI exists. Open before the deposit: the licence of the archive and whether the experiment runners are included. The source licences were read on 2026-12-10 and are listed in `results_dd/README.md`. Two sources state none (the COFs repository of Gantzler et al. and the HOPV15 dataset record), the experimental band gaps come from a publisher's Supporting Information, and the Materials Project terms page could not be read automatically.
- Reference list rewritten in the journal's printed style: all authors, abbreviated journal names, bold year, italic volume, page range or article number, with article titles kept. Every entry was compared with the publisher's record (Crossref, PMLR, NeurIPS, JMLR, arXiv or DataCite). `references_dd.bib` holds the same entries for a later template conversion (50 since the three references for the fidelity-selecting acquisition functions were added to the Methods). Typeset with rsc.bst it reproduces the list except for the preprints, the RDKit release and the PyTorch proceedings paper, which the list prints in the fuller form the journal uses.
- Methods section 2.6 names the software with versions and citations (PyTorch, BoTorch, GPyTorch, scikit-learn, NumPy, SciPy, RDKit) and matminer without a version, because the environment that built the inorganic benchmark tables was not available to read. The other versions were read from the environments on both computing systems on 2026-12-10. The Materials Project is cited as the source of the PBE band gaps.
- Acknowledgements carry the statements requested by Isambard-AI (docs.isambard.ac.uk/acknowledge) and King's CREATE (docs.er.kcl.ac.uk/CREATE/acknowledging), both read on 2026-12-10, with their references.
- Two Introduction sentences were reworded after re-reading the cited sources: models "can lose accuracy on groups of structures that their training data do not cover" (Li et al. report robust generalisation on most such tasks), and the method of Mikkola et al. makes the search robust to unreliable sources.
- Two copies are built from one source. `원고_dd_미리보기.pdf` is the review copy: the lead sentence of a paragraph is blue, and four paragraphs whose opening is a transition carry a one-line label above them (`\storyline`). `원고_dd_투고용.pdf` is the submission copy with the same words and neither colour nor labels (`main_clean.tex` in `원고_dd.zip`). The SI PDF carries no coloured sentences.
- Values of a benchmark that were not replaced are called original values (not recorded values) in the text, the SI and the figure labels.
- Still to do at submission: Zenodo DOI in Data availability, conversion to the RSC template if wanted, and confirmation of the author-guide items marked [S] above in a browser. The table of contents entry is drafted (last section) and is needed at revision.

## Applied to 원고_dd.tex on 2026-12-11

- The surrogates carry fixed names from the abstract to the Conclusions. The two primary surrogates are NN-BLR and the MFGP, and the four additional GPs are the linear autoregressive, sparse variational, deep-kernel and nonlinear autoregressive GPs. The paragraph that describes the additional GPs moved from Section 2.5 to Section 2.2.
- Fig. 1 has one row per benchmark, with the six benchmarks whose top-ten lists overlap first. Panel a gives the overall R² and the number of shared top-ten candidates, panel b the attainment gain of the two primary surrogates over each control, and panel c the outcome of every surrogate against the two controls.
- Fig. 3 has three panels. Panels a and b give the regret of each primary surrogate relative to the high-fidelity-only GP on original values and with two groups replaced, joined by an arrow, with the optimum's group retained (a) or replaced (b). Panel c gives the percentage of searches that found the optimum. The regret increases with their intervals, formerly panels c and d, are Fig. S5.
- The SI holds Note S1, Tables S1–S7 and Figs S1–S5.

## Table of contents entry (drafted 2026-12-11)

- Graphic: `outline_dd_figures/toc_graphic.pdf` (vector), `toc_graphic.png` and `toc_graphic.tif` (600 dpi, RGB), 8 cm × 4 cm, drawn by `scripts_dd/make_toc_graphic.py` from the contrast tables in `results_dd/`.
- The top strip names the searches compared at equal cost. These are MFBO with the two primary surrogates and the four additional GPs, and the two controls.
- The left half is the first experiment, on original values. It counts the comparisons in which a primary surrogate was ahead of both controls, 11 of 12 on the six benchmarks whose top-ten lists overlap and 2 of 8 on the other four. A comparison counts when the 95% paired bootstrap interval of the attainment difference from each control lies above zero, as in Fig. 1c. The second count is not quoted as a number in the manuscript. It restates the sentence of Section 3.1 that only ExptGap-PBE showed a gain over both controls, with both primary surrogates.
- The right half is the second experiment, in which random-forest predictions replaced the low-fidelity values of two of four structural groups. Over seven benchmarks, the mean regret of both primary surrogates was lower than that of the high-fidelity-only GP with the optimum's group retained and higher with it replaced (Section 3.3, Fig. 3).
- Draft text, 242 characters: "Multi-fidelity Bayesian optimisation outperformed high-fidelity-only searches when the low- and high-fidelity top-ten lists overlapped, but not when random-forest predictions replaced the low-fidelity values of the optimum's structural group."
- A search on 2026-12-11 again gave 8 cm × 4 cm and one to two sentences for the entry [S]. It did not return the 250-character limit noted above, and the draft text stays within that limit.
