from Global_Files.GetConnectionWithDB import get_connection,get_connection_async
from Global_Files.Bot_Instance import bot


    
async def found_models_skaut(index):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                print('STARTING...')
                cursor.execute(
                    """SELECT user_name, chat_id, fake_name FROM users WHERE %s = ANY(model_id)""",(index,) 
                )
                print('COMPLETE')
                name_id = cursor.fetchone()
                print('GET DATA')
                if name_id:
                    user_name, chat_id, fake_name = name_id
                    print('DATA RETRIEVED SUCCESSFULLY')
                    return user_name, chat_id, fake_name
                else:
                    print('FAILED')
        except Exception as _ex:
            print(f'ERROR - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')


async def get_data_by_username(user_name):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT chat_id,fake_name FROM users WHERE user_name = %s""",(user_name,)
                )
                data = cursor.fetchone()
                if data:
                    return data
                    print('GET CHAT_ID BY OWNER')
                 
                else:
                    print('ERROR GETTING CHAT_ID')
        except Exception as _ex:
            print(f'ERROR GET OWNER - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')

async def get_data_by_user_id(chat_id):
    print(chat_id)
    try:
        connection = await get_connection_async('main')
        reuqest =  """SELECT user_name, fake_name, chat_id FROM users WHERE chat_id = $1"""
        data = await connection.fetchrow(reuqest,chat_id)
        if data:
            return data
        else:
            print('No data')
            return None    
    except Exception as _ex:
        print(f'ERROR getting data by user_id - {_ex}')
    finally: await connection.close()

async def get_ids_models(user_name):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT model_id FROM users WHERE user_name = %s""",(user_name,)
                )
                data = cursor.fetchone()[0]
                if data:
                     return data
                else:
                    return False
        except Exception as _ex:
            print(f'ERROR GETTING ALL IDS MODELS - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')

async def check_users_order_terms(user_name):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT terms_one, terms_two FROM users WHERE user_name = %s""",(user_name,)
                )
                data = cursor.fetchone()
                print(data)
                if data:
                    terms_one, terms_two = data
                    return terms_one, terms_two
                else:
                    print('ERROR GETTING CHAT_ID')
        except Exception as _ex:
            print(f'ERROR GET OWNER - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')

async def set_status_terms(user_name: str, num: int):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                if num == 0:
                    cursor.execute(
                        """UPDATE users SET terms_one = %s WHERE user_name = %s""", (True, user_name)
                    )
                elif num == 1:
                    cursor.execute(
                        """UPDATE users SET terms_two = %s WHERE user_name = %s""", (True, user_name)
                    )
                else:
                    print('Unknown ARGS')
                    return  # Early return if arguments are not valid

                print(f'Successfully updated terms for {user_name} to {"terms_one" if num == 0 else "terms_two"}')
        
        except Exception as _ex:
            print(f'ERROR SET TERMS - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')




async def get_model_price(model_id):
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT price FROM models_posts WHERE model_id = %s""",(model_id,)
                )
                price = cursor.fetchone()[0]
                if price:
                    print('GET PRICE BY ID')
                    return price
                else:
                    print('ERROR GETTING PRICE')
        except Exception as _ex:
            print(f'ERROR GET PRICE - {_ex}')
        finally:
            connection.close()
            print('CONNECTION CLOSED')


async def insert_model_id(owner,id,type:str):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                if type == 'main':
                    cursor.execute(
                        """UPDATE users SET model_id = array_cat(model_id, ARRAY[%s]) WHERE user_name = %s""",(id,owner)
                    )
                elif type == 'draw':
                    cursor.execute(
                        """UPDATE users SET model_id_draw = array_cat(model_id, ARRAY[%s]) WHERE user_name = %s""",(id,owner)
                    )
        except Exception as _ex:
            print(f'ERROR WHILE ADDING MODEL ID TO OWNER - {_ex}')
        finally:
            connection.close()



async def check_user_banned(user_name):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT user_name FROM banned_users WHERE user_name = %s", (user_name,)
                )
                data = cursor.fetchone()  

                if data is None:
                    return False  
                else:
                    return True   
        except Exception as _ex:
            print(f'ERROR while checking banned status {user_name} - {_ex}')
            return False  
        finally:
            connection.close()

