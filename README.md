# Dimatech Backend API

Асинхронное веб-приложение в парадигме REST API для управления пользователями, счетами и платежами.

## Технологии

- **FastAPI** - веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **PostgreSQL** - база данных
- **Alembic** - миграции БД
- **Docker Compose** - развертывание
- **JWT** - аутентификация

## Структура проекта

```
app/
├── api/v1/          # API endpoints
├── core/            # Конфигурация, БД, логирование, security
├── errors/          # AppError, подклассы и HTTP-обработчики
├── models/          # Модели SQLAlchemy
├── schemas/         # Pydantic схемы
├── services/        # Бизнес-логика
└── repositories/    # Доступ к данным
```

## Предварительные требования

- Python 3.11+
- PostgreSQL
- Docker и Docker Compose (опционально)

## Быстрый запуск с Docker (рекомендуется)

### 1. Клонирование и настройка
```bash
git clone git@github.com:Khamtsev/dimatech_test.git
cd dimatech_test
```

### 2. Настройка переменных окружения
```bash
# Копируем пример файла окружения и редактируем при необходимости
cp .env.example .env
```

### 3. Запуск с Docker Compose
```bash
docker compose up --build
```

Приложение будет доступно по адресу: http://localhost:8000

**Сервисы:** `db` (PostgreSQL), `init` (миграции), `backend` (API). Порядок старта задан в `docker-compose.yml`.

### 4. Проверка работы
```bash
# Проверка здоровья приложения
curl http://localhost:8000/health

# Документация API
open http://localhost:8000/docs
```

## Запуск без Docker

### 1. Установка зависимостей
```bash
# Создание виртуального окружения
python -m venv venv

# Активация виртуального окружения
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

### 2. Настройка PostgreSQL
Укажите данные для подключения к БД в `.env` файле:
- `POSTGRES_DB` - имя базы данных
- `POSTGRES_USER` - пользователь БД  
- `POSTGRES_PASSWORD` - пароль
- `POSTGRES_HOST` - хост (localhost для локальной разработки)
- `POSTGRES_PORT` - порт (5432 по умолчанию)

### 3. Настройка переменных окружения
```bash
# Копируем пример файла окружения и редактируем при необходимости
cp .env.example .env
```

### 4. Применение миграций
```bash
alembic upgrade head
```

### 5. Запуск приложения
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Тестовые данные

Тестовые данные создаются автоматически при применении миграций:

### Тестовый пользователь:
- **Email:** test@example.com
- **Пароль:** password123
- **Полное имя:** Test User
- **Роль:** обычный пользователь

### Тестовый администратор:
- **Email:** admin@example.com
- **Пароль:** password123
- **Полное имя:** Admin User
- **Роль:** администратор

### Тестовый счет:
- **Владелец:** test@example.com
- **Баланс:** 0.00

## API Endpoints

### Аутентификация
- `POST /api/v1/auth/login` - вход в систему

### Пользователи
- `GET /api/v1/users/me` - данные текущего пользователя
- `GET /api/v1/users/me/accounts` - счета пользователя
- `GET /api/v1/users/me/payments` - платежи пользователя

### Администратор (требует admin прав)
- `GET /api/v1/users` - список всех пользователей
- `POST /api/v1/users` - создание пользователя
- `PUT /api/v1/users/{user_id}` - обновление пользователя
- `DELETE /api/v1/users/{user_id}` - удаление пользователя
- `GET /api/v1/users/{user_id}/accounts` - счета пользователя
- `POST /api/v1/users/{user_id}/accounts` - создание счета

### Платежи
- `POST /api/v1/payments/webhook` - webhook от платежной системы

## Тестирование API

### 1. Аутентификация
```bash
# Получение токена для тестового пользователя
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=password123"

# Получение токена для администратора
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=password123"
```

**Ответ:** `{"access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...", "token_type": "bearer"}`

### Использование JWT токена

Для всех защищенных endpoints (кроме webhook) используйте заголовок:
```bash
-H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Примеры:**
```bash
# Получение данных текущего пользователя
curl -X GET "http://localhost:8000/api/v1/users/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Получение списка всех пользователей (только для админов)
curl -X GET "http://localhost:8000/api/v1/users" \
  -H "Authorization: Bearer ADMIN_JWT_TOKEN"

# Получение счетов конкретного пользователя (только для админов)
curl -X GET "http://localhost:8000/api/v1/users/1/accounts" \
  -H "Authorization: Bearer ADMIN_JWT_TOKEN"

# Получение платежей текущего пользователя
curl -X GET "http://localhost:8000/api/v1/users/me/payments" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 2. Тестирование webhook'а
```bash
curl -X POST http://localhost:8000/api/v1/payments/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "5eae174f-7cd0-472c-bd36-35660f00132b",
    "account_id": 1,
    "user_id": 1,
    "amount": 100.5,
    "signature": "89bb7bf3bf31631c656bbca64fa9c44a67fa7d644dd7d84acc406265252e10f6"
  }'
```

**Примечание:** Подпись рассчитана для `WEBHOOK_SECRET_KEY=gfdmhghif38yrf9ew0jkf32`

### 3. Тестирование через Swagger UI
Откройте http://localhost:8000/docs в браузере и протестируйте API endpoints.

## Документация API

После запуска приложения документация доступна по адресам:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## Структура базы данных

### Таблица users
- `id` - первичный ключ
- `email` - уникальный email пользователя
- `hashed_password` - хешированный пароль
- `full_name` - полное имя пользователя
- `is_admin` - флаг администратора

### Таблица accounts
- `id` - первичный ключ
- `user_id` - внешний ключ на users.id
- `balance` - баланс счета

### Таблица payments
- `id` - первичный ключ
- `transaction_id` - уникальный UUID транзакции
- `user_id` - внешний ключ на users.id
- `account_id` - внешний ключ на accounts.id
- `amount` - сумма платежа
