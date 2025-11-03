import streamlit as st
import base64
from translations import EN, TA
from auth import create_user_table
from expense import add_expense_page, view_expense_page
from goal_tracker import goal_tracker_page
from smart_budget import smart_budget_page
from ai_prediction import ai_prediction_page
from chatbot import chatbot_page
from ocr_page import show_ocr_page
from family_dashboard import family_dashboard_page
from gamification_view import gamification_view

# -------------------- PAGE SETUP --------------------
st.set_page_config(
    page_title="SpendMate",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- PREMIUM GOLD THEME --------------------
def apply_premium_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Exo+2:wght@600;700&family=Poppins:wght@400;600&display=swap');

    @keyframes moveDots {
        0% { background-position: 0 0, 0 0; }
        100% { background-position: 8000px 4000px, -4000px 8000px; }
    }
    .stApp {
        background:
            radial-gradient(#3B2B00 1px, transparent 1px),
            radial-gradient(#3B2B00 1px, transparent 1px),
            #060A16;
        background-size: 120px 120px, 200px 200px;
        animation: moveDots 200s linear infinite;
        font-family: 'Poppins', sans-serif;
        color: #E0C86D;
    }

    h1, h2, h3 {
        font-family: 'Exo 2', sans-serif;
        color: #FFD95A;
        text-shadow: 0 0 15px rgba(255,215,0,0.4);
        letter-spacing: 0.05em;
    }

    .stForm, .block-container {
        background: linear-gradient(145deg, rgba(10,15,30,0.9), rgba(18,22,45,0.95));
        border: 1px solid rgba(255,215,0,0.15);
        border-radius: 18px;
        box-shadow: 0 0 35px rgba(255,215,0,0.08);
        padding: 2rem;
        width: 95%;
        margin: 1rem auto;
        transition: 0.3s ease;
    }

    .stForm:hover, .block-container:hover {
        box-shadow: 0 0 40px rgba(255,215,0,0.15);
    }

    .stTextInput label, .stTextArea label, .stNumberInput label, .stSelectbox label {
        color: #EAC14B !important;
        font-weight: 600;
        text-shadow: 0 0 8px rgba(255,215,0,0.3);
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    .stTextInput input, .stTextArea textarea, .stNumberInput input {
        background: rgba(22,25,45,0.8);
        border: 1px solid rgba(255,215,0,0.3);
        color: #FFFFFF;
        border-radius: 10px;
        font-size: 1rem;
        padding: 10px;
        width: 100%;
        transition: 0.3s ease;
    }

    .stTextInput input:focus, .stTextArea textarea:focus, .stNumberInput input:focus {
        border: 1px solid #FFD700;
        box-shadow: 0 0 25px rgba(255,215,0,0.4);
        background: rgba(32,28,50,0.95);
        color: #FFFFFF;
        outline: none;
    }

    div.stButton > button {
        background: linear-gradient(135deg, #0047AB, #002B7F) !important;
        color: #FFFFFF !important;
        font-weight: 800 !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 0.8em 2em !important;
        font-size: 1.1rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        box-shadow: 0 0 25px rgba(0, 72, 170, 0.5);
    }

    div.stButton > button:hover {
        transform: scale(1.07);
        background: linear-gradient(135deg, #FFE97A, #FFC300) !important;
        color: #001F3F !important;
        text-shadow: 0 0 8px rgba(0,0,0,0.6);
        box-shadow: 0 0 45px rgba(255,230,130,0.9) !important;
    }

    section[data-testid="stSidebar"] {
        background: #070B18;
        border-right: 1px solid rgba(255,215,0,0.1);
        box-shadow: 4px 0 20px rgba(0,0,0,0.3);
    }

    ::-webkit-scrollbar { width: 10px; }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #D4AF37, #7D6300);
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

apply_premium_theme()

# -------------------- INITIAL SETUP --------------------
create_user_table()

if "lang" not in st.session_state:
    st.session_state.lang = "EN"
if "page" not in st.session_state:
    st.session_state.page = "login"
if "user" not in st.session_state:
    st.session_state.user = None

# -------------------- TRANSLATION HELPER --------------------
def t(key):
    try:
        return EN[key] if st.session_state.lang == "EN" else TA[key]
    except KeyError:
        return key

# -------------------- APP TITLE --------------------
st.title(t("app_title"))

# -------------------- LOGIN PAGE --------------------
if st.session_state.page == "login":
    st.subheader(t("login_title"))
    with st.form("login_form"):
        username = st.text_input(t("username"))
        password = st.text_input(t("password"), type="password")
        family_code = st.text_input("Enter Family Code (ID)")
        submitted = st.form_submit_button(t("login_btn"))

    if submitted:
        if not username or not password or not family_code:
            st.error("Please enter all details.")
        else:
            st.session_state.user = {
                "id": 1,
                "username": username,
                "display_name": username.capitalize(),
                "family_id": 1,
                "family_name": "Velmurugan Family"
            }
            st.session_state.page = "dashboard"
            st.success(f"Welcome {username.capitalize()}! You are now viewing the Velmurugan Family demo data.")

    st.markdown(f"{t('no_account')}👇")
    if st.button(t("register_here")):
        st.session_state.page = "register"

# -------------------- REGISTER PAGE --------------------
elif st.session_state.page == "register":
    st.subheader(t("register_title"))
    from auth import register_with_family
    with st.form("register_form"):
        username = st.text_input(t("username"))
        password = st.text_input(t("password"), type="password")
        confirm = st.text_input(t("confirm_password"), type="password")
        display_name = st.text_input("Display Name (optional)")

        st.markdown("### 👨‍👩‍👧‍👦 Family Setup")
        family_action = st.radio("Choose an option:", ["Create a new family", "Join existing family"])

        if family_action == "Create a new family":
            family_name_or_id = st.text_input("Enter your Family Name")
            fam_action = "create"
        else:
            family_name_or_id = st.text_input("Enter Family ID to join")
            fam_action = "join"

        reg_submit = st.form_submit_button(t("register_btn"))

    if reg_submit:
        if not username or not password:
            st.error("All fields are required.")
        elif password != confirm:
            st.error("Passwords do not match.")
        elif not family_name_or_id:
            st.error("Please provide family name or ID.")
        else:
            ok, result = register_with_family(username, password, display_name, fam_action, family_name_or_id)
            if ok:
                st.success(result)
                st.info("You can use your Family Code to log in with other members.")
                st.session_state.page = "login"
            else:
                st.error(result)

    if st.button(t("login_here")):
        st.session_state.page = "login"

# -------------------- DASHBOARD PAGE --------------------
elif st.session_state.page == "dashboard":
    user = st.session_state.user
    st.subheader(f"{t('welcome')} {user['display_name'] or user['username']}")
    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        if st.button(t("add_expense")):
            st.session_state.page = "add_expense"
        if st.button(t("view_expense")):
            st.session_state.page = "view_expense"
        if st.button(t("goal_tracker")):
            st.session_state.page = "goal_tracker"
        if st.button(t("smart_budget")):
            st.session_state.page = "smart_budget"

    with col2:
        if st.button(t("prediction")):
            st.session_state.page = "prediction"
        if st.button(t("ocr_voice")):
            st.session_state.page = "ocr_voice"
        if st.button(t("gamified_rewards")):
            st.session_state.page = "rewards"
        if st.button(t("chatbot")):
            st.session_state.page = "chatbot"

    st.markdown("---")
    if st.button("👪 Family Dashboard"):
        st.session_state.page = "family_dashboard"

    st.markdown("---")
    if st.button(t("logout")):
        st.session_state.page = "login"
        st.session_state.user = None
        st.success("Logged out successfully.")

# -------------------- FEATURE PAGES --------------------
elif st.session_state.page == "add_expense":
    add_expense_page(t)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "view_expense":
    view_expense_page(t)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "goal_tracker":
    goal_tracker_page(t)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "smart_budget":
    smart_budget_page(t, st.session_state.user)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "prediction":
    ai_prediction_page(t)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "ocr_voice":
    show_ocr_page(t)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "rewards":
    gamification_view(t)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "chatbot":
    chatbot_page(t)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"

elif st.session_state.page == "family_dashboard":
    family_dashboard_page(st.session_state.user)
    if st.button("⬅ Back to Dashboard"):
        st.session_state.page = "dashboard"
