# app.py
from flask import Flask, render_template, redirect, url_for, flash
from analyzer import get_market_outlook  # your analyzer (returns a string)
from notifier import send_email, send_whatsapp

app = Flask(__name__)
app.secret_key = "replace_this_with_any_random_secret"  # used for flash messages

@app.route("/")
def home():
    market_outlook = get_market_outlook()
    return render_template("dashboard.html", market_outlook=market_outlook)

@app.route("/send_email", methods=["POST"])
def send_email_route():
    market_outlook = get_market_outlook()
    status = send_email(market_outlook)
    flash(status)
    return redirect(url_for("home"))

@app.route("/send_whatsapp", methods=["POST"])
def send_whatsapp_route():
    market_outlook = get_market_outlook()
    status = send_whatsapp(market_outlook)
    flash(status)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
