from aiogram import Router
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery, InputMediaPhoto
from Global_Files.Bot_Instance import bot
from Global_Files.GetConnectionWithDB import get_connection, get_connection_async
from Global_Files.config import id_of_post_channel
from aiogram.types.input_file import FSInputFile
from Skaut.Skaut_Keyboards import skaut_first_menu_tapped, show_user_lots, clear_lots_from_chat, choose_lots, support_menu, support_faq, support_moderator, deals_menu
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from Dialog.DialogueDb_requests import get_data_from_dialogue
from Anketa.Database_Files.Anket_User_Own_DB import merge_data_from_draw_to_main
from Skaut.Skaut_Database import get_all_models_from_db, get_order_list, remove_model_row, get_model_first_photo
from Anketa.Database_Files.Anket_User_Own_DB import get_data_from_draw
from Global_Files.Global_Func import return_string, return_string_order, delete_message_later
from Order.OldOrder.Order_Db_Requests import get_data_from_order
from Database_Users.Request_Main_Database import get_orders_ids, found_models_skaut
import asyncio

dp_skaut = Router()

class Moderator(StatesGroup):
    message = State()
    send = State()
    chat_id = State()
    mess_id = State()
    bot_mess_id = State()
    model_id = State()
    owner = ()


class DeleteMessages(StatesGroup):
    mess_list = State()

