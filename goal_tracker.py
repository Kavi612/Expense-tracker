import streamlit as st
import pandas as pd
import datetime
import matplotlib.pyplot as plt
import random

GOAL_FILE = "goals.csv"

# -------------------- Load & Save --------------------
def load_goals():
    try:
        return pd.read_csv(GOAL_FILE)
    except FileNotFoundError:
        return pd.DataFrame(columns=["Goal Name", "Target Amount", "Saved Amount", "Deadline"])

def save_goals(df):
    df.to_csv(GOAL_FILE, index=False)

# -------------------- Smart Tips Generator --------------------
def generate_tips(goal_name, target, saved, deadline, t):
    today = datetime.datetime.now()
    days_left = max((pd.to_datetime(deadline) - today).days, 0)
    remaining = target - saved

    if remaining <= 0:
        return f"🎉 {goal_name}: {t('You achieved your goal! Great job!')}"
    if days_left <= 0:
        return f"⏰ {goal_name}: {t('Deadline passed! Try setting a new goal.')}"

    daily_save = remaining / days_left
    weekly_save = daily_save * 7

    messages = [
        f"💪 {t('You can do it! Save')} ₹{daily_save:.0f} {t('per day to reach your goal on time.')}",
        f"📅 {t('Try saving about')} ₹{weekly_save:.0f} {t('per week to stay on track for')} '{goal_name}'.",
        f"💰 {t('You have')} {days_left} {t('days left. Saving just')} ₹{daily_save:.0f} {t('per day can help you achieve it!')}",
        f"🚀 {t('Keep going! Only')} ₹{remaining:.0f} {t('left to reach your goal')} '{goal_name}'."
    ]
    return random.choice(messages)

# -------------------- Goal Tracker Page --------------------
def goal_tracker_page(t):
    st.title("🎯 " + t("Goal Tracker"))

    goals = load_goals()

    # --- Add New Goal ---
    with st.expander("➕ " + t("Add New Goal"), expanded=False):
        with st.form("goal_form"):
            goal_name = st.text_input(t("Goal Name"))
            target_amount = st.number_input(t("Target Amount (₹)"), min_value=0.0)
            deadline = st.date_input(t("Deadline"), min_value=datetime.date.today())
            submitted = st.form_submit_button(t("Save Goal"))

        if submitted:
            if goal_name and target_amount > 0:
                new_goal = pd.DataFrame([{
                    "Goal Name": goal_name,
                    "Target Amount": target_amount,
                    "Saved Amount": 0,
                    "Deadline": deadline
                }])
                goals = pd.concat([goals, new_goal], ignore_index=True)
                save_goals(goals)
                st.success("✅ " + t("Goal added successfully!"))
                st.rerun()
            else:
                st.warning("⚠️ " + t("Please enter all details."))

    # --- Display Goals ---
    st.subheader("📋 " + t("Your Goals"))

    if goals.empty:
        st.info(t("No goals yet. Add one above!"))
        return

    for i, row in goals.iterrows():
        progress = min(row["Saved Amount"] / row["Target Amount"], 1.0) if row["Target Amount"] > 0 else 0
        days_left = (pd.to_datetime(row["Deadline"]) - datetime.datetime.now()).days

        with st.container(border=True):
            st.markdown(f"### 💡 {row['Goal Name']}")
            st.progress(progress)
            st.caption(f"💰 ₹{row['Saved Amount']:.2f} / ₹{row['Target Amount']:.2f} | ⏳ {max(days_left, 0)} days left")

            col1, col2 = st.columns([2, 1])
            with col1:
                add_amount = st.number_input(
                    t("Add Savings") + f" - {row['Goal Name']} (₹)",
                    min_value=0.0,
                    key=f"add_{i}"
                )
            with col2:
                if st.button(t("💾 Add"), key=f"btn_{i}"):
                    goals.loc[i, "Saved Amount"] += add_amount
                    save_goals(goals)
                    st.success(f"Added ₹{add_amount} to {row['Goal Name']}!")
                    st.rerun()

    # --- Visual Summary ---
    st.subheader("📊 " + t("Visual Summary"))
    progress_percentages = (goals["Saved Amount"] / goals["Target Amount"].replace(0, 1)) * 100
    fig, ax = plt.subplots(figsize=(8, len(goals) * 0.6))
    ax.barh(goals["Goal Name"], progress_percentages, color="#4CAF50")
    ax.set_xlabel(t("Progress (%)"))
    ax.set_title(t("Goal Achievement Overview"))
    ax.set_xlim(0, 100)

    for i, v in enumerate(progress_percentages):
        ax.text(v + 2, i, f"{v:.1f}%", va='center')

    st.pyplot(fig)

    # --- Smart Tips ---
    st.subheader("🧠 " + t("Smart Tips"))
    for i, row in goals.iterrows():
        tip = generate_tips(
            goal_name=row["Goal Name"],
            target=row["Target Amount"],
            saved=row["Saved Amount"],
            deadline=row["Deadline"],
            t=t
        )
        st.info(tip)

    # --- Clear All Button ---
    st.markdown("---")
    st.subheader("🗑️ " + t("Clear All Goals"))

    confirm_clear = st.checkbox(t("I confirm I want to delete all goals."))
    if st.button("🔥 " + t("Delete All Goals Now")):
        if confirm_clear:
            save_goals(pd.DataFrame(columns=["Goal Name", "Target Amount", "Saved Amount", "Deadline"]))
            st.success(t("✅ All goals cleared successfully!"))
            st.rerun()
        else:
            st.warning(t("Please tick the confirmation box before deleting."))
