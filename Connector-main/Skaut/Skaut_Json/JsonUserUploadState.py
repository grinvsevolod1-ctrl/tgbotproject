import os
import json

STATE_FILE = 'Skaut/photo_state.json'
MESSAGE_IDS = 'Skaut/Message_IDS.json'

def load_state():
    try:
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}  

def save_state(state_data):
    with open(STATE_FILE, 'w') as f:
        json.dump(state_data, f)

def get_user_state(user_id):
    state_data = load_state()
    user_id_str = str(user_id)  # Ensure user_id is a string
    if user_id_str not in state_data:
        state_data[user_id_str] = {"downloaded_photos": 0}
    return state_data[user_id_str]

def add_one(user_id):
    state_data = load_state()
    user_id_str = str(user_id)  # Ensure user_id is a string
    if user_id_str not in state_data:
        state_data[user_id_str] = {"downloaded_photos": 0}

    state_data[user_id_str]["downloaded_photos"] += 1
    save_state(state_data)

def set_zero(user_id):
    state_data = load_state()
    user_id_str = str(user_id)  # Ensure user_id is a string
    if user_id_str not in state_data:
        state_data[user_id_str] = {"downloaded_photos": 0}
        
    state_data[user_id_str]["downloaded_photos"] = 0
    save_state(state_data)




def load_state_message():
    try:
        with open(MESSAGE_IDS, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {} 

def save_state_message(state_data):
    with open(MESSAGE_IDS, 'w') as f:
        json.dump(state_data, f)

def get_message_ids(user_name):
    state_data = load_state_message()  # Load existing state data

    if user_name in state_data:
        # Return the message_ids for the user
        return state_data[user_name]["message_ids"]
    else:
        print(f'No data found for user: {user_name}')
        return None  # Return None if the user does not exist


def insert_message_ids(user_name, array_of_msg):
    state_data = load_state_message()  # Load existing state data

    if user_name not in state_data:
        # Initialize a new entry for the user if it doesn't exist
        state_data[user_name] = {"message_ids": []}

    # Append the new array of message IDs to the existing list
    state_data[user_name]["message_ids"] = array_of_msg

    # Save the updated state data
    save_state_message(state_data)

def set_message_none(user_name):
    state_data = load_state_message()  # Load existing state data

    if user_name not in state_data:
        # Initialize a new entry for the user if it doesn't exist
        state_data[user_name] = {"message_ids": []}

    # Append the new array of message IDs to the existing list
    state_data[user_name]["message_ids"] = []

    # Save the updated state data
    save_state_message(state_data)