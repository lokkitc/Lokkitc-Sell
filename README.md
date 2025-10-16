# Lokkitc Sell - Платформа продажи виртуальных товаров

## Описание проекта

Lokkitc Sell - это микросервисная платформа для продажи виртуальных товаров в играх, аналогичная FunPay или PlayerOK. Платформа построена с использованием современного стека технологий Python и предоставляет полный функционал для покупки и продажи игровых товаров.

## Технологический стек

- **Backend Framework**: FastAPI (асинхронный, высокопроизводительный)
- **Database**: PostgreSQL (основная база данных)
- **ORM**: SQLAlchemy 2.0 (асинхронная ORM)
- **Migrations**: Alembic (управление миграциями)
- **Authentication**: JWT (JSON Web Tokens)
- **Containerization**: Docker & Docker Compose
- **Message Queue**: Redis (для фоновых задач Celery)
- **Task Queue**: Celery (для асинхронной обработки задач)
- **File Storage**: MinIO (S3-совместимое хранилище)
- **Payment Processing**: Stripe (интеграция для платежей)
- **Frontend**: React + TypeScript + Vite + Tailwind CSS

## Архитектура системы

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   API Gateway   │    │  Load Balancer  │    │   Frontend      │
│   (FastAPI)     │    │    (Nginx)      │    │   (React/Vue)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │    Application Layer    │
                    │   ┌─────────────────┐   │
                    │   │   REST API      │   │
                    │   │  (FastAPI)      │   │
                    │   └─────────────────┘   │
                    └────────────┬────────────┘
                                 │
       ┌─────────────────────────┼─────────────────────────┐
       │                         │                         │
       ▼                         ▼                         ▼
┌─────────────┐          ┌─────────────┐          ┌─────────────┐
│ Auth System │          │ CRUD Layer  │          │ Task Worker │
│  (JWT)      │          │ (SQLAlchemy)│          │ (Celery)    │
└─────────────┘          └─────────────┘          └─────────────┘
       │                         │                         │
       └─────────────────────────┼─────────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │   Data & Services Layer │
                    │  ┌─────────────────┐    │
                    │  │   PostgreSQL    │    │
                    │  └─────────────────┘    │
                    │  ┌─────────────────┐    │
                    │  │     Redis       │    │
                    │  └─────────────────┘    │
                    │  ┌─────────────────┐    │
                    │  │     MinIO       │    │
                    │  └─────────────────┘    │
                    │  ┌─────────────────┐    │
                    │  │    Stripe       │    │
                    │  └─────────────────┘    │
                    └─────────────────────────┘
