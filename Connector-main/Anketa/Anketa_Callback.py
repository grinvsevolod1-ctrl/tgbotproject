import os
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import Router
from aiogram.types import Message, CallbackQuery,InlineKeyboardButton, InlineKeyboardMarkup
from Skaut.Skaut_Json.JsonUserUploadState import get_user_state, add_one, set_zero
from Global_Files.Bot_Instance import bot
from Global_Files.config import  folder_path
from Anketa.Json_Files.Anket_Model_Add_Json import add_photo,clear_photos_by_username
from Anketa.Database_Files.Anket_User_Own_DB import insert_draw_data_nd_db, check_and_set_default_value, get_data_from_draw,edit_param, get_data_from_draw_local
from Anketa.Anketa_Keyboards import ask_before_sending,show_edit_list, send_after_yes, change_platfrom
from Global_Files.Global_Func import delete_message_later
from Skaut.Skaut_Keyboards import skaut_first_menu_tapped, choose_lots
from Database_Users.Request_Main_Database import check_user_banned, get_data_by_username, check_user_subs
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, InputMediaPhoto
from Global_Files.Bot_Instance import bot
from Global_Files.config import folder_path,id_of_moderator_channel
from aiogram.types.input_file import FSInputFile
from Admin.Json.JsonAdmin import check_value_in_json_array
from Subscription.Subs_DB_Requests import get_data_subs
from Global_Files.Global_Func import delete_message_later
from Moderator.Reject_Reasons import Message_Delete
import asyncio
dp_anket = Router()

lock = asyncio.Lock()

class Pages(StatesGroup):
    photo = State()
    age = State()
    documents = State()
    platform = State()
    accountActualCount = State()
    phoneModel = State()
    timePerDay = State()
    taboo = State()
    moveSocial = State()
    languageLevel = State()
    percent = State()
    user_name = State()
    chat_id = State()
    additionalInfo = State()
    price = State()
    message_id = State()
    max_index = State()

class Redact(StatesGroup):
    message = State()
    data_type = State()
    model_id = State()
    mess_id = State()
    
async def handle_state_update(message: Message, state: FSMContext, next_state: State, data_key: str, response: str):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена', callback_data='clear_state_and_return')]])
        await state.update_data(**{data_key: message.text})  
        await state.set_state(next_state)
        data = await state.get_data()
        message_id = data.get('message_id')
        await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
        await bot.edit_message_text(text=response, chat_id=message.chat.id, message_id=message_id, reply_markup=keyboard)

@dp_anket.callback_query(lambda c: c.data == 'clear_state_and_return')
async def clear_all(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await choose_lots(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_anket.callback_query(lambda c: c.data.startswith('load_model_to_database'))
async def first_phase(callback: CallbackQuery, state: FSMContext):
    data = callback.data.replace('load_model_to_database','')
    id_mess = callback.message.message_id
    if data == 'Yes':
        await bot.delete_messages(callback.message.chat.id,message_ids=[id_mess-1,id_mess-2,id_mess-3,id_mess-4,])
    banned = await check_user_banned(user_name=callback.from_user.username)
    if banned:
        await callback.message.answer(text='Вы были забанены по причине - чмо')
    else:
        await repeat_block(callback=callback,state=state)
       



async def repeat_block(callback,state):
    if check_value_in_json_array(callback.from_user.username):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=' Мой юзернейм',callback_data='mine_username')],
            [InlineKeyboardButton(text='Отмена',callback_data='clear_state_and_return')]

            ])
        mess = await callback.message.edit_text(text='Введите юзернейм пользователя',reply_markup=keyboard)
        await state.update_data(message_id = mess.message_id)
        await state.set_state(Pages.user_name)

    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена',callback_data='clear_state_and_return')]])
        mess = await callback.message.edit_text('Отправьте 4 фото',reply_markup=keyboard)
        await state.update_data(message_id = mess.message_id)
        await state.update_data(user_name = callback.from_user.username)
        await state.update_data(chat_id = callback.message.chat.id)
        await state.set_state(Pages.photo)


@dp_anket.message(Pages.user_name)
async def admin_phase(message: Message, state: FSMContext):
    data = await get_data_by_username(message.from_user.username)

    await state.update_data(chat_id = data[0])
    await handle_state_update(message=message,state=state,next_state=Pages.photo,data_key='user_name',response='Отправьте 4 фото')

