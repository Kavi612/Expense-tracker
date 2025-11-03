import streamlit as st

# ------------------ Knowledge Base ------------------
RESPONSES = {
    "how can i save money": "Start by tracking your expenses, set clear goals, and automate savings.",
    "how to build wealth": "Invest regularly, diversify your portfolio, and live below your means.",
    "what is compound interest": "Compound interest is earning interest on both your initial principal and the accumulated interest over time.",
    "should i pay off debt first": "Yes, prioritize paying off high-interest debt first before investing.",
    "what are index funds": "Index funds are passive investment funds that track a specific market index like the Nifty 50 or S&P 500.",
    "how much should i save for retirement": "Aim to save at least 20% of your income. Start with an emergency fund (3–6 months expenses), then focus on retirement and long-term goals like buying a home.",
    "goal tracker": "You can set financial goals like buying a fridge or saving ₹10,000 here!",
    "budget tips": "Plan your monthly expenses, track every spend, and use the 50/30/20 rule to balance needs, wants, and savings.",
}

# ------------------ Helper Functions ------------------
def get_bot_response(user_input):
    user_input = user_input.lower().strip()
    for key in RESPONSES:
        if key in user_input:
            return RESPONSES[key]
    return "I'm here to help with savings, budgeting, or financial goals! Try asking about saving or investment tips 💬."


# ------------------ Chatbot Page ------------------
def chatbot_page(t):
    st.markdown(
        """
        <style>
        .chat-container {
            background: #0a0f29;
            padding: 25px;
            border-radius: 20px;
            width: 90%;
            margin: auto;
            box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
        }
        .header {
            background: linear-gradient(90deg, #6a5acd, #836fff);
            padding: 15px 25px;
            border-radius: 20px 20px 0 0;
            color: white;
            font-family: 'Poppins', sans-serif;
        }
        .chat-bubble-user {
            background: linear-gradient(90deg, #7b68ee, #6a5acd);
            color: white;
            padding: 10px 15px;
            border-radius: 15px 15px 0 15px;
            margin-left: auto;
            width: fit-content;
            margin-bottom: 10px;
        }
        .chat-bubble-bot {
            background: #e9f0ff;
            color: #333;
            padding: 10px 15px;
            border-radius: 15px 15px 15px 0;
            margin-right: auto;
            width: fit-content;
            margin-bottom: 10px;
        }
        .suggestions button {
            border: none;
            background: #1a3cff;
            color: white;
            font-weight: 600;
            border-radius: 25px;
            padding: 8px 16px;
            margin: 6px;
            cursor: pointer;
            transition: 0.3s;
        }
        .suggestions button:hover {
            background: #0025b3;
        }
        .input-box {
            display: flex;
            align-items: center;
            background: #11183d;
            border-radius: 30px;
            padding: 5px 10px;
            box-shadow: 0px 2px 6px rgba(0,0,0,0.2);
            margin-top: 15px;
        }
        .input-box input {
            border: none;
            outline: none;
            flex: 1;
            padding: 10px;
            background: transparent;
            color: white;
        }
        .send-btn {
            background: #1a3cff;
            border: none;
            cursor: pointer;
            font-size: 20px;
            color: white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # Chat container
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    st.markdown('<div class="header"><h3>💰 SpendMate Assistant</h3><p>Online · Ready to help with your finances</p></div>', unsafe_allow_html=True)

    # Initialize chat state
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display conversation
    for msg in st.session_state.messages:
        role, text = msg
        if role == "user":
            st.markdown(f'<div class="chat-bubble-user">{text}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bubble-bot">{text}</div>', unsafe_allow_html=True)

    # Suggestion buttons (no <hr> now)
    st.markdown("<p style='margin-top:15px; color:#f9f9f9; font-weight:600;'>💬 Try asking:</p>", unsafe_allow_html=True)

    col1, col2, col3, col4, col5 = st.columns(5)
    suggestions = [
        ("How can I save money?", "how can i save money"),
        ("How to build wealth?", "how to build wealth"),
        ("What is compound interest?", "what is compound interest"),
        ("Should I pay off debt first?", "should i pay off debt first"),
        ("What are index funds?", "what are index funds")
    ]

    for i, (label, query) in enumerate(suggestions):
        with [col1, col2, col3, col4, col5][i]:
            if st.button(label, key=f"sugg_{i}"):
                st.session_state.messages.append(("user", query))
                st.session_state.messages.append(("bot", get_bot_response(query)))
                st.rerun()

    # Input area (clean, no hr line)
    st.markdown('<div class="input-box">', unsafe_allow_html=True)
    cols = st.columns([9, 1])
    with cols[0]:
        user_input = st.text_input("", placeholder="Type your question here...", key="chat_input", label_visibility="collapsed")
    with cols[1]:
        if st.button("➤", key="send_btn"):
            if user_input.strip():
                st.session_state.messages.append(("user", user_input))
                st.session_state.messages.append(("bot", get_bot_response(user_input)))
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
