from Account.Balance_Database import get_balance
from Global_Files.Bot_Instance import bot
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from Global_Files.config import adressKey
from Account.Balance_Keyboards import add_balance_user,show_balance_menu,check_user_balance, wait_wallet_from_user, user_did_payed, show_edit_wallet, sure_remove, sure_remove_edited_wallet
from Account.Balance_Database import get_balance,user_waller_operations, get_user_data
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from Global_Files.config import id_of_transaction_group
from Global_Files.Global_Func import delete_message_later, create_handler, delete_fast
from Transactions.Transactions_Database import transaction_insert_data, transaction_update_data
from Transactions.Transaction_Remote import requestInTron, errors_switch
from Global_Files.config import adressKey
import asyncio
from aiogram.types.input_file import FSInputFile
import datetime
import os

class Balance_Await(StatesGroup):
    amount = State()
    amount_db = State()
    token = State()
    mess_del = State()

class Token_Await(StatesGroup):
    token = State()
    mess_id = State()
    message_redact = State()

class ModeratorPhotoInput(StatesGroup):
    photo = State()
    amount = State()
    trans_id = State()
    user_name = State()

class AddBalance(StatesGroup):
    hash = State()
    mess_id = State()

dp_bal = Router()

@dp_bal.callback_query(lambda c:c.data.startswith('show_balance_menu'))
async def show_balance_callback(call_back: CallbackQuery, state: FSMContext):
    tip = call_back.data.replace('show_balance_menu','')
    data = await user_waller_operations(user_name=call_back.from_user.username,operation='check')
    print(data)
    if data[0]:
        await show_balance_menu(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id,tip=tip)
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Отмена',callback_data='clear_all_token')]
        ])
        mess_id = await bot.send_message(chat_id=call_back.message.chat.id,text='Укажите ваш USDT TRC-20 адресс',reply_markup=keyboard)
        await state.set_state(Token_Await.token)
        await state.update_data(mess_id = mess_id.message_id)


@dp_bal.callback_query(lambda c:c.data == 'clear_all_token')
async def clear_state(call_back: CallbackQuery, state: FSMContext):
    await bot.delete_message(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id)
    await state.clear()  

@dp_bal.callback_query(lambda c:c.data == 'check_bal')
async def check_balance_callback(call_back: CallbackQuery):
    amount = await get_balance(call_back.from_user.username,operation='check')
    await check_user_balance(chat_id=call_back.message.chat.id,amount=amount,call_back=call_back)

# Add balance


@dp_bal.callback_query(lambda c:c.data == 'add_bal')
async def add_balance_callback(call_back: CallbackQuery):
    await add_balance_user(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id)
    
@dp_bal.callback_query(lambda c:c.data == 'user_did_payed')
async def cancel_pay(call_back: CallbackQuery, state: FSMContext):
    mess_id = await user_did_payed(chat_id=call_back.message.chat.id)
    await state.update_data(mess_id=mess_id.message_id)
    await state.set_state(AddBalance.hash)

# HASH OPERATIONS

@dp_bal.message(AddBalance.hash)
async def check_hash(message: Message, state: FSMContext):
    
    result = await requestInTron(hash=message.text,user_name=message.from_user.username,chat_id=message.chat.id,adressKey=adressKey)
    response = await errors_switch(result=result)
    await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
    if result == 101:
        mess = await message.answer(text='Успешно, проверьте баланс!')
        asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess.message_id,delay=7))
        await state.clear()
    else:
        data = await state.get_data()
        mess_id = data.get('mess_id')
        await user_did_payed(chat_id=message.chat.id,message_id=mess_id,text=f'{response}\nПопробуйте снова')



@dp_bal.callback_query(lambda c:c.data == 'cancel_pay')
async def cancel_pay(call_back: CallbackQuery, state: FSMContext):
    await state.clear()
    await bot.delete_message(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id,)


# ПРОВЕРКА КОШЕЛЬКА

@dp_bal.callback_query(lambda c:c.data == 'remove_bal')
async def remove_balance_callback(call_back: CallbackQuery, state: FSMContext):
    wallet = await user_waller_operations(user_name=call_back.from_user.username,operation='check')

    if wallet[0] != None:
            
            
            await state.update_data(token = wallet)

            await sure_remove(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id,wallet=wallet[0])
    else :
        await wait_wallet_from_user(chat_id=call_back.message.chat.id)

@dp_bal.callback_query(lambda c:c.data == 'yeah_remove')
async def sure_remove_caller(call_back: CallbackQuery, state: FSMContext):
    amount = await get_balance(user_name=call_back.from_user.username,operation='check')
    text = ''
    if amount == 0:
        text = 'Ваш баланс равен 0'
        mess = await call_back.answer(text=text)
    else:
        text = f'Ваш баланс - {amount}, введите сумму для вывода' 
        mess = await create_handler(chat_id=call_back.message.chat.id,callback='remove_action',text=text)
        await state.update_data(mess_del = mess)
        await state.set_state(Balance_Await.amount)
    

@dp_bal.callback_query(lambda c:c.data == 'clearremove_action')
async def sure_remove_caller(call_back: CallbackQuery, state: FSMContext):
    await bot.delete_message(call_back.message.chat.id,call_back.message.message_id)
    await state.clear()

# Remove Balance

