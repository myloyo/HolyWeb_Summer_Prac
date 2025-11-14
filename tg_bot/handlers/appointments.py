import json
import os
from datetime import datetime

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
    except Exception:
        return None


def format_appointment(app):
    date_str = app['date']
    try:
        appointment_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        formatted_date = appointment_date.strftime('%d.%m.%Y %H:%M')
    except Exception:
        formatted_date = date_str

    status_text = {
        'completed': '[Завершено]',
        'canceled_by_organization': '[Отменено клиникой]',
        'canceled_by_the_patient': '[Отменено вами]',
        'planned': '[Запланировано]',
        'confirmed': '[Подтверждено]'
    }.get(app['status'], f"[{app['status']}]")

    result = f"{status_text} {formatted_date}\n"
    result += f"   Услуга: {app['service_name']}\n"
    result += f"   Врач: {app['doctor_name']}\n"

    # Добавляем дополнительную информацию в зависимости от статуса
    if app['status'] == 'completed' and app.get('protocol'):
        result += f"   Результат: {app['protocol']}\n"
    elif app['status'].startswith('canceled') and app.get('cancel_reason'):
        result += f"   Причина отмены: {app['cancel_reason']}\n"

    return result + "\n"


@router.message(Command("appointments"))
async def my_appointments(message: types.Message):
    token = get_user_token(message.from_user.id)
    if not token:
        await message.answer("⚠ Сначала авторизуйся через /start")
        return

    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(
                    f"{API_BASE_URL}/api/appointments/my/",
                    headers={"Authorization": f"Bearer {token}"}
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if not data:
                        await message.answer("У вас пока нет записей на прием!")
                        return

                    data.sort(key=lambda x: x['date'], reverse=True)
                    text = "Ваши записи на прием:\n\n"

                    for app in data:
                        appointment_text = format_appointment(app)
                        if len(text) + len(appointment_text) > 4000:
                            await message.answer(text)
                            text = appointment_text
                        else:
                            text += appointment_text
                    if text:
                        await message.answer(text)

                else:
                    await message.answer("Не удалось получить список записей.")
        except Exception:
            await message.answer("Ошибка соединения с сервером")