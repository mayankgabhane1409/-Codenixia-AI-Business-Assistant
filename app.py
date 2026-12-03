import hmac
import re
<!---->
import pandas as pd
import streamlit as st
<!---->
from assistant import generate_answer
from automation import send_lead_notification
from config import get_setting
from database import (
    get_activity_logs,
    get_leads,
    init_db,
    log_event,
    save_lead,
)
<!---->

st.set_page_config(
    page_title="Codenixia AI Business Assistant",
    page_icon="🤖",
    layout="wide",
)
<!---->
init_db()
<!---->

def valid_email(email: str) -> bool:
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.fullmatch(pattern, email.strip()))
<!---->

st.title("🤖 Codenixia AI Business Assistant")
st.caption(
    "Ask about the assessment, submit an enquiry, or open the admin dashboard."
)
<!---->
chat_tab, lead_tab, admin_tab = st.tabs(
    [
        "💬 AI Assistant",
        "📝 Submit an Enquiry",
        "🔐 Admin Dashboard",
    ]
)
<!---->

# AI chatbot
with chat_tab:
    st.subheader("Ask a question")
    st.write(
        "Ask about the assessment requirements, technologies, "
        "submission items, or deadline."
    )
<!---->
    if "messages" not in st.session_state:
        st.session_state.messages = []
<!---->
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
<!---->
    question = st.chat_input("Type your question here...")
<!---->
    if question:
        st.session_state.messages.append(
            {"role": "user", "content": question}
        )
<!---->
        with st.chat_message("user"):
            st.markdown(question)
<!---->
        with st.chat_message("assistant"):
            with st.spinner("Preparing an answer..."):
                answer = generate_answer(question)
<!---->
            st.markdown(answer)
<!---->
        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )
<!---->
        log_event(
            "chatbot_response",
            "Assistant generated a response.",
        )
<!---->

# Lead capture form
with lead_tab:
    st.subheader("Submit your enquiry")
    st.write("Fields marked with * are required.")
<!---->
    with st.form("lead_form", clear_on_submit=True):
        name = st.text_input("Full name *")
        email = st.text_input("Email address *")
        phone = st.text_input("Phone number")
<!---->
        interest = st.selectbox(
            "Area of interest",
            [
                "AI / LLM",
                "Business Automation",
                "Internship Program",
                "Other",
            ],
        )
<!---->
        message = st.text_area("Message")
        submitted = st.form_submit_button("Submit enquiry")
<!---->
    if submitted:
        if not name.strip():
            st.error("Please enter your name.")
        elif not valid_email(email):
            st.error("Please enter a valid email address.")
        else:
            lead_id = save_lead(
                name=name.strip(),
                email=email.strip(),
                phone=phone.strip(),
                interest=interest,
                message=message.strip(),
            )
<!---->
            email_sent, status_message = send_lead_notification(
                name=name.strip(),
                email=email.strip(),
                phone=phone.strip(),
                interest=interest,
                message=message.strip(),
            )
<!---->
            log_event(
                "email_notification",
                (
                    "Email notification sent."
                    if email_sent
                    else "Email notification not sent."
                ),
            )
<!---->
            st.success(
                f"Enquiry submitted successfully. Reference ID: {lead_id}"
            )
            st.info(status_message)
<!---->

# Password-protected admin dashboard
with admin_tab:
    st.subheader("Admin Dashboard")
<!---->
    admin_password = get_setting("ADMIN_PASSWORD")
<!---->
    if not admin_password:
        st.warning(
            "Admin dashboard is locked. Configure ADMIN_PASSWORD in your "
            "local .env file or hosting secrets."
        )
    else:
        entered_password = st.text_input(
            "Admin password",
            type="password",
            key="admin_password_input",
        )
<!---->
        if entered_password and hmac.compare_digest(
            entered_password,
            admin_password,
        ):
            leads = get_leads()
            activities = get_activity_logs()
<!---->
            st.success("Admin access granted.")
<!---->
            total_col, activity_col = st.columns(2)
            total_col.metric("Total leads", len(leads))
            activity_col.metric(
                "Recent activity entries",
                len(activities),
            )
<!---->
            if leads:
                leads_df = pd.DataFrame(leads)
                st.dataframe(leads_df, use_container_width=True)
<!---->
                csv_data = leads_df.to_csv(index=False).encode("utf-8")
<!---->
                st.download_button(
                    label="Download leads as CSV",
                    data=csv_data,
                    file_name="codenixia_leads.csv",
                    mime="text/csv",
                )
            else:
                st.info("No leads have been submitted yet.")
<!---->
            st.markdown("### Recent activity")
<!---->
            if activities:
                st.dataframe(
                    pd.DataFrame(activities),
                    use_container_width=True,
                )
            else:
                st.info("No activity has been recorded yet.")
<!---->
        elif entered_password:
            st.error("Incorrect admin password.")
