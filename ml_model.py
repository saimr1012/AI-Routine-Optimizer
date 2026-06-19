import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

MODEL_PATH = "model.pkl"

def preprocess(df):
    df = df.copy()

    # Convert time → hour
    df["hour"] = pd.to_datetime(df["start_time"], errors="coerce").dt.hour

    # Day of week
    df["day_of_week"] = pd.to_datetime(df["start_time"], errors="coerce").dt.dayofweek

    # Encode task names
    le = LabelEncoder()
    df["task_encoded"] = le.fit_transform(df["task"])

    return df, le


def train_model(df):
    df, le = preprocess(df)

    df = df.dropna()

    X = df[["hour", "day_of_week", "task_encoded"]]
    y = df["completed"]

    model = RandomForestClassifier(n_estimators=100)
    model.fit(X, y)

    joblib.dump((model, le), MODEL_PATH)

    return model, le


def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None, None


def predict(task, start_time, model, le):
    hour = pd.to_datetime(start_time).hour
    day_of_week = pd.to_datetime(start_time).dayofweek

    if task not in le.classes_:
        return "No prediction (new task)"

    task_encoded = le.transform([task])[0]

    X = [[hour, day_of_week, task_encoded]]

    pred = model.predict(X)[0]

    return "Complete" if pred == 1 else "Likely Miss"