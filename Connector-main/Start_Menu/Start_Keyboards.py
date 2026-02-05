from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from Global_Files.Bot_Instance import bot
from Skaut.Skaut_Json.JsonUserUploadState import load_state, save_state
from Global_Files.GetConnectionWithDB import get_connection
from Start_Menu.Start_Menu_Database import get_and_remove_username
from Global_Files.config import text_file, post_group_url

async def startMenu(message: Message):
    
    user_name = message.from_user.username
    chat_id = message.chat.id
    user_id = str(message.from_user.id)
    print(f"USER: {user_name}") 
   
    state_data = load_state()
    if user_id not in state_data:
        print('NO SUCH USER IN JSON, ADDING...')
        state_data[user_id] = {"downloaded_photos": 0}
        save_state(state_data)
   
    connection = get_connection(letter='main')
    if connection:
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """SELECT user_id FROM users WHERE user_name = %s""",(user_name,)
                )
                user = cursor.fetchone()
                if user:
                    print('ALREADY WAS')
                    # await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
                    await not_first_time(message)

                    await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
                else:
                    print('NO SUCH USER IN DB')
                    nick_name = get_and_remove_username(file_path=text_file)
                    cursor.execute(
                        """INSERT INTO users (user_name, chat_id,user_id,fake_name) VALUES (%s,%s,%s,%s)""",(user_name, chat_id,user_id,nick_name)
                    )
                    await not_first_time(message)
        except Exception as _ex:
            print(f'ERROR - {_ex}')
        finally:
            connection.close()

async def not_first_time(message: Message,back=None):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Агентство", callback_data="agency")],
            [InlineKeyboardButton(text="Скаут/Маркет", callback_data="menu_anket")],
            [InlineKeyboardButton(text="Модель", callback_data="model")]
    ])

    text = 'SmB — инновационная экосистема, объединяющая интересы агентств, скаутов и моделей'
    if back:
        await message.edit_text(text=text,reply_markup=keyboard)
    else:
        await message.answer(text=text, reply_markup=keyboard)


async def menu_anket(chat_id,message_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Загрузить анкету в базу',callback_data='load_model_to_database')],
        [InlineKeyboardButton(text='Публичный каталог',url=post_group_url)],
        [InlineKeyboardButton(text='Меню скаута',callback_data='skaut')],
        [InlineKeyboardButton(text='Назад',callback_data='back_first_menu')]
    ])
    text = 'SmB - возможность быстро и безопасно предложить свою модель сотням агентств одним нажатием, самостоятельно установив размер вознаграждение'
    await bot.edit_message_text(text=text,chat_id=chat_id,message_id=message_id,reply_markup=keyboard)
    


async def menu_model(chat_id,message_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Модератор',url='https://t.me/soard_scout')],
        [InlineKeyboardButton(text='Назад',callback_data='back_first_menu')]
    ])
    text = 'На данны момент модуль с моделями в разработке по всем вопросам пишите модератору'
    await bot.edit_message_text(text=text,chat_id=chat_id,message_id=message_id,reply_markup=keyboard)
    
    
async def shom_message_catalog(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Каталог',url='https://t.me/+D4az5-yp9G40ODUx')]
    ])
    text = 'Ссылка на каталог'
    await bot.send_message(text=text,chat_id=message.chat.id,reply_markup=keyboard)
    await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)