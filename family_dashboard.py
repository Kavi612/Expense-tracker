import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from db import (
    get_expenses_for_family,
    get_summary_for_family,
    get_family_for_user,
    list_goals_for_user,
    get_conn,
)

def family_dashboard_page(user):
    st.title("Family Dashboard")
    st.markdown("View your family's overall spending, goals, and member performance.")

    # -------------------- CHECK FAMILY --------------------
    if not user or "family_id" not in user or user["family_id"] is None:
        st.warning("No family linked to this account. Please join or create a family.")
        return

    family_id = user["family_id"]
    family_name = user.get("family_name", "Unknown Family")
    st.subheader(f" {family_name}")

    # -------------------- FAMILY SUMMARY --------------------
    summary = get_summary_for_family(family_id)
    total_spent = summary["total"]
    st.metric("Total Family Spending", f"₹{total_spent:.2f}")

    # -------------------- CATEGORY VISUALIZATION --------------------
    st.markdown("Spending by Category")
    cat_data = summary["by_category"]
    if cat_data:
        df_cat = pd.DataFrame(list(cat_data.items()), columns=["Category", "Amount"])
        fig, ax = plt.subplots(figsize=(4, 4))  # smaller pie
        ax.pie(
            df_cat["Amount"],
            labels=df_cat["Category"],
            autopct="%1.1f%%",
            startangle=90,
            textprops={"fontsize": 8},
        )
        st.pyplot(fig)
    else:
        st.info("No expenses yet for visualization.")

    # -------------------- FAMILY SPENDING LEADERBOARD --------------------
    st.markdown("Family Spending Leaderboard")
    expenses = get_expenses_for_family(family_id)
    if expenses:
        df_exp = pd.DataFrame(expenses)

        # Get member names for each user_id
        conn = get_conn()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, display_name, username FROM users WHERE id IN (%s)"
            % ",".join(str(uid) for uid in df_exp["user_id"].unique())
        )
        user_map = {row["id"]: row["display_name"] or row["username"] for row in cur.fetchall()}
        conn.close()

        df_exp["Member"] = df_exp["user_id"].map(user_map)
        leaderboard = (
            df_exp.groupby("Member")["amount"].sum().sort_values(ascending=False).reset_index()
        )
        leaderboard.rename(columns={"amount": "Total Spent (₹)"}, inplace=True)

        st.dataframe(leaderboard)

        # --- Safe bar chart plotting ---
        spent_col = None
        for c in leaderboard.columns:
            if "Total" in c and "Spent" in c:
                spent_col = c
                break

        if spent_col is None:
            st.error("No 'Total Spent' column found in leaderboard data.")
        else:
            fig, ax = plt.subplots(figsize=(5, 3))  # smaller bar
            ax.bar(leaderboard["Member"], leaderboard[spent_col], color="#FFD95A", edgecolor="#EAC14B")
            ax.set_xlabel("Family Members")
            ax.set_ylabel("Total Spent (₹)")
            ax.set_title("Spending by Family Members")
            plt.xticks(rotation=30)
            st.pyplot(fig)
    else:
        st.info("No expenses found for leaderboard.")

    # -------------------- FAMILY GOALS --------------------
    st.markdown("Family Goals Overview")
    goals = list_goals_for_user(user["id"])
    if goals:
        df_goals = pd.DataFrame(goals)
        df_goals["Progress (%)"] = (
            (df_goals["saved_amount"] / df_goals["target_amount"].replace(0, 1)) * 100
        ).round(2)
        st.dataframe(
            df_goals[["title", "target_amount", "saved_amount", "target_date", "Progress (%)"]]
        )

        # Progress visualization
        fig, ax = plt.subplots(figsize=(5, len(df_goals) * 0.35))  # smaller barh
        ax.barh(df_goals["title"], df_goals["Progress (%)"], color="#50C878")
        ax.set_xlabel("Progress (%)")
        ax.set_title("Family Goal Completion Status")
        for i, v in enumerate(df_goals["Progress (%)"]):
            ax.text(v + 2, i, f"{v:.1f}%", va="center", fontsize=8)
        st.pyplot(fig)
    else:
        st.info("No goals set for this family yet.")

    # -------------------- FAMILY REWARDS --------------------
    st.markdown("Family Rewards (Gamified Coins)")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT u.display_name, IFNULL(SUM(c.amount), 0) as total_coins
        FROM users u
        LEFT JOIN coins c ON c.user_id = u.id
        JOIN family_members fm ON fm.user_id = u.id
        WHERE fm.family_id = ?
        GROUP BY u.id
    """, (family_id,))
    coins_data = cur.fetchall()
    conn.close()

    if coins_data:
        df_coins = pd.DataFrame(coins_data, columns=["Member", "Total Coins"])
        st.dataframe(df_coins)

        # Highlight top saver
        top = df_coins.loc[df_coins["Total Coins"].idxmax()]
        st.success(f"🏅 Top Saver: **{top['Member']}** with {top['Total Coins']} coins!")

        # Visualization
        fig, ax = plt.subplots(figsize=(5, 3))  # smaller bar
        ax.bar(df_coins["Member"], df_coins["Total Coins"], color="#FFD700", edgecolor="#B8860B")
        ax.set_title("Family Coin Leaderboard")
        plt.xticks(rotation=25)
        st.pyplot(fig)
    else:
        st.info("No rewards data available yet.")

    # -------------------- BACK BUTTON --------------------
    if st.button("⬅ Back to Dashboard", key="family_dashboard_back"):
        st.session_state.page = "dashboard"
