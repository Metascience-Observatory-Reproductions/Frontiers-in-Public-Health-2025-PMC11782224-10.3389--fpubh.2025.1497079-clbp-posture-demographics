# Reproducing data in "Chronic low back pain and postural instability: interaction effects of pain severity, age, BMI, and disability" with a random number generator

## Summary

- **1,320 of 1,320 cells** of the paper's supplementary participant table (`Table_1.xlsx`, 176 rows) are reproduced exactly by one run of NumPy's legacy generator after `np.random.seed(42)`: 616 continuous values (age, BMI, duration of pain, VAS, ODI) at 2 decimals and 704 category labels (sex, activity, smoking, work status).
- The recipe uses the paper's **Table 1 as its parameters**: each continuous column is `np.random.normal(mean, SD, 88)` with the mean ± SD printed in Table 1, and each categorical column is `np.random.choice(..., p=...)` with the proportions printed in Table 1.
- The paper presents the table as participant data: 88 patients and 88 controls "recruited using a convenience sampling method from the outpatient clinics". It does not say the values were simulated.
- The rows do not match the Table 1 that generated them (for example, 17 of 18 counts differ), and 5 of 88 pain durations are negative.

## Paper

Alshahrani A., Reddy R. S., Ravi S. K. "Chronic low back pain and postural instability: interaction effects of pain severity, age, BMI, and disability." *Frontiers in Public Health* 2025; 13: 1497079.
[doi:10.3389/fpubh.2025.1497079](https://doi.org/10.3389/fpubh.2025.1497079) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11782224).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The Data availability statement says "The datasets presented in this study can be found in online repositories." and points to the Supplementary material, whose only file is `Table_1.xlsx`. It has one row per participant (88 "CLBP" rows, then 88 "Asymptomatic" rows) and the columns Group, Age, Sex, BMI, Duration of CLBP (years), Pain Severity (VAS), ODI Score, Physical Activity Level, Smoking Status and Work Status. `table_1.csv` is a transcription with the paper's column names; the CLBP-only columns are empty for controls.

The Methods say "This cross-sectional study was conducted between April 2023 and February 2024" and "Written informed consent was obtained from all participants prior to their inclusion." The Table 1 caption is "Demographic and clinical characteristics of study participants (n = 176)." Neither the Methods nor the Data analysis section says the participant values were simulated or randomly generated; the word "simulated" does not occur in the article. The statistical software named is SPSS.

## Finding

```python
import numpy as np

np.random.seed(42)                      # one seed; every column below draws from this one stream
n = 88                                  # participants per group (CLBP first, then Asymptomatic)

# Age (published column "Age"): mean +- SD from Table 1
age_clbp = np.random.normal(45.6, 10.3, n)
age_ctrl = np.random.normal(43.9, 9.8, n)

# Sex: Male, Female; probabilities are Table 1 counts out of 88
sex_clbp = np.random.choice(["Male", "Female"], n, p=[46/88, 42/88])
sex_ctrl = np.random.choice(["Male", "Female"], n, p=[48/88, 40/88])

# BMI
bmi_clbp = np.random.normal(27.2, 3.8, n)
bmi_ctrl = np.random.normal(25.8, 3.1, n)

# CLBP-only columns: Duration of CLBP (years), Pain Severity (VAS), ODI Score
duration = np.random.normal(7.5, 4.3, n)
vas = np.random.normal(6.3, 1.4, n)
odi = np.random.normal(34.5, 15.2, n)

# Physical Activity Level: Low, Moderate, High
act_options = ["Low", "Moderate", "High"]
act_clbp = np.random.choice(act_options, n, p=[35/88, 45/88, 8/88])
act_ctrl = np.random.choice(act_options, n, p=[28/88, 50/88, 10/88])

# Smoking Status: Smoker, Non-smoker
smoke_clbp = np.random.choice(["Smoker", "Non-smoker"], n, p=[20/88, 68/88])
smoke_ctrl = np.random.choice(["Smoker", "Non-smoker"], n, p=[15/88, 73/88])

# Work Status: Employed, Unemployed
work_clbp = np.random.choice(["Employed", "Unemployed"], n, p=[50/88, 38/88])
work_ctrl = np.random.choice(["Employed", "Unemployed"], n, p=[55/88, 33/88])

# every continuous value is published rounded to 2 decimals
age_clbp, age_ctrl = age_clbp.round(2), age_ctrl.round(2)
bmi_clbp, bmi_ctrl = bmi_clbp.round(2), bmi_ctrl.round(2)
duration, vas, odi = duration.round(2), vas.round(2), odi.round(2)

# the generated columns, CLBP participants first (spreadsheet rows 2-89)
for i in range(n):
    print("CLBP", age_clbp[i], sex_clbp[i], bmi_clbp[i], duration[i], vas[i], odi[i],
          act_clbp[i], smoke_clbp[i], work_clbp[i])
# then the controls (spreadsheet rows 90-177): the CLBP-only columns are empty
for i in range(n):
    print("Asymptomatic", age_ctrl[i], sex_ctrl[i], bmi_ctrl[i],
          act_ctrl[i], smoke_ctrl[i], work_ctrl[i])
```

- **Continuous columns: 616 of 616 cells** match at 2 decimals. Every (mean, SD) pair is the one printed in Table 1, for example age 45.60 ± 10.30 (CLBP) and 43.90 ± 9.80 (controls).
- **Categorical columns: 704 of 704 labels** match. The probabilities are the Table 1 counts divided by 88 (e.g. male 46 of 88 in CLBP). The 10 cut-points involved all fall inside the narrow interval the published labels allow; `replay.py` prints each interval, and the narrowest is 0.0049 wide (controls, moderate activity).
- **One stream, in column order.** Age, sex, BMI, duration, VAS, ODI, then the three categorical columns, each taking CLBP first and then controls, all from the single seed and in the order of the spreadsheet's columns.
- **The generator-details table below** lists only the 616 continuous cells, the part the screen flagged by itself. Its stream positions skip 176–317, where the sex labels' uniform draws sit. The 704 category labels were found by following the same stream, and are in `replay.py`.
- **Derived columns:** none. Group is a constant label.
- **The paper does not say the values were simulated**; it describes recruitment, consent and measurement.

Run `python replay.py` (NumPy only). It regenerates every cell, writes `compare.csv`, and exits non-zero on any mismatch:

    numeric: 616 of 616 cells reproduced at 2 decimals
    categorical: 704 of 704 cells reproduced
    1320 of 1320 published cells reproduced exactly

## Published vs generated values

First and last row of each group (generated values rounded as printed; `compare.csv` has all 176 rows with exact generator output and differences).

<table>
<tr><th rowspan="2">Row</th><th rowspan="2">Group</th><th colspan="2">Age</th><th colspan="2">Sex</th><th colspan="2">BMI</th><th colspan="2">Duration of CLBP (years)</th><th colspan="2">Pain Severity (VAS)</th><th colspan="2">ODI Score</th><th colspan="2">Physical Activity Level</th><th colspan="2">Smoking Status</th><th colspan="2">Work Status</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>CLBP</td><td>50.72</td><td>50.72</td><td>Female</td><td>Female</td><td>28.43</td><td>28.43</td><td>14.05</td><td>14.05</td><td>7.19</td><td>7.19</td><td>53.44</td><td>53.44</td><td>Moderate</td><td>Moderate</td><td>Non-smoker</td><td>Non-smoker</td><td>Unemployed</td><td>Unemployed</td></tr>
<tr><td>89</td><td>CLBP</td><td>48.99</td><td>48.99</td><td>Male</td><td>Male</td><td>29.57</td><td>29.57</td><td>5.71</td><td>5.71</td><td>7.83</td><td>7.83</td><td>37.31</td><td>37.31</td><td>Moderate</td><td>Moderate</td><td>Non-smoker</td><td>Non-smoker</td><td>Employed</td><td>Employed</td></tr>
<tr><td>90</td><td>Asymptomatic</td><td>38.71</td><td>38.71</td><td>Male</td><td>Male</td><td>22.49</td><td>22.49</td><td></td><td></td><td></td><td></td><td></td><td></td><td>Moderate</td><td>Moderate</td><td>Non-smoker</td><td>Non-smoker</td><td>Employed</td><td>Employed</td></tr>
<tr><td>177</td><td>Asymptomatic</td><td>52.01</td><td>52.01</td><td>Female</td><td>Female</td><td>23.13</td><td>23.13</td><td></td><td></td><td></td><td></td><td></td><td></td><td>Moderate</td><td>Moderate</td><td>Non-smoker</td><td>Non-smoker</td><td>Unemployed</td><td>Unemployed</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Table 1 prints the generator's parameters, not the table's own summary.** Table 1 reports 45.60 ± 10.30 for CLBP age; the 88 rows have 44.56 ± 9.71. Controls: 43.90 ± 9.80 printed, 44.01 ± 9.04 in the rows. The same holds for every continuous variable (e.g. duration 7.50 ± 4.30 vs 6.79 ± 4.08; ODI 34.50 ± 15.20 vs 33.05 ± 15.03). The Results text repeats "an average pain severity of 6.30 (VAS) and an average Oswestry Disability Index (ODI) score of 34.50%"; the rows give 6.38 and 33.05.
2. **The counts in Table 1 differ from the rows.** 17 of 18 category counts differ (only CLBP moderate activity, 45, agrees). For example, Table 1 gives 46 male and 42 female CLBP participants; the rows have 42 male and 46 female. Smoking among controls is 15 in Table 1 and 23 in the rows.
3. **The Table 1 p-values do not follow from either set of numbers.** Age: printed 0.350, a t-test on the rows 0.696, a t-test on Table 1's own mean ± SD with n = 88 per group 0.264. BMI: printed 0.023, rows 0.002, Table 1's summary 0.008. The printed sex p-value (0.750) is near a chi-square test on Table 1's counts (0.762 without continuity correction); the smoking and work p-values are not.
4. **Negative pain durations.** 5 of 88 CLBP rows have a duration below zero (minimum -3.13 years), so those 5 are also below the stated 12-week criterion ("persisting for at least 12 weeks").
5. **Eligibility criteria.** 5 of 88 CLBP rows have VAS below 4 (the criterion is a VAS "of 4 or higher at least once in the preceding 3 months"). CLBP ages range from 18.62 to 64.68, within 18-65.
6. **Variables are uncorrelated.** In the CLBP group none of the 10 pairs among age, BMI, duration, VAS and ODI has |r| above 0.3 (VAS vs ODI r = +0.02, age vs duration +0.14). Every age has 2 decimals; none is a whole number.

## Not explained

- **Postural sway data.** Tables 2 and 3 and Figures 2-4 (sway area, velocity, CoP displacement, correlations with VAS and ODI) have no participant-level data in the supplement, so they cannot be checked here.
- **The category counts of Table 1.** The generator's probabilities equal the printed proportions, yet the rows contain different counts (observation 2).
- **The p-values** of Table 1 (observation 3) are not reproduced by the tests in `checks.py`.
- **How the file came to exist.** The match does not show who ran the generator or why. A placeholder file uploaded in error is one possibility.

## Open checks

- Is there an earlier version (preprint, thesis or conference abstract) of this study? A web search found only the Frontiers article.
- Does the publisher's page carry a different supplement, or a repository with the sway measurements?

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

Ravi Shankar Reddy (King Khalid University, Abha; same name and affiliation in the Europe PMC XML) is an author of this paper and of the 13 papers below. The same screen flagged each of them with `numpy_legacy` normal draws (seed 0 or 42). None has a repository on GitHub yet; the first four have a local one in their paper folder.

- Related flagged paper (no reproduction repo yet): Alkhamis et al., *J Orthop Surg Res* 2025, doi:10.1186/s13018-025-05572-y; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Alqahtani et al., *J Orthop Surg Res* 2025, doi:10.1186/s13018-025-06054-x; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Koura et al., *Front Med* 2026, doi:10.3389/fmed.2026.1760680; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Reddy et al., *Front Neurol* 2025, doi:10.3389/fneur.2025.1601778; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): ALMohiza and Reddy, *J Orthop Surg Res* 2025, doi:10.1186/s13018-025-05683-6; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Alkhamis et al., *PLOS ONE* 2024, doi:10.1371/journal.pone.0298625; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Anand et al., *PLOS ONE* 2025, doi:10.1371/journal.pone.0323457; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Kardm et al., *Front Aging Neurosci* 2025, doi:10.3389/fnagi.2025.1615399; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Koura et al., *Front Pediatr* 2025, doi:10.3389/fped.2025.1595125; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Alkhamis et al., *Front Psychiatry* 2025, doi:10.3389/fpsyt.2025.1610894; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Reddy et al., *Front Public Health* 2024, doi:10.3389/fpubh.2024.1415882; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Reddy et al., *PeerJ* 2024, doi:10.7717/peerj.17630; shared author Reddy R. S.
- Related flagged paper (no reproduction repo yet): Reddy et al., *PeerJ* 2025, doi:10.7717/peerj.20372; shared author Reddy R. S.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- NumPy's legacy `RandomState` (seeded with `np.random.seed`) draws normals in pairs with the polar method; each block here has 88 values, an even number, so no value is carried over between blocks.
- `np.random.choice(options, n, p=p)` takes one uniform per element and picks the option by `searchsorted` on the cumulative probabilities, so a block of 88 labels uses 88 uniforms.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table_1.xlsx [Sheet1], column 'Age' | `np.random.seed(42)`, then `np.random.normal(45.6, 10.3, 88)` | — | 0–87 | 88 of 88 |
| F1B2 | Table_1.xlsx [Sheet1], column 'Age' | `np.random.seed(42)`, then `np.random.normal(43.9, 9.8, 176)` | — | 88–175 | 88 of 88 |
| F1B3 | Table_1.xlsx [Sheet1], column 'BMI' | `np.random.seed(42)`, then `np.random.normal(27.2, 3.8, 406)` | — | 318–405 | 88 of 88 |
| F1B4 | Table_1.xlsx [Sheet1], column 'BMI' | `np.random.seed(42)`, then `np.random.normal(25.8, 3.1, 494)` | — | 406–493 | 88 of 88 |
| F1B5 | Table_1.xlsx [Sheet1], column 'Duration of CLBP (years)' | `np.random.seed(42)`, then `np.random.normal(7.5, 4.3, 582)` | — | 494–581 | 88 of 88 |
| F1B6 | Table_1.xlsx [Sheet1], column 'Pain Severity (VAS)' | `np.random.seed(42)`, then `np.random.normal(6.3, 1.4, 670)` | — | 582–669 | 88 of 88 |
| F1B7 | Table_1.xlsx [Sheet1], column 'ODI Score' | `np.random.seed(42)`, then `np.random.normal(34.5, 15.2, 758)` | — | 670–757 | 88 of 88 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table_1.csv` | the published supplementary table, transcribed with the paper's column names |
| `replay.py` | regenerates the cells with NumPy and compares every one; exits non-zero on any mismatch |
| `checks.py` | consistency checks against Table 1 and the Methods; no generator needed |
| `compare.csv` | published value, generated value (the generator's exact output) and diff (published − generated), written by `replay.py` |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | downloaded papers and data for local reference; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declare that financial support was received for the research, authorship, and/or publication of this article. This study was supported by Deanship of Scientific Research, King Khalid University: Grant number: RGP.2/471/45."
