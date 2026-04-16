# Pereval API

Решение для первого спринта проекта ФСТР.

## Что сделано

- спроектирована нормализованная схема PostgreSQL
- добавлено поле `status` со значениями `new`, `pending`, `accepted`, `rejected`
- создан класс `PerevalRepository` для работы с БД
- реализован метод `POST /submitData`
- настройки подключения читаются из переменных окружения

## Структура

```text
pereval_api/
├─ app/
│  ├─ db.py
│  ├─ main.py
│  ├─ schemas.py
│  └─ settings.py
├─ schema.sql
├─ requirements.txt
└─ .env.example
```

## Запуск

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

На Windows:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Создание таблиц

Сначала создай базу `pereval`, затем выполни `schema.sql`.

```sql
CREATE DATABASE pereval;
```

После этого импортируй схему в PostgreSQL.

## Пример запроса

```json
{
  "beauty_title": "пер.",
  "title": "Пхия",
  "other_titles": "Триев",
  "connect": "",
  "add_time": "2021-09-22T13:18:13",
  "user": {
    "email": "qwerty@mail.ru",
    "fam": "Пупкин",
    "name": "Василий",
    "otc": "Иванович",
    "phone": "+7 555 55 55"
  },
  "coords": {
    "latitude": 45.3842,
    "longitude": 7.1525,
    "height": 1200
  },
  "level": {
    "winter": "",
    "summer": "1А",
    "autumn": "1А",
    "spring": ""
  },
  "images": [
    {
      "data": "iVBORw0KGgoAAAANSUhEUg...",
      "title": "Седловина"
    }
  ]
}
```

## Формат ответа

Успех:

```json
{ "status": 200, "message": null, "id": 42 }
```

Ошибка валидации:

```json
{ "status": 400, "message": "images: Нужно передать хотя бы одну фотографию", "id": null }
```

Ошибка БД:

```json
{ "status": 500, "message": "Ошибка подключения к базе данных", "id": null }
```