@dp_bal.message(Balance_Await.amount)
async def wait_amount_from_user(message: Message,state: FSMContext):
    user = message.from_user.username
    data = await state.get_data()
    wallet_data = await user_waller_operations(user_name=message.from_user.username,operation='check')
    wallet = wallet_data[0]
    print(f'WALLET - {wallet}')
    mess_del = data.get('mess_del')
    amount_available = await get_balance(user_name=message.from_user.username,operation='check')
    amount = int(message.text)

    print(message.from_user.username,message.chat.id,message.from_user.id)

    if amount <= amount_available:
            current_date = datetime.datetime.now().strftime("%d%m%Y_%H%M")
            trans_id = await transaction_insert_data(trans_type='Снятие',amount=amount,date=current_date,user_name=user)
            await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess_del,message.message_id])
            mess_new_del = await bot.send_message(chat_id=message.chat.id,text='Запрос на вывод USDT отправлен, после одобрения транзакции, вам придет уведомление')
            asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess_new_del.message_id,delay=300))
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='После оплаты нажмите апрув и приложите фото',
                                      callback_data=f'moderator_balance_filled{user}|amount{amount}|id{trans_id}')]
            ])
            text = f'Пользователь - {escape_markdown(user)}\n\nадресс - `{escape_markdown(wallet)}`\n\nСумма - {amount}'
            await bot.send_message(chat_id=id_of_transaction_group,text=text,reply_markup=keyboard,parse_mode='MARKDOWN')
            await state.clear() 
            asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess_new_del.message_id,delay=300))

    else:
            text = f'Ваш баланс меньше запрашиваемой суммы ваш баланс - {amount_available}\nвведите сумму ниже'
            await bot.send_message(text=text,chat_id=message.chat.id)


# MODERATOR OPERATIONS
import re
def escape_markdown(text):
    escape_chars = r'\*_`[]()'
    return re.sub(f'([{re.escape(escape_chars)}])', r'\\\1', text)

@dp_bal.callback_query(lambda c:c.data.startswith('moderator_balance_filled'))
async def ask_moderator_photo(callback: CallbackQuery, state: FSMContext):
    data = callback.data.split('|')
    user_name  = data[0].replace('moderator_balance_filled','')
    amount = data[1].replace('amount','')
    trans_id = data[2].replace('id','')

    await callback.message.answer(text='Отправьте фото с успешной транзакцией')
    await state.update_data(user_name = user_name)
    await state.update_data(amount = amount)
    await state.update_data(trans_id = trans_id)

    await state.set_state(ModeratorPhotoInput.photo)
    





@dp_bal.message(ModeratorPhotoInput.photo)
async def wait_photo_from_moderator(message: Message, state: FSMContext):
    if not message.photo:
        await message.answer(text='Отправьте фото, пожалуйста')
        return

    data = await state.get_data()
    user_name = data.get('user_name')
    amount = data.get('amount')
    trans_id = data.get('trans_id')

    # Create a folder for the user
    folder_path = f"Moderator_Proves/{user_name}"
    os.makedirs(folder_path, exist_ok=True)

    # Generate the file name with current date
    # current_date = datetime.datetime.now() + datetime.timedelta(minutes=1).strftime("%d%m%Y_%H%M")
    current_date = datetime.datetime.now().strftime("%d%m%Y")
    photo_name = f"{user_name}_{current_date}.jpg"
    photo_path = os.path.join(folder_path, photo_name)

    # Get the highest resolution photo and download it
    photo = message.photo[-1]
    photo_file = await bot.get_file(photo.file_id)
    await bot.download_file(photo_file.file_path, photo_path)

    # Perform further operations
    chat_id = await get_user_data(by='name', user_name=user_name)
    await get_balance(user_name=user_name, operation='remove', amount=int(amount))
    await transaction_update_data(trans_id=trans_id, moder_user_name=message.from_user.username, photo_path=photo_path)

    # Send the downloaded photo back to the user
    await bot.send_photo(chat_id=chat_id, caption='Успешный вывод, проверьте адресс', photo=FSInputFile(photo_path))
    await message.answer(text='Успех')
    await state.clear()


#  USER OPERATIONS WITH WALLET ID

@dp_bal.message(Token_Await.token)
async def get_user_message(message: Message, state: FSMContext):
    await user_waller_operations(user_name=message.from_user.username,operation='update',user_wallet=message.text)
    data = await state.get_data()
    mess_id = data.get('mess_id')
    message_redact = data.get('message_redact')
    await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess_id,message.message_id])
    await sure_remove_edited_wallet(chat_id=message.chat.id,message_id=message_redact,wallet=message.text)
    mess = await message.answer(text='Ваш кошелек USDT TRC-20 был изменен')
    asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess.message_id,delay=7))
    await state.clear()



@dp_bal.callback_query(lambda c:c.data == 'reedit_wallet')
async def clear_status_wallet(callback: CallbackQuery,state: FSMContext):
    data = await user_waller_operations(user_name=callback.from_user.username,operation='check')
    if data[0]:
        pass
        text = f"""
Ваш текущий адрес кошелька USDT TRC-20: {data[0]}

Отправьте новый адрес <b>USDT TRC-20</b>

<b><i>Если вы допустите ошибку в адрессе кошлелька или укажите другую сеть, вы можете потерять свои средства!</i></b>""" 
    else:
        text = 'У вас еще не добавлен адрес кошелька'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена',callback_data='clear_wallet_status')]])
    mess_id = await callback.message.answer(text=text,reply_markup=keyboard,parse_mode='HTML')
    await state.update_data(mess_id = mess_id.message_id)
    await state.update_data(message_redact = callback.message.message_id)
    await state.set_state(Token_Await.token)


@dp_bal.callback_query(lambda c:c.data == 'enter_wallet')
async def clear_status_wallet(callback: CallbackQuery, state: FSMContext):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена',callback_data='clear_wallet_status')]])
    await callback.message.answer(text='Введите',reply_markup=keyboard)
    await state.set_state(Token_Await.token)

@dp_bal.callback_query(lambda c:c.data == 'clear_wallet_status')
async def clear_status_wallet(callback: CallbackQuery, state: FSMContext):
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await state.clear()


