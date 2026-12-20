"""
Syntecxhub Data Analysis Internship - Project 1: Bank Loan Analysis
STEP 2: KPIs (with MTD and MoM), good vs bad loans, trends, risk factors, charts, dashboard image

Input : data/clean_loans.csv
Output: charts/*.png, data/summary_stats.json, data/by_*.csv

Run: python 02_loan_analysis.py
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

df = pd.read_csv("data/clean_loans.csv", parse_dates=["issue_date"])
BLUE, ORANGE, GREEN, RED, GREY, INK = "#4C6EF5", "#FF922B", "#2F9E44", "#E03131", "#868E96", "#212529"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.alpha": 0.2, "axes.axisbelow": True, "figure.dpi": 110})
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def save(name):
    plt.tight_layout(); plt.savefig(f"charts/{name}.png", dpi=130, facecolor="white"); plt.close()


def kpis(d):
    return {"applications": len(d), "funded": d.loan_amount.sum(), "received": d.total_payment.sum(),
            "int_rate": d.int_rate.mean() * 100, "dti": d.dti.mean() * 100}


# ------------------------------------------------------------------ KPIs, MTD, MoM
latest = df.MonthIndex.max()                      # latest month in the data = December 2021 (up to 12 Dec)
tot, mtd, pmtd = kpis(df), kpis(df[df.MonthIndex == latest]), kpis(df[df.MonthIndex == latest - 1])
mom = {k: (mtd[k] - pmtd[k]) / pmtd[k] * 100 for k in tot}
print("TOTAL", {k: round(v, 2) for k, v in tot.items()})
print("MTD  ", {k: round(v, 2) for k, v in mtd.items()})
print("MoM %", {k: round(v, 1) for k, v in mom.items()})

# ------------------------------------------------------------------ good vs bad
gb = df.groupby("LoanType").agg(Applications=("id", "size"), Funded=("loan_amount", "sum"), Received=("total_payment", "sum"))
gb["PctOfApplications"] = (gb.Applications / len(df) * 100).round(2)
gb["ReceivedToFunded"] = (gb.Received / gb.Funded * 100).round(1)
status = df.groupby("loan_status").agg(Applications=("id", "size"), Funded=("loan_amount", "sum"), Received=("total_payment", "sum"),
                                       AvgIntRate=("int_rate", "mean"), AvgDTI=("dti", "mean"))
status["ReceivedToFunded"] = (status.Received / status.Funded * 100).round(1)
gb.to_csv("data/good_vs_bad.csv"); status.to_csv("data/by_loan_status.csv")
print(gb, status, sep="\n")


def rate(by, order=None):
    g = df.groupby(by, observed=True).agg(Applications=("id", "size"), Funded=("loan_amount", "sum"), Received=("total_payment", "sum"),
                                         Bad=("BadLoanFlag", "sum"), AvgRate=("int_rate", "mean"), AvgDTI=("dti", "mean"))
    g["BadLoanRate"] = (g.Bad / g.Applications * 100).round(1)
    if order is not None: g = g.reindex(order)
    g.to_csv(f"data/by_{by}.csv")
    return g


monthly = rate("IssueMonth", MONTHS)
state = rate("address_state").sort_values("Funded", ascending=False)
term = rate("term"); emp = df.groupby("emp_length").agg(Applications=("id", "size"), Funded=("loan_amount", "sum"), Received=("total_payment", "sum"),
                                                          Bad=("BadLoanFlag", "sum"), Sort=("EmpSort", "first")).sort_values("Sort")
emp["BadLoanRate"] = (emp.Bad / emp.Applications * 100).round(1); emp.to_csv("data/by_emp_length.csv")
purpose = rate("purpose").sort_values("Funded", ascending=False)
home = rate("home_ownership").sort_values("Applications", ascending=False)
grade = rate("grade", list("ABCDEFG")); ver = rate("verification_status")
dti_b = rate("DTIBand", ["<8%", "8-12%", "12-16%", "16-20%", "20%+"]); rate_b = rate("RateBand", ["<8%", "8-11%", "11-14%", "14-17%", "17%+"])
inc_b = rate("IncomeBand", ["<40K", "40-60K", "60-80K", "80-120K", "120K+"]); size_b = rate("LoanSizeBand", ["<5K", "5-10K", "10-15K", "15-20K", "20K+"])

# ------------------------------------------------------------------ correlation with default
num = df[["int_rate", "dti", "annual_income", "loan_amount", "installment", "total_acc", "TermMonths", "EmpSort", "BadLoanFlag"]]
corr = num.corr()["BadLoanFlag"].drop("BadLoanFlag").sort_values()
print("Correlation with bad loan:\n", corr.round(3))

# ------------------------------------------------------------------ CHARTS (white background, for GitHub)
# 1 monthly trend
fig, axs = plt.subplots(1, 2, figsize=(13, 4.6))
x = np.arange(12); w = 0.38
axs[0].bar(x - w / 2, monthly.Funded / 1e6, w, color=BLUE, label="Funded"); axs[0].bar(x + w / 2, monthly.Received / 1e6, w, color=GREEN, label="Received")
axs[0].set_xticks(x); axs[0].set_xticklabels(MONTHS); axs[0].set_ylabel("$ million"); axs[0].legend(frameon=False); axs[0].set_title("Funded vs Received Amount by Month")
axs[1].plot(MONTHS, monthly.Applications, marker="o", color=ORANGE, lw=2.5)
for m, v in zip(MONTHS, monthly.Applications): axs[1].annotate(f"{v:,}", (m, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
axs[1].set_ylim(0, monthly.Applications.max() * 1.2); axs[1].set_ylabel("Applications"); axs[1].set_title("Loan Applications by Month")
save("1_monthly_trend")

# 2 good vs bad
fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.5))
axs[0].pie(gb.Applications, labels=[f"{i}\n{v:,} ({p:.1f}%)" for i, v, p in zip(gb.index, gb.Applications, gb.PctOfApplications)], colors=[RED, GREEN],
           startangle=90, counterclock=False, wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2}); axs[0].set_title("Applications: Good vs Bad"); axs[0].grid(False)
xx = np.arange(2)
axs[1].bar(xx - w / 2, gb.Funded / 1e6, w, color=BLUE, label="Funded"); axs[1].bar(xx + w / 2, gb.Received / 1e6, w, color=GREEN, label="Received")
axs[1].set_xticks(xx); axs[1].set_xticklabels(gb.index); axs[1].set_ylabel("$ million"); axs[1].legend(frameon=False); axs[1].set_title("Funded vs Received: Good vs Bad")
for i, (f, r_) in enumerate(zip(gb.Funded / 1e6, gb.Received / 1e6)): axs[1].text(i - w / 2, f + 6, f"${f:,.0f}M", ha="center", fontsize=9); axs[1].text(i + w / 2, r_ + 6, f"${r_:,.0f}M", ha="center", fontsize=9)
st = status.reindex(["Fully Paid", "Current", "Charged Off"])
b = axs[2].bar(st.index, st.ReceivedToFunded, color=[GREEN, BLUE, RED], width=0.55); axs[2].bar_label(b, fmt="%.0f%%", padding=3); axs[2].axhline(100, color=GREY, ls="--", lw=1)
axs[2].set_ylabel("Received as % of funded"); axs[2].set_title("Money Recovered by Loan Status"); axs[2].set_ylim(0, 140)
save("2_good_vs_bad_loans")

# 3 states
fig, axs = plt.subplots(1, 2, figsize=(13, 5)); top = state.head(10).iloc[::-1]
axs[0].barh(top.index, top.Funded / 1e6, color=BLUE); axs[0].set_xlabel("Funded amount ($ million)"); axs[0].set_title("Top 10 States by Funded Amount"); axs[0].grid(axis="y", visible=False)
for y, v in enumerate(top.Funded / 1e6): axs[0].text(v + 1, y, f"${v:,.0f}M", va="center", fontsize=9)
big = state[state.Applications >= 300].sort_values("BadLoanRate").tail(10)
axs[1].barh(big.index, big.BadLoanRate, color=RED); axs[1].set_xlabel("Bad loan rate (%)"); axs[1].set_title("Highest Bad Loan Rate (states with 300+ loans)"); axs[1].grid(axis="y", visible=False)
for y, v in enumerate(big.BadLoanRate): axs[1].text(v + 0.2, y, f"{v}%", va="center", fontsize=9)
axs[1].axvline(df.BadLoanFlag.mean() * 100, color=GREY, ls="--", lw=1)
save("3_state_analysis")

# 4 term / home / employment
fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
axs[0].pie(term.Applications, labels=[f"{i}\n{p:.1f}%" for i, p in zip(term.index, term.Applications / term.Applications.sum() * 100)], colors=[BLUE, ORANGE],
           startangle=90, counterclock=False, wedgeprops={"width": 0.42, "edgecolor": "white", "linewidth": 2}); axs[0].set_title("Applications by Loan Term"); axs[0].grid(False)
h = home[home.Applications > 100]; b = axs[1].bar(h.index, h.Funded / 1e6, color=BLUE, width=0.55); axs[1].bar_label(b, fmt="$%.0fM", padding=3, fontsize=9)
axs[1].set_ylabel("Funded ($ million)"); axs[1].set_title("Funded Amount by Home Ownership"); axs[1].set_ylim(0, h.Funded.max() / 1e6 * 1.15)
b = axs[2].bar(emp.index, emp.Applications, color=ORANGE); axs[2].set_title("Applications by Employment Length"); axs[2].tick_params(axis="x", rotation=60, labelsize=8.5); axs[2].set_ylabel("Applications")
save("4_term_home_employment")

# 5 purpose
fig, ax = plt.subplots(figsize=(9, 5.4)); p_ = purpose.iloc[::-1]
ax.barh(p_.index, p_.Funded / 1e6, color=BLUE); ax.set_xlabel("Funded amount ($ million)"); ax.set_title("Funded Amount by Loan Purpose"); ax.grid(axis="y", visible=False)
for y, (v, a) in enumerate(zip(p_.Funded / 1e6, p_.Applications)): ax.text(v + 1.5, y, f"${v:,.1f}M  ({a:,} loans)", va="center", fontsize=8.5)
ax.set_xlim(0, p_.Funded.max() / 1e6 * 1.3)
save("5_loan_purpose")

# 6 factors: bad loan rate
avg = df.BadLoanFlag.mean() * 100
fig, axs = plt.subplots(2, 3, figsize=(14, 8))
for ax, (t, ttl) in zip(axs.flat, [(grade, "Grade"), (rate_b, "Interest rate"), (dti_b, "Debt-to-income (DTI)"), (inc_b, "Annual income"), (term, "Loan term"), (ver, "Income verification")]):
    bb = ax.bar([str(i) for i in t.index], t.BadLoanRate, color=RED, width=0.6); ax.bar_label(bb, fmt="%.1f%%", padding=2, fontsize=8.5)
    ax.axhline(avg, color=GREY, ls="--", lw=1); ax.set_ylim(0, t.BadLoanRate.max() * 1.2); ax.set_title(f"Bad loan rate by {ttl}"); ax.tick_params(axis="x", labelsize=8.5)
fig.suptitle(f"What goes with defaults? (dashed line = overall {avg:.1f}%)", fontweight="bold")
save("6_factors_affecting_repayment")

# 7 correlation
fig, ax = plt.subplots(figsize=(7.5, 4.6)); c = corr.reindex(corr.abs().sort_values().index)
ax.barh(c.index, c.values, color=[RED if v > 0 else BLUE for v in c.values]); ax.axvline(0, color=INK, lw=0.8); ax.grid(axis="y", visible=False)
for y, v in enumerate(c.values): ax.text(v + (0.002 if v > 0 else -0.002), y, f"{v:+.3f}", va="center", ha="left" if v > 0 else "right", fontsize=9)
ax.set_xlim(-0.06, 0.12); ax.set_title("Correlation with Bad Loan (red = more defaults)"); ax.set_xlabel("Pearson correlation")
save("7_correlation_with_bad_loan")

# 8 loan size vs grade (what lender approved)
fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
bb = axs[0].bar(grade.index, grade.Applications, color=BLUE); axs[0].bar_label(bb, fmt="{:,.0f}".format, padding=2, fontsize=8.5); axs[0].set_title("Loans by Grade (lender's risk grade)"); axs[0].set_ylabel("Applications")
ga = df.groupby("grade").loan_amount.mean().reindex(list("ABCDEFG")); bb = axs[1].bar(ga.index, ga.values, color=ORANGE); axs[1].bar_label(bb, fmt="${:,.0f}".format, padding=2, fontsize=8.5)
axs[1].set_title("Average Loan Amount by Grade"); axs[1].set_ylabel("$")
save("8_grade_and_loan_size")

# ------------------------------------------------------------------ DASHBOARD IMAGE (dark, like the Power BI report)
BG, PANEL, TXT, YEL, PINK, ACC = "#05080F", "#0B2A4F", "#FFFFFF", "#F2C94C", "#F78FB3", "#C0522D"
fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=BG)
bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, 1); bg.set_ylim(0, 1); bg.axis("off")
def panel(x, y, w, h, c=PANEL): bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.005", fc=c, ec="none"))
bg.text(0.5, 0.955, "BANK LOAN REPORT  |  SUMMARY", color=TXT, fontsize=22, fontweight="bold", ha="center", va="center")
bg.text(0.99, 0.985, "Generated with Python  |  2021 loan data", color="#8FA3BF", fontsize=9, ha="right", va="top")
items = [("Total Loan Applications", f"{tot['applications'] / 1e3:.1f}K", f"{mtd['applications'] / 1e3:.1f}K", mom["applications"]),
         ("Total Funded Amount", f"\\${tot['funded'] / 1e6:.1f}M", f"\\${mtd['funded'] / 1e6:.1f}M", mom["funded"]),
         ("Total Amount Received", f"\\${tot['received'] / 1e6:.1f}M", f"\\${mtd['received'] / 1e6:.1f}M", mom["received"]),
         ("Avg Interest Rate", f"{tot['int_rate']:.1f}%", f"{mtd['int_rate']:.1f}%", mom["int_rate"]),
         ("Avg DTI", f"{tot['dti']:.1f}%", f"{mtd['dti']:.1f}%", mom["dti"])]
kw = (0.98 - 4 * 0.01) / 5
for i, (t, v, m1, m2) in enumerate(items):
    x = 0.01 + i * (kw + 0.01); panel(x, 0.77, kw, 0.14)
    bg.text(x + kw / 2, 0.895, t, color="#9DB7D9", fontsize=11, ha="center", va="center", fontweight="bold")
    bg.text(x + kw / 2, 0.845, v, color=TXT, fontsize=26, ha="center", va="center", fontweight="bold")
    bg.text(x + 0.012, 0.79, "MTD", color=YEL, fontsize=9, fontweight="bold"); bg.text(x + 0.012, 0.775, m1, color=TXT, fontsize=10.5)
    bg.text(x + kw - 0.012, 0.79, "MoM", color=PINK, fontsize=9, fontweight="bold", ha="right"); bg.text(x + kw - 0.012, 0.775, f"{m2:+.1f}%", color=TXT, fontsize=10.5, ha="right")
# good / bad panels
for j, (lbl, key, col_) in enumerate([("Good Loans", "Good Loan", "#51CF66"), ("Bad Loans", "Bad Loan", "#FF6B6B")]):
    x0 = 0.01 + j * 0.2475; panel(x0, 0.47, 0.2375, 0.275)
    g = gb.loc[key]; bg.text(x0 + 0.012, 0.725, lbl, color=col_, fontsize=13, fontweight="bold", va="center")
    for k, (t, v) in enumerate([("Applications %", f"{g.PctOfApplications:.1f}%"), ("Applications", f"{int(g.Applications):,}"),
                                ("Funded Amount", f"\\${g.Funded / 1e6:.1f}M"), ("Received Amount", f"\\${g.Received / 1e6:.1f}M")]):
        yy = 0.675 - k * 0.058; bg.text(x0 + 0.012, yy, t, color="#9DB7D9", fontsize=10, va="center"); bg.text(x0 + 0.2255, yy, v, color=TXT, fontsize=13, fontweight="bold", va="center", ha="right")
# loan status table
panel(0.505, 0.47, 0.485, 0.275); bg.text(0.517, 0.725, "Loan Status Grid View", color=TXT, fontsize=13, fontweight="bold", va="center")
hdr = ["Loan Status", "Applications", "Funded", "Received", "Int. Rate", "DTI"]; xs = [0.517, 0.62, 0.70, 0.78, 0.86, 0.93]
for hx, ht in zip(xs, hdr): bg.text(hx, 0.685, ht, color="#9DB7D9", fontsize=9.5, fontweight="bold")
for r_, (nm, row) in enumerate(status.reindex(["Fully Paid", "Current", "Charged Off"]).iterrows()):
    yy = 0.635 - r_ * 0.05
    vals = [nm, f"{int(row.Applications):,}", f"\\${row.Funded / 1e6:.1f}M", f"\\${row.Received / 1e6:.1f}M", f"{row.AvgIntRate * 100:.1f}%", f"{row.AvgDTI * 100:.1f}%"]
    for hx, vv in zip(xs, vals): bg.text(hx, yy, vv, color=TXT, fontsize=10.5)
# charts
cw3 = (0.98 - 2 * 0.01) / 3; cy0, chh = 0.03, 0.41
chart_axes = []
for c in range(3):
    panel(0.01 + c * (cw3 + 0.01), cy0, cw3, chh)
    a = fig.add_axes([0.01 + c * (cw3 + 0.01) + 0.035, cy0 + 0.065, cw3 - 0.05, chh - 0.145]); chart_axes.append(a)
    a.set_facecolor(PANEL); a.tick_params(colors="#C9D6EA", labelsize=8.5); a.grid(alpha=0.12, color="white")
    for sp in a.spines.values(): sp.set_color("#2B4A75")
tt = ["Monthly Funded Amount ($M)", "Bad Loan Rate by Grade", "Funded Amount by Purpose ($M)"]
for c in range(3): fig.text(0.01 + c * (cw3 + 0.01) + 0.012, cy0 + chh - 0.03, tt[c], color=TXT, fontsize=11.5, fontweight="bold")
a = chart_axes[0]; a.fill_between(range(12), monthly.Funded / 1e6, color="#4DABF7", alpha=0.35); a.plot(range(12), monthly.Funded / 1e6, color="#4DABF7", lw=2.5, marker="o", ms=5)
a.set_xticks(range(12)); a.set_xticklabels(MONTHS, rotation=45); a.set_ylim(0, 62)
a = chart_axes[1]; bb = a.bar(list(grade.index), grade.BadLoanRate, color="#FF6B6B", width=0.6); a.bar_label(bb, fmt="%.0f%%", padding=2, color=TXT, fontsize=9); a.set_ylim(0, 40)
a = chart_axes[2]; p6 = purpose.head(6).iloc[::-1]; a.barh([{"Debt Consolidation": "Debt Consol.", "Home Improvement": "Home Improv."}.get(n, n) for n in p6.index], p6.Funded / 1e6, color="#FF922B")
for y, v in enumerate(p6.Funded / 1e6): a.text(v + 2, y, f"{v:,.0f}", va="center", color=TXT, fontsize=9)
a.set_xlim(0, 260); a.grid(axis="y", visible=False)
fig.savefig("charts/0_bank_loan_dashboard_overview.png", dpi=120, facecolor=BG); plt.close()

# ------------------------------------------------------------------ STATS
def d_(t, cols): return t[cols].round(4).to_dict("index")
S = {"total": {k: float(v) for k, v in tot.items()}, "mtd": {k: float(v) for k, v in mtd.items()}, "mom": {k: float(v) for k, v in mom.items()},
     "good_bad": gb.round(2).to_dict("index"), "status": status.round(4).to_dict("index"),
     "bad_rate_overall": round(avg, 2), "grade": d_(grade, ["Applications", "BadLoanRate"]), "dti": d_(dti_b, ["Applications", "BadLoanRate"]),
     "rate_band": d_(rate_b, ["Applications", "BadLoanRate"]), "income": d_(inc_b, ["Applications", "BadLoanRate"]), "term": d_(term, ["Applications", "Funded", "BadLoanRate"]),
     "verification": d_(ver, ["Applications", "BadLoanRate"]), "loan_size": d_(size_b, ["Applications", "BadLoanRate"]),
     "home": d_(home, ["Applications", "Funded", "BadLoanRate"]), "purpose": d_(purpose, ["Applications", "Funded", "BadLoanRate"]),
     "state_top": d_(state.head(10), ["Applications", "Funded", "BadLoanRate"]), "emp": emp[["Applications", "Funded", "BadLoanRate"]].to_dict("index"),
     "monthly": d_(monthly, ["Applications", "Funded", "Received"]), "corr": {k: round(float(v), 3) for k, v in corr.items()},
     "latest_month": "Dec 2021 (to 12 Dec)", "states": int(df.address_state.nunique())}
json.dump(S, open("data/summary_stats.json", "w"), indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print("Done.")
