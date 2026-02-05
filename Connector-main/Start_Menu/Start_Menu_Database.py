from Global_Files.GetConnectionWithDB import get_connection
from aiogram.types import Message
from Global_Files.Bot_Instance import bot



# def get_and_remove_username(file_path):
#     try:
#         with open(file_path, "r") as file:
#             usernames = file.readlines()
#         if not usernames:
#             return None  
#         username = usernames[0].strip()
#         with open(file_path, "w") as file:
#             file.writelines(usernames[1:]) 

#         return username 
#     except Exception as e:
#         print(f"Ошибка: {e}")
#         return None

def get_and_remove_username(file_path):
    try:
        # Читаем файл
        with open(file_path, "r+") as file:
            content = file.read().strip()  # Убираем лишние пробелы в начале и конце
            
            if not content:  # Если файл пуст
                return None
            
            # Убираем скобки и разделяем слова
            usernames = content.strip("()").split(", ")  
            
            if not usernames:  # Если список пуст
                return None
            
            # Удаляем последний никнейм
            last_username = usernames.pop()  
            
            # Перезаписываем файл
            file.seek(0)  # Перемещаем указатель в начало
            file.write(", ".join(usernames))  # Записываем оставшиеся никнеймы
            file.truncate()  # Удаляем остаток данных
            
            return last_username  # Возвращаем удаленный никнейм
    except Exception as e:
        print(f"Ошибка: {e}")
        return None



