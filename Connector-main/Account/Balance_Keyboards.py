from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from Global_Files.Bot_Instance import bot
from Global_Files.config import adressKey
import asyncio
from Global_Files.Global_Func import delete_message_later
async def show_balance_menu(chat_id,message_id,tip):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Изменить адрес кошелька',callback_data='reedit_wallet')],
            [InlineKeyboardButton(text='Посмотреть баланс',callback_data='check_bal')],
            [InlineKeyboardButton(text='Пополнить баланс',callback_data='add_bal')],
            [InlineKeyboardButton(text='Вывести',callback_data='remove_bal')],
            [InlineKeyboardButton(text='Назад',callback_data=tip)]
        ])
    

    text = 'Выберите опцию:'
    await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text=text,reply_markup=keyboard)


async def add_balance_user(chat_id,message_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Я оплатил',callback_data='user_did_payed')],
        [InlineKeyboardButton(text='Назад',callback_data='show_balance_menu')]
    ])
    response = f'Отправьте USDT в сети TRC-20 на адрес:\n\n`{adressKey}`\n\nПосле оплаты нажмите "Я оплатил"'
    await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text=response,reply_markup=keyboard,parse_mode='MARKDOWN')


async def check_user_balance(chat_id,amount,call_back):
    text = f'Ваш баланс - <i>USDT</i> <b>{amount}</b>'
    
    message_del = await bot.send_message(chat_id=chat_id,text=text,parse_mode='HTML')
    asyncio.create_task(delete_message_later(chat_id=call_back.message.chat.id,message_id=message_del.message_id,delay=7))


async def wait_wallet_from_user(chat_id):
    text = 'Укажите ваш USDT TRC-20 адресс'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text = 'Ввод',callback_data='reedit_wallet')]
     ])
    await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)



#  Ожидание хэша кошелька от пользователя


async def user_did_payed(chat_id,text:str=None,message_id=None):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Отмена',callback_data='cancel_pay')]
    ]) 
    text_local = 'Введите хэш транзакции'
    if text:
        mess = await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text=text,reply_markup=keyboard)
        return mess
    else:
        mess = await bot.send_message(chat_id=chat_id,text=text_local,reply_markup=keyboard)
        return mess


# РЕАКЦИЯ НА КНОПКУ ИЗМЕНИТЬ адресс

async def show_edit_wallet(chat_id,message_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Ввести адресс',callback_data='reedit_wallet')],
        [InlineKeyboardButton(text='Отмена',callback_data='clear_wallet_status')],
    ])

    await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text='Введите новый адрес кошелька',reply_markup=keyboard)



async def sure_remove(chat_id,message_id,wallet):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Да, вывести',callback_data='yeah_remove')],
        [InlineKeyboardButton(text='Изменить адресс',callback_data='reedit_wallet')],
        [InlineKeyboardButton(text='Назад',callback_data='show_balance_menumenu_anket')]
    ])
    text = f'Вы хотите вывести на адресс: •{wallet}'
    await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text=text,reply_markup=keyboard)



async def sure_remove_edited_wallet(chat_id,message_id,wallet):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Да, вывести',callback_data='yeah_remove')],
        [InlineKeyboardButton(text='Изменить адресс',callback_data='reedit_wallet')],
        [InlineKeyboardButton(text='Назад',callback_data='show_balance_menumenu_anket')]
    ])
    text = f'Вы хотите вывести на адресс: •{wallet}'
    await bot.edit_message_text(chat_id=chat_id,message_id=message_id,text=text,reply_markup=keyboard)
