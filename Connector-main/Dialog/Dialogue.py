from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from aiogram import Router
from Global_Files.Bot_Instance import bot
from Dialog.DialogueDb_requests import get_data_from_dialogue
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from Dialog.Dialog_Keyboards import prepare_keyboard_dialogue
from Global_Files.Global_Func import delete_message_later
from Database_Users.Request_Main_Database import found_models_skaut
import asyncio
dp_dialogue = Router()

class Dialogue(StatesGroup):
    id = State()
    mess_del = State()

@dp_dialogue.callback_query(lambda c: c.data.startswith('$'))
async def connect_users(callback: CallbackQuery, state: FSMContext):
    dialogue_id = callback.data.removeprefix('$')
    await state.update_data(id = dialogue_id)
    mess = await bot.send_message(callback.message.chat.id,'Отправьте сообщение')
    await state.update_data(mess_del=mess.message_id)
    await state.set_state(Dialogue.id)

    asyncio.create_task(delete_message_later(chat_id=callback.message.chat.id,message_id=mess.message_id,delay=30))
    asyncio.create_task(delete_status(state=state,delay=30))


async def delete_status(state: FSMContext, delay: int = 5):
    await asyncio.sleep(delay) 
    await state.clear()

@dp_dialogue.message(Dialogue.id)
async def send_message_in_dialogue(message: Message,state: FSMContext):
    data = await state.get_data()
    dialogue_id = data.get('id')
    mess_del = data.get('mess_del')
    await bot.delete_message(chat_id=message.chat.id,message_id=mess_del)
    dialogue_data = await get_data_from_dialogue(by='id',dialogue_id=dialogue_id)
    model_id = dialogue_data[0]
    seller_chat_id = dialogue_data[2]
    buyer_chat_id = dialogue_data[4]
    fake_name_buyer = dialogue_data[5]
    fake_name_seller = dialogue_data[6]

    chat = str(message.chat.id)
    await prepare_keyboard_dialogue(chat_id=chat,seller_chat_id=seller_chat_id,buyer_chat_id=buyer_chat_id,
                                    user_text=message.text, model_id = model_id, dialogue_id= dialogue_id,
                                    user_name=message.from_user.username,fake_name_buyer=fake_name_buyer, fake_name_seller=fake_name_seller)


@dp_dialogue.callback_query(lambda c: c.data.startswith('start_dialogue'))
async def start_dialogue(callback_data: CallbackQuery):
   
    buyer_user_name = callback_data.from_user.username
    model_id = int(callback_data.data.replace('start_dialogue',''))
    data = await found_models_skaut(index=model_id)
    print(data[1],callback_data.from_user.id)
    seller_chat_id = data[1]
    if callback_data.from_user.id == int(seller_chat_id):
        await callback_data.answer(text='Не шали')
        
    else:
        
        text = 'С вами связывается покупатель нажмите подтвердить если желаете перейти в диалог'
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Подтвердить',callback_data=f'accept_order_{buyer_user_name}|model_id{model_id}')]])
        await bot.send_message(chat_id=seller_chat_id,text=text,reply_markup=keyboard)
        await callback_data.answer(text='Запрос отправлен')
    