```

## Структура проекта

```
lokkitc-sell/
├── README.md
├── requirements.txt          # Полный набор библиотек
├── requirements-prod.txt     # Только для продакшена
├── requirements-dev.txt      # Для разработки
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── alembic.ini
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── app/
│   ├── __init__.py
│   ├── main.py               # Точка входа приложения
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py         # Конфигурация приложения
│   │   ├── database.py       # Подключение к БД
│   │   ├── security.py       # Аутентификация и безопасность
│   │   ├── celery.py         # Конфигурация Celery
│   │   └── exceptions.py     # Пользовательские исключения
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py           # Модель пользователя
│   │   ├── product.py        # Модель товара
│   │   ├── order.py          # Модель заказа
│   │   ├── category.py       # Модель категории
│   │   └── transaction.py    # Модель транзакции
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py           # Схемы для пользователей
│   │   ├── product.py        # Схемы для товаров
│   │   ├── order.py          # Схемы для заказов
│   │   ├── category.py       # Схемы для категорий
│   │   └── transaction.py    # Схемы для транзакций
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py           # Зависимости API
│   │   └── v1/
│   │       ├── __init__.py
│   │       ├── api.py        # Маршруты API
│   │       ├── auth.py       # Аутентификация
│   │       ├── users.py      # Пользователи
│   │       ├── products.py   # Товары
│   │       ├── orders.py     # Заказы
│   │       ├── categories.py # Категории
│   │       └── transactions.py # Транзакции
│   ├── crud/
│   │   ├── __init__.py
│   │   ├── base.py           # Базовые CRUD операции
│   │   ├── user.py           # CRUD для пользователей
│   │   ├── product.py        # CRUD для товаров
│   │   ├── order.py          # CRUD для заказов
│   │   ├── category.py       # CRUD для категорий
│   │   └── transaction.py    # CRUD для транзакций
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py   # Сервис аутентификации
│   │   ├── payment_service.py # Сервис платежей
│   │   ├── notification_service.py # Сервис уведомлений
│   │   └── file_service.py   # Сервис работы с файлами
│   └── utils/
│       ├── __init__.py
│       ├── helpers.py        # Вспомогательные функции
│       └── validators.py     # Валидаторы
├── web-app/                  # Frontend приложение
│   ├── src/
│   │   ├── components/       # Компоненты React
│   │   ├── pages/            # Страницы приложения
│   │   ├── services/         # Сервисы API
│   │   ├── App.tsx           # Главный компонент
│   │   ├── index.css         # Стили
│   │   └── main.tsx          # Точка входа
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── README.md
├── tests/
│   ├── __init__.py
│   └── conftest.py
└── scripts/
    ├── __init__.py
    ├── init_db.py            # Инициализация базы данных
    ├── seed_data.py          # Заполнение тестовыми данными
    └── backup_db.py          # Резервное копирование
