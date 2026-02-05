from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from Global_Files.Bot_Instance import bot
from aiogram import Router
from aiogram.types import Message, CallbackQuery
from Order.OldOrder.Order_Db_Requests import get_data_dialog_to_order, add_order_values,get_data_from_order,update_order_status
from Dialog.DialogueDb_requests import get_data_from_dialogue
from Database_Users.Request_Main_Database import get_model_price
from Order.OldOrder.Order_Keyboard import show_terms_one,show_terms_two,del_second_terms,send_order_message_buyer 
from Database_Users.Request_Main_Database import check_users_order_terms,set_status_terms
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from Account.Balance_Database import get_balance
from Global_Files.Global_Func import delete_message_later
from Database_Users.Request_Main_Database import get_data_by_username
from Order.NewOrder.NewOrder_DB import create_dialogue
import asyncio



class Order_Seller(StatesGroup):
    model_name = State()
    order_id = State()
    mess_del = State()



class Order_Buyer(StatesGroup):
    amount = State
dp_order = Router()



@dp_order.callback_query(lambda c:c.data.startswith('open_order_buyer'))
async def open_order(call_back: CallbackQuery):
    call_data = call_back.data.split('|')
    dialogue_id = call_data[1].replace('id','')
    data = await get_data_from_dialogue(by='id',dialogue_id=dialogue_id)
    model_id = data[0]
    seller_user_name = data[1]
    seller_chat_id = data[2]
    buyer_fake = data[5]
    seller_fake = data[6]

    # order_draw_id = await crate_order_draw(model_id,call_back.from_user.username,call_back.message.chat.id,seller_user_name,seller_chat_id,buyer_fake,seller_fake,call_back.message.chat.id)
    # await set_ready(who='buyer_ready',order_draw_id=order_draw_id)

@dp_order.callback_query(lambda c:c.data.startswith('open_order_seller'))
async def open_order(call_back: CallbackQuery):
    call_data = call_back.data.split('|')
    dialogue_id = call_data[1].replace('id','')
    data = await get_data_from_dialogue(by='id',dialogue_id=dialogue_id)
    model_id = data[0]
    buyer_user_name = data[3]
    byuer_chat_id = data[4]
    buyer_fake = data[5]
    seller_fake = data[6]
    # order_draw_id = await crate_order_draw(model_id,buyer_user_name,byuer_chat_id,call_back.from_user.username,call_back.message.chat.id,buyer_fake,seller_fake,call_back.message.chat.id)
    # await set_ready(who='seller_ready',order_draw_id=order_draw_id)


@dp_order.callback_query(lambda c:c.data.startswith('order_terms_one'))
async def call_first_term(call_back: CallbackQuery):
    await set_status_terms(user_name=call_back.from_user.username,num=0)
    data = await check_users_order_terms(call_back.from_user.username)
    if data[1] == True:
        print('SECOND ALREADY PASSED')
    else:
        await show_terms_two(call_back.message.chat.id,user_name=call_back.message.from_user.username)

@dp_order.callback_query(lambda c:c.data.startswith('order_terms_two'))
async def dell_second_term(call_back: CallbackQuery):
    await set_status_terms(user_name=call_back.from_user.username,num=1)
    await del_second_terms(call_back.message.chat.id,user_name=call_back.message.from_user.username)


# @dp_order.callback_query(lambda c:c.data.startswith('accept_order_'))
# async def sent_user_name_seller(call_back: CallbackQuery):
#     data = call_back.data.split('|')
#     who_aproved = data[0].replace('accept_order_','')
#     order = data[1].replace('id','')
    
#     await set_ready(who=f'{who_aproved}_ready',order_draw_id=order)
#     await bot.delete_message(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id)

@dp_order.callback_query(lambda c:c.data.startswith('gefwghiowpgfwhpwpfhoprgo'))
async def sent_user_name_seller(call_back: CallbackQuery, state: FSMContext):
    data = call_back.data.split('|')
    model_id = data[1].replace('id','')
    order_id = data[0].replace('sent_user_name_seller','')
    user_order_stats = await check_users_order_terms(user_name=call_back.from_user.username)

    await state.update_data(order_id = order_id)
    await state.set_state(Order_Seller.model_name)
    if user_order_stats[0] == True and user_order_stats[1] == True: 
        text = 'Отправьте никнейм'
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Отмена',callback_data='retain_model_username')]])
        mess_del = await call_back.message.answer(text=text,reply_markup=keyboard)
        await state.update_data(mess_del = mess_del.message_id)
    elif user_order_stats[0]:
        print('reason1')
        await show_terms_two(chat_id=call_back.message.chat.id,user_name=call_back.from_user.username)
    elif user_order_stats[1]:
        print('reason2')
        await show_terms_one(chat_id=call_back.message.chat.id,user_name=call_back.from_user.username)
    else: 
        print('reason3')
        await show_terms_one(chat_id=call_back.message.chat.id,user_name=call_back.from_user.username)


