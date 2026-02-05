from Global_Files.GetConnectionWithDB import get_connection


async def transaction_get_data(trans_id):
    connection = get_connection('trans')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT trans_type, amount, user_name, moder_user_name, photo_path, trans_date WHERE trans_id = %s""",(trans_id,)
                )
                data = cursor.fetchone()
                if data:
                    return data
                else:
                    print('No data about transaction')
        except Exception as _ex:
            print(f'Error getting transaction data by id - {_ex}')
        finally:
            connection.close()

async def transaction_insert_data(trans_type, amount, date, user_name, moder_name=None, photo_path=None):
    connection = get_connection('trans')
    if connection:
        try:
            with connection.cursor() as cursor:

                cursor.execute("""SELECT MAX(trans_id) FROM trans_users""")
                max_id = cursor.fetchone()[0]

                if max_id:
                    max_id += 1
                else:
                    max_id = 1
                if trans_type == 'Пополнение':
                    cursor.execute(
                        """INSERT INTO trans_users (trans_id,trans_type, amount, user_name, trans_date) 
                           VALUES (%s, %s, %s, %s, %s)""",
                        (max_id,trans_type, amount, user_name, date)
                    )
                    print(f'Max id add - {max_id}')
                    return max_id
                elif trans_type == 'Снятие':
                    print('HERE WE GET')
                    cursor.execute(
                        """INSERT INTO trans_users (trans_id,trans_type, amount, user_name, trans_date) 
                           VALUES (%s,%s, %s, %s, %s)""",
                        (max_id,trans_type, amount, user_name, date)
                    )
                    print(f'Max id witdraw - {max_id}')
                    return max_id
        except Exception as _ex:
            print(f'Error managing transaction data - {_ex}')
        finally:
            connection.close()

async def transaction_update_data(trans_id,moder_user_name,photo_path,):

    connection = get_connection('trans')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """UPDATE trans_users SET moder_user_name = %s, photo_path = %s WHERE trans_id = %s""",(moder_user_name,photo_path,trans_id)
                )
           
        except Exception as _ex:
            print(f'Error updating transaction data by id - {_ex}')
        finally:
            connection.close()

async def check_hash(hash_id):
    connection = get_connection('trans')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT hash_id FROM hashes WHERE hash_id = %s", (hash_id,)
                )
                hash_id = cursor.fetchone()
                if hash_id:
                    print("Hash ID exists:", hash_id)
                    return True
                else:
                    return False
        except Exception as e:
            print("An error occurred:123", e)
            return False
        finally:
            connection.close()

async def check_hash_exists(hash_id,user_name,chat_id,date,amount):
    connection = get_connection('trans')
    if connection:
        try:
            with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO hashes (hash_id, user_name, chat_id, date, amount) VALUES (%s, %s, %s, %s, %s)",
                        (hash_id, user_name, chat_id, date, amount)
                    )
                    print('SUCCESS')
                    await transaction_insert_data(trans_type='Пополнение',amount=amount,date=date,user_name=user_name)
        except Exception as e:
            print("An error occurred:", e)
            return False
        finally:
            await connection.close()


