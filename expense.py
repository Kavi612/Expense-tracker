import streamlit as st
import pandas as pd
from datetime import datetime
from db import add_expense, get_expenses_for_user

# -------------------- ADD EXPENSE PAGE --------------------
def add_expense_page(t):
    st.title(t("add_expense"))
    st.markdown("Record a new expense entry below.")

    user = st.session_state.user

    with st.form("add_expense_form"):
        category = st.selectbox("Select Category", ["Food", "Travel", "Bills", "Shopping", "Others"])
        amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
        note = st.text_area("Notes (optional)")
        submit = st.form_submit_button("💾 Add Expense")

    if submit:
        if amount <= 0:
            st.error("Please enter a valid amount.")
        else:
            # ✅ Correct order for add_expense() function
            add_expense(
                user_id=user["id"],
                amount=amount,
                category=category,
                note=note,
                family_id=user.get("family_id", None),
                source="manual"
            )
            st.success("✅ Expense added successfully!")

# -------------------- VIEW EXPENSE PAGE --------------------
def view_expense_page(t):
    st.title(t("view_expense"))
    user = st.session_state.user

    # Fetch all expenses for this user
    expenses = get_expenses_for_user(user["id"])

    if not expenses:
        st.info("No expenses recorded yet.")
        return

    # Convert to DataFrame
    df = pd.DataFrame(expenses)

    # ✅ Safe datetime conversion to avoid parsing errors
    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(df["created_at"], errors='coerce', format='ISO8601').dt.strftime("%Y-%m-%d %H:%M")

    # Display DataFrame
    st.dataframe(df[["category", "amount", "note", "created_at"]])

    # Total summary
    total = df["amount"].sum()
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #002B7F, #0047AB);
        color: #FFFFFF;
        padding: 18px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        margin: 15px 0;
    ">
        💸 <b style="font-size:22px;">Total Spend</b><br>
        <span style="font-size:28px; font-weight:700; color:#FFD700;">₹{total:.2f}</span>
    </div>
""", unsafe_allow_html=True)


    # Category summary
    st.markdown("### 📊 Spending by Category")
    category_summary = df.groupby("category")["amount"].sum().reset_index()
    st.bar_chart(category_summary.set_index("category"))
