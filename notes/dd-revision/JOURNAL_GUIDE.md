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
- The benchmark table moved from the SI to the main text as Table 1 (objective, high- and low-fidelity source, size, cost ratio, evaluation counts). The SI now holds Note S1, Tables S1 and S2 and Fig. S1.
- Fig. 3 shows the comparison with the high-fidelity-only GP in panels a and b and the regret increase in panels c and d, so the text cites the panels in order.
- Decided on 2026-12-10: before submission, archive the data and plotting scripts at Zenodo and give the DOI in Data availability. The statement keeps the GitHub links until the DOI exists. Open before the deposit: the licence of the archive (the objective pairs derive from third-party datasets, so their licences need checking), and whether the experiment runners are included.
- Still to do at template conversion: reference list in RSC style from a .bib file (all authors, abbreviated journals), table of contents entry.
