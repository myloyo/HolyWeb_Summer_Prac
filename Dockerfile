# Используем официальный образ Python 3.13
FROM python:3.13-slim AS base

# Установим зависимости для работы Poetry и построения
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Установим Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Добавим Poetry в PATH
ENV PATH="$PATH:/root/.local/bin"

# Рабочая директория внутри контейнера
WORKDIR /app

# Копируем только файлы зависимостей для кеширования
COPY pyproject.toml poetry.lock /app/

# Устанавливаем зависимости с Poetry (кешируем слой)
RUN poetry install --no-ansi --no-root --only main

# Копируем весь проект в контейнер
COPY . /app/

# Устанавливаем все dev-зависимости (pytest)
RUN poetry install --no-ansi --no-root

# Настройка ENTRYPOINT для запуска команд через Poetry
ENTRYPOINT ["poetry", "run"]
