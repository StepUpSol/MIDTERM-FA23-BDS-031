"""Validate a running service against the exact checkout being deployed."""
import csv
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

base = sys.argv[1]
config = json.loads(Path("config.json").read_text())
dataset = Path("dataset/train.csv")
with dataset.open() as stream:
    rows = list(csv.DictReader(stream))
digest = hashlib.sha256(dataset.read_bytes()).hexdigest()
for attempt in range(30):
    try:
        with urlopen(base + "/metrics", timeout=2) as response:
            metrics = json.load(response)
        break
    except OSError:
        if attempt == 29:
            raise
        time.sleep(1)
assert metrics["student_id"] == config["student_id"]
assert metrics["git_sha"] == os.environ["GIT_COMMIT"]
assert metrics["model_version"] == digest[:12]
assert metrics["training_rows"] == len(rows)
assert 0 <= metrics["accuracy"] <= 1
records = [{f: row[f] for f in config["features"]} for row in rows[:3]]
request = Request(base + "/predict", data=json.dumps({"records": records}).encode(),
                  headers={"Content-Type": "application/json"})
with urlopen(request, timeout=5) as response:
    prediction = json.load(response)
assert len(prediction["predictions"]) == len(prediction["probabilities"]) == len(records)
for label, probability in zip(prediction["predictions"], prediction["probabilities"]):
    assert label in (0, 1) and 0 <= probability <= 1
print(json.dumps(metrics))
