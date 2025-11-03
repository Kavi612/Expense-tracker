import streamlit as st
import pandas as pd
from datetime import datetime
from db import get_coins_for_user, add_coins, get_conn

# -------------------- GAMIFICATION / REWARDS PAGE --------------------
def gamification_view(t):
    st.title("🏆 " + t("Gamified Rewards Center"))

    user = st.session_state.user

    # --- Fetch total coins ---
    total_coins = get_coins_for_user(user["id"])
    st.metric(label="💰 " + t("Your Total Coins"), value=f"{total_coins} 🪙")

    st.markdown("---")

    # --- Earn More Coins Section ---
    st.subheader("🎯 " + t("Earn More Coins"))

    st.info(
        t("Complete actions below to earn rewards!")
        + "\n\n"
        + "💸 Add an expense = +5 coins\n"
          "🎯 Add a goal = +10 coins\n"
          "📊 Set a budget = +8 coins"
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("➕ Add Expense Reward"):
            add_coins(user["id"], 5, "Added an expense")
            st.success("You earned 5 coins for adding an expense!")
            st.rerun()
    with col2:
        if st.button("🎯 Add Goal Reward"):
            add_coins(user["id"], 10, "Created a new goal")
            st.success("You earned 10 coins for adding a goal!")
            st.rerun()
    with col3:
        if st.button("📊 Add Budget Reward"):
            add_coins(user["id"], 8, "Created a smart budget")
            st.success("You earned 8 coins for budgeting smartly!")
            st.rerun()

    st.markdown("---")

    # --- Coin History ---
    st.subheader("📜 " + t("Your Coin History"))

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT amount, reason, created_at FROM coins WHERE user_id=? ORDER BY created_at DESC", (user["id"],))
    data = cur.fetchall()
    conn.close()

    if not data:
        st.info(t("No coin history yet. Start earning rewards!"))
    else:
        df = pd.DataFrame(data, columns=["Amount", "Reason", "Date"])
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="ISO8601").dt.strftime("%Y-%m-%d %H:%M")
        df["Amount"] = df["Amount"].astype(str) + " 🪙"
        st.dataframe(df, use_container_width=True)

    # --- Motivational Messages ---
    st.markdown("---")
    st.subheader("💡 " + t("Motivation Board"))

    if total_coins < 50:
        st.warning("Keep going! Every step saves money 💪")
    elif total_coins < 150:
        st.info("Great progress! You’re getting smarter with spending 🧠")
    else:
        st.success("Legendary Saver! You’re a budgeting master 🏅")
