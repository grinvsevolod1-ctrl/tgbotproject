from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, InputMediaPhoto
from Global_Files.Bot_Instance import bot
from Global_Files.config import folder_path,id_of_moderator_channel, post_group_url
import os
from aiogram.types.input_file import FSInputFile
from Global_Files.Global_Func import delete_message_later
from Anketa.Database_Files.Anket_User_Own_DB import get_data_from_draw
from Moderator.Reject_Reasons import Message_Delete
async def ask_before_sending(switch,max_id,message: Message=None,message_id=None,):
    print(f'MODEL ID222222 - {max_id}')

    await get_data_from_draw(model_id=max_id,user_name=message.from_user.username,local='true',chat_id=message.chat.id)
    keyboardReturn = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text='Да все верно',callback_data=f'send_to_moderation{max_id}|localfalse')],
                    [InlineKeyboardButton(text='Нет, отредактировать',callback_data=f'redact_before_postnety|id{max_id}')]
                ])
    response = 'Выберите:'
    if switch == 'send':
        await bot.delete_message(chat_id=message.chat.id,message_id=message.message_id)
        await bot.delete_message(chat_id=message.chat.id,message_id=message_id)
        
        # await bot.send_message(chat_id=message.chat.id,text=response,reply_markup=keyboardReturn)
    elif switch == 'edit':
         await bot.edit_message_text(text=response,chat_id=message.chat.id,message_id=message.message_id,reply_markup=keyboardReturn)



async def send_after_yes(chat_id):
     keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    
                    [InlineKeyboardButton(text='Добавить еще модель',callback_data='load_model_to_database')],
                    [InlineKeyboardButton(text='Публичный каталог',url=post_group_url)],
                    [InlineKeyboardButton(text='Вернуться в меню',callback_data='skaut')]
                ])
     text = 'Ваша заявка рассматривается модератором.\nВ случае одобрения, она будет опубликована\nв течении 5 минут в публичном каталоге.'

     mess = await bot.send_message(text=text,chat_id=chat_id,reply_markup=keyboard)
     return mess





async def change_platfrom(chat_id,message_id,model_id):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='OnlyFans',callback_data=f'redact_before_postonly|id{model_id}')],
        # [InlineKeyboardButton(text='Прочее',callback_data=f'redact_before_postelse|id{model_id}')],
        [InlineKeyboardButton(text='Назад',callback_data=f'redact_before_postnety|id{model_id}')]
    ])
    text = 'Выберите'
    await bot.edit_message_text(text=text,chat_id=chat_id,message_id=message_id,reply_markup=keyboard)
     




# FUNC OF REDACT 
async def show_edit_list(chat_id, message_id, model_id,message_to_edit):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text='Возраст', callback_data=f'edit_age|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Документы', callback_data=f'edit_documents|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Платформа', callback_data=f'edit_platform|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Количество зарегестрированных аккаунтов', callback_data=f'edit_account|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Модель телефона', callback_data=f'edit_phone|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Время в день', callback_data=f'edit_time|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Табу', callback_data=f'edit_taboo|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Продвижение через соцсети', callback_data=f'edit_social|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Уровень английского', callback_data=f'edit_language|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Желаемый процент', callback_data=f'edit_percent|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Дополнительная информация', callback_data=f'edit_additional|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Цена', callback_data=f'edit_price|id{model_id}|mess_id{message_to_edit}')],
        [InlineKeyboardButton(text='Назад', callback_data=f'back_pre_post_menu{model_id}|mess_id{message_to_edit}')],
    ])
    text = 'Выбери из списка:'
    await bot.edit_message_text(chat_id=chat_id, message_id=message_id, text=text, reply_markup=keyboard)



