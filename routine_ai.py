import pandas as pd

def clean_task_name(task):

    task = str(task).strip().lower()

    # remove extra spaces
    task = " ".join(task.split())

    # capitalize first letter
    task = task.capitalize()

    return task

def analyze_routines():

    try:
        df = pd.read_csv("routines.csv")
        df["hour"] = df["start_time"].str.split(":").str[0].astype(int)
        df["task"] = df["task"].apply(clean_task_name)
    except:
        return {}

    if df.empty:
        return {}

    # convert completed column to numeric
    df["completed"] = df["completed"].fillna(0).astype(int)

    # group by task and time slot
    grouped = df.groupby(["task","hour"]).agg(
    success_rate=("completed","mean"),
    attempts=("completed","count")
).reset_index()

    results = {}

    for _, row in grouped.iterrows():

        task = row["task"]
        hour = row["hour"]
        success_rate = row["success_rate"]
        attempts = row["attempts"]

        if attempts < 2:
            continue

    if task not in results or success_rate > results[task]["success_rate"]:
        results[task] = {
            "best_time": f"{hour}:00",
            "success_rate": success_rate,
            "attempts": attempts
        }

    return results

def productivity_score():

    try:
        df = pd.read_csv("routines.csv")

        today = pd.Timestamp.today().strftime("%Y-%m-%d")

        df_today = df[df["date"] == today]

        if len(df_today) == 0:
            return 0

        completed = df_today["completed"].astype(int).sum()

        total = len(df_today)

        score = (completed / total) * 100

        return round(score,1)

    except:
        return 0

def routine_recommendations():

    try:
        df = pd.read_csv("routines.csv")
    except:
        return []

    if df.empty:
        return []

    df["completed"] = df["completed"].astype(int)

    df["hour"] = df["start_time"].str.split(":").str[0].astype(int)

    grouped = df.groupby(["task","hour"])["completed"].mean().reset_index()

    recommendations = []

    for task in grouped["task"].unique():

        task_data = grouped[grouped["task"] == task]

        best = task_data.loc[task_data["completed"].idxmax()]

        recommendations.append({
"task": task,
"start_time": f"{int(best['hour'])}:00",
"success_rate": round(best["completed"] * 100,1),
"reason": "Highest historical completion rate"
})

    return recommendations