```

## Основные сущности

### 1. Пользователи (Users)
- Три роли: Покупатель, Продавец, Администратор
- Профили с аватарами и рейтингами
- Система верификации
- История активности
- Баланс пользователя для покупок

### 2. Товары (Products)
- Четыре типа: Аккаунты, Валюта, Предметы, Услуги
- Детализированная информация о товаре
- Изображения товара
- Статусы товаров

### 3. Заказы (Orders)
- Полный цикл заказа от создания до завершения
- Система статусов заказов
- Комментарии и переписка между покупателем и продавцом
- Автоматическое завершение заказов

### 4. Категории (Categories)
- Иерархическая система категорий
- Игры и подкатегории
- Система слагов для URL

### 5. Транзакции (Transactions)
- Все финансовые операции
- Различные типы транзакций: платежи, возвраты, комиссии
- Статусы обработки транзакций

## API Endpoints

### Аутентификация (`/api/v1/auth`)
- `POST /register` - Регистрация нового пользователя
- `POST /login` - Вход в систему
- `POST /refresh` - Обновление токена
- `POST /logout` - Выход из системы
- `GET /me` - Получить информацию о текущем пользователе
- `POST /change-password` - Изменить пароль
- `POST /forgot-password` - Восстановление пароля
- `POST /reset-password` - Сброс пароля

### Пользователи (`/api/v1/users`)
- `GET /me` - Профиль текущего пользователя
- `PUT /me` - Обновление профиля
- `GET /me/balance` - Получить баланс пользователя
- `POST /me/balance/add` - Пополнить баланс
- `POST /me/balance/deduct` - Списать с баланса
- `GET /{user_id}` - Публичный профиль пользователя
- `GET /` - Список всех пользователей (админ)
- `GET /search/` - Поиск пользователей

### Товары (`/api/v1/products`)
- `POST /` - Создать товар (продавец)
- `GET /{product_id}` - Детали товара
- `PUT /{product_id}` - Обновить товар
- `DELETE /{product_id}` - Удалить товар
- `POST /search` - Поиск товаров с фильтрами
- `GET /` - Список активных товаров
- `GET /featured/` - Избранные товары
- `GET /seller/{seller_id}` - Товары продавца
- `GET /category/{category_id}` - Товары по категории
- `GET /game/{game_title}` - Товары по игре

### Заказы (`/api/v1/orders`)
- `POST /` - Создать заказ
- `GET /{id}` - Детали заказа
- `PUT /{id}` - Обновить заказ
- `DELETE /{id}` - Удалить заказ (админ)
- `GET /{id}/status` - Обновить статус заказа
- `GET /` - Список заказов пользователя
- `GET /stats/` - Статистика заказов

### Категории (`/api/v1/categories`)
- `POST /` - Создать категорию (админ)
- `GET /{category_id}` - Детали категории
- `PUT /{category_id}` - Обновить категорию
- `DELETE /{category_id}` - Удалить категорию
- `GET /` - Список категорий
- `GET /tree/` - Дерево категорий
- `GET /slug/{slug}` - Категория по slug

### Транзакции (`/api/v1/transactions`)
- `POST /payment-intent` - Создать платежный интент
- `POST /confirm-payment/{payment_intent_id}` - Подтвердить платеж
- `GET /{transaction_id}` - Детали транзакции
- `GET /my/` - Мои транзакции
- `POST /search` - Поиск транзакций
- `GET /balance/` - Получить баланс

## База данных

### Основные таблицы:

1. **users** - Пользователи
2. **products** - Товары
3. **orders** - Заказы
4. **categories** - Категории
5. **transactions** - Транзакции

### Структура таблиц:

#### users
- id (SERIAL, PRIMARY KEY)
- email (VARCHAR(255), UNIQUE)
- username (VARCHAR(50), UNIQUE)
- hashed_password (VARCHAR(255))
- first_name (VARCHAR(100))
- last_name (VARCHAR(100))
- phone (VARCHAR(20))
- avatar_url (VARCHAR(500))
- bio (TEXT)
- role (ENUM: buyer, seller, admin)
- balance (NUMERIC(12, 2), DEFAULT 0.00)
- status (ENUM: active, inactive, banned, pending)
- is_verified (BOOLEAN)
- is_active (BOOLEAN)
- created_at (TIMESTAMP WITH TIME ZONE)
- updated_at (TIMESTAMP WITH TIME ZONE)
- last_login (TIMESTAMP WITH TIME ZONE)

#### products
- id (SERIAL, PRIMARY KEY)
- name (VARCHAR(255))
- description (TEXT)
- price (NUMERIC(10, 2))
- currency (VARCHAR(3), DEFAULT 'KZT')
- quantity (INTEGER, DEFAULT 1)
- status (ENUM: active, inactive, sold, deleted)
- is_featured (BOOLEAN, DEFAULT FALSE)
- image_url (VARCHAR(500))
- delivery_method (VARCHAR(50))
- game_title (VARCHAR(255))
- seller_id (INTEGER, FOREIGN KEY to users.id)
- category_id (INTEGER, FOREIGN KEY to categories.id)
- created_at (TIMESTAMP WITH TIME ZONE)
- updated_at (TIMESTAMP WITH TIME ZONE)

#### orders
- id (SERIAL, PRIMARY KEY)
- order_id (VARCHAR(50), UNIQUE)
- quantity (INTEGER)
- unit_price (NUMERIC(10, 2))
- total_amount (NUMERIC(10, 2))
- currency (VARCHAR(3), DEFAULT 'KZT')
- status (ENUM: pending, confirmed, paid, processing, delivered, completed, cancelled, disputed)
- delivery_info (TEXT)
- buyer_id (INTEGER, FOREIGN KEY to users.id)
- seller_id (INTEGER, FOREIGN KEY to users.id)
- product_id (INTEGER, FOREIGN KEY to products.id)
- created_at (TIMESTAMP WITH TIME ZONE)
- updated_at (TIMESTAMP WITH TIME ZONE)
- completed_at (TIMESTAMP WITH TIME ZONE)

#### categories
- id (SERIAL, PRIMARY KEY)
- name (VARCHAR(100), UNIQUE)
- slug (VARCHAR(100), UNIQUE)
- description (TEXT)
- icon_url (VARCHAR(500))
- parent_id (INTEGER, FOREIGN KEY to categories.id)
- is_active (BOOLEAN)
- sort_order (INTEGER)
- created_at (TIMESTAMP WITH TIME ZONE)
- updated_at (TIMESTAMP WITH TIME ZONE)

#### transactions
- id (SERIAL, PRIMARY KEY)
- transaction_id (VARCHAR(100), UNIQUE)
- amount (NUMERIC(10, 2))
- currency (VARCHAR(3), DEFAULT 'KZT')
- transaction_type (ENUM: payment, refund, commission, withdrawal, deposit)
- status (ENUM: pending, processing, completed, failed, cancelled)
- description (TEXT)
- user_id (INTEGER, FOREIGN KEY to users.id)
- order_id (INTEGER, FOREIGN KEY to orders.id)
- created_at (TIMESTAMP WITH TIME ZONE)
- updated_at (TIMESTAMP WITH TIME ZONE)
- processed_at (TIMESTAMP WITH TIME ZONE)

## Быстрый старт

### 1. Установка Docker

Убедитесь, что у вас установлен Docker и Docker Compose.

### 2. Запуск приложения

```bash
# Клонируйте репозиторий
git clone <repository-url>
cd lokkitc-sell

