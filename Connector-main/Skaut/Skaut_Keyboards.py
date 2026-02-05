from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, InputFile, InputMediaPhoto, Message
from Skaut.Skaut_Database import get_all_models_from_db
from Global_Files.Global_Func import return_string
from aiogram.types.input_file import FSInputFile
from Global_Files.Bot_Instance import bot
from Skaut.Skaut_Json.JsonUserUploadState import get_message_ids, insert_message_ids, set_message_none
from Global_Files.Global_Func import delete_message_later
from Subscription.Subs_DB_Requests import get_data_subs
import asyncio
# SKAUT
async def skaut_first_menu_tapped(callback: CallbackQuery):
    data = await get_data_subs(which_value='subs_status')
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    if data:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Анкеты',callback_data='user_lots')],
            [InlineKeyboardButton(text='Сделки',callback_data='user_deals')],
            [InlineKeyboardButton(text='Баланс',callback_data='show_balance_menuskaut')],
            [InlineKeyboardButton(text='Подписка',callback_data='show_subs_menuskaut')],
            [InlineKeyboardButton(text='Поддержка',callback_data='user_support')],
            [InlineKeyboardButton(text='Назад',callback_data='menu_anket')]
        ])
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Анкеты',callback_data='user_lots')],
            [InlineKeyboardButton(text='Сделки',callback_data='user_deals')],
            [InlineKeyboardButton(text='Баланс',callback_data='show_balance_menuskaut')],
            [InlineKeyboardButton(text='Поддержка',callback_data='user_support')],
            [InlineKeyboardButton(text='Назад',callback_data='menu_anket')]
        ])
    answer = """Функционал SmB <b>обеспечивает удобное взаимодействие</b> с лотами и <b>безопасное заключение сделок</b> с контрагентами"""
    await callback.message.edit_text(text=answer,reply_markup=keyboard,parse_mode='HTML')

# USER_LOTS
async def choose_lots(chat_id,message_id):
     keyboard = InlineKeyboardMarkup(inline_keyboard=[
          [InlineKeyboardButton(text='Загрузить анкету в базу',callback_data='load_model_to_database')],
          [InlineKeyboardButton(text='Опубликованные',callback_data='show_lots_main')],
          [InlineKeyboardButton(text='Назад',callback_data='skaut')]
     ])
     text = 'Выберите:'
     await bot.edit_message_text(text=text,chat_id=chat_id,message_id=message_id,reply_markup=keyboard)                    
                        
# GET DATA FROM DB
async def show_user_lots(user_name,base_type,chat_id):
    message_ids_array = []
    message_sup = 0
    models = await get_all_models_from_db(database_type=base_type,user_name=user_name)
    if models:
        for model in models:
            model_id = model[11]
            photos = model[12]
            media_group = []
            caption_text = return_string(model[0],model[1],model[2],model[3],model[4],model[5],model[6],model[7],model[8],model[9],model[10],model[11],actual=model[13],additional=model[14])     
            if photos:
                    for i, photo in enumerate(photos):
                        media_group.append(InputMediaPhoto(media=FSInputFile(photo),caption=caption_text if len(media_group) == 0 else None))
            if media_group:
                message_stash = await bot.send_media_group(chat_id=chat_id, media=media_group)
                message_ids = [msg.message_id for msg in message_stash]
                if base_type == 'main':
                    if model[13]:  
                        message_sup = await main_message_list(chat_id=chat_id,model_id=model_id,switch='no',message_id=message_ids[0])
                    else:
                        message_sup = await main_message_list(chat_id=chat_id,model_id=model_id,switch='yes',message_id=message_ids[0])

                elif base_type == 'draw':
                    print(model_id)
                    message_sup = await draw_message_list(chat_id=chat_id,model_id=model_id)
                print('EXECUTE APPEND')
                message_ids.append(message_sup)
                message_ids_array.append(message_ids)
        print('EXECUTE APPEND TO JSON')
        insert_message_ids(user_name=user_name,array_of_msg=message_ids_array)

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Скрыть',callback_data='clear_all')]
        ])

        await bot.send_message(chat_id=chat_id,text='Скрыть моделей',reply_markup=keyboard)                      
    else:
        message_del = await bot.send_message(chat_id=chat_id,text='У вас нет моделей') 
        asyncio.create_task(delete_message_later(chat_id=chat_id,message_id=message_del.message_id,delay=5))


async def draw_message_list(chat_id,model_id):
     keyboard = InlineKeyboardMarkup(inline_keyboard=[
          [InlineKeyboardButton(text='Редактировать',callback_data=f'redact_before_post{model_id}')],
          [InlineKeyboardButton(text='Отправить',callback_data=f'send_to_moderation{model_id}|localtrue')]
     ])
     text = 'Выберите:'
     mess = await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)
     return mess.message_id


async def main_message_list(chat_id,model_id,switch,message_id):
    
     keyboard = InlineKeyboardMarkup(inline_keyboard=[
          [InlineKeyboardButton(text='Изменить Статус',callback_data=f'change_actual{model_id}|switch{switch}|mess{message_id}')]
     ])
     text = 'Выберите:'
     mess = await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)
     return mess.message_id


# CLEAR_ALL
async def clear_lots_from_chat(user_name, chat_id,id):
    mess_ids = get_message_ids(user_name=user_name)
    for mess in mess_ids:
        await bot.delete_messages(chat_id=chat_id,message_ids=mess)
       
    await bot.delete_message(chat_id=chat_id,message_id=id)
    set_message_none(user_name=user_name)
    print('cleared')
        
# Deals????
async def deals_menu(chat_id,message_id):
     keyboard = InlineKeyboardMarkup(inline_keyboard=[
          [InlineKeyboardButton(text='Открытые сделки',callback_data='deals_open')],
          [InlineKeyboardButton(text='Закрытые сделки',callback_data='deals_closed')],
          [InlineKeyboardButton(text='Назад',callback_data='skaut')]
     ])
     text = 'Выберите:'
     await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)

# Support

async def support_menu(chat_id,message_id):
     keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='FAQ',callback_data='support_faq')],
        [InlineKeyboardButton(text='CEO',url='https://t.me/steIIan')],
        [InlineKeyboardButton(text='Модератор',url='https://t.me/Soard_manager')],
        [InlineKeyboardButton(text='Назад',callback_data='skaut')],

     ])
     text = 'Выберите:'
     await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)
     
# FAQ

async def support_faq(chat_id,message_id):
     keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Не понял тут кнопки или проссто текст',callback_data='go')],
        [InlineKeyboardButton(text='Назад',callback_data='user_support')]

          
     ])
     text = 'ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ'
     await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)

# Support_moderator
async def support_moderator(chat_id,message_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Не тоже не понятно что тут должно быть',callback_data='go')],
        [InlineKeyboardButton(text='Назад',callback_data='user_support')]

    ])
    text = 'ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ ТЕКСТ'
    await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)