async def check_user_subs(user_name):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT subscription FROM users WHERE user_name = %s", (user_name,)
                )
                data = cursor.fetchone()[0]  
                return data
                  
        except Exception as _ex:
            print(f'ERROR while checking banned status {user_name} - {_ex}')
            return False  
        finally:
            connection.close()


async def ban_user(user_name,chat_id):

    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                data = await check_user_banned(user_name=user_name)
                if data:
                    await bot.send_message(chat_id=chat_id,text='User already banned')
                else:
                    await cursor.execute("""
                        INSERT INTO banned_users (user_name) VALUES (%s)
                    """, (user_name,))
                    await bot.send_message(chat_id=chat_id,text=f'User {user_name} was banned')
        except Exception as _ex:
            print(f'ERROR while checking banned status of {user_name} - {_ex}')
            return False
        finally:
            connection.close()

async def get_orders_ids(user_name):
    try:
        connection = await get_connection_async('main')
        query = """
        SELECT order_id_list
        FROM users
        WHERE user_name = $1
        """
        data = await connection.fetchval(query, str(user_name)) 
        if data:
            print(data)
            return data
        else:
            print('No Users IN DataBase')
            return None
    except Exception as _ex:
        print(f'Error - {_ex}')
        return None
    finally:
        if connection:
            await connection.close()

async def get_all_chat_ids():
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT chat_id FROM users"""
                )
                data = cursor.fetchall()
                if data:
                    print(data)
                    return data
                else:
                    print('No Users IN DataBase')
        except Exception as _ex:
            print(f'Error - {_ex}')
        finally:
            connection.close()

async def insert_order_id_both(order_id, user_name_one, user_name_buyer):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE users
                    SET order_id_list = array_append(order_id_list, %s)
                    WHERE user_id = %s OR user_id = %s
                    """,
                    (order_id, user_name_one, user_name_buyer)
                )
                 
                print(f"Successfully inserted order_id {order_id} for {user_name_one} and {user_name_buyer}")
        except Exception as _ex:
            print(f'FAILED TO INSERT {_ex}')
        finally:
            connection.close()

async def remove_order_id_both(order_id, user_name_one, user_name_two):
    try:
        connection = get_connection('main')
        with connection.cursor() as cursor:
            cursor.execute(
    "UPDATE users SET order_id_list = array_remove(order_id_list, %s) WHERE user_id = %s OR user_id = %s",
    (order_id, user_name_one, user_name_two)
)
        print(f"Successfully inserted order_id {order_id} for {user_name_one} and {user_name_two}")
    except Exception as _ex:
            print(f'FAILED TO INSERT {_ex}')
    finally:
            connection.close()


async def add_chat_to_person(chat_id, user_id_seller, user_id_buyer):
    print(user_id_seller, user_id_buyer)
    try:
        connection = await get_connection_async('main')
        request = """
        UPDATE users
        SET chat_room_ids = COALESCE(chat_room_ids, '{}') || $1
        WHERE user_id = $2 OR user_id = $3
        """
        await connection.execute(request, [chat_id], user_id_seller, user_id_buyer)
        print(f"Chat ID {chat_id} added for users {user_id_seller} or {user_id_buyer}")
    except Exception as _ex:
        print(f'Error updating chat_ids - {_ex}')
    finally:
        if connection:
            await connection.close()

async def remove_chat_person(chat_id, user_id_seller, user_id_buyer):
    try:
        connection = await get_connection_async('main')
        request = """
        UPDATE users
        SET chat_room_ids = array_remove(COALESCE(chat_room_ids, '{}'), $1)
        WHERE user_id = $2 OR user_id = $3
        """
        await connection.execute(request, chat_id, user_id_seller, user_id_buyer)
        print(f"Chat ID {chat_id} removed for users {user_id_seller} or {user_id_buyer}")
    except Exception as _ex:
        print(f'Error updating chat_ids - {_ex}')
    finally:
        if connection:
            await connection.close()

async def get_expiration_count(user_name):
    print(user_name)
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT subscription_expire FROM users WHERE user_name = %s""",(user_name,)
                )
                data = cursor.fetchone()[0]
                if data:
                    print(data)
                    return data
                else:
                    return 0
                    print('No Users IN DataBase')
        except Exception as _ex:
            print(f'Error - {_ex}')
        finally:
            connection.close()