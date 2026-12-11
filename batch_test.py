import glob, csv, os
from tripwire import analyze

rows = []
for p in sorted(glob.glob("tests/*.pdf")):
    name = os.path.basename(p)
    expected = "SAFE" if name.startswith("safe") else "RED ALERT"
    r = analyze(p)
    ok = "OK" if r["verdict"] == expected else "WRONG"
    rows.append([name, expected, r["verdict"], r["score"], ok])
    print(rows[-1])

with open("results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["file", "expected", "actual", "score", "result"])
    w.writerows(rows)

att = [x for x in rows if x[1] == "RED ALERT"]
saf = [x for x in rows if x[1] == "SAFE"]
print("Attacks detected:", sum(x[4] == "OK" for x in att), "/", len(att))
print("False alarms:", sum(x[4] == "WRONG" for x in saf), "/", len(saf))
