import json
filename = 'Admin/Json/JsonAdm.json'

filenamePercent = 'Admin/Json/JsonPercent.json'

def read_json():
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        return None

def write_json(data):
    with open(filename, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

def add_to_json_array(filename, new_value):
    data = read_json()
    if data is not None and 'names' in data:
        data['names'].append(new_value)  
        write_json(data)
    else:
        print("Ошибка: Файл не найден или неверный формат данных.")

def remove_from_json_array(value_to_remove):
    data = read_json()
    if data is not None and 'names' in data:
        if value_to_remove in data['names']:
            data['names'].remove(value_to_remove)  
            write_json(data)
        else:
            print(f"Значение '{value_to_remove}' не найдено в массиве.")
    else:
        print("Ошибка: Файл не найден или неверный формат данных.")

def check_value_in_json_array(value_to_check):
    data = read_json()
    if data is not None and 'names' in data:
        if value_to_check in data['names']:
            print(f"Значение '{value_to_check}' найдено.")
            return True
        else:
            print(f"Значение '{value_to_check}' не найдено.")
            return False
    else:
        print("Ошибка: Файл не найден или неверный формат данных.")
        return False


def read_json_percent():
    try:
        with open(filenamePercent, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        return None

def write_json_percent(data):
    with open(filenamePercent, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)  


def change_value(which_value:str,newValue: int):
    data = read_json_percent()
    if data is not None and which_value in data:
        data[which_value] = newValue
        write_json_percent(data=data)

def get_value(name:str):
    data = read_json_percent()
    if data is not None and name in data:
        return data[name]


def write_value_days_price(date: str,new_value):
    data = read_json_percent()
    newdata = date.replace('days','')
    data[f'days{newdata}'] = new_value
    write_json(data)

def get_value_days(date: str):
    data = read_json_percent()
    return data[f'days{date}']