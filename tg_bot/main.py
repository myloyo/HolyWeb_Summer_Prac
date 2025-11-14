import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from tg_bot.config import BOT_TOKEN
from tg_bot.handlers import appointments, auth, balance

logging.basicConfig(level=logging.INFO)

commands = [
    types.BotCommand(command="start", description="Начало работы"),
    types.BotCommand(command="auth", description="Авторизация по email"),
    types.BotCommand(command="balance", description="Просмотр баланса"),
    types.BotCommand(command="appointments", description="Просмотр записей"),
]


async def set_bot_commands(bot: Bot):
    await bot.set_my_commands(commands)


async def main():
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    # Устанавливаем команды меню
    await set_bot_commands(bot)

    # Подключаем роутеры
    dp.include_router(auth.router)
    dp.include_router(balance.router)
    dp.include_router(appointments.router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())