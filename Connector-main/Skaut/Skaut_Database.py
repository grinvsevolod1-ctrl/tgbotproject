from Global_Files.GetConnectionWithDB import get_connection, get_connection_async
from Database_Users.Request_Main_Database import get_ids_models
from Order.OldOrder.Order_Db_Requests import get_data_from_order
from Database_Users.Request_Main_Database import get_orders_ids


async def get_all_models_from_db(database_type: str, user_name: str):
    if database_type == 'main':
        from_db = 'models_posts'
    elif database_type == 'draw':
        from_db = 'models_draw_list'
    else:
        print(f'ERROR: Invalid database_type {database_type}')
        return None 
     
    connection = get_connection('model')
    if connection:
        model_ids = await get_ids_models(user_name)
        result = []
        try:
            with connection.cursor() as cursor:
                for id in model_ids:
                    cursor.execute(
                        f"""SELECT age, documents, platform, account, phone, time, taboo, social, 
                        language, percent, price, model_id, photos, actual, additional
                        FROM {from_db} 
                        WHERE model_id = %s""", (id,)
                    )
                    data = cursor.fetchone()
                    if data:
                        result.append(data)
            
                return result
                
        except Exception as _ex:
            print(f'Error getting all posts from {from_db} - {_ex}')
       
        finally:
            connection.close()  
           

async def get_order_list(user_name, which):
    order_ids = await get_orders_ids(user_name=user_name)
    if order_ids:
        order_list_view = []
        for id in order_ids:
            order_data = await get_data_from_order(order_id=id)
            if order_data:
                print(order_data)
                if which == 'open':
                    if order_data['order_status']:
                        order_list_view.append(order_data)
                else:
                    if order_data['order_status'] == False and order_data['order_finished'] == True:
                        order_list_view.append(order_data)
        return order_list_view
        

async def remove_model_row(model_id):
    try:
        connection = await get_connection_async('model')
        request = "DELETE FROM models_draw_list WHERE model_id = $1"
        await connection.execute(request,model_id)
        print('success')
    except Exception as _ex:
        print(f'ERROR DELETING MODEL FROM DATABASE - {_ex}')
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