@dp_anket.callback_query(lambda c:c.data =='mine_username')
async def user_names_choose(callback: CallbackQuery, state: FSMContext):
    print('here')
    await state.update_data(user_name=callback.from_user.username)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена', callback_data='clear_state_and_return')]])
    await bot.edit_message_text(chat_id=callback.message.chat.id,text='Отправьте 4 фото',message_id=callback.message.message_id,reply_markup=keyboard)
    await state.update_data(message_id = callback.message.message_id)
    await state.update_data(chat_id = callback.message.chat.id)

    await state.set_state(Pages.photo)

async def procced_code_sync(message: Message, iteration, user_id):
    # Вызов асинхронной функции без asyncio.run()
    await run_code_block(message, iteration, user_id)

async def run_code_block(message: Message, iteration, user_id):
    # Синхронные операции, такие как создание директорий и работа с файлами
    user_folder = f'{folder_path}/{message.from_user.username}'
    
    if not os.path.exists(user_folder):
        os.makedirs(user_folder)

    photo = message.photo[-1]  # Берем последнюю фотографию
    file_id = photo.file_id
    photo_number = iteration['downloaded_photos']
    save_path = os.path.join(user_folder, f'{photo_number}.jpg')

    add_photo(user_id, save_path)  # Добавляем путь фотографии в базу данных
    print('adding photo to folder')

    # Асинхронная операция загрузки файла
    await download_file(file_id, save_path)

# Асинхронная операция загрузки файла
async def download_file(file_id, save_path):
    file = await bot.get_file(file_id)  # Асинхронная операция
    file_path = file.file_path
    await bot.download_file(file_path, save_path)  # Асинхронная операция
    print('BOT DOWNLOADED [PHOTO]')

@dp_anket.message(Pages.photo)
async def second_phase(message: Message, state: FSMContext):
    if not message.photo:
        mess_delete = await message.answer("Пожалуйста, отправьте 4 фотографии одним сообщением")
        asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess_delete.message_id,delay=3))
        return
    user_id = str(message.from_user.username)
    add_one(user_id)
    iteration = get_user_state(user_id)
    print(f'ITERATION - {iteration}')
    await procced_code_sync(message=message,iteration=iteration,user_id=user_id)
    print(f'CODE AFTER SYNC - {iteration}')
    if iteration['downloaded_photos'] == 4:
        set_zero(user_id=user_id)
        data = await state.get_data()
        user_name = data.get('user_name')
        chat_id = data.get('chat_id')
        index = await check_and_set_default_value(owner=user_name,chat_id=chat_id)
        await state.update_data(max_index = index)
        await bot.delete_messages(message.chat.id,message_ids=[message.message_id,message.message_id-1,message.message_id-2,message.message_id-3])
       
        clear_photos_by_username(message.from_user.username)
        
        data = await state.get_data()
        id = data.get('message_id')
        await state.set_state(Pages.age)

        keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена',callback_data='clear_state_and_return')]])
        await bot.edit_message_text(text='Укажите возраст модели',chat_id=message.chat.id,message_id=id,reply_markup=keyboard)



@dp_anket.message(Pages.age)
async def third_phase(message: Message, state: FSMContext):
    try:
        age = int(message.text)
    except ValueError:
        await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
        mess_delete = await bot.send_message(chat_id=message.chat.id,text='Пожалуйста, введите возраст в цифровом формате') 
        asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess_delete.message_id,delay=3)) 
        return 
    await handle_state_update(message=message,state=state,next_state=Pages.documents,data_key='age',response='Укажите актуальные документы')

@dp_anket.message(Pages.documents)
async def third_phase(message: Message, state: FSMContext):
    await state.update_data(documents = message.text)
    data = await state.get_data()
    message_id = data.get('message_id')
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='OnlyFans',callback_data='platform_OnlyFans')],
        # [InlineKeyboardButton(text='Прочее',callback_data='platform_Прочее')],
        [InlineKeyboardButton(text='Отмена',callback_data='clear_state_and_return')]
    ])
    try:
        await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
    except Exception as _ex:
        print(f'ERROR DELETE MESS - {_ex}')
    try:
        await bot.edit_message_text(text='Укажите платформу',chat_id=message.chat.id,message_id=message_id,reply_markup=keyboard)
    except Exception as _ex:
        print(f'ERROR EDITING MESS - {_ex}')
    

