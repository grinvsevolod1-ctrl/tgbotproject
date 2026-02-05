import json
import os
from Global_Files.config import order_json


def load_state():
    try:
        with open(order_json, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {} 

def save_state(state_data):
    with open(order_json, 'w') as f:
        json.dump(state_data, f)

def get_term_status(user_id,num):
    if num == 0:
        mess = 'mess_one'
    elif num == 1:
        mess = 'mess_two'
    state_data = load_state()
    user_id_str = str(user_id)  
    if user_id_str not in state_data:
        state_data[user_id_str] = {mess: 0}
    return state_data[user_id_str]

def get_term_status_both(user_id):
    state_data = load_state()
    user_id_str = str(user_id)
    if user_id_str not in state_data:
        state_data[user_id_str] = {'mess_one': False, 'mess_two': False} 
    return state_data[user_id_str]  


def order_status_set_true(user_id,num,message_id):
    if num == 0:
        status = 'mess_one'
    elif num == 1:
        status = 'mess_two'

    state_data = load_state()
    user_id_str = str(user_id)  
    if user_id_str not in state_data:
        state_data[user_id_str] = {status: True}

    state_data[user_id_str][status] = message_id
    save_state(state_data)
