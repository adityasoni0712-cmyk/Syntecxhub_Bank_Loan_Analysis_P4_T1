# Bank Loan Analysis

Syntecxhub Data Analysis Internship - Project 1 (Bank Loan Analysis).

How much money did the bank lend, how much came back, and which loans go bad? This project analyses 38,576 loan applications from 2021 (applications, funded amount, repayments), builds the lending KPIs with month-to-date (MTD) and month-over-month (MoM) tracking, splits loans into good and bad, looks at trends by time, state and borrower, finds the factors linked to defaults, and presents everything in a Power BI dashboard.

![Dashboard](charts/0_bank_loan_dashboard_overview.png)

> The image above is generated with Python (matplotlib). The interactive Power BI version is in `powerbi/` (open `Bank_Loan_Dashboard.pbip`; see `powerbi/HOW_TO_OPEN.txt`). It has 3 pages: Summary, Overview (with a "Select Measure" dropdown) and Details.

## Dataset
`financial_loan.csv` - 38,576 loan applications, 24 columns (loan amount, total payment, interest rate, DTI, term, grade, purpose, state, employment length, home ownership, loan status, issue date and more). Issue dates run from 2021-01-01 to 2021-12-12.

## Steps (matching the task)
| Task requirement | Where |
|---|---|
| Analyse applications, funded amount, repayments | `02_loan_analysis.py`, chart 1 |
| KPIs: total applications, funded and received amounts | Summary page and dashboard image |
| Good vs bad loans | chart 2, `data/good_vs_bad.csv` |
| Trends by time, region, customers | charts 1, 3, 4, 5 |
| Factors affecting approval and repayment | charts 6, 7, 8 |
| Power BI dashboard | `powerbi/` and the dashboard image |

## Method
1. **Clean** (`01_prepare_data.py`): 0 duplicate loan ids; the only missing values were 1,438 employer titles, filled with "Unknown". Dates are day-month-year and were parsed that way. Added `LoanType`, `BadLoanFlag`, month fields and risk bands (DTI, interest rate, income, loan size).
2. **KPIs**: total applications = number of loans; funded amount = sum of `loan_amount`; amount received = sum of `total_payment`; average interest rate and DTI.
   - **MTD** = the latest month in the data (December 2021). **MoM** = MTD compared with the previous month (November 2021): (MTD - previous month) / previous month.
3. **Good vs bad**: *Good loan* = Fully Paid or Current. *Bad loan* = Charged Off (defaulted).
4. **Trends and risk factors**: bad-loan rate for every group, plus the Pearson correlation of each numeric column with the bad-loan flag.

## Key KPIs
| KPI | Total | MTD (Dec 2021) | MoM |
|---|---|---|---|
| Total loan applications | 38,576 | 4,314 | +6.9% |
| Total funded amount | $435.8M | $54.0M | +13.0% |
| Total amount received | $473.1M | $58.1M | +15.8% |
| Average interest rate | 12.05% | 12.36% | +3.5% |
| Average DTI | 13.33% | 13.67% | +2.7% |

These totals match the Power BI tutorial figures (38.6K applications, $435.8M funded, $473.1M received, 12.0% interest, 13.3% DTI).

## Good vs bad loans
| | Applications | % of all | Funded | Received | Received / funded |
|---|---|---|---|---|---|
| Good loans | 33,243 | 86.18% | $370.2M | $435.8M | 117.7% |
| Bad loans | 5,333 | 13.82% | $65.5M | $37.3M | 56.9% |

"Received" includes interest, so good loans return more than was funded. Bad loans returned only about 57% of the money lent.

## Loan status grid
| Status | Applications | Funded | Received | Avg interest | Avg DTI |
|---|---|---|---|---|---|
| Fully Paid | 32,145 | $351.4M | $411.6M | 11.6% | 13.2% |
| Current | 1,098 | $18.9M | $24.2M | 15.1% | 14.7% |
| Charged Off | 5,333 | $65.5M | $37.3M | 13.9% | 14.0% |

## Top 10 states by funded amount
| State | Applications | Funded | Bad loan rate |
|---|---|---|---|
| CA | 6,894 | $78.5M | 15.3% |
| NY | 3,701 | $42.1M | 12.6% |
| TX | 2,664 | $31.2M | 11.3% |
| FL | 2,773 | $30.0M | 17.3% |
| NJ | 1,822 | $21.7M | 15.0% |
| IL | 1,486 | $17.1M | 12.9% |
| VA | 1,375 | $16.0M | 12.4% |
| PA | 1,482 | $15.8M | 11.4% |
| GA | 1,355 | $15.5M | 15.3% |
| MA | 1,310 | $15.1M | 11.5% |

## Correlation with bad loans
| Factor | Correlation |
|---|---|
| int_rate | +0.197 |
| TermMonths | +0.149 |
| loan_amount | +0.053 |
| dti | +0.041 |
| annual_income | -0.038 |
| installment | +0.027 |
| total_acc | -0.020 |
| EmpSort | +0.013 |

All correlations are weak, so no single number predicts a default. Interest rate and loan term are the strongest.

## Key findings
- **Lending is growing fast.** Monthly applications went from 2,332 in January to 4,314 in December, and funded amount from $25.0M to $54.0M.
- **13.82% of loans went bad**, tying up $65.5M of funding and returning only $37.3M.
- **Risk grade works.** Bad-loan rate rises from 5.7% for grade A to 31.3% for grade G. The same pattern shows for interest rate: 5.0% below 8% vs 27.6% above 17%.
- **Long loans are riskier.** 60-month loans default at 22.3% vs 10.7% for 36 months, and 60-month loans are only 27% of the book.
- **Income and DTI matter.** Borrowers earning under $40K default at 17.1% vs 10.6% above $120K; a DTI of 20%+ goes with 15.6% vs 11.7% below 8%.
- **Purpose:** small-business loans are the riskiest (25.6% bad); wedding (9.3%) and major-purchase (9.8%) loans are the safest. Debt consolidation is the biggest purpose by far ($232.5M).
- **Region:** California has the most lending ($78.5M); Florida has the highest bad-loan rate among the big states (17.3%).
- **Larger loans are riskier:** 18.5% bad for loans over $20K vs 12.4% for $5-10K.
- **Little effect:** employment length and home ownership barely change the default rate (about 12-15%).
- **Surprise:** loans with *verified* income default slightly more (15.7%) than unverified ones (12.2%). Verification does not reduce risk in this data.

## Recommendations
1. Price and cap risk for grades E-G and for 60-month loans; grades E-G default roughly 4-5 times as often as grade A, and 60-month loans about twice as often as 36-month loans.
2. Add a DTI and income check for loans over $15K and for borrowers under $40K income.
3. Review small-business lending criteria.
4. Watch Florida, California and New Jersey bad-loan rates by state.
5. Use the dashboard's MTD and MoM cards for monthly reviews of funding growth and risk.

## Limitations
- **Approval cannot be analysed directly.** The data only has loans that were approved, with no rejected applications. "Factors affecting approval" is covered through the lender's risk grade, interest rate and loan size; repayment is covered through good vs bad loans.
- "Current" loans are counted as good loans, as in the task definition, but some may still default later.
- Issue dates fall mostly on the 7th-11th of each month, so the analysis uses months, not days.
- Single year of data (2021); correlation is not causation.

## Run it yourself
```
pip install -r requirements.txt
python 01_prepare_data.py
python 02_loan_analysis.py
```

## Folder
```
01_prepare_data.py       step 1: clean + prepare
02_loan_analysis.py      step 2: KPIs, MTD/MoM, good vs bad, trends, risk factors, charts
requirements.txt
data/                    raw_financial_loan.csv, clean_loans.csv, summary_stats.json, by_*.csv, good_vs_bad.csv
charts/                  9 PNG charts incl. dashboard overview
powerbi/                 Power BI project (.pbip): Summary, Overview, Details
LINKEDIN_POST.txt        post text
```

Author: Aditya Soni
