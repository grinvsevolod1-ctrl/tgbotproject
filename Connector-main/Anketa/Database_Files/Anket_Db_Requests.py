import os
from Global_Files.Bot_Instance import bot
from Anketa.Json_Files.Anket_Model_Add_Json import get_photo_paths_by_user_id
from Global_Files.GetConnectionWithDB import get_connection
from Database_Users.Request_Main_Database import insert_model_id

     


async def insert_main_db(user_name,chat_id, photos,age, documents, platform, accountActualCount, phoneModel,
                                 timePerDay, taboo, moveSocial, languageLevel, percent, price, index, additional):
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO models_posts (photos, age, documents, platform, account, phone, time, taboo, 
                                               social, language, percent, price, model_id, owner, owner_chat_id, additional)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,%s,%s,%s)
                    """,
                    (photos,age, documents, platform, accountActualCount, phoneModel, timePerDay, 
                     taboo, moveSocial, languageLevel, percent, price, index, user_name,chat_id, additional)
                )
                await insert_model_id(owner=user_name, id=index, type='main')

        except Exception as _ex:
            print(f'ERROR --- {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')
    
                    
                
async def get_chat_user_name_by_id(model_id):
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT owner,owner_chat_id FROM models_posts WHERE model_id = %s""",(model_id,)
                )  
                data = cursor.fetchone()
                if data:
                    seller_user_name, seller_chat_id = data
                    return seller_user_name,seller_chat_id
                else:
                    print('Nonen OF DATA')
        except Exception as _ex:
            print(f'ERROR -GETTING DATA- {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')


def return_string(age,documents,platform, accountActualCount,phoneModel,timePerDay,
                  taboo,moveSocial,languageLevel,percent,price,id):
    cap = f"""#{id}
Возраст: {age}
Документы: {documents}

Платформа: {platform}
Аккаунты: {accountActualCount}

Модель смартфона: {phoneModel}
Готова уделять в день: {timePerDay}

Табу на контент: {taboo}
Продвижение через соцсети: {moveSocial}

Английский: {languageLevel}
Желаемый процент: {percent}%

Стату: Доступна

Цена: {price}$
"""
    return cap










