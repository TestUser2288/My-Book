"""Downloads the REAL dataset "Default of Credit Card Clients" (UCI / OpenML id 42477, CC0 license) and writes it to
data/credit_default.csv with explicit column names. Run it ONCE (the CSV is versioned: the book is reproducible offline).

Source: Yeh, I-C. and Lien, C-H. (2009), "The comparisons of data mining techniques for the predictive accuracy of probability of default
of credit card clients", Expert Systems with Applications 36(2). 30,000 customers of a bank (Taiwan, 2005), 23 features + target.
Columns: limit_bal (credit limit, in NT dollars), sex (1 male, 2 female), education (1 graduate school, 2 university, 3 high school,
4 other), marriage (1 married, 2 single, 3 other), age, pay_1…pay_6 (repayment status from September back to April: -1 paid on time,
1 to 9 = months of delay), bill_amt1…6 (amount of the bill), pay_amt1…6 (amount paid), default (1 = default the following month).
"""
import os
import pandas as pd
from sklearn.datasets import fetch_openml

names = (["limit_bal", "sex", "education", "marriage", "age"] + [f"pay_{k}" for k in range(1, 7)]
         + [f"bill_amt{k}" for k in range(1, 7)] + [f"pay_amt{k}" for k in range(1, 7)] + ["default"])
d = fetch_openml(data_id=42477, as_frame=True, parser="auto").frame
d.columns = names
d["default"] = d["default"].astype(int)
output = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "credit_default.csv")
d.to_csv(output, index=False)
print(d.shape, "default rate", round(d["default"].mean(), 4), "->", output)
