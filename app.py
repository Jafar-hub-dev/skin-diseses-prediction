from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"
bcrypt = Bcrypt(app)

UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ================= DATABASE =================
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            mobile TEXT,
            email TEXT UNIQUE,
            password TEXT,
            created_at TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


create_tables()


# ================= HOME =================
@app.route("/")
def home():
    return render_template("index.html")


# ================= REGISTER =================
@app.route("/register", methods=["POST"])
def register():
    name = request.form["name"]
    mobile = request.form["mobile"]
    email = request.form["email"]
    password = request.form["password"]

    hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

    try:
        conn = get_db()
        conn.execute("""
            INSERT INTO users (name, mobile, email, password, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (name, mobile, email, hashed_pw, datetime.now()))
        conn.commit()
        conn.close()
        flash("Registration successful! Please login.", "success")
    except sqlite3.IntegrityError:
        flash("Email already exists!", "error")

    return redirect(url_for("home"))


# ================= LOGIN =================
@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    conn.close()

    if user and bcrypt.check_password_hash(user["password"], password):
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]
        flash("Login successful!", "success")
    else:
        flash("Invalid credentials!", "error")

    return redirect(url_for("home"))


# ================= UPLOAD PAGE =================
@app.route("/upload")
def upload_page():
    if "user_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("home"))
    return render_template("upload.html")


# ================= PREDICT =================
@app.route("/predict", methods=["POST"])
def predict():
    if "user_id" not in session:
        flash("Please login first!", "error")
        return redirect(url_for("home"))

    image = request.files["image"]
    model = request.form["model"]

    image_path = os.path.join(app.config["UPLOAD_FOLDER"], image.filename)
    image.save(image_path)

    # 🔥 ML MODEL WILL BE CONNECTED HERE
    print("User:", session["user_name"])
    print("Model:", model)
    print("Image saved:", image_path)

    return "Prediction Done (Next: Result Page)"


# ================= LOGOUT =================
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
