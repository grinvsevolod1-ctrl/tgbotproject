from aiogram.types import InlineKeyboardButton,InlineKeyboardMarkup
from Global_Files.Bot_Instance import bot
from Order.OldOrder.Order_Json import get_term_status,get_term_status_both,order_status_set_true
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext

async def show_terms_one(chat_id,user_name):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Принять',callback_data='order_terms_one')]
    ])
    terms = 'Условия 1'
    message_terms_one = await bot.send_message(chat_id=chat_id,text=terms,reply_markup=keyboard)
    order_status_set_true(user_name,num=0,message_id=message_terms_one.message_id)

async def show_terms_two(chat_id,user_name):
    data = get_term_status(user_name,0)
    mess_id = data.get('mess_one')
    print(mess_id)
    await bot.delete_message(chat_id=chat_id,message_id=mess_id)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
       [InlineKeyboardButton(text='Принять',callback_data='order_terms_two')]
    ])
    terms = 'Условия 2'
    message_terms_two = await bot.send_message(chat_id=chat_id,text=terms,reply_markup=keyboard)
    order_status_set_true(user_name,num=1,message_id=message_terms_two.message_id)

async def del_second_terms(chat_id,user_name):
    data = get_term_status(user_name,1)
    mess_id = data.get('mess_two')
    await bot.delete_message(chat_id=chat_id,message_id=mess_id)

# //////////////////////////////////////
async def send_order_message_buyer(buyer_chat_id:str,price,order_id):
    text = f'Сумма сделки - USDT{price}'
    call = f'with{order_id}|price{price}'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Внести с баланса',callback_data=call)]
    ])
    await bot.send_message(chat_id=buyer_chat_id,text=text,reply_markup=keyboard)

# withdraw_buyer


async def check_buyer_satisfied(chat_id, order_id):
    text = 'Прошло 9 дней с момента заключения сделки, есть ли у вас какие-то претензии подайте аппеляцию'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Аппеляция',callback_data=f'argue_with_client{order_id}')]
        # [InlineKeyboardButton(text='Все впорядке',callback_data='all_okey_finish')]
    ])
    await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)