from Global_Files.GetConnectionWithDB import get_connection_async


async def add_room_queue(model_id, buyer_chat_id, seller_chat_id):
    connection = None
    try:
        connection = await get_connection_async('stock')
        max_queue_id_request = "SELECT COALESCE(MAX(queue_id), 0) + 1 FROM queue"
        max_id = await connection.fetchval(max_queue_id_request)

        insert_request = """
        INSERT INTO queue (model_id, buyer_chat_id, seller_chat_id, queue_id)
        VALUES ($1, $2, $3, $4)
        """
        await connection.execute(insert_request, model_id, buyer_chat_id, seller_chat_id, max_id)

        print(f"Successfully added room to queue with queue_id {max_id}.")

    except Exception as _ex:
        print(f'Error inserting data in queue - {_ex}')

    finally:
        if connection:
            await connection.close()


async def remove_from_queue(queue_id):
    try:
        connection = await get_connection_async('stock')
        request = "DELETE FROM queue WHERE queue_id = $1"
        await connection.execute(request,queue_id)
    except Exception as _ex:
        print(f'Error removing pair from queue - {_ex}')
    finally: await connection.close()


async def check_queue_empty():
    try:
        connection = await get_connection_async('stock')
        queue_exists_request = "SELECT EXISTS (SELECT 1 FROM queue)"
        queue_exists = await connection.fetchval(queue_exists_request)
        if queue_exists:
            max_queue_id_request = "SELECT COALESCE(MIN(queue_id), 0) FROM queue"
            first_in_queue_id = await connection.fetchval(max_queue_id_request)
            if first_in_queue_id > 0:
                users_data_request = """
                    SELECT model_id, seller_chat_id, buyer_chat_id, queue_id
                    FROM queue
                    WHERE queue_id = $1
                """
                users_data = await connection.fetchrow(users_data_request, first_in_queue_id)
                return users_data
        else:
            return None
    except Exception as _ex:
        print(f'Error checking queue_data - {_ex}')
        return None
    finally:await connection.close()
