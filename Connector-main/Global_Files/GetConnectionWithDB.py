import psycopg2
from Global_Files.config import host, user, password, dbname, port, dbnamedialog, dbnamem, dbnameorder, dbbalance, dbtrans, dbstock
import asyncpg


def connection_type(letter):
    database_mapping = {
        'main': dbname,
        'model': dbnamem,
        'dialog': dbnamedialog,
        'order': dbnameorder,
        'bal': dbbalance,
        'trans': dbtrans,
        'stock':dbstock
    }
    databaseName = database_mapping.get(letter)
    if databaseName is None:
        print('WRONG ARGUMENT')
    return databaseName

def get_connection(letter):
    uid = connection_type(letter=letter)
    try:
        connection = psycopg2.connect(
            host = host,
            user = user,
            password = password,
            database = uid,
            port = port 
        )
        connection.autocommit = True
        return connection
    except Exception as _ex:
        print(f'Eror with {uid} {_ex}')
        return None
    




async def get_connection_async(letter):
    uid = connection_type(letter=letter)
    try:
        connection = await asyncpg.connect(
            host = host,
            user = user,
            password = password,
            database = uid,
            port = port 
        )
        
        return connection
    except Exception as _ex:
        print(f'Eror with {uid} {_ex}')
        return None