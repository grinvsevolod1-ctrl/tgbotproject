import requests
from Transactions.Transactions_Database import check_hash, check_hash_exists
from aiogram.types import Message
from datetime import datetime
from Account.Balance_Database import get_balance
from Admin.Json.JsonAdmin import get_value_days


async def requestInTron(hash,user_name,chat_id,adressKey,need:bool=False) -> int:
    print('Called')
    state = await check_hash(hash)
    print(state)
    url = f'https://apilist.tronscanapi.com/api/transaction-info?hash={hash}'
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if not data:
                return 105
            
            amount_str = int(data["trc20TransferInfo"][0]["amount_str"]) /1000000
            to_address = data["trc20TransferInfo"][0]["to_address"]

            if adressKey == to_address:
                if state == True:
                    return 107
                else:
                    if need == False:
                        current_date = datetime.datetime.now().strftime("%d%m%Y_%H%M")
                        await check_hash_exists(hash_id=hash,user_name=user_name,chat_id=chat_id,date=current_date,amount=amount_str)
                        await get_balance(user_name=user_name,operation='add',amount=amount_str)
                        return 101
                    else:
                        if amount_str >= get_value_days('One') and amount_str < get_value_days('Three'):
                            return 114
                        elif amount_str >= get_value_days('Three') and amount_str < get_value_days('Six'):
                            return 115
                        elif amount_str >= get_value_days('Six'):
                            return 116
                        else:
                            return 117
            else:
                return 106
        else:
            print(f"Error: {response.status_code}")
            return 110
    except Exception as e:
        print(f"An error occurred: {e}")
        return 111



async def errors_switch(result) -> str:
    error_messages = {
        101: 'Успешное пополнение проверьте баланс',
        105: 'Неправильный хэш (hash)',
        106: 'Неверный адрес кошелька',
        107: 'Проходка по данному хэшу уже была куплена',
        110: 'Ошибка на сервере, попробуйте позже',
        111: 'Ошибка на сервере, попробуйте позже',
        114: 'Успешная оплата подписки на месяц',
        115: 'Успешная оплата подписки на 3 месяца',
        116: 'Успешная оплата подписки на 6 месяцев',
        117: 'Сумма меньше нужно'
        }
    return error_messages.get(result, '')