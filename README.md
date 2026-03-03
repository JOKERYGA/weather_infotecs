Тестовое задание: реализация асинхронного HTTP-сервера для получения и хранения данных о погоде с использованием **FastAPI** и публичного API **Open-Meteo**.

---

## 📌 Описание

Сервис предоставляет REST API для:

- получения текущей погоды по координатам
- добавления города в отслеживание
- хранения прогноза на текущий день
- получения прогноза по времени с выбором параметров
- автоматического обновления данных каждые 15 минут

Проект реализован с использованием асинхронной архитектуры.

---

## 🚀 Стек технологий

- Python 3.12
- FastAPI
- httpx (async client)
- Poetry (dependency management)
- pytest + pytest-asyncio
- respx (mock внешнего API)
- asgi-lifespan (lifespan для тестов)
- flake8 (линтинг)

---

## 📂 Архитектура проекта

Проект построен по принципам:
https://github.com/zhanymkanov/fastapi-best-practices


# 🛠 Полезные команды

## 🔹 Клонирование проекта

```bash
git clone <URL_проекта>
cd weather_api
poetry install
poetry env info
poetry shell
```

---

## 🔹 Запуск сервера
```bash
poetry run uvicorn src.main:app --reload
```
http://127.0.0.1:8000/docs

## 🔹 ЗАпуск тестов
```bash
poetry run pytest -q
```
или
```bash
poetry run pytest -v
```
---

## 🔹 Запуск линтера
```bash
poetry run flake8 .
```

Хотел еще сделать докер образ, но чутка не успеваю и он где-то ломается при сборке :(