@dp_skaut.callback_query(lambda c:c.data == 'user_support')
async def clear_all_caller(callback: CallbackQuery):
    await support_menu(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_skaut.callback_query(lambda c:c.data == 'support_faq')
async def clear_all_caller(callback: CallbackQuery):
    await support_faq(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_skaut.callback_query(lambda c:c.data == 'support_moderator')
async def clear_all_caller(callback: CallbackQuery):
    await support_moderator(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_skaut.callback_query(lambda c:c.data == 'user_deals')
async def clear_all_caller(callback: CallbackQuery):
    await deals_menu(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_skaut.callback_query(lambda c:c.data == 'clear_all')
async def clear_all_caller(callback: CallbackQuery):
    await clear_lots_from_chat(callback.from_user.username,chat_id=callback.message.chat.id,id=callback.message.message_id)

@dp_skaut.callback_query(lambda c: c.data == 'user_lots')
async def skaut_parser(callback: CallbackQuery):
    await choose_lots(chat_id=callback.message.chat.id,message_id=callback.message.message_id)

@dp_skaut.callback_query(lambda c: c.data.startswith('show_lots_'))
async def skaut_parser(callback: CallbackQuery):
    type_db = callback.data.replace('show_lots_','')
    
    await show_user_lots(user_name=callback.from_user.username,base_type=type_db,chat_id=callback.message.chat.id)
@dp_skaut.callback_query(lambda c: c.data == 'skaut')
async def skaut_parser(callback: CallbackQuery):
    await skaut_first_menu_tapped(callback=callback)

@dp_skaut.callback_query(lambda c: c.data.startswith('aprove'))
async def aprove_post_from_skaut(callback: CallbackQuery):
    data = callback.data.split('|')
    print(f'BOTH IDS - {data}')
    model_id_draw = int(data[0].replace('aprove',''))
    model_id = int(data[1].replace('id_main',''))
    await merge_data_from_draw_to_main(model_id=model_id_draw)
    
    await wait_for(model_id=model_id,model_draw = model_id_draw)
    await callback.answer('Отправлено')
    await bot.edit_message_text(text='Пост был одобрен',chat_id=callback.message.chat.id,message_id=callback.message.message_id)

async def wait_for(model_id,model_draw):
    print('Came here')
    connection = get_connection('model')
    if connection:
        seller_user_name = ''
        seller_chat_id = ''
        try:
            with connection.cursor() as cursor:

                cursor.execute(
                    """SELECT age, documents, platform, account, phone, time, taboo, social, language, percent, price, photos, owner , owner_chat_id, additional 
                    FROM models_posts WHERE model_id = %s""", (model_id,)
                )
                result = cursor.fetchone()
                
                if result:
                    age, documents, platform, accountActualCount, phoneModel, timePerDay, taboo, \
                    moveSocial, languageLevel, percent, price, photos, owner, owner_chat_id, additional = result
                    seller_user_name = owner
                    seller_chat_id = owner_chat_id

                    caption_text = return_string( age, documents, platform, accountActualCount, phoneModel,
                                                  timePerDay,taboo, moveSocial, languageLevel, percent, price, model_id,additional=additional)
                    media_group = []
                    
                    if photos:
                        for i, photo in enumerate(photos):
                                media_group.append(InputMediaPhoto(media=FSInputFile(photo),caption=caption_text if len(media_group) == 0 else None))
                    if media_group:
                        messages = await bot.send_media_group(chat_id=id_of_post_channel, media=media_group)
                        keyboard = InlineKeyboardMarkup(inline_keyboard=[
                            [InlineKeyboardButton(text='Уточнить актуальность', callback_data=f'actual{model_id}')],
                            [InlineKeyboardButton(text='Связаться со скаутом',callback_data=f'start_dialogue{model_id}')]
                        
                        ])
                        text = f'Модель #{model_id}'
                        await bot.send_message(chat_id=id_of_post_channel,text=text,reply_markup=keyboard)

                        mess_id = messages[0].message_id
                        cursor.execute(
                            """UPDATE models_posts SET post_id = %s WHERE model_id = %s AND owner = %s""",
                            (mess_id,model_id,seller_user_name)
                        )
                        keyboard = InlineKeyboardMarkup(inline_keyboard=[
                            [InlineKeyboardButton(text='Меню скаута', callback_data='skaut')],
                           
                        
                        ])
                        mess_del = await bot.send_message(chat_id=seller_chat_id, text=f'Ваша заявка под номером #{model_id} была одобрена и опубликована в каталоге!',reply_markup=keyboard)
                        asyncio.create_task(delete_message_later(mess_del.chat.id,mess_del.message_id,delay=7200))
                        await remove_model_row(model_draw)
                else:
                    print(f"No data found for model_id: {model_id}")

        except Exception as e:
            print(f"Error occurred: {e}")
        finally:
            connection.close()
        
@dp_skaut.callback_query(lambda c:c.data.startswith('reject'))
async def aprove_post_from_skaut(callback: CallbackQuery,state: FSMContext):
    data = callback.data.split('|')
    model_id_draw = data[0].replace('reject','')
    model_id = data[1].replace('id_main','')
    await state.update_data(model_id = model_id_draw)
    connection = get_connection('model')
    owner = ''
    chat_id = ''
    response = 'Укажите причину отказа'
    print(f'model_fraw - {model_id_draw}')
    print(f'model_main - {model_id}')
    bot_mess_id = await bot.send_message(chat_id=callback.message.chat.id,text=response)
    if connection:
        try:
            with connection.cursor() as cursor:
                print('PRINT1')
                cursor.execute("""SELECT owner FROM models_draw_list WHERE model_id = %s""",(model_id_draw,))
                print('PRINT2')
                owner = cursor.fetchone()[0]
                print('PRINT3')
                await state.update_data(model_id = model_id_draw, owner = owner)
                print('PRINT4')
            connectionMain = get_connection('main')
            if connectionMain:
                try:
                    with connectionMain.cursor() as cursorMain:
                        print('PRINT5')
                        cursorMain.execute("""SELECT chat_id FROM users WHERE user_name = %s""",(owner,))
                        print('PRINT6')
                        chat_id = cursorMain.fetchone()[0]
                        print('PRINT7')
                        await state.update_data(chat_id = chat_id)
                        print('PRINT8')
                        await state.update_data(mess_id = callback.message.message_id)
                        print('PRINT9')
                        await state.update_data(bot_mess_id = bot_mess_id.message_id)
                        print('PRINT10')
                        await state.set_state(Moderator.message)
                except Exception as _exM:
                    print(f'ERROR MAIN - {_exM}')
                finally:
                    connectionMain.close()
        except Exception as _ex:
            print(f'ERROR MODELS - {_ex}')
        finally:
            connection.close()

@dp_skaut.message(Moderator.message)
async def choose_reason(message: Message, state: FSMContext):
    await state.update_data(message = message.text)
    await state.set_state(Moderator.send)
    data = await state.get_data()
    chat_id = data.get('chat_id')
    mess_id = data.get('mess_id')
    bot_mess_id = int(data.get('bot_mess_id'))
    model_id = data.get('model_id')
    owner = data.get('owner')
    text = data.get('message')
    await bot.edit_message_text(chat_id=message.chat.id,message_id=mess_id,text=f'Пост был отменен причина:\n"{text}"')
    await bot.delete_messages(chat_id=message.chat.id,message_ids=[bot_mess_id,message.message_id])
    await state.clear()
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text='Заполнить заново',callback_data='load_model_to_databaseYes')],
                    [InlineKeyboardButton(text='Отредактировать',callback_data=f'redact_before_postnety|id{model_id}')],
                    [InlineKeyboardButton(text='Удалить',callback_data='delete_request')]
                ])
    await get_data_from_draw(model_id=model_id,user_name=owner,local='reject',chat_id=chat_id)
    response = f'Ваша заявка на размещение анкеты была отклонена по причине:\n\n"{text}"'
    
    await bot.send_message(chat_id=chat_id,text=response,reply_markup=keyboard)
    # asyncio.create_task(delete_message_later(chat_id=message.chat.id))

