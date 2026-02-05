from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from Global_Files.Bot_Instance import bot
from Global_Files.Global_Func import btn

#  ГЛАВНОЕ МЕНЮ

async def show_admin_panel(chat_id,message_id=None,need: bool = False):
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Создать рассылку',callback_data='create_post_all')],        
        [InlineKeyboardButton(text='Изменить процент сделок',callback_data='change_deals_percent')],
        [InlineKeyboardButton(text='Подписка',callback_data='subscribe_menu')],
        [InlineKeyboardButton(text='Администраторы',callback_data='config_admins')],
        [InlineKeyboardButton(text='Выйти',callback_data='exit_admin')] 
    ])
    text = 'Выберите:'
    if need:
        await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)
    else:
     await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)

#  ПРОЦЕНТ СДЕЛОК

async def change_percent(chat_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Отмена','clear_percent_all')],
    ])
    text = 'Введите новое значение'
    mess = await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)
    return mess

# ПОДПИСКА

async def subscirbe_menu(chat_id,message_id,subs_status):
    word = ''
    if subs_status:
        word = 'Выключить'
    else:
        word = 'Включить'

    print(word)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Изменить цену','change_subs_price')],
        [btn(word,f'subs_turn_{word}')],
        [btn('Назад','admin')]
    ])
    text = 'Выберите'
    await bot.edit_message_text(chat_id=chat_id,text=text,reply_markup=keyboard,message_id=message_id)

async def choose_price_for(chat_id,message_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Цена на месяц','change_subs_per_one')],
        [btn('Цена на 3 месяца','change_subs_per_three')],
        [btn('Цена на 6 месяцев','change_subs_per_six')],
        [btn('Цена на 12 месяцев','change_subs_per_twelve')],
        [btn('Назад','subscribe_menu')]
    ])
    text = 'Выберите'
    await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text=text,reply_markup=keyboard)


#  ПОСТЫ

async def cancel_post(chat_id,text=None):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Отмена','clear_post_all')],
    ])
    text = 'Отправьте текст поста'
    mess = await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)
    return mess

async def need_photo(chat_id,message_id):

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('С фото','with_photo')],
        [btn('Без фото','without_photo')],
        [btn('Отмена','admin')],
        ])
    text = 'Выберите с фото или без'
    await bot.edit_message_text(chat_id=chat_id,text=text,reply_markup=keyboard,message_id=message_id)

async def choose_option(chat_id,message_id):
    text = 'Выберите'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Действуюшие админы','current_admins')],
        [btn('Добавить админа','ladmin_add')],
        [btn('Удалить админа','ladmin_remove')],
        [btn('Назад','admin')]
        ])
    await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)
