from Global_Files.GetConnectionWithDB import get_connection, get_connection_async
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from Order.NewOrder.QueueOrder import check_queue_empty, add_room_queue, remove_from_queue
from Global_Files.Bot_Instance import bot
from Global_Files.Global_Func import delete_fast,unpin_fast
from Database_Users.Request_Main_Database import get_data_by_user_id, add_chat_to_person, remove_chat_person
from Account.Balance_Database import get_balance
from aiogram import Bot
from Order.NewOrder.NewOrder_Keyboard import chat_room_board, no_room_message, chat_room_board_seller
from Order.NewOrder_Json.NewOrderJson_Actor import format_mess_and_add, format_mess_and_get
from aiogram.types.input_file import FSInputFile
import time
import asyncio

tasks = {}

async def create_dialogue(seller_chat_id, buyer_chat_id,seller_user_name, buyer_user_name,seller_fake_name, buyer_fake_name,model_id:int, need: bool = False):
    try:
        connection = await get_connection_async('stock')
        query = """
    UPDATE chat_stock
    SET seller_chat_id = $1,buyer_chat_id = $2,seller_user_name = $3,buyer_user_name = $4,seller_fake_name = $5,buyer_fake_name = $6,open = $7,model_id = $8
    WHERE chat_id = (SELECT chat_id FROM chat_stock WHERE open = TRUE LIMIT 1)
    RETURNING chat_id, chat_seller, chat_buyer;
"""
        
        try:
            data = await connection.fetchrow(query,seller_chat_id, buyer_chat_id,seller_user_name, buyer_user_name,seller_fake_name, buyer_fake_name,False, model_id)
            print('Получили данные о комнате')
            if data:
                print('Данные комнаты есть!')
                room_id = data['chat_id']
                if room_id in tasks:
                    tasks[room_id].cancel()
                tasks[room_id] = asyncio.create_task(check_order_created(room_id,need=need))
                print('ПУНКТ 1')
                await add_chat_to_person(chat_id=room_id,user_id_seller=seller_chat_id,user_id_buyer = buyer_chat_id)
                print('Добавили чат айди в список в бд пользователя')
                await prepare_data_for_room(chat_seller=data['chat_seller'],chat_buyer=data['chat_buyer'],
                    seller_fake_name=seller_fake_name,buyer_fake_name=buyer_fake_name,
                    chat_id_seller=seller_chat_id,chat_id_buyer=buyer_chat_id,
                    room_id=room_id,model_id=model_id, need=need
                )
                print('Успешно подготовили данные для комнат')
            else:
                print('Данные комнаты отсутствуют')
                await no_room_message(chat_id_buyer=buyer_chat_id,chat_id_seller=seller_chat_id)
                await add_room_queue(model_id=model_id,buyer_chat_id=buyer_chat_id,seller_chat_id=seller_chat_id)
        except Exception as _ex:
            print(f'Данные комната возможные ошибки - {_ex}')
            await no_room_message(chat_id_buyer=buyer_chat_id,chat_id_seller=seller_chat_id)
            await add_room_queue(model_id=model_id,buyer_chat_id=buyer_chat_id,seller_chat_id=seller_chat_id)

    except Exception as _ex:
        print(f'ERROR UPDATING DIALOGUE - {_ex}')
    finally:
        await connection.close()

async def make_room_open(room_id):
    try:
        
        connection = await get_connection_async('stock')
        request = "SELECT order_created, order_id, order_values_true FROM chat_stock WHERE chat_id = $1"
        data = await connection.fetchrow(request,room_id)
        await configure_order(order_id=data['order_id'],value=data['order_values_true'])
        query = """UPDATE chat_stock SET open = $1,seller_user_name = $3 , buyer_user_name = $4, model_id = $5,
          seller_joined = $6, buyer_joined = $7, order_id = $8, seller_chat_id = $9, buyer_chat_id = $10,
            seller_fake_name = $11, buyer_fake_name = $12,order_created = $13, order_values_true = $14
        WHERE chat_id = $2"""
        await connection.execute(query,True, room_id, None, None, None, False, False,None,None,None,None,None,False,False)
        
        print('СДЕЛАЛИ КОМНАТУ ОТКРЫТОЙ')
    except Exception as _ex:
        print(f'Error updating room status - {_ex}')
    finally: await connection.close()

