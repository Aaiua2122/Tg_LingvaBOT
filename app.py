import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from handlers.user_private import router_user_private

from dotenv import find_dotenv, load_dotenv
load_dotenv(find_dotenv())

from middlewares.db import DataBaseSession
from database.engine import create_db, session_maker

ALLOWED_UPDATE = [
    'message',
    'edited_message',
    'callback_query'
    ]

bot = Bot(
    token=os.getenv('BOT_TOKEN'),
    default=DefaultBotProperties(parse_mode='html')
    )
dp = Dispatcher()
dp.include_routers(
    router_user_private
)

async def on_startup(bot):
    await create_db()


async def main():
    dp.update.middleware(DataBaseSession(session_pool=session_maker))
    dp.startup.register(on_startup)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot, allowed_updates=ALLOWED_UPDATE)

asyncio.run(main())