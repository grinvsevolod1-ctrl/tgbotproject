from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, CallbackQuery, InputMediaPhoto
from aiogram.filters import Command
from aiogram import Router
from Admin.Json.JsonAdmin import check_value_in_json_array

from Admin.AdminKeyboards import cancel_post, show_admin_panel, change_percent, subscirbe_menu, choose_price_for, need_photo, choose_option

from Database_Users.Request_Main_Database import get_all_chat_ids
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from Global_Files.Bot_Instance import bot
from Global_Files.Global_Func import delete_message_later, create_handler, btn, delete_fast
from Admin.Json.JsonAdmin import change_value
from Global_Files.config import id_of_message_drop
from Subscription.Subs_DB_Requests import change_value_subs, get_data_subs, admins_operations
from aiogram.types.input_file import FSInputFile
from Skaut.Skaut_Json.JsonUserUploadState import get_user_state, add_one, set_zero
from Anketa.Json_Files.Anket_Model_Add_Json import add_photo,clear_photos_by_username, get_photo_paths_by_user_id
from Global_Files.config import admin_folder
import asyncio 
import os

class Createpost(StatesGroup):
    needphoto = State()
    photocount = State()
    post = State()
    photos = State()
    photos = State()
    file_paths_db = ()
    mess = State()
    mess_edit = State()
    mess_del = State()

class ChangePercent(StatesGroup):
    newpercent = State()
    mess = State()

class ChangePriceForSubs(StatesGroup):
    price = State()
    subs_type = State()
    mess = State()

class DelAddAdmin(StatesGroup):
    admin = State()
    mess_admin = State()

class AddRemoveAdmin(StatesGroup):
    operation = State()
    mess_admin = State()

dp_admin = Router()

@dp_admin.message(Command(commands='admin'))
async def call_admin_panel(message: Message):
    
    admins = await admins_operations(operation='check')

    if message.from_user.username in admins:
        await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
        await show_admin_panel(chat_id=message.chat.id)
        await bot.send_message(chat_id=id_of_message_drop,text=f'Пользователь @{message.from_user.username} вошел в админку')
    else:
        print(f'NON ADMIN - {message.from_user.username}')

# ПОСТЫ

@dp_admin.callback_query(lambda c:c.data.startswith('create_post_all'))
async def create_post_caller(callback: CallbackQuery):
    await need_photo(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

# С ФОТО

@dp_admin.callback_query(lambda c:c.data=='with_photo')
async def with_photo(callback:CallbackQuery,state:FSMContext):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn('Отмена','clear_post_all')]])
    text = 'Введите количество'
    mess = await bot.edit_message_text(chat_id=callback.message.chat.id,message_id=callback.message.message_id,text=text,reply_markup=keyboard)
    await state.update_data(needphoto = 'yes')
    await state.update_data(mess_del = mess.message_id)
    await state.set_state(state=Createpost.photocount)

# КОЛИЧЕСТВО ФОТО

@dp_admin.message(Createpost.photocount)
async def with_photo(message:Message,state:FSMContext):
    try:
        int(message.text)
    except ValueError as _ex:
        await message.answer(text='Введите число пожалуйста')
        return
    data  = await state.get_data()
    dele = data.get('mess_del')
    await bot.delete_messages(chat_id=message.chat.id,message_ids=[dele,message.message_id])
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn('Отмена','clear_post_all')]])
    new_mess = await message.answer(f'Пришлите {message.text} фотографии',reply_markup=keyboard)
    await state.update_data(mess_del = new_mess.message_id,photocount = message.text)
    await state.set_state(Createpost.photos)
    

# БЕЗ ФОТО

@dp_admin.callback_query(lambda c:c.data=='without_photo')
async def without_photo(callback:CallbackQuery,state:FSMContext):   
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn('Отмена','clear_post_all')]])
    text = 'Отправьте текст поста'
    mess = await bot.edit_message_text(chat_id=callback.message.chat.id,message_id=callback.message.message_id,text=text,reply_markup=keyboard)
    await state.update_data(mess_delete_admin = mess.message_id)
    await state.set_state(state=Createpost.post)

#  ПРИНЯТЬ ФОТО ОТ АДМИНА