async def configure_order(order_id, value):
    try: 
        db = await get_connection_async('order')
        if value:
            
            request_order = "SELECT order_status, buyer_ready, buyer_amount, buyer_user_name FROM orders WHERE order_id = $1"
            data_order = await db.fetchrow(request_order, order_id)
            print(data_order)
            if data_order['order_status'] == False:
                if data_order['buyer_ready'] == True:
                    await get_balance(user_name=data_order['buyer_user_name'],operation='add',amount=data_order['buyer_amount'])
        else:
            print('no values were procced to order')
    except Exception as _ex:
        print(f'Error updating order data after close - {_ex}')
    finally: await db.close()

async def check_order_created(room_id,need):
    await asyncio.sleep(3600)
    try:
        connection = await get_connection_async('stock')
        query = "SELECT order_created,chat_buyer, chat_seller, seller_chat_id, buyer_chat_id FROM chat_stock WHERE chat_id = $1"
        order_created = await connection.fetchrow(query,room_id)
        if order_created['order_created']:
            pass
        else:
            text = 'Ордер не был создан поэтому распускаем группу'
            queue_data = await clear_room(room_id=room_id,text=text)
            if queue_data:
                print('Есть пользователи в очереди')
                await get_data_for_room(model_id=queue_data['model_id'],seller_chat_id=queue_data['seller_chat_id'],
                                        buyer_chat_id=queue_data['buyer_chat_id'],room_id=room_id,need=need,queue_id=queue_data['queue_id'])
            else:
                print('Нет пользователей в очереди')
    except asyncio.CancelledError:
        print(f"Task for room_id {room_id} was cancelled.")
    except Exception as _ex:
        print(f'ERROR REMOVING USERS BY TIMER - {_ex}')
    finally: await connection.close()

async def get_data_for_room(model_id,seller_chat_id,buyer_chat_id,room_id,need,queue_id):
     if room_id in tasks:
         tasks[room_id].cancel()
         del tasks[room_id]
     
     seller_data = await get_data_by_user_id(chat_id=seller_chat_id)
     print('Получили данные продавца при создании комнаты')
     buyer_data = await get_data_by_user_id(chat_id=buyer_chat_id)
     print('Получили данные покупателя при создании команты')
     await remove_from_queue(queue_id=queue_id)
     await create_dialogue(seller_chat_id=seller_chat_id,buyer_chat_id=buyer_chat_id,
                           seller_user_name=seller_data['user_name'],buyer_user_name=buyer_data['user_name'],
                           seller_fake_name=seller_data['fake_name'],buyer_fake_name=buyer_data['fake_name'],
                           model_id=model_id,need=need)
     
async def set_room_order_created_true(room_id, order_id):
    try:
        connection = await get_connection_async('stock')
        query = "UPDATE chat_stock SET order_created = $1, order_id = $2 WHERE chat_id = $3"
        await connection.execute(query,True,order_id,room_id)
    except Exception as _ex:
        print(f'Error changin order_created in room')
    finally: await connection.close()

async def get_room_data(room_id):
    try:
        connection = await get_connection_async('stock')
        request = """SELECT chat_buyer,chat_seller,seller_fake_name,buyer_fake_name,seller_chat_id,buyer_chat_id,model_id, buyer_user_name, seller_user_name, order_id, order_created FROM chat_stock WHERE chat_id = $1"""
        data = await connection.fetchrow(request,room_id)
        if data:
            return data
        else:
            print('Нету данных о комнате по этому айди комнаты')
            return None
    except Exception as _ex:
        print(f'ERROR GETTING DATA ROOM CHAT - {_ex}')
    finally: await connection.close()

