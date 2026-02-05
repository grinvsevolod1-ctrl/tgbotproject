from Global_Files.Bot_Instance import bot
from aiogram.types import Message
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message
from aiogram.filters import Command
from Database_Users.Request_Main_Database import ban_user
import re
from aiogram import Router
from aiogram.fsm.state import State,StatesGroup
from aiogram.fsm.context import FSMContext

class Message_Delete(StatesGroup):
    mess = State()

dp_moder = Router()

async def choose_reason(message: Message):
    response = 'Укажите причину'
    await bot.send_message(chat_id=message.chat.id,text=response)


@dp_moder.message(Command(commands=['ban']))
async def ban_user_command(message: Message):
    # Using regex to extract username
    match = re.match(r'/ban\s+@?(\w+)', message.text)
    
    if match:
        user_name = match.group(1)
        await ban_user(user_name=user_name, chat_id=message.chat.id)
    else:
        await message.reply("Please provide a valid username. Usage: /ban {username}")



