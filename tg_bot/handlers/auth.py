import json
import logging
import os

import aiohttp
from aiogram import F, Router, types
from aiogram.filters import Command

from tg_bot.config import API_BASE_URL

router = Router()
USERS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "users.json")


def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}


def save_users(data):
    os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)
    with open(USERS_FILE, "w") as f:
        json.dump(data, f)


@router.message(Command("start"))
async def start(message: types.Message):
    welcome_text = (
        "Привет! Это бот для клиентов различных клиник.\n\n"
        "Доступные команды:\n"
        "/auth - Авторизация по email\n"
        "/balance - Просмотр баланса\n"
        "/appointments - Просмотр записей на прием\n\n"
        "Для начала работы выполните авторизацию с помощью команды /auth"
    )
    await message.answer(welcome_text)


@router.message(Command("auth"))
async def start_auth(message: types.Message):
    await message.answer("Введи свой email для авторизации:")


@router.message(F.text.contains("@"))
async def auth_email(message: types.Message):
    email = message.text.strip()
    user_data = load_users()

    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(
                    f"{API_BASE_URL}/api/users/simple-auth/",
                    json={"email": email}
            ) as resp:
                content_type = resp.headers.get('content-type', '')
                response_text = await resp.text()

                # Всегда логируем ответ для отладки
                logging.info(
                    f"Auth response: status={resp.status}, content_type={content_type}, text={response_text[:200]}...")

                # Пытаемся обработать JSON ответ
                data = None
                if 'application/json' in content_type:
                    try:
                        data = await resp.json()
                    except Exception as e:
                        logging.error(f"Failed to parse JSON: {e}")
                        await message.answer("Ошибка при обработке ответа от сервера")
                        return

                if resp.status == 200 and data:
                    access_token = data.get("access_token")

                    if not access_token:
                        await message.answer("Не удалось получить токен авторизации")
                        return

                    user_data[str(message.from_user.id)] = {
                        "email": email,
                        "access_token": access_token,
                        "refresh_token": data.get("refresh_token"),
                        "user_id": data.get("user_id")
                    }
                    save_users(user_data)

                    await message.answer(
                        "Авторизация успешна! Теперь ты можешь использовать команды /balance и /appointments")
                else:
                    # Обрабатываем различные случаи ошибок
                    if data:
                        error_msg = data.get('email', ['Ошибка авторизации'])[0] if isinstance(data.get('email'),
                                                                                               list) else data.get(
                            'email', 'Ошибка авторизации')
                        await message.answer(f"Ошибка авторизации: {error_msg}")
                    else:
                        await message.answer(f"Ошибка сервера: статус {resp.status}")

        except Exception as e:
            logging.error(f"Ошибка при авторизации: {e}")
            await message.answer("Ошибка соединения с сервером")