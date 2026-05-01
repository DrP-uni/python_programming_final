import pickle
import os

SAVE_FILE = "savegame.dat"

def save_game_state(manager):
    """Serializes the entire SplendorManager object to a binary file."""
    try:
        with open(SAVE_FILE, "wb") as f:
            pickle.dump(manager, f)
        return True
    except Exception as e:
        print(f"Failed to save game: {e}")
        return False

def load_game_state():
    """Deserializes and returns the SplendorManager object if a save exists."""
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "rb") as f:
                return pickle.load(f)
        except Exception as e:
            print(f"Failed to load game: {e}")
            return None
    return None

def clear_save():
    """Removes the save file once a game is finished."""
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)