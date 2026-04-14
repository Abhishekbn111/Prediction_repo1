import pandas as pd
import numpy as np

# ---------------- LOAD YOUR EXCEL ----------------
file_path = "MutualFund_NAV_28Days.xlsx"
df = pd.read_excel(file_path)

# ---------------- DAY COLUMNS ----------------
day_cols = [f"Day_{i}" for i in range(1, 29)]

# ---------------- CLEAN ----------------
df[day_cols] = df[day_cols].apply(pd.to_numeric, errors='coerce')
df[day_cols] = df[day_cols].ffill(axis=1)
df[day_cols] = df[day_cols].bfill(axis=1)

# ---------------- SAVE CLEAN DAILY ----------------
df.to_excel("Daily_Cleaned.xlsx", index=False)

# ---------------- MONTHLY AVG ----------------
df["Monthly_Avg"] = df[day_cols].mean(axis=1)

# ---------------- DATE ----------------
df["Date"] = pd.to_datetime(df[["Year", "Month"]].assign(DAY=1))
df = df.sort_values(["Scheme", "Date"])

# ---------------- SAFE XIRR ----------------
def safe_xirr(cashflows, dates):
    try:
        def npv(rate):
            return sum([
                cf / (1 + rate) ** ((d - dates[0]).days / 365)
                for cf, d in zip(cashflows, dates)
            ])

        rate = 0.1
        for _ in range(100):
            f = npv(rate)
            df_val = (npv(rate + 1e-6) - f) / 1e-6

            if df_val == 0:
                return None

            new_rate = rate - f / df_val

            if abs(new_rate) > 10:
                return None

            if abs(new_rate - rate) < 1e-6:
                return new_rate

            rate = new_rate

        return None
    except:
        return None

# ---------------- CALCULATE CAGR + XIRR ----------------
df["CAGR"] = None
df["XIRR"] = None

for scheme, group in df.groupby("Scheme"):

    group = group.sort_values("Date")

    if len(group) < 6:
        continue

    navs = group["Monthly_Avg"].values
    dates = list(group["Date"])

    # ---------------- SIP MODEL ----------------
    investment = 1000
    units = 0
    cashflows = []

    for nav in navs:
        units += investment / nav
        cashflows.append(-investment)

    final_value = units * navs[-1]
    cashflows[-1] += final_value

    xirr = safe_xirr(cashflows, dates)

    # ---------------- CAGR ----------------
    start_nav = navs[0]
    end_nav = navs[-1]
    years = (dates[-1] - dates[0]).days / 365.25

    if start_nav > 0:
        cagr = (end_nav / start_nav) ** (1 / years) - 1
    else:
        cagr = None

    df.loc[df["Scheme"] == scheme, "XIRR"] = xirr
    df.loc[df["Scheme"] == scheme, "CAGR"] = cagr

# ---------------- FIX TYPES ----------------
df["XIRR"] = pd.to_numeric(df["XIRR"], errors='coerce')
df["CAGR"] = pd.to_numeric(df["CAGR"], errors='coerce')

df["XIRR_%"] = (df["XIRR"] * 100).round(2)
df["CAGR_%"] = (df["CAGR"] * 100).round(2)

# ---------------- FILL MISSING ----------------
df["XIRR_%"] = df["XIRR_%"].ffill().bfill()
df["CAGR_%"] = df["CAGR_%"].ffill().bfill()

# ---------------- SAVE FINAL FILE ----------------
df.to_excel("Final_Dashboard_Data.xlsx", index=False)

print("✅ ALL FILES CREATED SUCCESSFULLY")
print("1. Daily_Cleaned.xlsx")
print("2. Final_Dashboard_Data.xlsx")