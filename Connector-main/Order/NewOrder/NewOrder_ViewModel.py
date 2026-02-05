from Order.NewOrder.NewOrder_Keyboard import (drop_room_message, chat_room_board, notify_customers_about_order, 
send_warning, no_balance, send_message_to_client, success_add_balance, succes_send_username,send_message_to_buyer,
send_cancel_message,contragent_didnt_joined,argue_with_client,order_already_opened, chat_room_board_seller)
from Order.NewOrder.NewOrder_DB import get_room_data,kick_user_by_id, get_room_data_by_chat, make_room_open, set_room_order_created_true, check_both_users_joined, update_joined_room, create_dialogue, get_data_for_room, clear_room, update_order_value,set_order_false
from Order.OldOrder.Order_Db_Requests import create_order, get_data_from_order, add_order_values, get_post_id_set_sold, set_barrier_value, stop_order
from Order.NewOrder.QueueOrder import check_queue_empty
from Database_Users.Request_Main_Database import get_model_price, remove_chat_person, check_user_subs
from Account.Balance_Database import get_balance
from Subscription.Subs_DB_Requests import get_data_subs, admins_operations
from Global_Files.Bot_Instance import bot
from Global_Files.Global_Func import delete_fast
import asyncio

async def test_drop_room(chat_id):
    data = await get_room_data_by_chat(chat_id=str(chat_id))
    if str(chat_id) == data['chat_seller']:
        print('зашел продавец')
        await chat_room_board_seller(chat_id=chat_id,room_id=data['chat_id'])
    else:
        print('зашел покупатель')
        await chat_room_board(chat_id=chat_id,room_id=data['chat_id'])

async def drop_room_viewmodel(room_id, chat_id):
    data = await get_room_data(room_id=room_id)
    if data['order_created']:
        mess = await bot.send_message(chat_id=chat_id, text='У вас открыт ордер нельзя распусить комнату!')
        asyncio.create_task(delete_fast(message=mess,delay=10))
    else:
        queue_data = await clear_room(room_id=room_id,text='Освобождаем комнату')
        if queue_data:
            print('В ОЧЕРЕДИ КТО ТО БЫЛ ДОБАВЛЯЕМ В КОМНАТУ')
            await get_data_for_room(model_id=queue_data['model_id'],seller_chat_id=queue_data['seller_chat_id'],buyer_chat_id=queue_data['buyer_chat_id'],room_id=room_id,need=True,queue_id=queue_data['queue_id'])
            print('ДОБАВИЛИ ЛЮДЕЙ ИЗ ОЧЕРЕДИ')
        else:
            print('В очереди нету никого')

async def user_opened_order(room_id,chat_id, user_name):
    allow = await check_both_users_joined(room_id=room_id)
    if allow:
        subs_on = await get_data_subs(which_value='subs_status')
        if subs_on:
            user_subbed = await check_user_subs(user_name=user_name)
            if user_subbed:
               await repeat_block(room_id=room_id,chat_id=chat_id)
        else:
          await repeat_block(room_id=room_id,chat_id=chat_id)  
    else:
        await contragent_didnt_joined(chat_id=chat_id)

async def repeat_block(room_id,chat_id):
     data = await get_room_data(room_id=room_id)
     model_price = await get_model_price(model_id=data['model_id'])
     account_amount = await get_balance(user_name=data['buyer_user_name'],operation='check')
     order = await create_order(seller_chat_id=data['seller_chat_id'],buyer_chat_id=data['buyer_chat_id'],price=model_price,model_id=data['model_id'],
                                        seller_user_name=data['seller_user_name'],buyer_user_name=data['buyer_user_name'],
                                        seller_fake_name = data['seller_fake_name'],buyer_fake_name = data['buyer_fake_name'])
        
     if order:
        await notify_customers_about_order(model_id=data['model_id'],chat_buyer=int(data['chat_buyer']),chat_seller=int(data['chat_seller']),
                                                    order_id=order,chat_room=room_id,model_price=model_price,user_amount=account_amount)
     else:
        await order_already_opened(chat_id=chat_id, model_id=data['model_id'])