@dp_anket.callback_query(lambda c:c.data.startswith('platform_'))
async def third_phase(callback: CallbackQuery,state: FSMContext):
    text = callback.data.replace('platform_','')
    await state.update_data(platform = text)
    data = await state.get_data()
    message_id = data.get('message_id')
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Отмена',callback_data='clear_state_and_return')]
    ])
    await bot.edit_message_text(text='Количество зарегестрированных аккаунтов',
                                chat_id=callback.message.chat.id,message_id=callback.message.message_id,reply_markup=keyboard)
    await state.set_state(Pages.accountActualCount)


@dp_anket.message(Pages.accountActualCount)
async def third_phase(message: Message, state: FSMContext):
    await handle_state_update(message=message,state=state,next_state=Pages.phoneModel,data_key='accountActualCount',response='Модель смартфона модели')
   
@dp_anket.message(Pages.phoneModel)
async def third_phase(message: Message, state: FSMContext): 
    await handle_state_update(message=message,state=state,next_state=Pages.timePerDay,data_key='phoneModel',response='Готовность уделять времени в день\nУкажите в часах')

@dp_anket.message(Pages.timePerDay)
async def third_phase(message: Message, state: FSMContext):
    await handle_state_update(message=message,state=state,next_state=Pages.taboo,data_key='timePerDay',response='Табу на контент')

@dp_anket.message(Pages.taboo)
async def third_phase(message: Message, state: FSMContext):
    await handle_state_update(message=message,state=state,next_state=Pages.moveSocial,data_key='taboo',response='Продвижение через соцсети') 

@dp_anket.message(Pages.moveSocial)
async def third_phase(message: Message, state: FSMContext): 
    await handle_state_update(message=message,state=state,next_state=Pages.languageLevel,data_key='moveSocial',response='Уровень английского')

@dp_anket.message(Pages.languageLevel)
async def third_phase(message: Message, state: FSMContext):
    await handle_state_update(message=message,state=state,next_state=Pages.percent,data_key='languageLevel',response='Желаемый процент')

@dp_anket.message(Pages.percent)
async def third_phase(message: Message, state: FSMContext): 
    try:
        age = int(message.text)
    except ValueError:
        await bot.send_message(chat_id=message.chat.id,text='Пожалуйста, введите процент в цифровом формате') 
        return
    await handle_state_update(message=message,state=state,next_state=Pages.additionalInfo,data_key='percent',response='Дополнительная информация')

@dp_anket.message(Pages.additionalInfo)
async def third_phase(message: Message, state: FSMContext):
    await handle_state_update(message=message,state=state,next_state=Pages.price,data_key='additionalInfo',response='Укажите цену, которую вы хотите получить за модель')

@dp_anket.message(Pages.price)
async def third_phase(message: Message, state: FSMContext):
    await state.update_data(price=message.text) 
    try:
        age = int(message.text)
    except ValueError:
        await bot.send_message(chat_id=message.chat.id,text='Пожалуйста, введите процент в цифровом формате') 
        return
    data = await state.get_data()
    age = data.get('age')
    documents = data.get('documents')
    platform = data.get('platform')
    accountActualCount = data.get('accountActualCount')
    phoneModel = data.get('phoneModel')
    timePerDay = data.get('timePerDay')
    taboo = data.get('taboo')
    moveSocial = data.get('moveSocial')
    languageLevel = data.get('languageLevel')
    percent = data.get('percent')
    additionalInfo = data.get('additionalInfo')
    priceMain = data.get('price') 
    price = int(float(priceMain)*1.2)
    message_id = data.get('message_id')
    max_index = data.get('max_index')
    user_name = data.get('user_name')
    chat_id = data.get('chat_id')
   
    await insert_draw_data_nd_db(user_name=user_name,age=age,documents=documents,platform=platform,accountActualCount=accountActualCount,
                                phoneModel=phoneModel,timePerDay=timePerDay,taboo=taboo,moveSocial=moveSocial,languageLevel=languageLevel,
                                percent=percent,price=price, index= max_index,additional=additionalInfo)
    await ask_before_sending(switch='send',message=message,message_id=message_id,max_id=max_index)
    await state.clear()


