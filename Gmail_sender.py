import streamlit as st
import pandas as pd
import smtplib
import ssl
from email.message import EmailMessage
from bs4 import BeautifulSoup
import time

# Default templates
DEFAULT_SUBJECT = "Welcome to ROLLER, {name}!"
DEFAULT_BODY = """<html>
  <body style="font-family: Arial, sans-serif;">
    <p>Hi <strong>{name}</strong>,</p>
    <p>Welcome aboard! We're excited to have you at <b>ROLLER</b>.</p>
    <p>📘 Please visit your onboarding portal here:<br>
       <a href="https://example.com/onboarding">Onboarding Portal</a></p>
    <p style="background-color: #ffffcc;"><strong>Next Step:</strong> Complete your onboarding by <b>Friday</b>.</p>
    <p>Best,<br>{sender_name}</p>
  </body>
</html>"""

# Strip HTML for plain-text fallback
def strip_html_tags(html):
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text()

# Send one personalized email
def send_email(smtp, sender_email, sender_name, recipient, subject_tpl, body_tpl):
    subject = subject_tpl.format(**recipient)
    personalized = dict(recipient)
    personalized['sender_name'] = sender_name
    html_body = body_tpl.format(**personalized)
    plain_body = strip_html_tags(html_body)

    msg = EmailMessage()
    msg["From"] = f"{sender_name} <{sender_email}>"
    msg["To"] = recipient["email"]
    msg["Subject"] = subject
    msg.set_content(plain_body)
    msg.add_alternative(html_body, subtype="html")
    smtp.send_message(msg)

# UI
st.set_page_config(page_title="Bulk Email Sender", page_icon="📧")
st.title("📧 Gmail Bulk Email Sender")

with st.sidebar:
    st.header("SMTP Configuration")
    sender_name = st.text_input("Sender Name")
    sender_email = st.text_input("Sender Email")
    smtp_password = st.text_input("App Password", type="password")
    smtp_host = st.text_input("SMTP Host", value="smtp.gmail.com")
    smtp_port = st.number_input("SMTP Port", value=465, step=1)
    delay = st.number_input("Delay between emails (seconds)", value=2.0, step=0.5)

st.subheader("Email Content")
subject = st.text_input("Subject", value=DEFAULT_SUBJECT)
body = st.text_area("HTML Body Template", value=DEFAULT_BODY, height=300)

uploaded_file = st.file_uploader("Upload Recipients CSV (must include 'email', 'name', etc.)", type="csv")

if st.button("🚀 Send Emails"):
    if not uploaded_file:
        st.warning("Please upload a CSV file.")
    elif not sender_email or not smtp_password or not sender_name:
        st.warning("Please complete SMTP configuration in the sidebar.")
    else:
        try:
            df = pd.read_csv(uploaded_file)
            df = df.dropna(subset=["email"])
            st.success(f"{len(df)} recipients loaded.")

            context = ssl.create_default_context()
            server = smtplib.SMTP_SSL(smtp_host, smtp_port, context=context)
            server.login(sender_email, smtp_password)

            for _, row in df.iterrows():
                try:
                    send_email(server, sender_email, sender_name, row, subject, body)
                    st.success(f"✅ Sent to {row['email']}")
                except Exception as e:
                    st.error(f"❌ Failed for {row['email']}: {e}")
                time.sleep(delay)

            server.quit()
            st.success("🎉 All emails processed successfully.")
        except Exception as e:
            st.exception(e)