async def get_room_data_by_chat(chat_id):
    try:
        connection = await get_connection_async('stock')
        request = """
            SELECT chat_buyer, chat_seller, seller_fake_name, buyer_fake_name, chat_id, seller_chat_id, buyer_chat_id, model_id, order_id
            FROM chat_stock
            WHERE chat_buyer = $1 OR chat_seller = $1
        """
        data = await connection.fetchrow(request,chat_id)
        if data:
            return data
        else:
            print('Нет данных комнаты по этому чат айди')
            return None
    except Exception as _ex:
        print(f'ERROR GETTING DATA ROOM CHAT - {_ex}')
    finally: await connection.close()

async def prepare_data_for_room(chat_seller,chat_buyer,seller_fake_name, buyer_fake_name, chat_id_seller, chat_id_buyer, room_id, model_id, need):
    bot_member_seller = await bot.get_chat_member(chat_seller, bot.id)
    photo_path = await get_model_first_photo(model_id=model_id)
    photo = FSInputFile(path=photo_path['photos'][0])
    url_seller = ''
    url_buyer = ''
    if bot_member_seller:
        await bot.set_chat_title(chat_id=chat_seller,title=f'Диалог по модели #{model_id} покупатель - {buyer_fake_name}')
        await bot.set_chat_photo(chat_id=chat_seller,photo=photo)
        url_seller = await bot.create_chat_invite_link(
                chat_id=chat_seller,
                expire_date=int(time.time()) + 3600,
                member_limit=0    
        )
        
    bot_member_buyer = await bot.get_chat_member(chat_buyer, bot.id)
    if bot_member_buyer:
        await bot.set_chat_title(chat_id=chat_buyer,title=f'Диалог по модели #{model_id} продавец - {seller_fake_name}')
        await bot.set_chat_photo(chat_id=chat_buyer,photo=photo)
        url_buyer = await bot.create_chat_invite_link(
            chat_id=chat_buyer,
            expire_date=int(time.time()) + 3600,
            member_limit=0)
        
    await chat_room_board_seller(chat_id=chat_seller,room_id=room_id)
    await chat_room_board(chat_id=chat_buyer,room_id=room_id)
    await prepare_invitation_message(url_seller=url_seller.invite_link,url_buyer=url_buyer.invite_link,
                                     chat_id_seller=chat_id_seller,chat_id_buyer=chat_id_buyer, model_id=model_id,need=need,room_id=room_id)
    
async def prepare_invitation_message(url_seller,url_buyer,chat_id_seller,chat_id_buyer,model_id,need,room_id):
    text = 'Перейти в диалог по модели'
    if need:
        text = 'Появилась открытая комната перейдите для обсжудения'

    keyboard_seller = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f'Перейти в диалог по модели #{model_id}',url=url_seller)]])
    keyboard_buyer = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f'Перейти в диалог по модели #{model_id}',url=url_buyer)]])
    text = 'Перейдите в диалог для обсуждения деталей по сделке'
    mess_seller = await bot.send_message(chat_id=chat_id_seller,text=text,reply_markup=keyboard_seller)
    mess_buyer = await bot.send_message(chat_id=chat_id_buyer,text=text,reply_markup=keyboard_buyer)
    format_mess_and_add(chat_id=chat_id_seller,mess_id=mess_seller.message_id,room_id=room_id,model_id=model_id)
    format_mess_and_add(chat_id=chat_id_buyer,mess_id=mess_buyer.message_id,room_id=room_id,model_id=model_id)
    # await bot.pin_chat_message(chat_id=chat_id_seller,message_id=mess_seller.message_id)
    # await bot.pin_chat_message(chat_id=chat_id_buyer,message_id=mess_buyer.message_id)
    try:
        # await unpin_fast(message=mess_seller,delay=60)
        # await unpin_fast(message=mess_buyer,delay=60)

        await delete_fast(message=mess_seller,delay=60)
        await delete_fast(message=mess_buyer,delay=60)
    except Exception as _ex:
        print(f'error delete message and unpin - {_ex}')
    
