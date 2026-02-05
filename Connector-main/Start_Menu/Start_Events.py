from aiogram import types
from aiogram.types import CallbackQuery
from aiogram import Router
from aiogram.filters import Command
from Start_Menu.Start_Keyboards import startMenu, not_first_time, menu_anket, menu_model, shom_message_catalog
from Order.OldOrder.Order_Db_Requests import check_all_orders
dp_start = Router()


@dp_start.message(Command(commands=['start']))
async def start(message: types.Message):
    await startMenu(message)


@dp_start.message(Command(commands=['catalog']))
async def start(message: types.Message):
    await shom_message_catalog(message)

@dp_start.message(Command(commands=['order']))
async def start(message: types.Message):
    await check_all_orders()
@dp_start.callback_query(lambda c:c.data == 'back_first_menu')
async def return_to_start(callback: CallbackQuery):
    await not_first_time(callback.message,True)

@dp_start.callback_query(lambda c:c.data == 'menu_anket')
async def menu_anket_call(callback: CallbackQuery):
    await menu_anket(callback.message.chat.id,callback.message.message_id)


@dp_start.callback_query(lambda c:c.data == 'model')
async def menu_model_call(callback: CallbackQuery):
    await menu_model(callback.message.chat.id,callback.message.message_id)