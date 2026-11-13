"""Regenerate the supplementary Table_1.xlsx of PMC11782224 from np.random.seed(42).

Paper: Alshahrani A., Reddy R. S., Ravi S. K. "Chronic low back pain and postural instability:
interaction effects of pain severity, age, BMI, and disability". Frontiers in Public Health 2025;
13:1497079. https://doi.org/10.3389/fpubh.2025.1497079

The supplementary file (transcribed in table_1.csv) has 176 rows: 88 "CLBP" then 88
"Asymptomatic". This script regenerates every cell of nine columns (the constant Group label
takes no draws):
  - Age, BMI (both groups), Duration of CLBP, Pain Severity (VAS), ODI Score (CLBP only), as
    np.random.normal(mean, sd, 88) rounded to 2 decimals, where (mean, sd) are the "mean +- SD"
    values printed in the paper's Table 1;
  - Sex, Physical Activity Level, Smoking Status, Work Status (both groups), as
    np.random.choice(options, 88, p=...), where p are the group's proportions in Table 1.
All of it is one stream: np.random.seed(42) once, then the calls below in this order.

Run:  python replay.py      (NumPy only; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 88
GROUPS = ["CLBP", "Asymptomatic"]

# --- Table 1 as printed in the paper ---------------------------------------------------------
# (mean, SD) of the continuous variables; the CLBP-only variables have no control value.
MEAN_SD = {
    "Age": {"CLBP": (45.6, 10.3), "Asymptomatic": (43.9, 9.8)},
    "BMI": {"CLBP": (27.2, 3.8), "Asymptomatic": (25.8, 3.1)},
    "Duration of CLBP (years)": {"CLBP": (7.5, 4.3)},
    "Pain Severity (VAS)": {"CLBP": (6.3, 1.4)},
    "ODI Score": {"CLBP": (34.5, 15.2)},
}
# counts out of 88 per option, in the order the options are passed to np.random.choice
COUNTS = {
    "Sex": (["Male", "Female"], {"CLBP": [46, 42], "Asymptomatic": [48, 40]}),
    "Physical Activity Level": (["Low", "Moderate", "High"],
                                {"CLBP": [35, 45, 8], "Asymptomatic": [28, 50, 10]}),
    "Smoking Status": (["Smoker", "Non-smoker"], {"CLBP": [20, 68], "Asymptomatic": [15, 73]}),
    "Work Status": (["Employed", "Unemployed"], {"CLBP": [50, 38], "Asymptomatic": [55, 33]}),
}

# --- the generating recipe: one seed, calls in this order -------------------------------------
gen = {g: {} for g in GROUPS}        # exact output, before rounding / as the category label
unif = {}                            # the uniform draws behind each choice (for the cut-points)
np.random.seed(42)


def normal_block(col):
    for g in GROUPS:
        if g in MEAN_SD[col]:
            mean, sd = MEAN_SD[col][g]
            gen[g][col] = np.random.normal(mean, sd, N)


def choice_block(col):
    options, counts = COUNTS[col]
    for g in GROUPS:
        p = np.array(counts[g]) / N
        state = np.random.get_state()
        unif[(col, g)] = np.random.random_sample(N)      # the same draws np.random.choice takes
        np.random.set_state(state)
        gen[g][col] = list(np.random.choice(options, N, p=p))


normal_block("Age")
choice_block("Sex")
normal_block("BMI")
normal_block("Duration of CLBP (years)")
normal_block("Pain Severity (VAS)")
normal_block("ODI Score")
choice_block("Physical Activity Level")
choice_block("Smoking Status")
choice_block("Work Status")

# --- compare with the published values --------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "table_1.csv", encoding="utf-8")))
columns = [c for c in rows[0] if c != "Group"]
numeric = list(MEAN_SD)
idx = {g: 0 for g in GROUPS}
out, tally = [], {"numeric": [0, 0], "categorical": [0, 0]}
per_col = {c: [0, 0] for c in columns}
for n, r in enumerate(rows):
    g = r["Group"]
    i = idx[g]
    idx[g] += 1
    o = {"sheet_row": n + 2, "Group": g}
    for c in columns:
        pub = r[c]
        if c in gen[g]:
            if c in numeric:
                x = float(gen[g][c][i])
                ok = pub != "" and float(f"{x:.2f}") == float(pub)
                d = float(pub) - x if pub != "" else float("nan")
                o[c + "_published"], o[c + "_generated"] = pub, repr(x)
                o[c + "_diff"] = "0" if d == 0 else f"{d:.2e}"
                kind = "numeric"
            else:
                v = gen[g][c][i]
                ok = pub == v
                o[c + "_published"], o[c + "_generated"], o[c + "_diff"] = pub, v, ""
                kind = "categorical"
            tally[kind][0] += ok
            tally[kind][1] += 1
            per_col[c][0] += ok
            per_col[c][1] += 1
        else:
            # no draws for this cell: it must be empty (CLBP-only columns in the control group)
            ok = pub == ""
            o[c + "_published"], o[c + "_generated"], o[c + "_diff"] = pub, "", ""
            if not ok:
                tally["numeric"][1] += 1       # a published value with no generated counterpart
                per_col[c][1] += 1
    out.append(o)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for c in columns:
    print(f"{c:<26} {per_col[c][0]:>3} of {per_col[c][1]:<3} cells reproduced")
print()
# cut-points the data allow: where p says "first option if u < cut", the largest u of a first
# option and the smallest u of the next option bound the cut (both groups, 88 draws each)
print("choice cut-points: Table 1 value vs the interval the 88 published labels allow")
for col, (options, counts) in COUNTS.items():
    for g in GROUPS:
        labs = [r[col] for r in rows if r["Group"] == g]
        u = unif[(col, g)]
        cum = np.cumsum(counts[g]) / N
        for k in range(len(options) - 1):
            lo = max(u[[l == options[k] for l in labs]]) if any(l == options[k] for l in labs) else 0.0
            nxt = [l not in options[:k + 1] for l in labs]
            hi = min(u[nxt]) if any(nxt) else 1.0
            print(f"  {col:<24} {g:<13} {options[k]:>8}|next  Table 1: {cum[k]:.4f}  allowed: ({lo:.4f}, {hi:.4f}]"
                  f"{'' if lo < cum[k] <= hi else '   OUTSIDE'}")
print()
nk, nn = tally["numeric"], tally["categorical"]
ok_all = nk[0] + nn[0]
n_all = nk[1] + nn[1]
print(f"numeric: {nk[0]} of {nk[1]} cells reproduced at 2 decimals")
print(f"categorical: {nn[0]} of {nn[1]} cells reproduced")
print(f"{ok_all} of {n_all} published cells reproduced exactly")
sys.exit(0 if ok_all == n_all else 1)
