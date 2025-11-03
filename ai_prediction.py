import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
import plotly.express as px
from data_utils import load_expenses

def ai_prediction_page(t):
    st.title(" SpendMate - Smart Family Expense Assistant")
    st.subheader(" AI Expense Prediction")

    # --- Load external expenses.csv ---
    df = load_expenses()

    if df.empty:
        st.warning("No expense data found. Please add data to 'expenses.csv'.")
        return

    st.write("### Expense Data (from external file)")
    st.dataframe(df.head(10))

    # --- Validate Columns ---
    if "Amount" not in df.columns:
        st.error("'Amount' column not found in expenses.csv. Please check your file.")
        return
    if "Date" not in df.columns:
        st.error("'Date' column not found in expenses.csv. Please check your file.")
        return

    # --- Clean & Prepare Data ---
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Amount", "Date"])

    if df.empty:
        st.warning(" No valid expense entries found after cleaning.")
        return

    # --- AI-Based Simple Prediction (using average) ---
    avg_daily = df["Amount"].mean()

    predicted_next_week = [avg_daily + np.random.randint(-100, 100) for _ in range(7)]
    future_dates = [df["Date"].max() + timedelta(days=i) for i in range(1, 8)]

    prediction_df = pd.DataFrame({
        "Date": future_dates,
        "Predicted Expense": predicted_next_week
    })

    st.write("###  Predicted Expenses for Next 7 Days")
    st.dataframe(prediction_df)

    # --- Visualization ---
    st.write("###  Expense Trend & Prediction")

    actual_df = df[["Date", "Amount"]].copy()
    actual_df["Type"] = "Actual"

    pred_df = prediction_df.rename(columns={"Predicted Expense": "Amount"})
    pred_df["Type"] = "Predicted"

    combined = pd.concat([actual_df, pred_df])

    fig = px.line(
        combined,
        x="Date",
        y="Amount",
        color="Type",
        markers=True,
        title="Actual vs Predicted Expenses"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.success("AI prediction using external dataset ready!")
