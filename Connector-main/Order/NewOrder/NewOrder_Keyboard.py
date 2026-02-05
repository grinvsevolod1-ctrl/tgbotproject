from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from Global_Files.Bot_Instance import bot
import asyncio
from Global_Files.Global_Func import delete_message_later,delete_fast
from Global_Files.config import id_of_chat_room_admin

async def chat_room_board(chat_id,room_id):
    text = 'Опции:'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Открыть ордер',callback_data=f'open_order_room{room_id}')],
        [InlineKeyboardButton(text='Закончить диалог',callback_data=f'drop_chat_room{room_id}')]
    ])
    mess = await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)
    await bot.pin_chat_message(chat_id=chat_id,message_id=mess.message_id)

async def chat_room_board_seller(chat_id,room_id):
    text = 'Опции:'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Закончить диалог',callback_data=f'drop_chat_room{room_id}')]
    ])
    mess = await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)
    await bot.pin_chat_message(chat_id=chat_id,message_id=mess.message_id)

async def drop_room_message(chat_with_seller,chat_with_buyer):
    text = 'Диалог будет завершен через 10 секунд'
    await bot.send_message(text=text,chat_id=chat_with_seller)
    await bot.send_message(text=text,chat_id=chat_with_buyer)

async def notify_customers_about_order(model_id,chat_seller,chat_buyer,order_id,chat_room,model_price, user_amount):
    text_seller = f'Ордер по модели #{model_id} был открыт, введите никнейм'
    keyboard_seller = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Ввести user_name',callback_data=f'sent_user_name_seller{order_id}|room{chat_room}')]])

    text_buyer = f'Ордер по модели #{model_id} был открыт, внесите требуемую сумму\nСумма {model_price} ваш баланс - {user_amount}'
    keyboard_buyer = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Внести сумму',callback_data=f'withdraw_buyer{order_id}|room{chat_room}')]])

    await bot.send_message(text=text_seller,chat_id=chat_seller,reply_markup=keyboard_seller)
    await bot.send_message(text=text_buyer,chat_id=chat_buyer,reply_markup=keyboard_buyer)

async def send_user_name(chat_id,message_id,model_id,order_id,chat_room):
    text_seller = f'Ордер по модели #{model_id} был открыт, введите никнейм'
    keyboard_seller = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Ввести user_name',callback_data=f'sent_user_name_seller{order_id}|room{chat_room}')]])
    await bot.delete_message(chat_id=chat_id,message_id=message_id)
    await bot.send_message(text=text_seller,chat_id=chat_id,reply_markup=keyboard_seller)   

async def send_warning(chat_seller,chat_buyer):

    text = 'Ордер не был создан поэтому комната будет распущена через 10 секунд'
    await bot.send_message(chat_id=chat_seller,text=text)
    await bot.send_message(chat_id=chat_buyer,text=text)

async def no_balance(chat_id, require_amount, amount_of_user):
    text = f'У вас не достаточно средств на балансе\n Требуемая сумма {require_amount} ваш баланс {amount_of_user}'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Пополните баланс в боте',url='https://t.me/TestSoardLogicBot')]])
    
    await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)

async def success_add_balance(chat_id,message_id,contr_chat_id):
    await bot.delete_message(chat_id=chat_id,message_id=message_id)
    text_contr = 'Покупатель внес депозит'
    await bot.send_message(chat_id=contr_chat_id,text=text_contr)


    text = 'Успешно!, ожидайте пока контрагент отправит никнейм'
    mess = await bot.send_message(chat_id=chat_id,text=text)
    asyncio.create_task(delete_message_later(chat_id=chat_id,message_id=mess.message_id,delay=10))

async def succes_send_username(chat_id,contr_chat_id):
    text_contr = 'Продавец отправил никнейм'
    mess = await bot.send_message(chat_id=contr_chat_id,text=text_contr)

    text = 'Успешно!, ожидайте пока контрагент внесет сумму'
    mess = await bot.send_message(chat_id=chat_id,text=text)
    asyncio.create_task(delete_message_later(chat_id=chat_id,message_id=mess.message_id,delay=10))

async def send_message_to_client(chat_id,model_id,contragent_name):
    text = f'Ордер по модели #{model_id} с покупателем {contragent_name} был создан'
    await bot.send_message(chat_id=chat_id,text=text)

async def send_message_to_buyer(chat_id,model_id, user_name,contragent_name,order_id,message_id=None):
    if message_id != None:
        await bot.delete_message(chat_id=chat_id,message_id=message_id)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Аппеляция',callback_data=f'argue_with_client{order_id}')]
    ])
    text = f'Ордер по модели #{model_id} с продавцом {contragent_name} был создан\nuser_name модели - {user_name}'
    await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)


async def send_cancel_message(chat_id,message_id):
    text = 'Отправьте user_name'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='отмена',callback_data='remove_state_send_user_name')]
    ])
    # await bot.delete_message(chat_id=chat_id,message_id=message_id)
    return await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)


async def contragent_didnt_joined(chat_id):
    text = 'Контрагент не зашел в диалог'
    mess = await bot.send_message(chat_id=chat_id,text=text)
    asyncio.create_task(delete_message_later(chat_id=chat_id,message_id=mess.message_id,delay=10))


async def no_room_message(chat_id_seller,chat_id_buyer):
    text = 'На данный момент нету свободных комнат для обсуждения как только комната освободится вам придет уведомление на присоединение'
    
    messOne = await bot.send_message(chat_id=chat_id_seller,text=text)
    messTwo = await bot.send_message(chat_id=chat_id_buyer,text=text)
    asyncio.create_task(delete_fast(message=messOne,delay=30))
    asyncio.create_task(delete_fast(message=messTwo,delay=30))



async def argue_with_client(chat_id, order_id, chat_seller):
    link_moder = await bot.create_chat_invite_link(chat_id=chat_id)
    link = link_moder.invite_link
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Перейти',url=link)]])
    await bot.send_message(chat_id=id_of_chat_room_admin,text=f'Покупатель произвел аппеляцию перейдите в диалог order_id = {order_id}',reply_markup=keyboard)

    text = 'Ордер приостановлен ожидайте пока модератор зайдет в чат для разбирательства'
    await bot.send_message(chat_id=chat_id,text=text)
    await bot.send_message(chat_id=chat_seller,text=text)
    

async def order_already_opened(chat_id,model_id):
    text = f'У вас уже открыт ордер по модели #{model_id}'
    mess = await bot.send_message(chat_id=chat_id,text=text)
    asyncio.create_task(delete_fast(mess,7))


