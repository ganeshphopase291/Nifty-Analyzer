# # notifier.py
# import json
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# import smtplib
# import requests
# from urllib.parse import quote_plus

# # load config
# with open("config.json", "r") as f:
#     CONFIG = json.load(f)

# def send_email(message):
#     try:
#         msg = MIMEMultipart()
#         msg["From"] = CONFIG["EMAIL_USER"]
#         msg["To"] = CONFIG["EMAIL_TO"]
#         msg["Subject"] = "NIFTY Market Insight"

#         msg.attach(MIMEText(message, "plain"))

#         server = smtplib.SMTP("smtp.gmail.com", 587)
#         server.starttls()
#         server.login(CONFIG["EMAIL_USER"], CONFIG["EMAIL_PASS"])
#         server.send_message(msg)
#         server.quit()
#         return "✅ Email sent successfully"
#     except Exception as e:
#         return f"❌ Email error: {e}"

# def send_whatsapp(message):
#     try:
#         # Using CallMeBot free API as an example. Replace with Twilio / WhatsApp Business if you prefer.
#         phone = CONFIG.get("WHATSAPP_PHONE")
#         apikey = CONFIG.get("WHATSAPP_APIKEY", "")
#         encoded = quote_plus(message)
#         url = f"https://api.callmebot.com/whatsapp.php?phone={phone}&text={encoded}&apikey={apikey}"
#         resp = requests.get(url, timeout=10)
#         if resp.status_code == 200:
#             return "✅ WhatsApp sent successfully"
#         else:
#             return f"❌ WhatsApp API returned {resp.status_code}"
#     except Exception as e:
#         return f"❌ WhatsApp error: {e}"

import json
import os

config = {}

if os.path.exists("config.json"):
    with open("config.json", "r") as f:
        config = json.load(f)

def send_email(subject, message):
    if not config:
        print("Email config not found. Skipping email notification.")
        return
    # email sending logic here...

def send_whatsapp(message):
    if not config:
        print("WhatsApp config not found. Skipping WhatsApp notification.")
        return
    # whatsapp sending logic here...

