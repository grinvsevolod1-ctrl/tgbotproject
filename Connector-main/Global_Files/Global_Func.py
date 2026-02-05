import asyncio
from Global_Files.Bot_Instance import bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery, Message

async def delete_message_later(chat_id: int, message_id: int, delay: int):
    """Function to delete a message after a specified delay."""
    
    await asyncio.sleep(delay)  
    await bot.delete_message(chat_id=chat_id, message_id=message_id)

async def delete_fast(message: Message,delay):
    await asyncio.sleep(delay)
    await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)

async def unpin_fast(message: Message, delay):
    await asyncio.sleep(delay)
    await bot.unpin_chat_message(chat_id=message.chat.id,message_id=message.message_id)

def return_string(age,documents,platform,accountActualCount,phoneModel,
                  timePerDay,taboo,moveSocial,languageLevel,percent,
                  price,id,additional,actual=True):
    actualWord = ''
    if actual:
        actualWord = 'Доступна'
    else:
        actualWord = 'Не доступна'
    cap = f"""#{id}
    
    
Возраст: {age}
Документы: {documents}

Платформа: {platform}
Аккаунты: {accountActualCount}

Модель смартфона: {phoneModel}
Готова уделять в день: {timePerDay}

Табу на контент: {taboo}
Продвижение через соцсети: {moveSocial}

Английский: {languageLevel}
Желаемый процент: {percent}%

Дополнительная ифнормация: {additional}

Статус: {actualWord}

Цена: {price}$
"""
    return cap


def btn(text,call: str) -> InlineKeyboardButton:
    
    if call.startswith('http'):
        board = InlineKeyboardButton(text=text,url=call)
        return board
    else:
        board = InlineKeyboardButton(text=text,callback_data=call)
        return board


async def create_handler(chat_id,callback,text):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [btn('Отмена',f'clear{callback}')]
    ])
    mess = await bot.send_message(chat_id=chat_id,text=text,reply_markup=keyboard)
    return mess.message_id




def return_string_order(model_id,date_open,date_close,who):
 
    result = f"""
Лот - #{model_id}
Контрагент - #{who}
Дата открытия - {date_open}
Дата закрытия - {date_close}
"""
    return result