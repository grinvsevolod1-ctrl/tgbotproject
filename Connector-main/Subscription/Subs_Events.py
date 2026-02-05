from aiogram.types import CallbackQuery, Message
from aiogram import Router
from Subscription.Subs_Keyboard import buy_subs, show_subs_menu,show_payment_window
from Subscription.Subs_DB_Requests import procced_subs
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from Transactions.Transaction_Remote import requestInTron,errors_switch
from Global_Files.config import adressKey
from Global_Files.Global_Func import delete_message_later
from Database_Users.Request_Main_Database import get_expiration_count
import asyncio
from Global_Files.Bot_Instance import bot
dp_subs = Router()

class Wait_Hash(StatesGroup):
    hash = State()
    amount = State()

@dp_subs.callback_query(lambda c:c.data.startswith('show_subs_menu'))
async def show_subs_menu_caller(callback: CallbackQuery):
    tip = callback.data.replace('show_subs_menu','')
    print(tip)
    await show_subs_menu(chat_id=callback.message.chat.id,message_id=callback.message.message_id,tip=tip)

@dp_subs.callback_query(lambda c:c.data.startswith('buy_subs'))
async def buy_subs_caller(callback: CallbackQuery):
    tip = callback.data.replace('buy_subs','')
    await buy_subs(chat_id=callback.message.chat.id,message_id=callback.message.message_id,tip=tip)





@dp_subs.callback_query(lambda c:c.data.startswith('subs_did_pay'))
async def check_type_of_subs(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer('Введите хэш')
    await state.set_state(Wait_Hash.hash)


@dp_subs.message(Wait_Hash.hash)
async def recieved_hash(message: Message, state: FSMContext):
    result = await requestInTron(hash=message.text,chat_id=message.chat.id,user_name=message.from_user.username,adressKey=adressKey,need=True)
    text = await errors_switch(result=result)
    await message.answer(text=text)
    await state.clear()


@dp_subs.callback_query(lambda c:c.data.startswith('!subs_buyer_month_'))
async def subs_buyer_month_caller(callback: CallbackQuery):
    data = callback.data.split('|')
    amount = data[0].replace('!subs_buyer_month_','')
    days = data[1].replace('day','')
    print(days)
    await show_payment_window(chat_id=callback.message.chat.id,amount=amount,days=days)


@dp_subs.callback_query(lambda c:c.data.startswith('!buy_subscription'))
async def subs_buyer_month_caller(callback: CallbackQuery):
    data = callback.data.split('|')
    amount = data[0].replace('!buy_subscription','')
    days = data[1].replace('day','')

    is_ = await procced_subs(user_name=callback.from_user.username,amount=amount,days=days,chat_id=callback.message.chat.id)
    if is_ :
        await bot.delete_message(chat_id=callback.message.chat.id,)
@dp_subs.callback_query(lambda c:c.data=='clear_payments_status')
async def subs_buyer_month_caller(callback: CallbackQuery):
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_subs.callback_query(lambda c:c.data.startswith('subscription_expiration'))
async def subs_buyer_month_caller(callback: CallbackQuery):
    count = await get_expiration_count(user_name=callback.from_user.username)
    if count != 0:
        mess = await callback.message.answer(text=f'Время истечения вашей подписки - {count} дней')
        asyncio.create_task(delete_message_later(chat_id=callback.message.chat.id,message_id=mess.message_id,delay=7))
    else:
        mess = await callback.message.answer(text=f'У вас нету активной подписки')
        asyncio.create_task(delete_message_later(chat_id=callback.message.chat.id,message_id=mess.message_id,delay=7))