async def kick_user_by_id(room_chat_id, user_id):
    try:
        await bot.unban_chat_member(chat_id=room_chat_id, user_id=user_id,only_if_banned=False)
    except Exception as e:
        print(f"Ошибка при удалении или разблокировке пользователя с ID {user_id}: {e}")
async def update_joined_room(chat_id):
    data = await get_room_data_by_chat(chat_id=str(chat_id))
    chat_id_room = data['chat_id']
    who = ''

    if str(chat_id) == data['chat_seller']:
        who = 'seller_joined'
        mess_id = format_mess_and_get(chat_id=data['seller_chat_id'],room_id=data['chat_id'],model_id=data['model_id'])
        
        await bot.delete_message(chat_id=data['seller_chat_id'],message_id=mess_id)
    elif str(chat_id) == data['chat_buyer']:
        who = 'buyer_joined'
        mess_id = format_mess_and_get(chat_id=data['buyer_chat_id'],room_id=data['chat_id'],model_id=data['model_id'])
        
        await bot.delete_message(chat_id=data['buyer_chat_id'],message_id=mess_id)
    if who:  
        try:
            connection = await get_connection_async('stock')
            
            request = f"UPDATE chat_stock SET {who} = TRUE WHERE chat_id = $1"
            await connection.execute(request, chat_id_room)
            print(f"Successfully updated {who} for chat_id {chat_id_room}")
        except Exception as _ex:
            print(f'Error updating joined_status for chat_id {chat_id_room} - {_ex}')
        finally:
            if connection:
                await connection.close()
    else:
        print(f"Invalid chat_id {chat_id_room}: no corresponding field to update")

async def check_both_users_joined(room_id):
    try:
        connection = await get_connection_async('stock')
        request = "SELECT seller_joined, buyer_joined FROM chat_stock WHERE chat_id = $1"
        joined_data = await connection.fetchrow(request,room_id)
        if joined_data['seller_joined'] and joined_data['buyer_joined']:
            return True
        else: 
            return False
    except Exception as _ex:
        print(f'Error checking joined status - {_ex}')
    finally: await connection.close()

async def get_model_first_photo(model_id):
    try:
        db= await get_connection_async('model')
        request = "SELECT photos, owner, owner_chat_id FROM models_posts WHERE model_id = $1"
        photos = await db.fetchrow(request,model_id)
        if photos:
            return photos
        else:
            return None
    except Exception as _ex:
        print(f'Error occured fethin model_photo - {_ex}')
    finally: await db.close()

async def clear_room(room_id,text):
    room_data = await get_room_data(room_id=room_id)
    await bot.send_message(chat_id=room_data['chat_seller'],text=text)
    await bot.send_message(chat_id=room_data['chat_buyer'],text=text)
    await asyncio.sleep(5)
    await kick_user_by_id(room_chat_id=room_data['chat_buyer'],user_id=int(room_data['buyer_chat_id']))
    await kick_user_by_id(room_chat_id=room_data['chat_seller'],user_id=int(room_data['seller_chat_id']))
    await remove_chat_person(chat_id=room_id,user_id_buyer=room_data['buyer_chat_id'],user_id_seller=room_data['seller_chat_id'])
    await make_room_open(room_id=room_id)
    queue_data = await check_queue_empty()
    return queue_data

async def update_order_value(room_id, order_id):
    try:
        connection = await get_connection_async('stock')
        req = "UPDATE chat_stock SET order_values_true = $1, order_id = $2 WHERE chat_id = $3"
        await connection.execute(req,True,order_id, room_id)
    except Exception as _ex:
        print(f'Error occured adding value - {_ex}')
    finally: await connection.close()

async def set_order_false(room_id):
    try:
        db = await get_connection_async('stock')
        rq = "UPDATE chat_stock SET order_created = false WHERE chat_id = $1"
        await db.execute(rq,room_id)
    except Exception as _ex:
        print(f'Error setting order created - {_ex}')
    finally: await db.close()