@dp_skaut.callback_query(lambda c:c.data=='delete_request')
async def check_is_actual(call_back: CallbackQuery):
    await bot.delete_message(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id)

@dp_skaut.callback_query(lambda c:c.data.startswith('actual'))
async def check_is_actual(call_back: CallbackQuery):
    model_id = call_back.data.replace('actual','')
    data = await found_models_skaut(index=model_id)
    print(data[1],call_back.from_user.id)
    seller_chat_id = data[1]
    if call_back.from_user.id == int(seller_chat_id):
        await call_back.answer(text='Не шали')
    else:
        buyer_chat_id = call_back.from_user.id
                  
        model_data = await get_model_first_photo(model_id=int(model_id))
        photo_path = model_data['photos'][0]
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Да',callback_data=f'yes{buyer_chat_id}|id{model_id}'),
            InlineKeyboardButton(text='Нет',callback_data=f'no{buyer_chat_id}|id{model_id}')]
        ])
        text = f'Вашим лотом #{model_id} интересуется покупатель, подскажите, модель по прежнему актуальна?'
        await bot.send_photo(chat_id=model_data['owner_chat_id'],photo=FSInputFile(path=photo_path),caption=text,reply_markup=keyboard)
        await call_back.answer(text='Запрос отправлен')

@dp_skaut.callback_query(lambda c:c.data.startswith('yes'))
async def actual_yes(call_back: CallbackQuery):
    await bot.delete_message(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id)
    data = call_back.data.split('|')
    buyer_chat_id = data[0].replace('yes', '')
    id = data[1].replace('id','')
 
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='Посмотреть другие анкеты',url='https://t.me/+qyBDA4agC6UxOTgy')]])
    
    response = f'Скаут подтвердил актуальность модели #{id}'
    await bot.send_message(chat_id=buyer_chat_id,text = response,reply_markup=keyboard)
    await update_model_actual(id_request=id,switch='yes')
    await call_back.answer(text='Отправлено')
    
@dp_skaut.callback_query(lambda c:c.data.startswith('no'))
async def actual_no(call_back: CallbackQuery):
    await bot.delete_message(chat_id=call_back.message.chat.id,message_id=call_back.message.message_id)
    data = call_back.data.split('|')
    buyer_chat_id = data[0].replace('no', '')
    id = data[1].replace('id','')
 
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='Посмотреть другие анкеты',url='https://t.me/+qyBDA4agC6UxOTgy')]])
    response = f'Модель больше не актуальна(( #{id}'
    await bot.send_message(chat_id=buyer_chat_id,text = response,reply_markup=keyboard)
    await update_model_actual(id_request=id,switch='no')
    await call_back.answer(text='Отправлено')
    
@dp_skaut.callback_query(lambda c:c.data.startswith('change_actual'))
async def change_actual(callback: CallbackQuery):
    data = callback.data.split('|')
    model_id = data[0].replace('change_actual','')
    switch = data[1].replace('switch','')
    id = data[2].replace('mess','')
    some = ''
    await update_model_actual(id_request=model_id,switch=switch,needPost=True,chat_id=callback.message.chat.id,message_id=id)
    if switch == 'yes':
        some = 'no'
    elif switch == 'no':
        some = 'yes'
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
          [InlineKeyboardButton(text='Изменить Актуальность',callback_data=f'change_actual{model_id}|switch{some}|mess{id}')]
     ])
    text = 'Выберите:'
    await bot.edit_message_text(text=text,chat_id=callback.message.chat.id,message_id=callback.message.message_id,reply_markup=keyboard)
    await callback.answer(text='Актуальность изменена')

async def update_model_actual(id_request,switch,needPost=None,chat_id=None,message_id=None):
    actual = False
    if switch == 'no':
        actual = False
    elif switch == 'yes':
        actual = True
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                print('PRINT1')
                cursor.execute(
                    """SELECT actual FROM models_posts WHERE model_id = %s""",(id_request,) 
                )
                print('PRINT2')
                status = cursor.fetchone()[0]
                if status == True:
                    print('PRINT3')
                else:
                   print('PRINT4')
                cursor.execute(
                        """UPDATE models_posts SET actual = %s WHERE model_id = %s""",(actual,id_request)
                    )
                print('PRINT5')
                try:
                    await get_data_if_need(id=id_request,status=actual,needPost=needPost,chat_id=chat_id,message_id=message_id)
                except Exception as _ex:
                    print(f'ERROR CALLIMG NUMBER - {_ex}')
                print('PRINT6')
        except Exception as _ex:
            print(f'ERROR WHILE SETTING ACTUAL - {_ex}')
        finally:
            connection.close()