@dp_admin.message(Createpost.photos)
async def wait_photos_from_user(message: Message, state: FSMContext):
    if not message.photo:
        await message.answer("Пожалуйста, отправьте 4 фотографии одним сообщением")
        return
    data = await state.get_data()
    count = int(data.get('photocount'))
    print(count)
    dele = data.get('mess_del')
    file_paphs_db = []
    user_id = str(message.from_user.username)
    
    add_one(user_id)
    iteration = get_user_state(user_id)

    if not os.path.exists(admin_folder):
        os.makedirs(admin_folder)

    photo = message.photo[-1] 
    file_id = photo.file_id
    photo_number = iteration['downloaded_photos']
    file = await bot.get_file(file_id)
    file_path = file.file_path
    save_path = os.path.join(admin_folder, f'{photo_number}.jpg')
    file_paphs_db.append(save_path)
    add_photo(user_id,save_path)
    

    await bot.download_file(file_path, save_path)
    await state.update_data(photo=message.photo)

    if iteration['downloaded_photos'] == count:
        dell_mess =[]
        set_zero(user_id=user_id)
        for i in range(0,count):
            dell_mess.append(message.message_id-i)
        dell_mess.append(dele)
        await bot.delete_messages(chat_id=message.chat.id,message_ids=dell_mess)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[btn('Отмена','clear_post_all')]])
        text = 'Отправьте текст поста'
        new_mess = await message.answer(text=text,reply_markup=keyboard)
        await state.update_data(mess_delete_admin = new_mess.message_id)
        await state.set_state(Createpost.post)


# РАЗОСЛАТЬ ПОСТ

@dp_admin.message(Createpost.post)
async def wait_post_from_user(message: Message, state: FSMContext):
    
    data = await state.get_data()
    mess = data.get('mess')
    need = data.get('needphoto')
    mess_del = data.get('mess_delete_admin')
    photos = get_photo_paths_by_user_id(user_id=message.from_user.username)
    media_group = []
    await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess_del,message.message_id])
    await show_admin_panel(chat_id=message.chat.id,message_id=mess_del,need=False)
    if need == 'yes':
        for i, photo in enumerate(photos):
            media_group.append(InputMediaPhoto(media=FSInputFile(photo),caption=message.text if len(media_group) == 0 else None))


        # await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess,message.message_id])
        users = await get_all_chat_ids()
        for user in users:
            
            await bot.send_media_group(chat_id=user[0],media=media_group)
             

        mess = await message.answer(text='Успешно')
        clear_photos_by_username(message.from_user.username)
        asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess.message_id,delay=10))
    else:
        # await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess,message.message_id])
        await state.clear()
        users = await get_all_chat_ids()
        for user in users:
            await bot.send_message(text=message.text,chat_id=user[0])
        
        mess = await message.answer(text='Успешно')
        await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
        asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess.message_id,delay=10))
        

# ИЗМЕНЕНИЕ ПРОЦЕНТА СДЕЛОК

@dp_admin.callback_query(lambda c:c.data.startswith('change_deals_percent'))
async def change_percent_call(callback: CallbackQuery, state: FSMContext):
    mess = await change_percent(chat_id=callback.message.chat.id)
    await state.update_data(mess = mess.message_id)
    await state.set_state(ChangePercent.newpercent)



@dp_admin.message(ChangePercent.newpercent)
async def waiter_new_value(message: Message, state: FSMContext):
    try :
        int(message.text)
        
    except ValueError as _ex:
        print('error not int')
    await change_value_subs(which_value='percent',new_value=int(message.text))
    data = await state.get_data()
    mess = data.get('mess')
    await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess,message.message_id])
    await state.clear()
    mess_del = await message.answer(text='успешно')
    asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess_del.message_id,delay=10))


# ВЫЙТИ ИЗ АДМИНКИ exit_admin

@dp_admin.callback_query(lambda c:c.data.startswith('exit_admin'))
async def exit_admin(callback: CallbackQuery):
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await bot.send_message(chat_id=id_of_message_drop,text=f'Пользователь - @{callback.from_user.username} вышел из админки')

# ОЧИСТКА СТАТУСА ПРОЦЕНТ

@dp_admin.callback_query(lambda c:c.data.startswith('clear_percent_all'))
async def exit_admin(callback: CallbackQuery, state: FSMContext):
    await bot.delete_message(callback.message.chat.id,callback.message.message_id)
    await state.clear()

# ОЧИСТКА СТАТУСА ПОСТ

