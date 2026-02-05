from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from Global_Files.Bot_Instance import bot
from Global_Files.config import id_of_message_drop
from Global_Files.Global_Func import delete_message_later
import asyncio

async def prepare_keyboard_dialogue(chat_id:str, seller_chat_id:str, buyer_chat_id:str, user_text, model_id, dialogue_id,user_name,fake_name_buyer, fake_name_seller):
    switch = ''
    keyboard_seller = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Новое сообщение',callback_data=f'${dialogue_id}')],
        [InlineKeyboardButton(text='Открыть ордер',callback_data=f'open_order_seller|id{dialogue_id}')]
    ])
    keyboard_buyer = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Новое сообщение',callback_data=f'${dialogue_id}')],
        [InlineKeyboardButton(text='Открыть ордер',callback_data=f'open_order_buyer|id{dialogue_id}')]
    ])
    print(chat_id,seller_chat_id,buyer_chat_id)
    
    if chat_id == seller_chat_id:
        switch = 'продавец'
        messToSellerAfter = f'Ваше сообщение по лоту #{model_id} было отправлено покупателю "{fake_name_buyer}"'
        messToBuyerAfter = f'Вы получили сообщение от поставщика "{fake_name_seller}" по лот #{model_id}\n\n«<i>{user_text}</i>»'
        mess_one = await bot.send_message(seller_chat_id,text=messToSellerAfter,reply_markup=keyboard_seller)
        mess_two = await bot.send_message(buyer_chat_id,text=messToBuyerAfter,reply_markup=keyboard_buyer,parse_mode='HTML')
        response = f'Сообщение от @{user_name} {switch} лот <b>#{model_id}</b>\n\n<i>{user_text}</i>'
        await bot.send_message(chat_id=id_of_message_drop,text=response,parse_mode='HTML')

        # asyncio.create_task(delete_message_later(chat_id=seller_chat_id,message_id=mess_one.message_id,delay=10))
        # asyncio.create_task(delete_message_later(chat_id=buyer_chat_id,message_id=mess_two.message_id,delay=10))

    elif chat_id == buyer_chat_id:
        switch = 'покупатель'
        messToSellerAfter2 = f'Ваше сообщение по лоту #{model_id} было отправлено поставщику "{fake_name_seller}"'
        messToBuyerAfter2 = f'Вы получили сообщение от покупателя "{fake_name_buyer}" по лоту #{model_id}\n\n«<i>{user_text}</i>»'
        mess_one = await bot.send_message(seller_chat_id,text=messToBuyerAfter2,reply_markup=keyboard_seller,parse_mode='HTML')
        mess_two = await bot.send_message(buyer_chat_id,text=messToSellerAfter2,reply_markup=keyboard_buyer)
        response = f'Сообщение от @{user_name} {switch} лот <b>#{model_id}</b>\n\n<i>{user_text}</i>'
        await bot.send_message(chat_id=id_of_message_drop,text=response,parse_mode='HTML')

        # asyncio.create_task(delete_message_later(chat_id=seller_chat_id,message_id=mess_one.message_id,delay=10))
        # asyncio.create_task(delete_message_later(chat_id=buyer_chat_id,message_id=mess_two.message_id,delay=10))

    else:
        print('DROP HERE')
    
    
