from flask import Flask, render_template, request, redirect
import sqlite3
import pandas as pd
from datetime import date

app = Flask(__name__)

# Create database
def create_database():
    conn = sqlite3.connect("database.db")

    conn.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        deadline TEXT,
        difficulty INTEGER,
        hours REAL,
        progress INTEGER
    )
    """)

    conn.commit()
    conn.close()


# Calculate deadline risk
def predict_risk(deadline, difficulty, hours, progress):

    today = date.today()
    deadline_date = date.fromisoformat(deadline)

    days_left = (deadline_date - today).days

    remaining_hours = hours * (100 - progress) / 100

    risk = 0

    if days_left <= 2:
        risk += 40
    elif days_left <= 5:
        risk += 25
    elif days_left <= 10:
        risk += 10

    risk += difficulty * 8

    if remaining_hours > days_left * 3:
        risk += 25

    if progress == 100:
        return "Completed"

    if risk >= 65:
        return "High Risk"

    elif risk >= 35:
        return "Medium Risk"

    else:
        return "Low Risk"


# Home page
@app.route("/")
def home():

    conn = sqlite3.connect("database.db")

    data = conn.execute("SELECT * FROM tasks").fetchall()

    conn.close()

    tasks = []

    for task in data:

        risk = predict_risk(
            task[2],
            task[3],
            task[4],
            task[5]
        )

        tasks.append({
            "id": task[0],
            "title": task[1],
            "deadline": task[2],
            "difficulty": task[3],
            "hours": task[4],
            "progress": task[5],
            "risk": risk
        })

    # Pandas workload analysis
    if tasks:
        df = pd.DataFrame(tasks)
        total_tasks = len(df)
        high_risk = len(df[df["risk"] == "High Risk"])
    else:
        total_tasks = 0
        high_risk = 0

    return render_template(
        "index.html",
        tasks=tasks,
        total=total_tasks,
        high_risk=high_risk
    )


# Add task
@app.route("/add", methods=["POST"])
def add_task():

    title = request.form["title"]
    deadline = request.form["deadline"]
    difficulty = int(request.form["difficulty"])
    hours = float(request.form["hours"])
    progress = int(request.form["progress"])

    conn = sqlite3.connect("database.db")

    conn.execute("""
    INSERT INTO tasks
    (title, deadline, difficulty, hours, progress)
    VALUES (?, ?, ?, ?, ?)
    """, (title, deadline, difficulty, hours, progress))

    conn.commit()
    conn.close()

    return redirect("/")


# Delete task
@app.route("/delete/<int:id>")
def delete_task(id):

    conn = sqlite3.connect("database.db")

    conn.execute("DELETE FROM tasks WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/")


if __name__ == "__main__":

    create_database()

    app.run(debug=True)
