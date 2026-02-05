from Global_Files.GetConnectionWithDB import get_connection
from Database_Users.Request_Main_Database import insert_model_id
from Anketa.Json_Files.Anket_Model_Add_Json import get_photo_paths_by_user_id
from Anketa.Database_Files.Anket_Db_Requests import insert_main_db
from Global_Files.config import folder_path,id_of_moderator_channel
from aiogram.types.input_file import FSInputFile
from Global_Files.Bot_Instance import bot
from aiogram.types import InputMediaPhoto, InlineKeyboardButton, InlineKeyboardMarkup
import asyncio
from Global_Files.Global_Func import delete_message_later
from Admin.Json.JsonAdmin import get_value
from Subscription.Subs_DB_Requests import get_data_subs

async def get_max_index_from_models(type:str):
    ids = []
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                if type == 'main':
                    cursor.execute(
                        """SELECT COALESCE(MAX(model_id), 0) FROM models_posts"""
                    )
                    max_main_id = cursor.fetchone()[0]
                    if max_main_id:
                        return max_main_id + 1
                    else:
                        return 1
                elif type == 'draw':
                    cursor.execute(
                        """SELECT COALESCE(MAX(model_id), 0) FROM models_draw_list"""
                    )
                    max_draw_id = cursor.fetchone()[0]
                    if max_draw_id:
                        return max_draw_id + 1
                    else:
                        return 1
                elif type == 'both':
                    cursor.execute(
                        """SELECT COALESCE(MAX(model_id), 0) FROM models_posts"""
                    )
                    id_main = cursor.fetchone()[0]
                    if id_main: 
                        ids.append(id_main+1)

                    else: ids.append(1)
                    cursor.execute(
                        """SELECT COALESCE(MAX(model_id), 0) FROM models_draw_list"""
                    )
                    id_draw = cursor.fetchone()[0]
                    if id_draw: ids.append(id_draw+1)
                    else: ids.append(1)
                
                return ids
        except Exception as _ex:
            print(f'ERROR FINDING ID TYPE - {type} - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')


async def check_and_set_default_value(owner: str,chat_id):
    photo = get_photo_paths_by_user_id(user_id=owner)
    
    connection = get_connection('model') 
    if connection:
        try:
            with connection.cursor() as cursor:
                index = await get_max_index_from_models(type='draw')
                cursor.execute(
                        """INSERT INTO models_draw_list (owner, owner_chat_id, photos, model_id) VALUES (%s, %s, %s, %s)""",
                        (owner,chat_id, photo, index) 
                )
                return index
        except Exception as e:
            print(f"Error occurred: {e}")
            connection.rollback()  
        finally:
            connection.close() 

async def insert_draw_data_nd_db(user_name,age,documents,platform,accountActualCount,phoneModel,timePerDay,taboo,moveSocial,languageLevel,percent,price,index,additional):
    
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE models_draw_list
                    SET age = %s, documents = %s, platform = %s, account = %s, phone = %s, 
                        time = %s, taboo = %s, social = %s, language = %s, percent = %s, price = %s, additional = %s
                    WHERE model_id = %s AND owner = %s
                    """,
                    (age, documents, platform, accountActualCount, phoneModel, timePerDay, 
                     taboo, moveSocial, languageLevel, percent, price,additional, index, user_name)
                )
                await insert_model_id(owner=user_name,id=index,type='draw')
              
        except Exception as _ex:
            print(f'ERROR - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')

async def get_data_from_draw(model_id,user_name,local=None,chat_id=None):
    ids = await get_max_index_from_models(type='both')
    if local == 'true' or local == 'reject':
        max_main = model_id
    else:

        max_main = ids[0]
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT age,documents,platform,account,phone,time,taboo,social,language,percent,price,photos,additional
                    FROM models_draw_list WHERE model_id = %s AND owner = %s """,(model_id,user_name)
                )
                data = cursor.fetchone()
                if data:
                    age,documents,platform,account,phone,time,taboo,social,language,percent,price,photos,additional = data
                    if local == 'true':
                        caption = return_string(age,documents,platform,account,phone,time,taboo,social,language,percent,price,model_id,additonal=additional)
                    else:
                        caption = return_string(age,documents,platform,account,phone,time,taboo,social,language,percent,price,max_main,additonal=additional)
                    await send_anket_to_channel(caption=caption,id_for_callback=model_id,id_main=max_main,photos=photos,chat_id=chat_id,local=local)
                    print('DATA GET SUCCESSFULLY DRAW!!!')
        except Exception as _ex:
            print(f'ERROR DATA RETRIEVED FROM DRAW FAILED REASON- {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')


