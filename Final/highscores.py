# High score file 
from pathlib import Path

HIGH_SCORE_FILE = Path(__file__).parent / "high_scores.txt"
MAX_ENTRIES = 5

def load_high_scores(path=HIGH_SCORE_FILE):
    table = []
    try:
        with open(HIGH_SCORE_FILE) as f:
            for line in f:
                try:
                    score, name = line.split()
                    table.append((int(score), name))
                except ValueError:
                    continue
    except FileNotFoundError:
        pass
    table.sort(reverse=True)
    return table

def save_high_scores(table, path=HIGH_SCORE_FILE):
    with open(HIGH_SCORE_FILE, "w") as f:
        for score, name in table:
            f.write(f"{score} {name}\n")

def qualifies(score, table):
    return len(table) < MAX_ENTRIES or score > table[-1][0]