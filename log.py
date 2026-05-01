import json
import os
import datetime

FILE_NAME = "game_records.json"

def save_game_record(winner_name, players):
    """Writes the winner's result to a permanent JSON file."""
    winner_points = next(p.points for p in players if p.name == winner_name)
    record = {
        "winner": winner_name,
        "points": winner_points,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    
    records = []
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as f:
            try:
                records = json.load(f)
            except:
                records = []
            
    records.append(record)
    with open(FILE_NAME, "w") as f:
        json.dump(records, f, indent=4)

def get_records():
    """Retrieves the last 10 game records."""
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as f:
            try:
                return json.load(f)[-10:]
            except:
                return []
    return []