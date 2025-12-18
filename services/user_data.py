import json
import os

USER_DATA_FILE = "user_data.json"

def load_user_data():
    if os.path.exists(USER_DATA_FILE):
        try:
            with open(USER_DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_user_data(data):
    with open(USER_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user_group(user_id):
    data = load_user_data()
    return data.get(str(user_id), "115")

def set_user_group(user_id, group_id):
    data = load_user_data()
    data[str(user_id)] = str(group_id)
    save_user_data(data)