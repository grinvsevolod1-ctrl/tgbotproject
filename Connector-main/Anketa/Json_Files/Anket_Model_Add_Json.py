import json
import os
from typing import Dict, Any
from typing import List
DATA_FILE = 'Anketa/upload.json'


def load_data() -> Dict[str, Any]:
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, 'r', encoding='utf-8') as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return {}

def save_data(data: Dict[str, Any]) -> None:
    with open(DATA_FILE, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

def add_photo(user_id: str, photo_path: str) -> None:
    data = load_data()
    if user_id not in data:
        data[user_id] = {"photos": []}
    next_index = len(data[user_id]["photos"]) + 1
    data[user_id]["photos"].append(photo_path)
    
    save_data(data)

def update_field(user_id: str, field: str, value: Any) -> None:
    data = load_data()
    if user_id not in data:
        data[user_id] = {"photos": []}
    data[user_id][field] = value
    save_data(data)

def get_user_data(user_id: str) -> Dict[str, Any]:
    data = load_data()
    return data.get(user_id, {})


def get_photo_paths_by_user_id(user_id: str) -> List[str]:
    with open(DATA_FILE, 'r') as file:
        data = json.load(file)
    user_data = data.get(user_id, {})
    photos = user_data.get("photos", [])
    return photos

def clear_photos_by_username(user_id: str) -> None:
    data = load_data()
    if user_id in data:
        data[user_id]["photos"] = [] 
        save_data(data)
    else:
        print(f"No entry found for user ID {user_id}. No photos to clear.")