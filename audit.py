import csv, os, datetime
import pandas as pd

FILE = "audit_log.csv"
COLS = ["time", "file", "verdict", "score", "action"]

def log(name, verdict, score, action):
    new = not os.path.exists(FILE)
    with open(FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(COLS)
        w.writerow([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), name, verdict, score, action])

def read():
    if os.path.exists(FILE):
        return pd.read_csv(FILE)
    return pd.DataFrame(columns=COLS)
