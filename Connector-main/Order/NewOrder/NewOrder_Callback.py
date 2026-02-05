from aiogram.types import CallbackQuery, ContentType, Message
from Order.NewOrder.NewOrder_ViewModel import drop_room_viewmodel, test_drop_room, user_opened_order, try_with_draw_buyer, try_send_user_name_seller,cancel_user_name, update_joined_room, user_pressed_argue, moderator_action, moder_entered_aprove, moder_entered_reject
from Order.NewOrder.NewOrder_Keyboard import send_user_name, argue_with_client
from Global_Files.config import chat_pairs
from Global_Files.Bot_Instance import bot
from aiogram import F
from aiogram.filters import Command
from aiogram import Router
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from Subscription.Subs_DB_Requests import admins_operations
import re

class AwaitUsername(StatesGroup):
     name = State()
     order_id = State()
     room_id = State()
     mess_id = State()
     second_mess = State()
    
dp_order_new = Router()

pattern_accept = r"^/accept (\d+)$"
patter_reject = r"^/reject (\d+)$"


@dp_order_new.message(Command('continue'))
async def approve_argue(message: Message):
    await moder_entered_aprove(chat_id=message.chat.id,user_name=message.from_user.username,message_id=message.message_id)

@dp_order_new.message(Command('stop'))
async def approve_argue(message: Message):
    await moder_entered_reject(chat_id=message.chat.id,user_name=message.from_user.username,message_id=message.message_id)

@dp_order_new.message(F.content_type == ContentType.NEW_CHAT_MEMBERS)
async def send_to_new_user(message: Message):
   await test_drop_room(message.chat.id)
   target_chat_id = chat_pairs.get(message.chat.id)
   if target_chat_id:
        await bot.send_message(text='Контрагент подключился к диалогу',chat_id=target_chat_id)
        await update_joined_room(chat_id=message.chat.id)
        

@dp_order_new.callback_query(lambda c:c.data.startswith('drop_chat_room'))
async def drop_chat_room_caller(callback: CallbackQuery):
   id = callback.data.replace('drop_chat_room','')
   await drop_room_viewmodel(room_id=int(id),chat_id = callback.message.chat.id)

@dp_order_new.message(AwaitUsername.name)
async def await_user_name_from_user(message: Message, state: FSMContext):
     order_id = int((await state.get_data()).get('order_id'))
     room_id = int((await state.get_data()).get('room_id'))
     data = await state.get_data()
     mess_id = data.get('mess_id')
     second_mess = data.get('second_mess')
     target_chat_id = chat_pairs.get(message.chat.id)

     await try_send_user_name_seller(order_id=order_id,model_user_name=message.text,room_id=room_id,chat_id=message.chat.id,contr_chat_id=target_chat_id)
     await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess_id,second_mess,message.message_id])
     await state.clear()

@dp_order_new.message(F.content_type.in_({ContentType.PHOTO, ContentType.TEXT}))
async def send_to_pair(message: Message):
    if message.forward_from or message.forward_from_chat:
        print("Пересланные сообщения запрещены")
        await message.reply("Пересылка сообщений запрещена.")
        return

    admins = await admins_operations(operation='check')
    target_chat_id = chat_pairs.get(message.chat.id)
    
    if target_chat_id:

        try:
            if message.photo:
                print('TEXT1')
                await bot.send_photo(chat_id=target_chat_id, photo=message.photo[-1].file_id, caption=message.caption)
            elif message.text:
                if message.from_user.username in admins:
                    match_accept = re.match(pattern=pattern_accept,string=message.text)
                    match_reject = re.match(pattern=patter_reject,string=message.text)
                    if match_accept:
                        order_id = match_accept.group(1)
                        await moderator_action(order_id=order_id,value=True)
                    elif match_reject:
                        order_id = match_reject.group(1)
                        await moderator_action(order_id=order_id,value=False)

                    else:
                        await bot.forward_message(chat_id=target_chat_id, from_chat_id=message.chat.id, message_id=message.message_id)
                
                else:
                    await bot.send_message(chat_id=target_chat_id, text=message.text)
        except Exception as e:
            print(f"Ошибка при пересылке: {e}")


@dp_order_new.callback_query(lambda c:c.data.startswith('open_order_room'))
async def open_order_room(callback: CallbackQuery):
    room_id = int(callback.data.replace('open_order_room',''))
    await user_opened_order(room_id=room_id,chat_id=callback.message.chat.id,user_name=callback.from_user.username)


@dp_order_new.callback_query(lambda c:c.data.startswith('withdraw_buyer'))
async def try_withdraw_user(callback: CallbackQuery):
     data = callback.data.split('|')
     order_id = int(data[0].replace('withdraw_buyer',''))
     room_id = int(data[1].replace('room',''))
     target_chat_id = chat_pairs.get(callback.message.chat.id)
     await try_with_draw_buyer(user_name=callback.from_user.username,order_id=order_id,chat_id=callback.message.chat.id,
                               room_id=room_id,message_id=callback.message.message_id,contr_chat_id=target_chat_id)

@dp_order_new.callback_query(lambda c:c.data.startswith('sent_user_name_seller'))
async def try_withdraw_user(callback: CallbackQuery, state: FSMContext):
     data = callback.data.split('|')
     order_id = int(data[0].replace('sent_user_name_seller',''))
     room_id = int(data[1].replace('room',''))
     mess = await cancel_user_name(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
     await state.update_data(order_id = order_id)
     await state.update_data(room_id = room_id)
     await state.update_data(mess_id=callback.message.message_id)
     await state.update_data(second_mess=mess.message_id)
     await state.set_state(AwaitUsername.name)

@dp_order_new.callback_query(lambda c:c.data=='remove_state_send_user_name')
async def try_withdraw_user(callback: CallbackQuery, state: FSMContext):  
    # await send_user_name(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await state.clear()


@dp_order_new.callback_query(lambda c:c.data.startswith('argue_with_client'))
async def try_withdraw_user(callback: CallbackQuery):
     order_id = int(callback.data.replace('argue_with_client',''))
     print(f'ордер по которму была аппеляция - {order_id}')
     chat_seller = chat_pairs.get(callback.message.chat.id)
     await user_pressed_argue(chat_id=callback.message.chat.id,order_id=order_id,chat_seller=chat_seller)
