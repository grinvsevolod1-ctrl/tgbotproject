from Global_Files.GetConnectionWithDB import get_connection, get_connection_async
from Global_Files.Bot_Instance import bot
from Account.Balance_Database import get_balance
from Global_Files.Global_Func import delete_message_later
from Global_Files.Bot_Instance import bot
import asyncio

async def get_data_subs(which_value):

    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT {which_value} FROM common_data")

                data = cursor.fetchone()[0]
                return data
        except Exception as _ex:
            print(f'ERROR SUBS - {_ex}')
        finally:
            connection.close()

async def change_value_subs(which_value,new_value):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                if which_value == 'subs_status':
                    cursor.execute(
                        """UPDATE common_data SET subs_status = %s RETURNING subs_status""",(new_value,) 
                    )
                    data = cursor.fetchone()[0]
                    if data:
                        return data
                    else:
                        return False
                else:
                    cursor.execute(f"""UPDATE common_data SET {which_value} = %s""", (new_value,))
             
        except Exception as _ex:
            print(f'ERROR SUBS updating - {_ex}')
        finally:
            connection.close()

async def admins_operations(operation: str, admin_name=None):
    try:
        db = await get_connection_async('main')

        if operation == 'check':
            # Получаем список администраторов
            req = "SELECT admins FROM common_data"
            data = await db.fetchval(req)
            if data:
                print(data)
                return data
            else:
                print("No admins found")
                return []

        elif operation == 'add':
            req_check = "SELECT $1 = ANY(admins) FROM common_data"
            exists = await db.fetchval(req_check, admin_name)

            if not exists:
                req = "UPDATE common_data SET admins = array_append(admins, $1)"
                await db.execute(req, admin_name)
                print(f"Admin {admin_name} added successfully")
            else:
                print(f"Admin {admin_name} already exists")

        elif operation == 'remove':
            # Удаляем администратора
            req_check = "SELECT $1 = ANY(admins) FROM common_data"
            exists = await db.fetchval(req_check, admin_name)

            if exists:
                req = "UPDATE common_data SET admins = array_remove(admins, $1)"
                await db.execute(req, admin_name)
                print(f"Admin {admin_name} removed successfully")
            else:
                print(f"Admin {admin_name} not found")

    except Exception as _ex:
        print(f'Error admin data - {_ex}')
    finally:await db.close()

async def process_subscriptions():
    connection = get_connection('main')  # Replace with your database connection function
    if connection:
        try:
            expired_users = []  # To store chat_ids of users whose subscriptions expired

            with connection.cursor() as cursor:
                # Fetch all users with subscription = true
                cursor.execute("SELECT user_id, chat_id, subscription_expire FROM users WHERE subscription = true")
                users = cursor.fetchall()
                
                for user in users:
                    user_id = user[0]
                    chat_id = user[1]
                    subscription_ex = user[2]
                    
                    # Decrement subscription_ex by 1
                    subscription_ex -= 1
                    
                    if subscription_ex == 0:
                        # Update subscription status and add to expired list
                        cursor.execute(
                            "UPDATE users SET subscription = false, subscription_expire = %s WHERE user_id = %s",
                            (subscription_ex, user_id)
                        )
                        expired_users.append(chat_id)
                    else:
                        # Update subscription_ex for active subscriptions
                        cursor.execute(
                            "UPDATE users SET subscription_expire = %s WHERE user_id = %s",
                            (subscription_ex, user_id)
                        )
                
                # Commit changes to the database
                connection.commit()

            # Notify users whose subscriptions have expired
            for chat_id in expired_users:
                await send_subscription_expired_message(chat_id)

        except Exception as _ex:
            print(f'Error processing subscriptions: {_ex}')
        finally:
            connection.close()

async def send_subscription_expired_message(chat_id):
    print(f"Subscription expired message sent to chat_id: {chat_id}")
    await bot.send_message(chat_id=chat_id,text='Подписка истекла')

async def set_subsription_and_days(days,user_name):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """UPDATE users SET subscription = %s, subscription_expire = %s WHERE user_name = %s""",(True,days,user_name)
                )
        except Exception as _ex:
            print(f'ERROR ADDING DAYS TO DB {_ex}')
        finally:
            connection.close()

async def procced_subs(user_name,amount,chat_id,days):


    result = await get_balance(user_name=user_name,operation='remove',amount=int(amount))
    if result:
        await set_subsription_and_days(days=days,user_name=user_name)
        mess = await bot.send_message(chat_id=chat_id,text='Успешно')
        asyncio.create_task(delete_message_later(chat_id=chat_id,message_id=mess.message_id,delay=10))
        return True
    else:
        mess = await bot.send_message(chat_id=chat_id,text='У вас недостаточно средств')
        return False

async def get_price_subs():
    connection = get_connection('main')
    if connection:
            try:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """SELECT monthone, monththree, monthsix FROM common_data"""
                    )
                    data = cursor.fetchone()
                    if data:
                        one,three,six = data
                        print(data)
                        print(one,three,six)
                        return one,three,six
            except Exception as _ex:
                print(f'ERROR GETTINF PRICE FOR SUBS - {_ex}')
            finally:
                connection.close()