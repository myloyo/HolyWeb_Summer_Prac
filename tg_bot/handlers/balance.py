import json
import logging
import os

import aiohttp
from aiogram import Router, types
from aiogram.filters import Command

from tg_bot.config import API_BASE_URL

router = Router()
USERS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "users.json")


def get_user_token(user_id):
    try:
        with open(USERS_FILE, "r") as f:
            users = json.load(f)
        return users.get(str(user_id), {}).get("access_token")
    except Exception as e:
        logging.error(f"Error getting user token: {e}")
        return None


@router.message(Command("balance"))
async def my_balance(message: types.Message):
    logging.info(f"Balance command received from user {message.from_user.id}")

    token = get_user_token(message.from_user.id)
    if not token:
        await message.answer("Сначала авторизуйся через /start")
        return

    logging.info(f"Using token: {token[:10]}...")

    async with aiohttp.ClientSession() as session:
        try:
            url = f"{API_BASE_URL}/api/users/me/"
            logging.info(f"Requesting URL: {url}")

            async with session.get(
                    url,
                    headers={"Authorization": f"Bearer {token}"}
            ) as resp:
                logging.info(f"Response status: {resp.status}")

                if resp.status == 200:
                    try:
                        user_data = await resp.json()
                        balance = user_data.get('patient_profile', {}).get('balance', '0.00')
                        await message.answer(f"💰 Ваш баланс: {balance} ₽")
                    except Exception as e:
                        logging.error(f"Error processing user data: {e}")
                        await message.answer("Ошибка при обработке данных пользователя")
                elif resp.status == 401:
                    await message.answer(
                        "Токен истек или недействителен. Пожалуйста, авторизуйтесь снова через /start")
                else:
                    await message.answer("Не удалось получить информацию о балансе. Попробуйте позже.")
        except Exception as e:
            logging.error(f"Error in balance request: {e}")
            await message.answer("Ошибка соединения с сервером")