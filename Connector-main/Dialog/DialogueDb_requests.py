from Global_Files.GetConnectionWithDB import get_connection, get_connection_async
from Database_Users.Request_Main_Database import found_models_skaut, get_data_by_username

async def get_data_from_dialogue(by: str, dialogue_id=None, model_id=None, user_name=None, buyer_chat_id=None):
   
    connection = get_connection('dialog')
    if connection:
        try:
            with connection.cursor() as cursor:
                if by == 'id':
                    print('id')
                    cursor.execute(
                        """SELECT model_id, seller_user_name, seller_chat_id, buyer_user_name, buyer_chat_id, fake_name_buyer, fake_name_seller 
                           FROM dialogue WHERE dialogue_id = %s""",
                        (dialogue_id,)
                    )
                    data = cursor.fetchone()
                    if data:
                        print('here1')
                        print(data)
                        model_id, seller_name, seller_chat_id, buyer_name, buyer_chat_id, fake_name_buyer, fake_name_seller = data
                        return model_id, seller_name, seller_chat_id, buyer_name, buyer_chat_id, fake_name_buyer, fake_name_seller 
                    
                    else:
                        print('EMPTY')
                        return None
                
                        
                elif by == 'user':
                    print('user')
                    cursor.execute(
                        """SELECT seller_user_name, seller_chat_id,buyer_chat_id,dialogue_id, fake_name_buyer, fake_name_seller  
                           FROM dialogue WHERE model_id = %s AND buyer_user_name = %s""",  
                        (model_id, user_name)
                    )
                    data = cursor.fetchone()
                    if data:
                        print('here2')
                        print(data)
                        seller_name, seller_chat_id, buyer_chat_id_user,dialogue_id_db,fake_name_buyer, fake_name_seller  = data
                        return seller_name,seller_chat_id,buyer_chat_id_user,dialogue_id_db,fake_name_buyer, fake_name_seller 
                    else:
                        print('here3')
                        print(data)
                        seller_data = await found_models_skaut(index=model_id)
                        seller_name = seller_data[0]
                        seller_chat_id = seller_data[1]
                        seller_fake_name = seller_data[2]
                        data_buyer = await get_data_by_username(user_name=user_name)
                        buyer_fake_name = data_buyer[1]
                        dialogue_id = await create_dialogue(model_id=model_id,name_seller=seller_name,chat_seller=seller_chat_id,name_buyer=user_name,chat_buyer=buyer_chat_id,
                                                            fake_name_buyer=buyer_fake_name,fake_name_seller=seller_fake_name)

                        return seller_name, seller_chat_id, user_name, dialogue_id, buyer_fake_name
                        
                else:
                    print(f"Unknown parameter: {by}")
                    return None
        except Exception as ex:
            print(f'ERROR GETTING DIALOG DATA - {ex}')
        finally:
            connection.close()  

async def create_dialogue(model_id, name_seller, chat_seller,name_buyer,chat_buyer,fake_name_buyer,fake_name_seller):

    connection = get_connection('dialog')  
    if connection:
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT COALESCE(MAX(dialogue_id), 0) FROM dialogue"""
                )
                max_dialogue_id = cursor.fetchone()[0]
                print(max_dialogue_id)
                if max_dialogue_id:
                    cursor.execute(
                        """INSERT INTO dialogue (dialogue_id,model_id,seller_chat_id,seller_user_name,buyer_chat_id,buyer_user_name,fake_name_buyer,fake_name_seller) 
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING dialogue_id""",
                        (max_dialogue_id+1,model_id,chat_seller,name_seller,chat_buyer,name_buyer, fake_name_buyer, fake_name_seller)     
                    )
                    dialogue_id = cursor.fetchone()[0]
                    print('DATA TO DIALOG SUCCESSFULLY INSERTED')

                    return dialogue_id
                else:
                    dialogue_id = 1
                    cursor.execute(
                        """INSERT INTO dialogue (dialogue_id,model_id,seller_chat_id,seller_user_name,buyer_chat_id,buyer_user_name, fake_name_buyer, fake_name_seller)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s) """,
                        (dialogue_id,model_id, chat_seller, name_seller, chat_buyer, name_buyer, fake_name_buyer, fake_name_seller)     
                    )
                    print('DATA TO DIALOG SUCCESSFULLY INSERTED NO DATA WAS')

                    return dialogue_id
        except Exception as _ex:
            print(f'ERROR WHILE MAKING DIALOGUE1 - {_ex}')
        finally:
            connection.close()





async def create_dialogue_new(model_id, name_seller, chat_seller, name_buyer, chat_buyer, fake_name_buyer, fake_name_seller):
    try:
        connection = get_connection_async('dialogue')
        max_dialogue_id = await connection.fetchval("SELECT COALESCE(MAX(dialogue_id), 0) FROM dialogue")
        new_dialogue_id = max_dialogue_id + 1
        dialogue_id = await connection.fetchval(
            """INSERT INTO dialogue (dialogue_id, model_id, seller_chat_id, seller_user_name,
                buyer_chat_id, buyer_user_name, fake_name_buyer, fake_name_seller)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)RETURNING dialogue_id""",
            new_dialogue_id, model_id, chat_seller, name_seller,
            chat_buyer, name_buyer, fake_name_buyer, fake_name_seller)
        print('DATA TO DIALOG SUCCESSFULLY INSERTED')
        return dialogue_id
    except Exception as _ex:
        print(f'ERROR WHILE MAKING DIALOGUE: {_ex}')
        return None
    finally:
        await connection.close()