async def get_data_if_need(id,status,needPost=None,chat_id=None,message_id=None):
    ('PRINT5.0.1')
    connection = get_connection('model')
    if connection:
        try:
            with connection.cursor() as cursor:
                ('PRINT5.0')
                cursor.execute(
                    """SELECT post_id,age,documents,platform,account,phone,time,taboo,social,language,percent,price,additional FROM models_posts WHERE model_id = %s""",(id,)
                )
                ('PRINT5.1')
                data = cursor.fetchone()
                if data:
                    post_id, age, documents, platform, account, phone, time, taboo, social, language, percent, price, additional = data
                    ('PRINT5.2')
                    response = return_string(
                        age, documents, platform, account, phone, time,
                        taboo, social, language, percent, price, id,additional,status
                    )
                    ('PRINT5.3')
                    if needPost:
                        await bot.edit_message_caption(chat_id=chat_id,message_id=message_id,caption=response)
                        ('PRINT5.4')
                    await bot.edit_message_caption(chat_id=id_of_post_channel, message_id=post_id, caption=response)
                    ('PRINT5.5')
                else:
                    print('MODEL IS NOT ACTUAL SO PASS')

        except Exception as _ex:
            print(f'ERROR WHILE SETTING ACTUAL TO YES - {_ex}')
        finally:
            connection.closed()

async def get_order_room(order_id):
    try:
        db = await get_connection_async('stock')
        rq = "SELECT chat_seller, chat_buyer, chat_id FROM chat_stock WHERE order_id = $1"
        data = await db.fetchrow(rq,order_id)
        if data:
            return data
        else: return None
    except Exception as _ex:
        print(f'Error finding room of order - {_ex}')
    finally: await db.close()

@dp_skaut.callback_query(lambda c:c.data.startswith('deals'))
async def deals_call_back(callback: CallbackQuery, state: FSMContext):
    which = callback.data.replace('deals_','')
    orders = await get_order_list(user_name=callback.from_user.username, which=which)
    if orders:
        message_ids_array = []
        for order in orders:
            order_room_id = await get_order_room(order_id=order['order_id'])
            if which == "open":
                
                if order['seller_user_name'] == callback.from_user.username:
                    link = await bot.create_chat_invite_link(chat_id=order_room_id['chat_seller'])
                    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Диалог ордера',url=link.invite_link)]])           
                    text = return_string_order(order['model_id'],order['date_open'],order['date_close'],order['buyer_fake_name'])
                    message_del = await bot.send_message(chat_id=callback.message.chat.id,text=text, reply_markup=keyboard)
                    message_ids_array.append(message_del.message_id)
                    print('2')
                else:
                    link = await bot.create_chat_invite_link(chat_id=order_room_id['chat_buyer'])
                    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Диалог ордера',url=link.invite_link)]])  
                    text = return_string_order(order['model_id'],order['date_open'],order['date_close'],order['seller_fake_name'])
                    print('1')
                    message_del = await bot.send_message(chat_id=callback.message.chat.id,text=text, reply_markup=keyboard)
                    message_ids_array.append(message_del.message_id)
            else:

                if order['seller_user_name'] == callback.from_user.username:            
                    text = return_string_order(order['model_id'],order['date_open'],order['date_close'],order['buyer_fake_name'])
                    message_del = await bot.send_message(chat_id=callback.message.chat.id,text=text)
                    message_ids_array.append(message_del.message_id)
                    print('2')
                else:
                    text = return_string_order(order['model_id'],order['date_open'],order['date_close'],order['seller_fake_name'])
                    print('1')
                    message_del = await bot.send_message(chat_id=callback.message.chat.id,text=text)
                    message_ids_array.append(message_del.message_id)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Очистить',callback_data='trash_orders')]])
        await state.update_data(mess_list = message_ids_array)
        await bot.send_message(chat_id=callback.message.chat.id,text='Нажмите чтобы скрыть информацию ордеров',reply_markup=keyboard)
    else:
        if which == 'open':
            mess = await callback.message.answer(text='У вас нет открытых ордеров')
            asyncio.create_task(delete_message_later(chat_id=callback.message.chat.id,message_id=mess.message_id,delay=7))
        else:
            mess = await callback.message.answer(text='У вас нет закрытых ордеров')
            asyncio.create_task(delete_message_later(chat_id=callback.message.chat.id,message_id=mess.message_id,delay=7))

@dp_skaut.callback_query(lambda c:c.data == 'trash_orders')
async def trash_orders_caller(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    ids = data.get('mess_list')
    print(ids)
    await bot.delete_message(chat_id=callback.message.chat.id,message_id=callback.message.message_id)
    await bot.delete_messages(chat_id=callback.message.chat.id,message_ids=ids)

   

