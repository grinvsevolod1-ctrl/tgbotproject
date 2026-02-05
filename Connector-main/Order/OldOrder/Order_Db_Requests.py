from Global_Files.GetConnectionWithDB import get_connection, get_connection_async
from Global_Files.Bot_Instance import bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from Account.Balance_Database import get_balance
from Database_Users.Request_Main_Database import get_model_price, insert_order_id_both, remove_chat_person, remove_order_id_both
from Global_Files.Global_Func import return_string_order, delete_message_later, return_string
from Order.OldOrder.OldOrder_ViewModel import satisfied_viewmodel
from Order.NewOrder.NewOrder_DB import make_room_open,kick_user_by_id, get_data_for_room
from Order.NewOrder.QueueOrder import check_queue_empty
from datetime import datetime
from Global_Files.config import id_of_post_channel, id_of_chat_room_admin
import asyncio



def get_current_time():
 
    now = datetime.now()
    return f"{now.second}/{now.minute}/{now.hour}/{now.day}/{now.month}/{now.year}"

def get_finish_date():
    now = datetime.now()
    return f"{now.second}/{now.minute}/{now.hour}/{now.day+10}/{now.month}/{now.year}"

async def check_both_clients_aprove(model_id):
    connection = get_connection('order')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT seller_aprove,buyer_aprove,seller_chat_id,buyer_chat_id FROM orders WHERE model_id = %s""",(model_id)
                )
                data = cursor.fetchone()
                if data:
                    seller_aprove, buyer_aprove,seller_chat_id,buyer_chat_id = data
                    if seller_aprove == True and buyer_aprove == True:
                        await bot.send_message(chat_id=seller_chat_id,text='ORDER APROVED FROM BUYER')
                        await bot.send_message(chat_id=buyer_chat_id,text='ORDER APROVED FORM SELLER')
        except Exception as _ex:
            print(f'ERROR ORDER 212 - {_ex}')
        finally:
            connection.close()

async def get_data_dialog_to_order(diaogue_id):
    pass
    
async def get_data_from_order(order_id: int):
    try:
        connection = await get_connection_async('order') 
        query = """
            SELECT seller_chat_id, buyer_chat_id, amount_model, buyer_amount,model_id,
                   date_open, date_close, order_status, order_finished, model_user_name, seller_user_name,buyer_user_name,seller_fake_name,buyer_fake_name, order_id
            FROM orders
            WHERE order_id = $1
        """
        order_data = await connection.fetchrow(query, order_id)
        if order_data:
            print('Order data exists')
            return order_data
        else:
            print('No data about order')
            return None
    except Exception as _ex:
        print(f'ERROR WHILE GETTING DATA FROM ORDER - {_ex}')
    finally:
        if connection:
            await connection.close()

async def create_order(seller_chat_id, buyer_chat_id,seller_user_name,buyer_user_name,seller_fake_name,buyer_fake_name, price, model_id):
    try:
        connection = await get_connection_async('order')
        query_check = """SELECT order_id, order_status FROM orders WHERE model_id = $1 AND seller_chat_id = $2 AND buyer_chat_id = $3"""
        existing_order = await connection.fetchrow(query_check, model_id, seller_chat_id, buyer_chat_id)

        if existing_order:
            print("Order already exists")
            return None
        query_max_id = "SELECT COALESCE(MAX(order_id), 0) + 1 AS new_order_id FROM orders"
        new_order_id_row = await connection.fetchrow(query_max_id)
        new_order_id = new_order_id_row["new_order_id"]
        query_insert = """
            INSERT INTO orders (order_id, seller_chat_id, buyer_chat_id, amount_model, model_id, seller_user_name,buyer_user_name,seller_fake_name,buyer_fake_name)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
        """
        await connection.execute(query_insert, new_order_id, seller_chat_id, buyer_chat_id, price, model_id,seller_user_name,buyer_user_name,seller_fake_name,buyer_fake_name)
        print(f"Order {new_order_id} created successfully")
        return new_order_id
    except Exception as _ex:
        print(f"Error creating order in database: {_ex}")
        return None
    finally:
        await connection.close()

async def get_post_id_set_sold(model_id, is_actual: bool, title, order_ended = False):
    try:
        connection = await get_connection_async('model')
        request = """
        UPDATE models_posts
        SET actual = $1, model_in_order = $2
        WHERE model_id = $3
        RETURNING post_id, model_id, age, documents, platform , account, phone, time, taboo, social, language, percent, price, additional
        """
        print('ORINT1')
        data = await connection.fetchrow(request, False, True, model_id)
        print('ORINT2')
        if data:
            print(data)
            print('ORINT3')
            caption = return_string(age=data['age'],documents=data['documents'],platform=data['platform'],accountActualCount=data['account'],
                                    phoneModel=data['phone'],timePerDay=data['time'],taboo=data['taboo'],moveSocial=data['social'],languageLevel=data['language'],
                                    percent=data['percent'],price=data['price'],id=data['model_id'],additional=data['additional'],actual=is_actual)
            print('ORINT4')
            if order_ended == False:
                await bot.edit_message_caption(chat_id=id_of_post_channel,message_id=data['post_id'],caption=caption)
            print('ORINT5')
            if is_actual:
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                            [InlineKeyboardButton(text='Уточнить актуальность', callback_data=f'actual{model_id}')],
                            [InlineKeyboardButton(text='Связаться со скаутом',callback_data=f'start_dialogue{model_id}')]
                        
                        ])
                await bot.edit_message_text(chat_id=id_of_post_channel,message_id=data['post_id']+4,text=f'Модель #{model_id}',reply_markup=keyboard)
            else:
                await bot.edit_message_text(chat_id=id_of_post_channel,message_id=data['post_id']+4,text=title)
            print('ORINT6')

        else:
            pass
    except Exception as _ex:
        print(f"Error setting post as sold: {_ex}")
        return None
    finally:
        if connection:
            await connection.close()

async def set_barrier_value(value,order_id):
    try:
        db = await get_connection_async('order')
        request = "UPDATE orders SET barrier = $1 WHERE order_id = $2 RETURNING expiration"
        exp = await db.fetchval(request,value,order_id)
        if exp == 0: 
            print('завершаем ордер в пользу продавца')
            await handle_expired_order(order_id=order_id)
        else:
            print('ордер продолжает свое действие')
    except Exception as _ex:
        print(f'Error updating barrier - {_ex}')
    finally: await db.close()

async def stop_order(order_id):
    try: 
        db = await get_connection_async('order')
        request = "SELECT buyer_amount, buyer_user_name, model_id, expiration, buyer_chat_id, seller_chat_id FROM orders WHERE order_id = $1"
        data = await db.fetchrow(request, order_id)
        if data['expiration'] == 0:
            await handle_expired_order(order_id=order_id)
            await remove_order_id_both(order_id=order_id,user_name_one=data['seller_chat_id'],user_name_two=data['buyer_chat_id'])

        else:
            request = "UPDATE orders SET barrier = $1, order_status = $2, buyer_amount = $3 WHERE order_id = $4"
            await db.fetchrow(request,True,False,0,order_id)
            await get_balance(user_name=data['buyer_user_name'],operation='add',amount=int(data['buyer_amount']))
            await get_post_id_set_sold(model_id=data['model_id'],is_actual=True,title='Доступна')
            await remove_order_id_both(order_id=order_id,user_name_one=data['seller_chat_id'],user_name_two=data['buyer_chat_id'])
            await db.execute("DELETE FROM orders WHERE order_id = $1",order_id)

    except Exception as _ex:
        print(f'Error stoping order - {_ex}')
    finally: await db.close()

async def add_order_values(order_type, order_id, user_name: str = None, amount=None):
    try:
        connection = await get_connection_async('order') 
        query_check_status = """
            SELECT order_status, order_finished
            FROM orders
            WHERE order_id = $1
        """
        data = await connection.fetchrow(query_check_status, order_id)
        if data:
            status, finished = data["order_status"], data["order_finished"]
            if status or finished:
                return True
            if order_type == 'seller':
                return await handle_seller_update(connection, order_id, user_name)
            elif order_type == 'buyer':
                return await handle_buyer_update(connection, order_id, amount)
    except Exception as ex:
        print(f"ERROR INSERTING DATA IN ORDER - {ex}")
    finally:
        if connection:
            await connection.close()
            print("CONNECTION ORDER CLOSED")

async def handle_seller_update(connection, order_id, user_name):
    update_seller_query = """
        UPDATE orders
        SET model_user_name = $1, seller_ready = $2
        WHERE order_id = $3
    """
    await connection.execute(update_seller_query, user_name, True, order_id)

    return await check_and_update_order_status(connection, order_id)

async def handle_buyer_update(connection, order_id, amount):
    update_buyer_query = """
        UPDATE orders
        SET buyer_amount = $1, buyer_ready = $2
        WHERE order_id = $3
    """
    await connection.execute(update_buyer_query, amount, True, order_id)

    return await check_and_update_order_status(connection, order_id)
  
async def check_and_update_order_status(connection, order_id):
    fetch_ready_query = """
        SELECT seller_chat_id, buyer_chat_id, amount_model, buyer_amount, buyer_ready, seller_ready, model_id
        FROM orders
        WHERE order_id = $1
    """
    data = await connection.fetchrow(fetch_ready_query, order_id)

    if data:
        seller_chat_id, buyer_chat_id, amount_model, amount_buyer, buyer_ready, seller_ready, model_id = data.values()

        if buyer_ready and seller_ready:
            date_start = get_current_time()
            date_finish = get_finish_date()

            update_status_query = """
                UPDATE orders
                SET order_status = $1, date_open = $2, date_close = $3
                WHERE order_id = $4
            """
            await connection.execute(update_status_query, True, date_start, date_finish, order_id)

            await insert_order_id_both(order_id=order_id, user_name_one=seller_chat_id, user_name_buyer=buyer_chat_id)

            return True
        elif buyer_ready:
            await get_balance(user_name=buyer_chat_id,operation='remove',amount=amount_model,key_value='chat_id')
            
    else:
        print("No data found for the order.")

    return None                     

async def process_expired_orders():
    orders_to_process = await decrement_expirations()
    if orders_to_process:
        for order_id, expiration in orders_to_process:
            if expiration <= 0:
                await handle_expired_order(order_id)
            elif expiration == 1:
                await last_day_notification(order_id=order_id)
           
async def decrement_expirations():
    connection = get_connection('order')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE orders SET expiration = expiration - 1 WHERE order_status = %s RETURNING order_id, expiration",
                    (True,)
                )
                orders_to_process = cursor.fetchall()
                return orders_to_process
        finally:
            connection.close()

async def last_day_notification(order_id):
    try:
        data_order = await get_data_from_order(order_id=order_id)
        connection = await get_connection_async('stock')
        request = "SELECT chat_buyer FROM chat_stock WHERE model_id = $1 AND buyer_chat_id = $2"
        chat_room_data = await connection.fetchrow(request,data_order['model_id'],data_order['buyer_chat_id'])
        if chat_room_data:
            await satisfied_viewmodel(chat_id=chat_room_data['chat_buyer'], order_id=order_id)
        else:
            print('no data found about this order')
    except Exception as _ex:
        print(f'Erro founding id - {_ex}')
    finally: await connection.close()

async def handle_expired_order(order_id: int):
    try:
         print('break 0')
         db = await get_connection_async('order')
         request = "SELECT seller_chat_id, seller_user_name, buyer_chat_id, buyer_user_name, buyer_amount, model_id, barrier, order_finished FROM orders WHERE order_id = $1"
         data_order = await db.fetchrow(request,order_id)
         print('break 0.1')
         if data_order:
            print('break 1')
            await db.execute("""UPDATE orders SET order_status = $1, order_finished = $2 WHERE order_id = $3""",False, True, order_id)
            print('break 2')
            if data_order['barrier']:
                 print('break barrier true')
                 if data_order['order_finished']:
                     print('order expiration was finished')
                     await get_post_id_set_sold(model_id=data_order['model_id'],is_actual=True,title='Доступна')
                     print('break here')
                     await db.execute("DELETE FROM orders WHERE order_id = $1",order_id)
                     print('delete order')
                 else:
                    print('order not finished calling moder')
                    data = await get_room_info_by_order(order_id=order_id)
                    link_moder = await bot.create_chat_invite_link(chat_id=data['chat_buyer'])
                    link = link_moder.invite_link
                    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Перейти',url=link)]])
                    await bot.send_message(chat_id=id_of_chat_room_admin,text=f'Покупатель произвел аппеляцию перейдите в диалог order_id = {order_id}',reply_markup=keyboard)
            else:
                print('break barrier false')
                request = "UPDATE orders SET buyer_amount = 0 WHERE order_id = $1"
                await db.execute(request,order_id)
                print('break 3')
                await get_balance(amount=data_order['buyer_amount'],user_name=data_order['seller_user_name'], operation='add')
                print('break 4')
                # await notify_clients_of_order(data_order['buyer_chat_id'], data_order['seller_chat_id'], data_order['model_id'], data_order['buyer_amount'], order_id)
                # print('break 5')
                data = await get_room_info_by_order(order_id)
                print('break 6')
                await kick(data=data,room_id=data['chat_id'])
                print('break 7')
                await notify_when_kicked(data['seller_chat_id'],data['buyer_chat_id'],data['model_id'],data_order['buyer_amount'])
                await get_post_id_set_sold(model_id=data_order['model_id'],is_actual=False,title='Продана',order_ended=True)
                print('break 8')
         else:
            print('NO DATA ABOUT ORDER')
    except Exception as _ex:
        print(f'Error PROыECING ORDER - {_ex}')
    finally: await db.close()

async def kick(data,room_id):
    await kick_user_by_id(room_chat_id=data['chat_buyer'],user_id=data['buyer_chat_id'])
    await kick_user_by_id(room_chat_id=data['chat_seller'],user_id=data['seller_chat_id'])
    await remove_chat_person(chat_id=room_id,user_id_buyer=data['buyer_chat_id'],user_id_seller=data['seller_chat_id'])
    await make_room_open(room_id=room_id)
    queue_data = await check_queue_empty()
    if queue_data:
        print('В ОЧЕРЕДИ КТО ТО БЫЛ ДОБАВЛЯЕМ В КОМНАТУ')
        await get_data_for_room(model_id=queue_data['model_id'],seller_chat_id=queue_data['seller_chat_id'],buyer_chat_id=queue_data['buyer_chat_id'],room_id=room_id,need=True,queue_id=queue_data['queue_id'])
        print('ДОБАВИЛИ ЛЮДЕЙ ИЗ ОЧЕРЕДИ')
    else:
        print('В очереди нету никого')

async def notify_when_kicked(seller_chat_id, buyer_chat_id, model_id, amount):
    text_seller = f'Ордер по модели #{model_id} был завершен на ваш баланс был переведеные  средства в размере {amount}'
    text_buyer = f'Ордер по модели #{model_id} был завершен успешно'
    await bot.send_message(chat_id=seller_chat_id,text=text_seller)
    await bot.send_message(chat_id=buyer_chat_id,text=text_buyer)  

async def get_room_info_by_order(order_id):
    try: 
        db = await get_connection_async('stock')
        request = "SELECT chat_buyer,model_id, chat_seller, buyer_chat_id, seller_chat_id, chat_id FROM chat_stock WHERE order_id = $1"
        data = await db.fetchrow(request,order_id)
        if data:
            return data
        else:
            return None
    except Exception as _ex:
        print(f'Error getting room data by order_id - {_ex}')
    finally: await db.close()

async def update_order_status(order_id, new_status):
    connection = get_connection('order')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "UPDATE orders SET order_status = %s, buyer_amount = 0 WHERE order_id = %s",
                    (new_status, order_id)
                )
        finally:
            connection.close()

async def check_all_orders():
    await process_expired_orders()

async def notify_clients_of_order(buyer_chat_id,seller_chat_id, model_id, amount, order_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Апрув',callback_data= f'for_buyer_order_aproved{order_id}')],
        [InlineKeyboardButton(text='Аппеляция',url='https://t.me/Soard_Manager')]
    ])
    text_seller = f'Время истечения ордера по модели #{model_id} истекло на ваш счет были переведены средства в размере {amount}.'
    text_buyer = f'Подтвердите завершение сделки #{model_id} если нет пожалуйтесь'

    await bot.send_message(chat_id=seller_chat_id,text=text_seller)
    await bot.send_message(chat_id=buyer_chat_id,text=text_buyer,reply_markup=keyboard)









            
