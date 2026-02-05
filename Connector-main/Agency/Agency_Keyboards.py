from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from Global_Files.Bot_Instance import bot
from Global_Files.Global_Func import btn
from Subscription.Subs_DB_Requests import get_data_subs

async def show_agency_menu(chat_id,message_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[])
    data = await get_data_subs(which_value='subs_status')
    if data:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [btn('Баланс','show_balance_menuapper_agency_menu_split')],
            [btn('Сделки','user_deals')],
            [btn('Подписка','show_subs_menuapper_agency_menu_split')],
            [btn('Назад','agency')]
        ])
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [btn('Баланс','123132')],
            [btn('Сделки','123')],
            [btn('Назад','agency')]
        ])  
    text = 'Здесь вы можете найти модель на любой вкус и безопастно заключить с ней сотрудничество'
    await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)

async def agency_pre_menu(chat_id,message_id,tip):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('OnlyFans',f'agency_only{tip}')],
        [btn('Меню агенства','apper_agency_menu_split')],
        [btn('Назад','back_first_menu')],
    ])
    text = 'Модельный каталог, с большой вариативностью и возможностью быстро и безопастно заключить сотрудничество'
    await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)

async def show_channel_agency(chat_id,message_id,tip):

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        
        [btn('Назад',tip)],
    ])
    text = 'Выберите платформу'
    await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)

async def show_channel_agency_split(chat_id,message_id,tip):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Открытый','https://t.me/+D4az5-yp9G40ODUx')],
        [btn('Закрытый','some_event_closed')],
        [btn('Назад',f'agency')],
    ])
    text = """У нас есть два типа каталога:

Открытый - с общими моделями
Закрытый - с отборными моделями

Выберите подходящий"""
    await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)




async def show_payment_window(chat_id,message_id, adress_key):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Я оплатил',callback_data='user_did_payed')],
        [InlineKeyboardButton(text='Назад',callback_data='agency_only')]
    ])
    response = f'Отправьте 99 USDT в сети TRC-20 на адрес:\n\n`{adress_key}`\n\nПосле оплаты нажмите "Я оплатил"'
    await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text=response,reply_markup=keyboard,parse_mode='MARKDOWN')