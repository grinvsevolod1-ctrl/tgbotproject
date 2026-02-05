import asyncio
from aiogram import Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv
from Global_Files.Bot_Instance import bot

from Skaut.Skaut_Callback import dp_skaut
from Anketa.Anketa_Callback import dp_anket
from Start_Menu.Start_Events import dp_start
from Account.Balance_Coordinator import dp_bal
from Dialog.Dialogue import dp_dialogue
from Order.OldOrder.Order_Events import dp_order
from Moderator.Reject_Reasons import dp_moder
from Admin.AdminPanel import dp_admin
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from pytz import timezone
from Subscription.Subs_Events import dp_subs
from Order.OldOrder.Order_Db_Requests import check_all_orders
from Order.NewOrder.NewOrder_Callback import dp_order_new
from Subscription.Subs_DB_Requests import process_subscriptions
from Agency.Agency_Events import dp_agency
moscow_tz = timezone('Europe/Moscow')
scheduler = AsyncIOScheduler(timezone=moscow_tz)

async def my_scheduled_task():
    await bot.send_message(chat_id=5927565110,text='NIHAONAMA')



load_dotenv()

dp = Dispatcher(storage=MemoryStorage())

async def main():
    dp.include_router(dp_skaut)
    dp.include_router(dp_anket)
    dp.include_router(dp_start)
    dp.include_router(dp_bal)
    dp.include_router(dp_order)
    dp.include_router(dp_dialogue)
    dp.include_router(dp_moder)
    dp.include_router(dp_admin)
    dp.include_router(dp_subs)
    dp.include_router(dp_agency)
    dp.include_router(dp_order_new)
    # scheduler.add_job(process_subscriptions, 'cron', hour=23, minute=49)
    scheduler.add_job(check_all_orders, 'interval', seconds = 30)  
    scheduler.start()
    await dp.start_polling(bot)



if __name__ == '__main__':
    # logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    # schedule_tasks()
    asyncio.run(main())