@dp_admin.callback_query(lambda c:c.data.startswith('clear_post_all'))
async def exit_admin(callback: CallbackQuery, state: FSMContext):
    clear_photos_by_username(callback.from_user.username)
    await bot.delete_message(callback.message.chat.id,callback.message.message_id)
    await state.clear()
    await show_admin_panel(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

# ПОДПИСКА

@dp_admin.callback_query(lambda c:c.data.startswith('admin'))
async def subs_amdin_caller(callback: CallbackQuery):
    await show_admin_panel(callback.message.chat.id,callback.message.message_id,need=True)

@dp_admin.callback_query(lambda c:c.data.startswith('subscribe_menu'))
async def subs_menu_caller(callback: CallbackQuery):
    value = await get_data_subs(which_value='subs_status')
    await subscirbe_menu(callback.message.chat.id,callback.message.message_id,value)


@dp_admin.callback_query(lambda c:c.data.startswith('change_subs_price'))
async def subs_menu_caller(callback: CallbackQuery):
    await choose_price_for(callback.message.chat.id,callback.message.message_id)

@dp_admin.callback_query(lambda c:c.data.startswith('change_subs_per'))
async def subs_menu_caller(callback: CallbackQuery,state: FSMContext):
    subs_type = callback.data.replace('change_subs_per_','')
    mess = await create_handler(chat_id=callback.message.chat.id,callback='_subs_status',text='Введите новую цену')
    await state.update_data(mess = mess)
    await state.update_data(subs_type = subs_type)
    await state.set_state(ChangePriceForSubs.price)


@dp_admin.callback_query(lambda c:c.data == 'clear_subs_status')
async def subs_menu_caller(callback: CallbackQuery,state: FSMContext):
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await state.clear()

@dp_admin.message(ChangePriceForSubs.price)
async def get_data_subs_caller(message: Message, state: FSMContext):
    data = await state.get_data()
    mess = data.get('mess')
    subs_type = data.get('subs_type')
    print(subs_type)
    await change_value_subs(which_value=f'month{subs_type}',new_value=int(message.text))
    await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess,message.message_id])


@dp_admin.callback_query(lambda c:c.data.startswith('subs_turn_'))
async def subs_menu_caller(callback: CallbackQuery):
    value = callback.data.replace('subs_turn_','')
    new_data = False
    if value == 'Включить':
        new_data = await change_value_subs(which_value='subs_status',new_value=True)
    elif value == 'Выключить':
        new_data = await change_value_subs(which_value='subs_status',new_value=False)
    await callback.answer('Успешно')
    await subscirbe_menu(chat_id=callback.message.chat.id,message_id=callback.message.message_id,subs_status=new_data)

@dp_admin.callback_query(lambda c:c.data.startswith('config_admins'))
async def subs_menu_caller(callback: CallbackQuery):
    await choose_option(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_admin.callback_query(lambda c:c.data=='current_admins')
async def subs_menu_caller(callback: CallbackQuery):
    data = await admins_operations(operation='check')
    mess = await callback.message.answer(text=f'Текущие админы - {data}')
    asyncio.create_task(delete_fast(mess,delay=10))

@dp_admin.callback_query(lambda c:c.data.startswith('ladmin_'))
async def subs_menu_caller(callback: CallbackQuery, state: FSMContext):
    operation = callback.data.replace('ladmin_','')
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена',callback_data='qwclear_admin_func')]])
    text = 'Добавьте  админа'
    if operation == 'remove':
        text = 'Удалите админа'
    mess_admin = await bot.send_message(chat_id=callback.message.chat.id,text=text,reply_markup=keyboard)
    await state.update_data(operation = operation)
    await state.update_data(mess_admin = mess_admin.message_id)
    await state.set_state(AddRemoveAdmin.operation)

@dp_admin.callback_query(lambda c:c.data.startswith('qwclear_admin_func'))
async def subs_menu_caller(callback: CallbackQuery, state: FSMContext):
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await state.clear()

@dp_admin.message(AddRemoveAdmin.operation)
async def adm_choice(message: Message, state: FSMContext):
    data = await state.get_data()
    mess_admin = data.get('mess_admin')
    operation = data.get('operation')
    await admins_operations(operation=operation,admin_name=message.text)
    await bot.delete_messages(message.chat.id,[mess_admin,message.message_id])
    mess = await message.answer(text='Успешно')
    asyncio.create_task(delete_fast(mess,7))

