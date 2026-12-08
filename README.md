# API Of The Book Library

REST API на Django REST Framework для каталога авторов и книг.

## 1. Создание виртуального окружения и установка зависимостей

В PowerShell из папки проекта:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 2. Применение миграций и запуск

```powershell
python manage.py makemigrations books
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Сервер будет доступен по адресу `http://127.0.0.1:8000/`. Создайте автора в Django Admin (`/admin/`) перед созданием книги. Миграция `books` создаётся командой `makemigrations`.

## 3. Файлы проекта

- `library/settings.py` — приложения, SQLite, DRF, токенная/сессионная авторизация, фильтры и пагинация.
- `library/urls.py` — маршруты admin, API, получения токена и Swagger.
- `books/models.py` — модели `Author` и `Book`; у книги внешний ключ `author` с `related_name="books"`.
- `books/serializers.py` — сериализация и проверка названия, имени автора и года издания.
- `books/views.py` — CRUD для книг, чтение авторов и вложенный список книг автора.
- `books/urls.py` — маршруты API через `DefaultRouter`.

## 4. Маршруты

| Метод | URL | Доступ |
|---|---|---|
| GET | `/api/books/` | всем |
| POST | `/api/books/` | авторизованным |
| GET | `/api/books/<id>/` | всем |
| PUT/PATCH | `/api/books/<id>/` | авторизованным |
| DELETE | `/api/books/<id>/` | авторизованным |
| GET | `/api/authors/` | всем |
| GET | `/api/authors/<id>/` | всем |
| GET | `/api/authors/<id>/books/` | всем |
| POST | `/api/token/` | username/password |
| GET | `/api/schema/` | схема OpenAPI |
| GET | `/api/docs/` | Swagger UI |

У списка книг включены `?search=` по названию, `?author=` по ID автора и пагинация по 5 записей (`?page=2`).

## 5. Проверка в Postman

В примерах используйте `http://127.0.0.1:8000` и замените `<author_id>`, `<book_id>` и `<token>` фактическими значениями. Сначала получите токен:

**POST** `/api/token/`, тело `Body` → `raw` → `JSON`:

```json
{
  "username": "ваш_логин",
  "password": "ваш_пароль"
}
```

Ответ содержит `"token": "..."`. Для защищённых запросов укажите заголовок:

```http
Authorization: Token <token>
```

### Получение данных

- Список: **GET** `/api/books/`. Ответ содержит `count`, `next`, `previous`, `results`.
- Одна книга: **GET** `/api/books/<book_id>/`.
- Книги автора: **GET** `/api/authors/<author_id>/books/`.
- Поиск: **GET** `/api/books/?search=война`.
- Фильтр автора: **GET** `/api/books/?author=<author_id>`.
- Следующая страница: **GET** `/api/books/?page=2`.

### Создание книги

**POST** `/api/books/`, с токеном и JSON телом:

```json
{
  "title": "Война и мир",
  "author": 1,
  "description": "Роман Льва Толстого",
  "published_year": 1869
}
```

Поле `author` — ID уже созданного автора. Создание автора через API не включено; добавьте авторов через `/admin/`.

### Изменение и удаление

Для изменения отправьте **PATCH** `/api/books/<book_id>/` с токеном:

```json
{
  "title": "Война и мир (издание 2)"
}
```

Для полной замены используйте **PUT** с полным набором полей. Для удаления отправьте **DELETE** `/api/books/<book_id>/` с токеном; успешный ответ — `204 No Content`.

### Проверка доступа без авторизации

Без заголовка токена:

- GET списка и книги разрешён — `200 OK`.
- POST, PUT/PATCH и DELETE запрещены — обычно `401 Unauthorized` при TokenAuthentication. При включённой сессионной авторизации и определённом способе запроса может быть `403 Forbidden`.
- В Postman не используйте cookies сессии, если проверяете именно запрос без авторизации.

Некорректное название, имя автора короче двух символов или будущий год приводят к `400 Bad Request`.

## 6. Проверка в браузере

- Browsable API: откройте `http://127.0.0.1:8000/api/books/`. Для изменения данных войдите через форму входа DRF или отправьте запрос с токеном из Postman.
- Swagger: откройте `http://127.0.0.1:8000/api/docs/`. Схема авторизации токеном отображается в Swagger UI; нажмите **Authorize**, введите `Token <token>` и подтвердите. Для публичных GET авторизация не нужна.
- Создавайте авторов и пользователей в `http://127.0.0.1:8000/admin/`.

## 7. Запуск тестов

```powershell
python manage.py test books
```

## Настройки и маршруты

Полная конфигурация проекта находится в `library/settings.py` и `library/urls.py`. В учебной конфигурации `DEBUG=True`, SQLite и тестовый `SECRET_KEY`; перед публикацией замените `SECRET_KEY`, настройте `DEBUG=False`, `ALLOWED_HOSTS`, базу данных и хранение секретов через переменные окружения.
