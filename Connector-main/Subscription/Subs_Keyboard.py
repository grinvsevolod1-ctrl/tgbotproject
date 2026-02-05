from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup
from Global_Files.Global_Func import btn
from Global_Files.Bot_Instance import bot
from Admin.Json.JsonAdmin import get_value_days
from Subscription.Subs_DB_Requests import get_price_subs


async def show_subs_menu(chat_id,message_id,tip):

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Информация','subscription_expiration')],
        [btn('Оформить',f'buy_subs{tip}')],
        [btn('Назад',tip)]
    ])
    text = 'Подписка на SmB открывает доступ ко всем возможностям экосистемы без ограничений'
    await bot.edit_message_text(text=text,chat_id=chat_id,message_id=message_id,reply_markup=keyboard)


# Пользователь нажимает добавить анкету ему кидает что у него не активна подписка показывает окно что она не активна хотите оформить?
# Подписка на бота 

async def buy_subs(chat_id,message_id,tip):
    data = await get_price_subs()
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('30 дней',f'!subs_buyer_month_{data[0]}|day30')],
        [btn('90 дней',f'!subs_buyer_month_{data[1]}|day90')],
        [btn('180 дней',f'!subs_buyer_month_{data[2]}|day180')],
        [btn('Назад',f'show_subs_menu{tip}')]
    ])
    text = f"""
Выберите срок подписки:

30 дней - {data[0]} USDT
90 дней - {data[1]} USDT
180 дней - {data[2]} USDT
"""
    await bot.edit_message_text(text=text,reply_markup=keyboard,chat_id=chat_id,message_id=message_id)

async def show_payment_window(chat_id,amount,days):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Оформить',f'!buy_subscription{amount}|day{days}')],
        [btn('Отмена','clear_payments_status')]
    ])
    text = f'Вы выбрали подписку на {days} дней, стоимостью {amount} USDT'
    await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)