# ОТПРАВКА ПОСТА ПОЛЬЗОВАТЕЛЕМ НА МОДЕРАЦИЮ 

@dp_anket.callback_query(lambda c:c.data.startswith('send_to_moderation'))
async def insert(call_back: CallbackQuery):
    mess_id = call_back.message.message_id
    data = call_back.data.split('|')
    index = data[0].replace('send_to_moderation','')
    local = data[1].replace('local','')
    await bot.delete_messages(chat_id=call_back.message.chat.id,message_ids=[mess_id,mess_id-1,mess_id-2,mess_id-3,mess_id-4])
    mess = await send_after_yes(chat_id=call_back.message.chat.id)
    if local == 'false':
        await get_data_from_draw(model_id=index,user_name=call_back.from_user.username,local=local)
    else:
        await get_data_from_draw(model_id=index,user_name=call_back.from_user.username,local=local)



@dp_anket.callback_query(lambda c:c.data.startswith('redact_before_post'))
async def redact(call_back: CallbackQuery):
    data = call_back.data.split('|')
    typeData = data[0].replace('redact_before_post','')
    model_id  = data[1].replace('id','')
    if typeData == 'only':
        await show_edit_list(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id,model_id=model_id,message_to_edit=call_back.message.message_id-4)
        await edit_param(data_type='platform',model_id=model_id,new_data='OnlyFans',chat_id=call_back.message.chat.id)
        await get_data_from_draw_local(model_id=model_id,user_name=call_back.from_user.username,chat_id=call_back.message.chat.id,message_id=call_back.message.message_id-4)
    elif typeData == 'else':
        await show_edit_list(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id,model_id=model_id,message_to_edit=call_back.message.message_id-4)
        await edit_param(data_type='platform',model_id=model_id,new_data='Прочее',chat_id=call_back.message.chat.id)
        await get_data_from_draw_local(model_id=model_id,user_name=call_back.from_user.username,chat_id=call_back.message.chat.id,message_id=call_back.message.message_id-4)
    else:
        await show_edit_list(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id,model_id=model_id,message_to_edit=call_back.message.message_id-4)


# РЕДАКТИОРОВАНИЕ ПОСТА И ДАННЫХ В БАЗЕ ДАННЫХ ПЕРЕД ОТПРАВКОЙ

@dp_anket.callback_query(lambda c:c.data.startswith('edit'))
async def redact_type(call_back: CallbackQuery, state: FSMContext):
    data = call_back.data.split('|')
    data_type = data[0].replace('edit_','')
    model_id = data[1].replace('id','')
    message_edit_id = data[2].replace('mess_id','')
    print(f'MODEL ID12 - {model_id}')
    if data_type == 'platform':
        await change_platfrom(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id,model_id=model_id)
    else:
        await state.update_data(data_type = data_type)
        await state.update_data(model_id = model_id)
        await state.update_data(mess_id = message_edit_id)

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Отмена',callback_data='cancel_delete')]
        ])
        mess_dell = await call_back.message.answer(text='Введите новое значение',reply_markup=keyboard)

        asyncio.create_task(delete_message_later(chat_id=call_back.message.chat.id,message_id=mess_dell.message_id,delay=5))
        await state.set_state(Redact.message)



# ОЖИДАНИЕ ВВВОДА ПОЛЬЗОВАТЕЛЯ 

@dp_anket.message(Redact.message)
async def edit_via_db(message: Message, state: FSMContext):
    data = await state.get_data()
    data_type = data.get('data_type')
    model_id = data.get('model_id')
    mess_id = data.get('mess_id')
    await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
    await edit_param(data_type=data_type,model_id=model_id,new_data=message.text,chat_id=message.chat.id)
    await get_data_from_draw_local(model_id=model_id,user_name=message.from_user.username,chat_id=message.chat.id,message_id=mess_id)

    await state.clear()





@dp_anket.callback_query(lambda c:c.data.startswith('back_pre_post_menu'))
async def return_from_red(callback: CallbackQuery):
    data = callback.data.split('|')
    max_id = data[0].replace('back_pre_post_menu','')
    await ask_before_sending(switch='edit',message=callback.message,max_id=max_id)


@dp_anket.callback_query(lambda c:c.data.startswith('cancel_delete'))
async def return_from_red(callback: CallbackQuery, state: FSMContext):
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await state.clear()



