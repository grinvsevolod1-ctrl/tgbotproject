from aiogram.types import CallbackQuery,Message
from aiogram import Router
from Agency.Agency_Keyboards import show_agency_menu, show_channel_agency, agency_pre_menu, show_channel_agency_split, show_payment_window
from Global_Files.config import adressKey
dp_agency = Router()


@dp_agency.callback_query(lambda c:c.data == 'agency')
async def show_agency_caller(call: CallbackQuery):
    await agency_pre_menu(chat_id=call.message.chat.id,message_id=call.message.message_id,tip='agency')

@dp_agency.callback_query(lambda c:c.data == 'apper_agency_menu_split')
async def show_agency_caller(call: CallbackQuery):
    await show_agency_menu(chat_id=call.message.chat.id,message_id=call.message.message_id)

@dp_agency.callback_query(lambda c:c.data.startswith('show_channel_'))
async def show_agency_caller(call: CallbackQuery):
    tip = call.data.replace('show_channel_','')
    await show_channel_agency(chat_id=call.message.chat.id,message_id=call.message.message_id,tip=tip)

@dp_agency.callback_query(lambda c:c.data.startswith('agency_only'))
async def show_agency_caller(call: CallbackQuery):
    tip = call.data.replace('agency_only','')
    print(tip)
    await show_channel_agency_split(chat_id=call.message.chat.id,message_id=call.message.message_id,tip=tip)

@dp_agency.callback_query(lambda c:c.data == 'some_event_closed')
async def show_agency_caller(call: CallbackQuery):
    await show_payment_window(chat_id=call.message.chat.id,message_id=call.message.message_id,adress_key=adressKey)


