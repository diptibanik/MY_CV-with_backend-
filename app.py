from flask import Flask, render_template, request, redirect, session, send_file, flash
import sqlite3
from fpdf import FPDF
import os

app = Flask(__name__)
app.secret_key = "secretkey"

# Database setup
def init_db():
    with sqlite3.connect("resume.db") as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users
                        (email TEXT PRIMARY KEY, password TEXT,
                         name TEXT, contact TEXT, bio TEXT, skills TEXT,
                         education TEXT, experience TEXT, projects TEXT)''')
init_db()

# Home/Login
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        with sqlite3.connect("resume.db") as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
            user = cur.fetchone()

            if user:
                session["email"] = email
                return redirect("/resume")
            else:
                flash("Wrong email or password!")
                return redirect("/")
    return render_template("login.html")

# Signup
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        with sqlite3.connect("resume.db") as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE email=?", (email,))
            if cur.fetchone():
                flash("Email already exists!")
                return redirect("/signup")
            cur.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, password))
            conn.commit()
        flash("Account created successfully! Please log in.")
        return redirect("/")
    return render_template("signup.html")

# Resume Form
@app.route("/resume", methods=["GET", "POST"])
def resume():
    if "email" not in session:
        return redirect("/")

    email = session["email"]

    with sqlite3.connect("resume.db") as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cur.fetchone()

    if request.method == "POST":
        name = request.form["name"]
        contact = request.form["contact"]
        bio = request.form["bio"]
        skills = request.form["skills"]
        education = request.form["education"]
        experience = request.form["experience"]
        projects = request.form["projects"]

        with sqlite3.connect("resume.db") as conn:
            conn.execute("""UPDATE users SET name=?, contact=?, bio=?, skills=?, education=?, experience=?, projects=?
                            WHERE email=?""",
                         (name, contact, bio, skills, education, experience, projects, email))
            conn.commit()

        # Generate PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(200, 10, txt=name + " - Resume", ln=True, align="C")

        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, f"Contact: {contact}\n\nBio:\n{bio}\n\nSkills:\n{skills}\n\nEducation:\n{education}\n\nExperience:\n{experience}\n\nProjects:\n{projects}")

        filename = f"{email}_resume.pdf"
        pdf.output(filename)

        flash("Resume saved and PDF generated successfully!")
        return send_file(filename, as_attachment=True)

    return render_template("resume.html", user=user)

# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
