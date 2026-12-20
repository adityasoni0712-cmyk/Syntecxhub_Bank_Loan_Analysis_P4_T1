"""
Syntecxhub Data Analysis Internship - Project 1: Bank Loan Analysis
STEP 1: Clean and prepare the loan data

Input : data/raw_financial_loan.csv   (38,576 loan applications, 24 columns)
Output: data/clean_loans.csv

Run: python 01_prepare_data.py
"""
import pandas as pd

df = pd.read_csv("data/raw_financial_loan.csv")
print("Loaded:", df.shape)

# ---- checks
print("Duplicate loan ids:", int(df.id.duplicated().sum()))
print("Missing values:\n", df.isnull().sum()[df.isnull().sum() > 0].to_string())
df = df.drop_duplicates("id")
df["emp_title"] = df["emp_title"].fillna("Unknown")          # only column with missing values (1,438 rows)

# ---- dates are written day-month-year in this file
for c in ["issue_date", "last_credit_pull_date", "last_payment_date", "next_payment_date"]:
    df[c] = pd.to_datetime(df[c], format="%d-%m-%Y")

# ---- tidy text
df["purpose"] = df["purpose"].str.strip().str.title().str.replace("_", " ")
df["term"] = df["term"].str.strip()
df["TermMonths"] = df["term"].str.extract(r"(\d+)").astype(int)
df["emp_length"] = df["emp_length"].str.strip()

# ---- Good vs Bad loan (definition used in the task)
#   Good loan = Fully Paid or Current (borrower is paying / has paid)
#   Bad loan  = Charged Off (borrower defaulted)
df["LoanType"] = df["loan_status"].map({"Fully Paid": "Good Loan", "Current": "Good Loan", "Charged Off": "Bad Loan"})
df["BadLoanFlag"] = (df["loan_status"] == "Charged Off").astype(int)

# ---- time columns
df["IssueMonthNum"] = df.issue_date.dt.month
df["IssueMonth"] = df.issue_date.dt.strftime("%b")
df["MonthIndex"] = df.issue_date.dt.year * 12 + df.issue_date.dt.month      # used for MTD / MoM

# ---- order for employment length (<1 year ... 10+ years)
order = ["< 1 year", "1 year", "2 years", "3 years", "4 years", "5 years", "6 years", "7 years", "8 years", "9 years", "10+ years"]
df["EmpSort"] = df["emp_length"].map({v: i + 1 for i, v in enumerate(order)})

# ---- bands for risk analysis
df["DTIBand"] = pd.cut(df.dti, [-1, 0.08, 0.12, 0.16, 0.20, 1], labels=["<8%", "8-12%", "12-16%", "16-20%", "20%+"])
df["RateBand"] = pd.cut(df.int_rate, [0, 0.08, 0.11, 0.14, 0.17, 1], labels=["<8%", "8-11%", "11-14%", "14-17%", "17%+"])
df["IncomeBand"] = pd.cut(df.annual_income, [0, 40000, 60000, 80000, 120000, 1e9], labels=["<40K", "40-60K", "60-80K", "80-120K", "120K+"])
df["LoanSizeBand"] = pd.cut(df.loan_amount, [0, 5000, 10000, 15000, 20000, 1e9], labels=["<5K", "5-10K", "10-15K", "15-20K", "20K+"])

# ---- sanity checks
assert df.EmpSort.notnull().all() and df.LoanType.notnull().all()
assert (df.loan_amount > 0).all() and (df.int_rate > 0).all()
print("Bands with missing values:", int(df[["DTIBand", "RateBand", "IncomeBand", "LoanSizeBand"]].isnull().sum().sum()))
print("Date range:", df.issue_date.min().date(), "to", df.issue_date.max().date())
print("Status counts:", df.loan_status.value_counts().to_dict())

df.to_csv("data/clean_loans.csv", index=False, date_format="%Y-%m-%d")
print("Saved data/clean_loans.csv", df.shape)
