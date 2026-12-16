import csv
from datetime import datetime
from pathlib import Path

class ReportManager:
    FIELDS = ["time", "action", "file", "bytes", "status"]
    def __init__(self, path="data/reports.csv"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
    def log(self, action, file, size, status="ok"):
        new = not self.path.exists()
        with self.path.open("a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new: w.writerow(self.FIELDS)
            w.writerow([datetime.now().isoformat(timespec="seconds"), action, file, size, status])
    def rows(self):
        if not self.path.exists(): return []
        with self.path.open(encoding="utf-8") as f:
            return list(csv.DictReader(f))