@dp_order.message(Order_Seller.model_name)
async def send_nick_name(message: Message, state: FSMContext):
    data = await state.get_data()
    order_id = data.get('order_id')
    mess_del = data.get('mess_del')
    await add_order_values(order_type='seller',order_id=order_id,user_name=message.text,chat_id=message.chat.id)
    await bot.delete_messages(chat_id=message.chat.id,message_ids=[mess_del,message.message_id])
    mess = await bot.send_message(chat_id=message.chat.id,text='Успешно ожидайте пока покупатель отправит сумму')
    asyncio.create_task(delete_message_later(chat_id=message.chat.id,message_id=mess.message_id,delay=10))
    # asyncio.create_task(retrieve_balance_from_order_to_buyer(order_id=order_id,chat_id=message.chat.id,who='seller',delay=30))

    await state.clear()

@dp_order.callback_query(lambda c:c.data =='retain_model_username')
async def retain_model_name_caller(callback: CallbackQuery, state: FSMContext):
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await state.clear()
     


@dp_order.callback_query(lambda c:c.data.startswith('deposit_balance_buyer'))
async def sent_user_name_seller(call_back: CallbackQuery):
    data = call_back.data.split('|')
    order_id = data[0].replace('deposit_balance_buyer','')
    model_id = data[1].replace('id','')
    user_order_stats = await check_users_order_terms(user_name=call_back.from_user.username)
    user_bal = await get_balance(operation='check',user_name=call_back.from_user.username)
    price = await get_model_price(model_id=model_id)

    if user_order_stats[0] == True and user_order_stats[1] == True:
            if user_bal >= price:
                await resume_task(amount_buyer=price,amount_account=user_bal,order_id=order_id,call_back=call_back)
                
            else:
                    keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text='Пополнить',callback_data='add_bal')]])
                    await call_back.message.answer(text='Недостаточно средств',reply_markup=keyboard)
    elif user_order_stats[0]:
        print('reason1')
        await show_terms_two(chat_id=call_back.message.chat.id,user_name=call_back.from_user.username)
    elif user_order_stats[1]:
        print('reason2')
        await show_terms_one(chat_id=call_back.message.chat.id,user_name=call_back.from_user.username)
    else: 
        print('reason3')
        await show_terms_one(chat_id=call_back.message.chat.id,user_name=call_back.from_user.username)

async def resume_task(amount_buyer,amount_account,order_id,call_back: CallbackQuery):
    print(order_id)
    data_order = await get_data_from_order(order_id=order_id)
    print(data_order)
    amount_buyer = data_order[2]       
    if int(amount_account) >= int(amount_buyer):
        await get_balance(operation='remove',user_name=call_back.from_user.username,amount=amount_buyer)
        need = await add_order_values(order_type='buyer',
                                      order_id=order_id,
                                      amount=amount_buyer,
                                      chat_id=call_back.message.chat.id,
                                      user_name=call_back.message.from_user.username)
        if need:
             pass
        else:
             await bot.delete_message(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id)
             mess = await call_back.message.answer('Успешно ожидайте пока Контрагент отправит user_name модели')
             asyncio.create_task(delete_message_later(chat_id=call_back.message.chat.id,message_id=mess.message_id,delay=10))
            #  asyncio.create_task(retrieve_balance_from_order_to_buyer(order_id=order_id,chat_id=call_back.message.chat.id,delay=30,who='buyer'))  
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Пополнить',callback_data='add_bal')]
        ])
        await call_back.message.answer(text='Недостаточно средств',reply_markup=keyboard)



@dp_order.callback_query(lambda c:c.data.startswith('for_buyer_order_aproved'))
async def order_aproved(call_back: CallbackQuery):
     order_id = call_back.data.replace('for_buyer_order_aproved','')
     data = await get_data_from_order(order_id=order_id)
     seller_user_name = data[4]
     buyer_amount = data[3]
     await get_balance(user_name=seller_user_name,operation='add',amount=buyer_amount)
     await update_order_status(order_id=order_id,new_status=False)
     await call_back.answer('Успешно')





@dp_order.callback_query(lambda c:c.data.startswith('accept_order_'))
async def accpet_order(call_back: CallbackQuery):
    call_data = call_back.data.split('|')
    buyer_user_name = call_data[0].replace('accept_order_','')
    model_id = int(call_data[1].replace('model_id',''))
    seller_user_name = call_back.from_user.username
    data_seller = await get_data_by_username(seller_user_name)
    buyer_data = await get_data_by_username(buyer_user_name)
    await bot.delete_message(call_back.message.chat.id,call_back.message.message_id)
    await create_dialogue(seller_chat_id=data_seller[0],buyer_chat_id=buyer_data[0],
                          seller_user_name=seller_user_name,buyer_user_name=buyer_user_name,
                          buyer_fake_name=buyer_data[1],seller_fake_name=data_seller[1],
                          model_id=model_id)
    

    
