import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Konsa Din Sahi Hai", layout="wide")

# ---------------- LOAD DATA ----------------
file_path = "Final_Dashboard_Data.xlsx"
df = pd.read_excel(file_path)

day_cols = [f"Day_{i}" for i in range(1, 29)]

# ---------------- BIG LOGO (CENTER) ----------------
st.image("SAMARTHA LOGO.png", width=250)  # ✅ BIGGER LOGO

st.title("📊 Konsa Din Sahi Hai Dashboard")
st.markdown("### Smart Mutual Fund Analysis System")

st.markdown("---")

# ---------------- SIDEBAR ----------------
st.sidebar.title("Filters")

years = sorted(df["Year"].unique())
selected_years = st.sidebar.multiselect("Select Years", years, default=years[-5:])

schemes = sorted(df["Scheme"].unique())
selected_schemes = st.sidebar.multiselect("Select Schemes", schemes, default=schemes[:5])

filtered_df = df[
    (df["Year"].isin(selected_years)) &
    (df["Scheme"].isin(selected_schemes))
]

# ---------------- KPI ----------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("Schemes", len(selected_schemes))
col2.metric("Years", len(selected_years))
col3.metric("Avg CAGR", f"{filtered_df['CAGR_%'].mean():.2f}%")
col4.metric("Avg XIRR", f"{filtered_df['XIRR_%'].mean():.2f}%")

st.markdown("---")

# ---------------- TABS ----------------
tab0, tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏠 Overview",
    "📊 Comparison",
    "🏆 Best & Worst",
    "🤖 Prediction",
    "📂 Data",
    "📑 Scheme Details"
])

# ---------------- OVERVIEW ----------------
with tab0:
    st.subheader("Dashboard Overview")

    st.markdown("""
    This dashboard helps analyze mutual fund performance.

    🔹 Compare schemes  
    🔹 Identify best SIP day  
    🔹 View prediction trends  
    🔹 Analyze investment patterns  

    🎯 Goal:
    Find the best investment day — **Konsa Din Sahi Hai**
    """)

# ---------------- COMPARISON ----------------
with tab1:
    fig = px.line(filtered_df, x="Date", y="Monthly_Avg",
                  color="Scheme", markers=True)
    st.plotly_chart(fig, use_container_width=True)

# ---------------- BEST & WORST ----------------
with tab2:
    filtered_df["Best_Day"] = filtered_df[day_cols].idxmax(axis=1)
    filtered_df["Worst_Day"] = filtered_df[day_cols].idxmin(axis=1)

    st.dataframe(filtered_df[["Scheme", "Year", "Month", "Best_Day", "Worst_Day"]])

# ---------------- PREDICTION ----------------
with tab3:
    st.subheader("📅 Next 30 Days Prediction (From Today)")

    prediction_data = []
    today = datetime.today()

    for scheme, group in filtered_df.groupby("Scheme"):

        group = group.sort_values("Date")
        group = group.dropna(subset=["Monthly_Avg"])

        if len(group) < 10:
            continue

        group = group.reset_index(drop=True)
        group["Time"] = range(len(group))

        model = LinearRegression()
        model.fit(group[["Time"]], group["Monthly_Avg"])

        future_dates = [today + timedelta(days=i) for i in range(1, 31)]

        future_X = np.array(range(len(group), len(group) + 30)).reshape(-1, 1)
        preds = model.predict(future_X)

        for i in range(30):
            prediction_data.append({
                "Scheme": scheme,
                "Date": future_dates[i].date(),
                "Predicted_NAV": round(preds[i], 2)
            })

    pred_df = pd.DataFrame(prediction_data)
    st.dataframe(pred_df)

# ---------------- DATA ----------------
with tab4:
    st.dataframe(df)

# ---------------- SCHEME DETAILS ----------------
with tab5:
    if "Scheme Code" in df.columns:
        scheme_details = df.groupby(["Scheme", "Scheme Code"]).agg(
            Start_Date=("Date", "min"),
            End_Date=("Date", "max")
        ).reset_index()
    else:
        scheme_details = df.groupby("Scheme").agg(
            Start_Date=("Date", "min"),
            End_Date=("Date", "max")
        ).reset_index()

    st.dataframe(scheme_details)