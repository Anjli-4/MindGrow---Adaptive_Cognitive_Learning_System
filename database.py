import csv
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "Data"

HISTORY_FILE = DATA_DIR / "game_history.csv"
COGNITIVE_FILE = DATA_DIR / "cognitive_data.csv"
DEMO_FILE = DATA_DIR / "demo_learner_history.csv"

FIELDS = [
    "timestamp",
    "user_id",
    "game",
    "difficulty",
    "score",
    "accuracy",
    "time_taken",
    "correct",
    "total",
    "mistakes",
    "recommended_difficulty"
]

# Fictional Indian Senior Demo Learner Profiles (Ages 60–75)
DEMO_PROFILES = [
    {
        "id": "DEMO-RAMESH",
        "name": "Ramesh Verma",
        "age": 68,
        "city": "Lucknow",
        "occupation": "Retired Bank Manager",
        "favorite": "Memory Matrix",
        "quote": "Morning memory training with ginger tea keeps my sequence recall sharp!",
        "avatar": "👨‍🦳",
        "rank": "⚡ Memory Champion"
    },
    {
        "id": "DEMO-SUNITA",
        "name": "Sunita Sharma",
        "age": 63,
        "city": "Jaipur",
        "occupation": "Retired School Principal",
        "favorite": "Pattern Path",
        "quote": "Solving number patterns keeps my mind agile and energised.",
        "avatar": "👩‍🏫",
        "rank": "🌟 Sharp Strategist"
    },
    {
        "id": "DEMO-BALJIT",
        "name": "Col. Baljit Singh (Retd.)",
        "age": 72,
        "city": "Chandigarh",
        "occupation": "Army Veteran",
        "favorite": "Focus Finder",
        "quote": "Observation speed and discipline are timeless cognitive skills.",
        "avatar": "🎖️",
        "rank": "🧠 Grandmaster Thinker"
    },
    {
        "id": "DEMO-MEENAKSHI",
        "name": "Dr. Meenakshi Iyer",
        "age": 66,
        "city": "Chennai",
        "occupation": "Former Botany Professor",
        "favorite": "Memory Matrix",
        "quote": "Noticing details and remembering chains of symbols is pure joy.",
        "avatar": "🔬",
        "rank": "🚀 Steady Challenger"
    }
]


def ensure_history_file():
    """
    Ensures that data files exist and schemas match without modifying or losing existing records.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
for file in [HISTORY_FILE, COGNITIVE_FILE, DEMO_FILE]:
        if not file.exists() or file.stat().st_size == 0:
            with open(file, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
            continue

        # Read existing records safely
        with open(file, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            old_fields = reader.fieldnames or []
            old_records = list(reader)

        # Check whether the CSV needs updated column headers
        if not set(FIELDS).issubset(set(old_fields)):
            updated_records = []
            for old in old_records:
                record = {
                    "timestamp": old.get("timestamp") or datetime.now().isoformat(timespec="seconds"),
                    "user_id": old.get("user_id") or "Learner-001",
                    "game": old.get("game") or old.get("game_type") or "Unknown",
                    "difficulty": old.get("difficulty") or "Easy",
                    "score": old.get("score") or 0,
                    "accuracy": old.get("accuracy") or 0,
                    "time_taken": old.get("time_taken") or 0,
                    "correct": old.get("correct") or 0,
                    "total": old.get("total") or 0,
                    "mistakes": old.get("mistakes") or 0,
                    "recommended_difficulty": old.get("recommended_difficulty") or old.get("difficulty") or "Medium"
                }
                updated_records.append(record)

            with open(file, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(updated_records)


def save_game_result(
    user_id,
    game,
    difficulty,
    score,
    accuracy,
    time_taken,
    correct=0,
    total=0,
    mistakes=0,
    recommended_difficulty="Medium"
):
    """
    Appends a new gameplay record strictly to real user CSV databases (game_history.csv and cognitive_data.csv).
    Keeps demo records and actual user records cleanly separated.
    """
    ensure_history_file()

    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "user_id": str(user_id),
        "game": game,
        "difficulty": difficulty,
        "score": int(round(float(score))),
        "accuracy": round(float(accuracy), 2),
        "time_taken": round(float(time_taken), 2),
        "correct": int(correct),
        "total": int(total),
        "mistakes": int(mistakes),
        "recommended_difficulty": str(recommended_difficulty)
    }

    # If an active session is under a demo ID, save to demo file; otherwise strictly to real user files
    if str(user_id).startswith("DEMO-"):
    target_files = [DEMO_FILE]
else:
    target_files = [HISTORY_FILE, COGNITIVE_FILE]

    for file in target_files:
        with open(file, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writerow(record)


def get_history(user_id=None, include_demo=False):
    """
    Returns list of gameplay records.
    - If user_id starts with 'DEMO-', loads strictly from demo_learner_history.csv.
    - Otherwise loads strictly from live game_history.csv (preserving user records separation).
    """
    ensure_history_file()
    records = []

    target_file = HISTORY_FILE
    if user_id and str(user_id).startswith("DEMO-"):
        target_file = DEMO_FILE if DEMO_FILE.exists() else HISTORY_FILE
    elif include_demo and DEMO_FILE.exists():
        # Optional combined view
        target_file = None

    files_to_read = [target_file] if target_file else [HISTORY_FILE, DEMO_FILE]

    for f_path in files_to_read:
        if not f_path.exists():
            continue
        with open(f_path, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if user_id is None or str(row.get("user_id")) == str(user_id):
                    for key in ["score", "accuracy", "time_taken", "correct", "total", "mistakes"]:
                        try:
                            row[key] = float(row.get(key) or 0)
                        except ValueError:
                            row[key] = 0.0
                    if "recommended_difficulty" not in row or not row["recommended_difficulty"]:
                        row["recommended_difficulty"] = row.get("difficulty", "Medium")
                    records.append(row)

    return records


def get_user_stats(user_id):
    """
    Calculates aggregated statistics for the specified user or demo profile.
    """
    records = get_history(user_id)

    if not records:
        return {
            "games": 0,
            "average_accuracy": 0,
            "best_score": 0,
            "total_points": 0,
            "avg_time": 0,
            "total_mistakes": 0,
            "mastery_level": "🌱 Brain Explorer"
        }

    total_games = len(records)
    avg_acc = round(sum(r["accuracy"] for r in records) / total_games, 1)
    best_score = int(max(r["score"] for r in records))
    total_pts = int(sum(r["score"] for r in records))
    avg_time = round(sum(r["time_taken"] for r in records) / total_games, 1)
    total_mistakes = int(sum(r.get("mistakes", 0) for r in records))

    # Arcade gamified cognitive ranks
    if total_games >= 10 and avg_acc >= 85:
        rank = "🧠 Grandmaster Thinker"
    elif total_games >= 5 and avg_acc >= 75:
        rank = "⚡ Cognitive Ninja"
    elif total_games >= 3 and avg_acc >= 65:
        rank = "🌟 Sharp Strategist"
    elif total_games >= 1:
        rank = "🚀 Rising Challenger"
    else:
        rank = "🌱 Brain Explorer"

    return {
        "games": total_games,
        "average_accuracy": avg_acc,
        "best_score": best_score,
        "total_points": total_pts,
        "avg_time": avg_time,
        "total_mistakes": total_mistakes,
        "mastery_level": rank
    }