# Запустите все сервисы
docker-compose up -d

# Проверьте статус контейнеров
docker-compose ps
```

### 3. Инициализация базы данных

```bash
# Инициализация структуры базы данных
docker exec -it lokkitc-api python scripts/init_db.py

# Заполнение тестовыми данными (опционально)
docker exec -it lokkitc-api python scripts/seed_data.py
```

### 4. Запуск Frontend приложения

```bash
# Перейдите в директорию frontend
cd web-app

# Установите зависимости
npm install

# Запустите development сервер
npm run dev
```

Frontend приложение будет доступно по адресу: http://localhost:5173

### 5. Доступ к API

- **API Root**: http://localhost:8000/
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Переменные окружения

``env
# Database
DATABASE_URL=postgresql://user:password@postgres:5432/lokkitc_sell

# Redis
REDIS_URL=redis://redis:6379

# Security
SECRET_KEY=your-super-secret-key-here-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
ALGORITHM=HS256

# API
API_V1_STR=/api/v1
PROJECT_NAME=Lokkitc Sell

# File Storage
MINIO_ENDPOINT=minio:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_NAME=lokkitc-sell

# Payment
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_PUBLIC_KEY=pk_test_your_stripe_public_key
```

## Основные команды

```bash
# Остановка всех сервисов
docker-compose down

# Просмотр логов
docker-compose logs api

# Пересборка контейнеров
docker-compose up --build -d

# Подключение к базе данных
docker exec -it lokkitc-postgres psql -U user -d lokkitc_sell
```

## Статус системы

✅ База данных инициализирована
✅ Тестовые данные загружены
✅ API доступен по адресу http://localhost:8000/
✅ Документация API доступна по адресу http://localhost:8000/docs
✅ Frontend приложение доступно по адресу http://localhost:5173
✅ Все микросервисы запущены и работают

## Масштабирование

Для масштабирования системы можно:

1. **Горизонтальное масштабирование**
   - Добавление новых экземпляров API сервисов
   - Использование load balancer (Nginx)
   - Горизонтальное масштабирование базы данных

2. **Вертикальное масштабирование**
   - Увеличение ресурсов сервера
   - Оптимизация запросов к БД
   - Кэширование данных

3. **Разделение сервисов**
   - Выделение отдельных микросервисов для разных функций
   - Использование message queues для асинхронной обработки

## Мониторинг и логирование

- **Логи**: Структурированные JSON логи
- **Метрики**: Prometheus + Grafana
- **Трассировка**: Jaeger
- **Мониторинг БД**: PostgreSQL metrics
- **Алерты**: AlertManager

## Безопасность

- JWT токены для аутентификации
- Хеширование паролей с argon2
- Rate limiting
- CORS настройки
- Валидация входных данных
- SQL injection защита через SQLAlchemy

## Контакты

- **Email**: lokkitcdev@gmail.com
- **Разработчик**: Lokkitc Development Team

## Лицензия

MIT License