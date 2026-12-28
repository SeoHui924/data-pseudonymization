import csv
import sys

from transform import transform

PAIRS = [("000000012", "STUDY-0001"), ("25", "STUDY-0002")]
ROWS = [
    {"id": x, "date": "2024-02-28", "name": "SYNTHETIC"}
    for x in ["12", "000000012", "25", "77", "X"]
]

if __name__ == "__main__":
    writer = csv.DictWriter(sys.stdout, fieldnames=["row", "alias", "date", "status"])
    writer.writeheader()
    writer.writerows(transform(ROWS, PAIRS))
