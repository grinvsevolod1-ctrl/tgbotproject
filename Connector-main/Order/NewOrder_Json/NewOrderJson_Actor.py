import json

MESSAGE_IDS = 'Order/NewOrder_Json/NewOrder.json'

def load_state_message():
    try:
        with open(MESSAGE_IDS, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {} 

def save_state_message(state_data):
    with open(MESSAGE_IDS, 'w') as f:
        json.dump(state_data, f)

def get_message_id(chat_id, message_id_prefix):
    state_data = load_state_message()  # Загружаем данные
    print(f"Looking for prefix: {message_id_prefix}")
    
    if chat_id in state_data:
        # Проходим по сообщениям в "message_ids"
        for value in state_data[chat_id]["message_ids"]:
            if value.startswith(message_id_prefix):  
                print(f'VALUE OF MESSAGE ID WAS FOUND - {value}')
                state_data[chat_id]["message_ids"].remove(value)  # Удаляем сообщение
                save_state_message(state_data)  # Сохраняем обновлённые данные
                return unformat_mess(message_id=value)  # Возвращаем результат
                
        # Если ничего не найдено
        print(f'No message starting with "{message_id_prefix}" found for Chat ID {chat_id}')
        return None
    else:
        # Если chat_id не найден
        print(f'No data found for Chat ID: {chat_id}')
        return None


  


def insert_message_ids(chat_id, message_id):
    print(message_id)
    state_data = load_state_message()  

    if chat_id not in state_data:
        state_data[chat_id] = {"message_ids": []}
    state_data[chat_id]["message_ids"].append(message_id)
    save_state_message(state_data)

def format_mess_and_add(chat_id,mess_id,room_id,model_id):
    mess = f'r{room_id}|m{model_id}|id{mess_id}'
    print(mess)
    insert_message_ids(chat_id=chat_id,message_id=mess)

def format_mess_and_get(chat_id,room_id,model_id):
    mess = f'r{room_id}|m{model_id}'
    mess
    return get_message_id(chat_id=chat_id,message_id_prefix=mess)

def unformat_mess(message_id: str):
    data = message_id.split('|')
    mess = data[2].replace('id','')
    print(f'HERE WE GO - {mess}')
    try: 
        return int(mess)
    except Exception as _ex:
        print(f'ERROR UNFORMATING - {_ex}')
        
        return None