async def merge_data_from_draw_to_main(model_id):
    ids = await get_max_index_from_models(type='both')
    max_main = ids[0]
    max_draw = ids[1]
    our_percent = await get_data_subs(which_value='percent')
    print(f'ID OF DRAW - {model_id}')
    print(f'ID OF MAIN - {max_main}')
    print(f'FUNC DRAW ID - {max_draw}')
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT age, documents, platform, account, phone, time, taboo, social, language, percent, price, photos, owner, owner_chat_id, additional
                    FROM models_draw_list 
                    WHERE model_id = %s""", (model_id,)
                )
                print('SUCESSFULL GETTING DATA')
                data = cursor.fetchone()
                print(data)
                if data:
                    age,documents,platform,account,phone,time,taboo,social,language,percent,price,photos,owner,chat_id, additional = data
                    await insert_main_db(owner,chat_id,photos,age,documents,platform,account,phone,time,taboo,social,language,percent,price+price*our_percent,max_main,additional=additional)
        except Exception as _ex:
            print(f'ERROR MERGING DATA- {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')




def return_string(age,documents,platform, accountActualCount,phoneModel,timePerDay,
                  taboo,moveSocial,languageLevel,percent,price,id,additonal):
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

Дополнительная информация: {additonal}

Статуc: Доступна

Цена: {price}$
"""
    return cap


async def edit_param(data_type: str, model_id: int, new_data: str, chat_id: int):
    print(f'MODEL ID - {model_id}')
    allowed_columns = {'age', 'documents', 'platform', 'account', 'phone', 
                       'time', 'taboo', 'social', 'language', 'percent', 
                       'price','additional','platform'}  

    if data_type not in allowed_columns:
        print(f'Invalid data type: {data_type}')
        return 
    if data_type == 'age':
        try:
            age = int(new_data)
        except ValueError:
            
            await wrong_type(chat_id=chat_id)
            return 

    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"""UPDATE models_draw_list SET {data_type} = %s WHERE model_id = %s""",
                    (new_data, model_id)
                )
                await edit_success(chat_id=chat_id)
                    
        except Exception as _ex:
            print(f'ERROR EDITING PARAM {data_type} - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')


async def send_anket_to_channel(caption,id_for_callback,photos,id_main=None,local=None,chat_id=None):
        media = []
        for photo_path in photos:
                media.append(InputMediaPhoto(media=FSInputFile(photo_path), caption=caption if len(media) == 0 else None))
        if media:
            if local == 'true' or local == 'reject':
                await bot.send_media_group(chat_id=chat_id, media=media)
            else:
                await bot.send_media_group(chat_id=id_of_moderator_channel, media=media)
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='Одобрить',callback_data=f'aprove{id_for_callback}|id_main{id_main}'),
                 InlineKeyboardButton(text='Отказать',callback_data=f'reject{id_for_callback}|id_main{id_main}')]
            ])
            keyboardReturn = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text='Да все верно',callback_data=f'send_to_moderation{id_for_callback}|localfalse')],
                    [InlineKeyboardButton(text='Нет, отредактировать',callback_data=f'redact_before_postnety|id{id_for_callback}')]
                ])
            if local == 'true':
                await bot.send_message(chat_id=chat_id,text='Перед отправкой убедитесь что все верно',reply_markup=keyboardReturn)
            elif local == 'reject':
                pass
            else:
                await bot.send_message(chat_id=id_of_moderator_channel,text='Новая заявка на размещение',reply_markup=keyboard)
        else:
            print("No photos found in the folder.")

async def wrong_type(chat_id):
     print('GOOD')
     text = 'Введите числовое значение'
     await bot.send_message(chat_id=chat_id,text=text)

async def edit_success(chat_id):



    text = 'Изменено'
    mess_id = await bot.send_message(chat_id=chat_id,text=text)
    asyncio.create_task(delete_message_later(chat_id=chat_id,message_id=mess_id.message_id,delay=5))




async def get_data_from_draw_local(model_id,user_name,chat_id,message_id):
    print(model_id)
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT age,documents,platform,account,phone,time,taboo,social,language,percent,price,photos,additional
                    FROM models_draw_list WHERE model_id = %s AND owner = %s """,(model_id,user_name)
                )
                
                data = cursor.fetchone()
                if data:
                    age,documents,platform,account,phone,time,taboo,social,language,percent,price,photos,additional = data
                    print(platform)
                    caption = return_string(age,documents,platform,account,phone,time,taboo,social,language,percent,price,model_id,additonal=additional)
                    await bot.edit_message_caption(chat_id=chat_id,message_id=message_id,caption=caption)
        except Exception as _ex:
            print(f'ERROR DATA RETRIEVED FROM DRAW FAILED REASON--- {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')