"""Consistency checks between the supplementary Table_1.xlsx of PMC11782224 and the paper's own
Table 1 and Methods (no generator needed).

1. Table 1 "mean +- SD" vs the mean and SD of the 88 + 88 rows.
2. Table 1 counts (sex, activity, smoking, work) vs the counts in the rows.
3. Table 1 p-values vs tests recomputed from the rows and from Table 1's own summary numbers.
4. Eligibility criteria in the Methods vs the rows.
5. Correlations between the variables within the CLBP group.
6. Other internal numbers (sample sizes).

Run:  python checks.py      (needs numpy and scipy)
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table_1.csv", encoding="utf-8")))
G = {g: [r for r in rows if r["Group"] == g] for g in ("CLBP", "Asymptomatic")}


def col(g, name):
    return np.array([float(r[name]) for r in G[g] if r[name] != ""])


print(f"rows: CLBP {len(G['CLBP'])}, Asymptomatic {len(G['Asymptomatic'])}")

# ---------------------------------------------------------------------------------------------
print("\n1. Table 1 mean ± SD vs the rows (SD with n-1)")
T1 = {  # variable: (CLBP, Asymptomatic) as printed in Table 1
    "Age": ((45.6, 10.3), (43.9, 9.8)),
    "BMI": ((27.2, 3.8), (25.8, 3.1)),
    "Duration of CLBP (years)": ((7.5, 4.3), None),
    "Pain Severity (VAS)": ((6.3, 1.4), None),
    "ODI Score": ((34.5, 15.2), None),
}
for v, (a, b) in T1.items():
    for g, pr in (("CLBP", a), ("Asymptomatic", b)):
        if pr is None:
            continue
        x = col(g, v)
        print(f"  {v:<26} {g:<13} Table 1: {pr[0]:>5.1f} ± {pr[1]:<5.1f} rows: {x.mean():>6.2f} ± {x.std(ddof=1):<5.2f}"
              f"  (range {x.min():.2f} to {x.max():.2f})")
print('  Results text: "an average pain severity of 6.30 (VAS) and an average ODI score of 34.50%"; '
      f"rows: VAS {col('CLBP', 'Pain Severity (VAS)').mean():.2f}, ODI {col('CLBP', 'ODI Score').mean():.2f}")

# ---------------------------------------------------------------------------------------------
print("\n2. Table 1 counts vs the rows (CLBP / Asymptomatic)")
COUNT = {
    "Sex": {"Male": ((46, 88), (48, 88)), "Female": ((42, 88), (40, 88))},
    "Physical Activity Level": {"Low": ((35, 88), (28, 88)), "Moderate": ((45, 88), (50, 88)), "High": ((8, 88), (10, 88))},
    "Smoking Status": {"Smoker": ((20, 88), (15, 88)), "Non-smoker": ((68, 88), (73, 88))},
    "Work Status": {"Employed": ((50, 88), (55, 88)), "Unemployed": ((38, 88), (33, 88))},
}
for c, opts in COUNT.items():
    for o, (a, b) in opts.items():
        da = sum(r[c] == o for r in G["CLBP"])
        db = sum(r[c] == o for r in G["Asymptomatic"])
        flag = "" if (da, db) == (a[0], b[0]) else "   differs"
        print(f"  {c:<24} {o:<10} Table 1: {a[0]:>2} / {b[0]:>2}   rows: {da:>2} / {db:>2}{flag}")

# ---------------------------------------------------------------------------------------------
print("\n3. Table 1 p-values: as printed, from the rows, and from Table 1's own summary numbers")
for v, printed in (("Age", 0.350), ("BMI", 0.023)):
    a, b = col("CLBP", v), col("Asymptomatic", v)
    pr = stats.ttest_ind(a, b, equal_var=True).pvalue
    (m1, s1), (m2, s2) = T1[v]
    ps = stats.ttest_ind_from_stats(m1, s1, 88, m2, s2, 88, equal_var=True).pvalue
    print(f"  {v:<8} printed p = {printed:.3f}   t-test on the rows p = {pr:.3f}   "
          f"t-test on Table 1's mean ± SD (n = 88 + 88) p = {ps:.3f}")


def chi(table):
    t = np.array(table)
    return stats.chi2_contingency(t, correction=True)[1], stats.chi2_contingency(t, correction=False)[1]


sx = [[COUNT["Sex"]["Male"][0][0], COUNT["Sex"]["Female"][0][0]], [COUNT["Sex"]["Male"][1][0], COUNT["Sex"]["Female"][1][0]]]
rows_sex = [[sum(r["Sex"] == o for r in G[g]) for o in ("Male", "Female")] for g in G]
rows_smk = [[sum(r["Smoking Status"] == o for r in G[g]) for o in ("Smoker", "Non-smoker")] for g in G]
rows_wrk = [[sum(r["Work Status"] == o for r in G[g]) for o in ("Employed", "Unemployed")] for g in G]
smk = [[20, 68], [15, 73]]
wrk = [[50, 38], [55, 33]]
for name, printed, t_tab, t_rows in (("Sex", 0.750, sx, rows_sex), ("Smoking", 0.370, smk, rows_smk),
                                     ("Work status", 0.470, wrk, rows_wrk)):
    a, b = chi(t_tab)
    c, d = chi(t_rows)
    print(f"  {name:<12} printed p = {printed:.3f}   chi-square on Table 1's counts p = {a:.3f} (Yates) / {b:.3f}   "
          f"on the rows p = {c:.3f} / {d:.3f}")
for lvl, printed in (("Low", 0.22), ("Moderate", 0.49), ("High", 0.61)):
    (a, _), (b, _) = COUNT["Physical Activity Level"][lvl]
    ca, cb = a, COUNT["Physical Activity Level"][lvl][1][0]
    pa, pb = chi([[ca, 88 - ca], [cb, 88 - cb]])
    ra = sum(r["Physical Activity Level"] == lvl for r in G["CLBP"])
    rb = sum(r["Physical Activity Level"] == lvl for r in G["Asymptomatic"])
    qa, qb = chi([[ra, 88 - ra], [rb, 88 - rb]])
    print(f"  Activity {lvl:<8} printed p = {printed:.2f}   level vs rest on Table 1's counts p = {pa:.2f} / {pb:.2f}   "
          f"on the rows p = {qa:.2f} / {qb:.2f}")

# ---------------------------------------------------------------------------------------------
print("\n4. Eligibility criteria in the Methods vs the rows")
age_c, age_a = col("CLBP", "Age"), col("Asymptomatic", "Age")
dur = col("CLBP", "Duration of CLBP (years)")
vas = col("CLBP", "Pain Severity (VAS)")
odi = col("CLBP", "ODI Score")
print(f'  Methods: CLBP "persisting for at least 12 weeks"; rows: duration < 0: {int((dur < 0).sum())} '
      f"(minimum {dur.min():.2f} years), duration < 12 weeks (0.23 years): {int((dur < 12 / 52.18).sum())} of {len(dur)}")
print(f"  Methods: CLBP aged 18-65; rows: CLBP ages {age_c.min():.2f} to {age_c.max():.2f}; "
      f"controls aged over 65: {int((age_a > 65).sum())} (maximum {age_a.max():.2f})")
print(f"  VAS pain score: minimum {vas.min():.2f}, maximum {vas.max():.2f}; below 4: {int((vas < 4).sum())} of {len(vas)}")
print(f"  ODI: minimum {odi.min():.2f}, maximum {odi.max():.2f}")
print(f"  Ages in whole years: {int(sum(abs(v - round(v)) < 1e-9 for v in np.r_[age_c, age_a]))} of 176; "
      f"every age is printed to 2 decimals (e.g. {age_c[0]:.2f})")

# ---------------------------------------------------------------------------------------------
print("\n5. Correlations between variables within the CLBP group (Pearson r, p)")
V = ["Age", "BMI", "Duration of CLBP (years)", "Pain Severity (VAS)", "ODI Score"]
data = {v: col("CLBP", v) for v in V}
big = 0
for i, a in enumerate(V):
    for b in V[i + 1:]:
        r, p = stats.pearsonr(data[a], data[b])
        big += abs(r) > 0.3
        print(f"  {a:<26} vs {b:<26} r = {r:+.3f}  p = {p:.2f}")
print(f"  pairs with |r| > 0.3: {big} of 10")
ra, pa = stats.pearsonr(col("Asymptomatic", "Age"), col("Asymptomatic", "BMI"))
print(f"  Asymptomatic group, Age vs BMI: r = {ra:+.3f}  p = {pa:.2f}")
print(f"  duration longer than the participant's age minus 18 years: "
      f"{int((data['Duration of CLBP (years)'] > data['Age'] - 18).sum())} of 88")

# ---------------------------------------------------------------------------------------------
print("\n6. Sample sizes")
print('  Table 1 caption "(n = 176)", Abstract and Methods: 88 per group; Table 2 caption "(n = 166)"; '
      f"the spreadsheet has {len(rows)} rows")
