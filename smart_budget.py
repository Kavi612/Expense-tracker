import streamlit as st
import pandas as pd
import datetime
import os
from data_utils import load_expenses

# Load expenses just in case you use it later
df = load_expenses()

BUDGET_FILE = "budgets.csv"

# ------------------ Load & Save ------------------
def load_budget(user):
    try:
        username = user["username"] if isinstance(user, dict) else user
        if os.path.exists(BUDGET_FILE):
            df = pd.read_csv(BUDGET_FILE)
            if "User" in df.columns:
                return df[df["User"] == username]
        return pd.DataFrame(columns=["User", "Category", "Limit", "Spent", "Month"])
    except Exception as e:
        st.error(f"Error loading budget: {e}")
        return pd.DataFrame(columns=["User", "Category", "Limit", "Spent", "Month"])


def save_budget(df):
    try:
        df.to_csv(BUDGET_FILE, index=False)
    except Exception as e:
        st.error(f"Error saving: {e}")

# ------------------ Smart Insights ------------------
def get_suggestion(limit, spent):
    ratio = spent / limit if limit > 0 else 0
    if ratio < 0.5:
        return "🟢 Great! You’re managing your spending well."
    elif ratio < 0.9:
        return "🟡 Be careful — you’re nearing your limit."
    else:
        return "🔴 Alert! You’ve almost reached or exceeded your budget."


def summarize_insights(df):
    if df.empty:
        return "No insights available yet. Add a few budgets first."

    highest = df.loc[df["Spent"].idxmax()]
    lowest = df.loc[df["Spent"].idxmin()]

    summary = (
        f"📈 *Top Spent Category:* **{highest['Category']}** (₹{highest['Spent']:.2f})\n\n"
        f"💡 *Least Spent Category:* **{lowest['Category']}** (₹{lowest['Spent']:.2f})"
    )
    return summary

# ------------------ Main Page ------------------
def smart_budget_page(t, user):
    st.title("💡 Smart Budget Planner")

    # Clean username display
    user_name = user.get("display_name") if isinstance(user, dict) else user
    st.markdown(f"### 👋 Welcome back, **{user_name}**! Let’s plan smartly 💰")

    df = load_budget(user)

    # --- Add New Budget ---
    with st.expander("➕ Add New Budget"):
        with st.form("budget_form"):
            category = st.text_input("Budget Category")
            limit = st.number_input("Monthly Limit (₹)", min_value=0.0)
            month = st.selectbox(
                "Select Month",
                pd.date_range(datetime.date.today(), periods=12, freq='M').strftime("%B %Y")
            )
            submitted = st.form_submit_button("Save Budget")

        if submitted:
            if category and limit > 0:
                username = user["username"] if isinstance(user, dict) else user
                new_budget = pd.DataFrame([{
                    "User": username,
                    "Category": category,
                    "Limit": limit,
                    "Spent": 0,
                    "Month": month
                }])
                df = pd.concat([df, new_budget], ignore_index=True)
                save_budget(df)
                st.success("✅ Budget added successfully!")
                st.rerun()
            else:
                st.warning("⚠️ Please enter all details.")

    # --- Show Budgets ---
    st.subheader("📊 Current Budgets")

    if df.empty:
        st.info("No budgets found. Add one above 👆")
    else:
        for i, row in df.iterrows():
            st.markdown(f"### 📂 {row['Category']} ({row['Month']})")
            progress = min(row["Spent"] / row["Limit"], 1.0)
            st.progress(progress)
            st.caption(f"💰 Spent ₹{row['Spent']:.2f} / ₹{row['Limit']:.2f}")

            suggestion = get_suggestion(row["Limit"], row["Spent"])
            st.write(suggestion)

            add_expense = st.number_input(
                f"Add Expense (₹) to {row['Category']}",
                min_value=0.0,
                key=f"add_{i}"
            )
            if st.button(f"Add to {row['Category']}", key=f"btn_{i}"):
                df.loc[i, "Spent"] += add_expense
                save_budget(df)
                st.success(f"Added ₹{add_expense} to {row['Category']}")
                st.rerun()

        # --- Insights ---
        st.markdown("---")
        st.subheader("📈 Insights Summary")
        st.markdown(summarize_insights(df))