async def check_order_was_created(chat_buyer,chat_seller):

    await send_warning(chat_buyer=chat_buyer,chat_seller=chat_seller)

async def try_with_draw_buyer(user_name, order_id,chat_id, room_id,message_id,contr_chat_id):
    amount_user_account = await get_balance(user_name=user_name,operation='check')
    data = await get_data_from_order(order_id=order_id)
    
    if amount_user_account >= data['amount_model']:
        created = await add_order_values(order_type='buyer',order_id=order_id,amount=data['amount_model'])
        if created:
            await created_order_notify(room_id,user_name=data['model_user_name'],message_id=message_id,order_id=order_id)
            await get_post_id_set_sold(model_id=data['model_id'],is_actual=False, title='На кастинге')
        else:
            await success_add_balance(chat_id=chat_id,message_id=message_id,contr_chat_id=contr_chat_id)
            await update_order_value(room_id=room_id, order_id=order_id)
        
    else:
        await no_balance(chat_id=chat_id,require_amount=data['amount_model'],amount_of_user=amount_user_account)

async def try_send_user_name_seller(order_id,model_user_name,room_id,chat_id,contr_chat_id):
    data = await get_data_from_order(order_id=order_id)
    created = await add_order_values(order_type='seller',order_id=order_id,user_name=model_user_name)
    if created:
        await created_order_notify(room_id,user_name=model_user_name, order_id=order_id)
        await get_post_id_set_sold(model_id=data['model_id'],is_actual=False, title='На кастинге')
    else:
        await succes_send_username(chat_id=chat_id,contr_chat_id=contr_chat_id)
        await update_order_value(room_id=room_id, order_id= order_id)

async def created_order_notify(room_id,order_id,message_id=None,user_name=None):
    await set_room_order_created_true(room_id,order_id = order_id)
    data = await get_room_data(room_id=room_id)
    await send_message_to_client(chat_id=int(data['chat_seller']),model_id=data['model_id'],contragent_name=data['buyer_fake_name'])
    await send_message_to_buyer(chat_id=int(data['chat_buyer']),model_id=data['model_id'],user_name=user_name,message_id=message_id,contragent_name=data['seller_fake_name'],order_id = order_id)
    
async def cancel_user_name(chat_id,message_id):

    return await send_cancel_message(chat_id=chat_id,message_id=message_id)

async def user_joined_update(chat_id):
    await update_joined_room(chat_id=chat_id)


async def user_pressed_argue(chat_id, order_id, chat_seller):
    await argue_with_client(chat_id=chat_id, order_id=order_id,chat_seller=chat_seller)
    await set_barrier_value(value=True, order_id=order_id)

async def moderator_action(order_id, value):
    await set_barrier_value(value=value, order_id=order_id)


async def moder_entered_aprove(chat_id, user_name, message_id):
    admins = await admins_operations(operation='check')
    if user_name in admins:
        await bot.delete_message(chat_id=chat_id,message_id=message_id)
        chat_data = await get_room_data_by_chat(chat_id=str(chat_id))
        await set_barrier_value(value=False,order_id=chat_data['order_id'])


async def moder_entered_reject(chat_id, user_name, message_id):
    admins = await admins_operations(operation='check')
    if user_name in admins:
        await bot.delete_message(chat_id=chat_id,message_id=message_id)
        # ставим барьер на тру обнуляем сумму ордера и получаем ее
        print(f'chat_id moder wrote in - {chat_id}')
        chat_data = await get_room_data_by_chat(chat_id=str(chat_id))
        
        await set_order_false(room_id=chat_data['chat_id'])
        # переводим сумму покупателю назад
        await drop_room_viewmodel(room_id=chat_data['chat_id'],chat_id=chat_id)
        await stop_order(order_id = int(chat_data['order_id']))
        # распускаем комнату
        

        # делаем модель снова актуальной

    

    