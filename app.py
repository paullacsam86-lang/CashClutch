from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "cashclutch_secret"

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount REAL,
        category TEXT,
        date TEXT,
        type TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/register_page")
def register_page():
    return render_template("register.html")

@app.route("/forgot_page")
def forgot_page():
    return render_template("forgot.html")

@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    password = request.form["password"]
    confirm_password = request.form["confirm_password"]

    if password != confirm_password:
        return "Passwords do not match"

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
              (username, password))

    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (username, password))

    user = c.fetchone()
    conn.close()

    if user:
        session["user_id"] = user[0]
        return redirect("/dashboard")

    return "Invalid login"

@app.route("/forgot_password", methods=["POST"])
def forgot_password():
    username = request.form["username"]
    new_password = request.form["new_password"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("UPDATE users SET password=? WHERE username=?",
              (new_password, username))

    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM expenses WHERE user_id=?",
              (session["user_id"],))
    expenses = c.fetchall()

    income_total = sum(e[2] for e in expenses if e[5] == "income")
    expense_total = sum(e[2] for e in expenses if e[5] == "expense")
    balance = income_total - expense_total

    c.execute("SELECT username FROM users WHERE id=?",
              (session["user_id"],))

    username = c.fetchone()[0]
    conn.close()

    return render_template("dashboard.html",
                           expenses=expenses,
                           income_total=income_total,
                           expense_total=expense_total,
                           balance=balance,
                           username=username)

@app.route("/add_transaction", methods=["POST"])
def add_transaction():
    if "user_id" not in session:
        return redirect("/")

    amount = float(request.form["amount"])
    category = request.form["category"]
    date = request.form["date"]
    ttype = request.form["type"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        INSERT INTO expenses (user_id, amount, category, date, type)
        VALUES (?, ?, ?, ?, ?)
    """, (session["user_id"], amount, category, date, ttype))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

@app.route("/delete_transaction/<int:id>")
def delete_transaction(id):
    if "user_id" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("DELETE FROM expenses WHERE id=? AND user_id=?",
              (id, session["user_id"]))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

@app.route("/edit_transaction/<int:id>")
def edit_transaction(id):
    if "user_id" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT * FROM expenses WHERE id=? AND user_id=?",
              (id, session["user_id"]))

    expense = c.fetchone()
    conn.close()

    return render_template("edit.html", expense=expense)

@app.route("/update_transaction/<int:id>", methods=["POST"])
def update_transaction(id):
    if "user_id" not in session:
        return redirect("/")

    amount = float(request.form["amount"])
    category = request.form["category"]
    date = request.form["date"]
    ttype = request.form["type"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        UPDATE expenses
        SET amount=?, category=?, date=?, type=?
        WHERE id=? AND user_id=?
    """, (amount, category, date, ttype, id, session["user_id"]))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT username FROM users WHERE id=?",
              (session["user_id"],))

    username = c.fetchone()[0]
    conn.close()

    return render_template("profile.html", username=username)

@app.route("/update_profile", methods=["POST"])
def update_profile():
    if "user_id" not in session:
        return redirect("/")

    username = request.form["username"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("UPDATE users SET username=?, password=? WHERE id=?",
              (username, password, session["user_id"]))

    conn.commit()
    conn.close()

    return redirect("/profile")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

    