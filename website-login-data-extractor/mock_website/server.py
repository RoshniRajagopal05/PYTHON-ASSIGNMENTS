import json
import os

from pathlib import Path

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR.parent / ".env")

app = Flask(__name__)

app.secret_key = os.getenv(
    "FLASK_SECRET_KEY",
    "local-development-secret-change-me"
)

USERNAME = os.getenv("TEST_USERNAME")
PASSWORD = os.getenv("TEST_PASSWORD")


def load_reports():
    file_path = BASE_DIR / "data" / "reports.json"

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


@app.route("/")
def home():

    if session.get("authenticated"):
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if username == USERNAME and password == PASSWORD:

            session.clear()

            session["authenticated"] = True
            session["username"] = username

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template("login.html", error=None)


@app.route("/dashboard")
def dashboard():

    if not session.get("authenticated"):
        return redirect(url_for("login"))

    reports = load_reports()

    return render_template(
        "dashboard.html",
        reports=reports
    )


@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("login"))


if __name__ == "__main__":

    if not USERNAME or not PASSWORD:
        raise RuntimeError(
            "TEST_USERNAME and TEST_PASSWORD must be configured."
        )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )