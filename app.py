from flask import Flask, render_template, request, redirect
import pandas as pd
from datetime import datetime
from routine_ai import analyze_routines, productivity_score, routine_recommendations

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():

    # AI insights
    insights = analyze_routines()

    # ROUTINE HISTORY (limit to last 5)
    try:
        df = pd.read_csv("routines.csv")
        df = df.tail(5).iloc[::-1]
        routines = df.to_dict(orient="records")
    except:
        routines = []

    # Productivity score
    score = productivity_score()

    # RECOMMENDATIONS (limit to top 5)
    try:
        recommendations = routine_recommendations()
        recommendations = recommendations[:5]
    except:
        recommendations = []

    # AI Behaviour Insights
    behavior_insights = []

    try:
        df_full = pd.read_csv("routines.csv")

        completion_rate = round((df_full["completed"].astype(int).mean()) * 100, 1)
        most_common_task = df_full["task"].mode()[0]
        most_common_hour = df_full["start_time"].str[:2].mode()[0]

        behavior_insights = [
            f"Average completion rate is {completion_rate}%",
            f"Your most frequent task is '{most_common_task}'",
            f"You usually perform tasks around {most_common_hour}:00",
            "Consider scheduling important tasks during your most successful hours"
        ]

    except:
        behavior_insights = []

    return render_template(
        "dashboard.html",
        insights=insights,
        behavior_insights=behavior_insights,
        routines=routines,
        score=score,
        recommendations=recommendations
    )


@app.route("/add_routine", methods=["POST"])
def add_routine():

    task = request.form["task"]
    start_time = request.form["start_time"]
    duration = request.form["duration"]
    completed = request.form["completed"]

    date = datetime.now().strftime("%Y-%m-%d")

    new_row = {
        "date": date,
        "task": task,
        "start_time": start_time,
        "duration": duration,
        "completed": completed
    }

    try:
        df = pd.read_csv("routines.csv")
    except:
        df = pd.DataFrame(columns=["date", "task", "start_time", "duration", "completed"])

    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

    df.to_csv("routines.csv", index=False)

    return redirect("/dashboard")


if __name__ == "__main__":
    app.run(debug=True)