from Global_Files.GetConnectionWithDB import get_connection

async def get_balance(user_name, operation, amount:int=None, key_value='user_name'):
    
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                if operation == 'check':
                    cursor.execute(
                    f"""SELECT balance FROM users WHERE {key_value} = %s""",(user_name,)
                    )
                    amount_db = cursor.fetchone()[0]
                    print(f'OPERATION CHECK : BALANCE - {amount_db}')
                    return amount_db 
                
                elif operation == 'add':
                    cursor.execute(
                    f"UPDATE users SET balance = balance + %s WHERE {key_value} = %s", (amount, user_name)
                    )
                    # amount_db = cursor.fetchone()[0]
                    # print(f'OPERATION ADD : BALANCE - {amount_db}')
                    print('gOOD')
                elif operation == 'remove':
                    cursor.execute(
                        f"SELECT balance FROM users WHERE {key_value} = %s",(user_name,)
                    )
                    amount_db = int(cursor.fetchone()[0])
                    if amount_db < amount:
                        print('YOUR BALANCE HAS NO SUCH FUNDS')
                        return False
                    else:
                        cursor.execute(
                            f"UPDATE users SET balance = balance - %s WHERE {key_value} = %s", (amount, user_name)
                        )
                        # amount_db = cursor.fetchone()[0]
                        print(f'OPERATION REMOVE : BALANCE - {amount_db}')
                        return True
                else:
                    print('UNKNOW TYPE OF OPERRTION')
                
                # bal = cursor.fetchone()[0]
                # if bal:
                #     print(f'BALANCE OF USER {user_name} - {bal}')
        except Exception as _ex:
            print(f'ERROR WITH BALANCE OPERATION  - {_ex}')
        finally:
            connection.close()




async def user_waller_operations(user_name: str, operation: str, user_wallet: str = None):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                if operation == 'check':
                    cursor.execute(
                        """SELECT user_wallet,chat_id FROM users WHERE user_name = %s""", (user_name,)
                    )
                    result = cursor.fetchone()
                    print(result)
                    if result:
                        wallet,chat_id = result
                        return wallet,chat_id
                    else:
                        print('NONE ALL')

                elif operation == 'insert':
                    cursor.execute(
                        """INSERT INTO users (user_wallet, user_name) VALUES (%s, %s)""", (user_wallet, user_name)
                    )
                    print('INSERT WALLET SUCCESS')
                    return True  # Indicate success

                elif operation == 'update':
                    cursor.execute(
                        """UPDATE users SET user_wallet = %s WHERE user_name = %s""", (user_wallet, user_name)
                    )
                    print('UPDATE SUCCESSFUL')
                    return True  # Indicate success

        except Exception as _ex:
            print(f'ERROR GETTING WALLET - {_ex}')
        finally:
            connection.close() 

async def get_user_data(by:str,user_name=None,chat_id=None):
    connection = get_connection('main')
    if connection:
        try:
            with connection.cursor() as cursor:
                if by == 'name':
                    cursor.execute(
                        """SELECT chat_id FROM users WHERE user_name = %s""", (user_name,)
                    )
                    result = cursor.fetchone()[0]
                    if result:
                        return result
                    else:
                        print('NONE USERS')
                        return None
                elif by == "chat":
                    cursor.execute(
                        """SELECT user_name FROM users WHERE chat_id = %s""", (chat_id,)
                    )
                    result = cursor.fetchone()[0]
                    if result:
                        return result
                    else:
                        print('NONE USERS')
                        return None
        except Exception as _ex:
            print(f'ERROR GETTING WALLET - {_ex}')
        finally:
            connection.close() 
