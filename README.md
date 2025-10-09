# LokKit Sell - Виртуальная Торговая Площадка

Микросервисная платформа для продажи виртуальных товаров (игровые аккаунты, валюта, предметы) на базе FastAPI, SQLAlchemy, Alembic и PostgreSQL.

## 🏗️ Микросервисная Архитектура

```
lokkitc-sell/
├── services/
│   ├── auth-service/                 # Сервис аутентификации
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models/
│   │   │   │   └── user.py
│   │   │   ├── schemas/
│   │   │   │   └── auth.py
│   │   │   ├── api/
│   │   │   │   └── v1/
│   │   │   │       ├── auth.py
│   │   │   │       └── users.py
│   │   │   ├── core/
│   │   │   │   ├── config.py
│   │   │   │   ├── database.py
│   │   │   │   └── security.py
│   │   │   └── services/
│   │   │       └── auth_service.py
│   │   ├── alembic/
│   │   ├── tests/
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   └── docker-compose.yml
│   │
│   ├── product-service/              # Сервис управления товарами
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models/
│   │   │   │   ├── product.py
│   │   │   │   └── category.py
│   │   │   ├── schemas/
│   │   │   │   └── product.py
│   │   │   ├── api/
│   │   │   │   └── v1/
│   │   │   │       ├── products.py
│   │   │   │       └── categories.py
│   │   │   ├── core/
│   │   │   │   ├── config.py
│   │   │   │   └── database.py
│   │   │   └── services/
│   │   │       └── product_service.py
│   │   ├── alembic/
│   │   ├── tests/
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   └── docker-compose.yml
│   │
│   ├── order-service/                # Сервис управления заказами
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models/
│   │   │   │   └── order.py
│   │   │   ├── schemas/
│   │   │   │   └── order.py
│   │   │   ├── api/
│   │   │   │   └── v1/
│   │   │   │       └── orders.py
│   │   │   ├── core/
│   │   │   │   ├── config.py
│   │   │   │   └── database.py
│   │   │   ├── services/
│   │   │   │   └── order_service.py
│   │   │   └── integrations/
│   │   │       ├── auth_client.py    # HTTP клиент для auth-service
│   │   │       └── product_client.py # HTTP клиент для product-service
│   │   ├── alembic/
│   │   ├── tests/
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   └── docker-compose.yml
│   │
│   ├── payment-service/              # Сервис платежей
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── models/
│   │   │   │   ├── payment.py
│   │   │   │   └── wallet.py
│   │   │   ├── schemas/
│   │   │   │   └── payment.py
│   │   │   ├── api/
│   │   │   │   └── v1/
│   │   │   │       ├── payments.py
│   │   │   │       └── wallets.py
│   │   │   ├── core/
│   │   │   │   ├── config.py
│   │   │   │   └── database.py
│   │   │   ├── services/
│   │   │   │   └── payment_service.py
│   │   │   └── integrations/
│   │   │       ├── qiwi.py
│   │   │       └── yoomoney.py
│   │   ├── alembic/
│   │   ├── tests/
│   │   ├── requirements.txt
│   │   ├── Dockerfile
│   │   └── docker-compose.yml
│   │
│   └── notification-service/         # Сервис уведомлений
│       ├── app/
│       │   ├── main.py
│       │   ├── models/
│       │   │   └── notification.py
│       │   ├── schemas/
│       │   │   └── notification.py
│       │   ├── api/
│       │   │   └── v1/
│       │   │       └── notifications.py
│       │   ├── core/
│       │   │   ├── config.py
│       │   │   └── database.py
│       │   └── services/
│       │       ├── email_service.py
│       │       └── telegram_service.py
│       ├── tests/
│       ├── requirements.txt
│       ├── Dockerfile
│       └── docker-compose.yml
│
├── gateway/                          # API Gateway (Kong/Nginx)
│   ├── kong.yml                     # Конфигурация Kong
│   ├── nginx.conf                   # Альтернатива - Nginx
│   └── docker-compose.yml
│
├── shared/                           # Общие компоненты
│   ├── proto/                       # gRPC протоколы (опционально)
│   │   ├── auth.proto
│   │   ├── product.proto
│   │   └── order.proto
│   ├── events/                      # Event schemas для Message Broker
│   │   ├── user_events.py
│   │   ├── order_events.py
│   │   └── payment_events.py
│   └── clients/                     # HTTP клиенты для межсервисного общения
│       ├── auth_client.py
│       ├── product_client.py
│       └── payment_client.py
│
├── infrastructure/                   # Инфраструктура
│   ├── databases/
│   │   ├── postgres-auth.yml        # БД для auth-service
│   │   ├── postgres-products.yml    # БД для product-service
│   │   ├── postgres-orders.yml      # БД для order-service
│   │   └── postgres-payments.yml    # БД для payment-service
│   ├── message-broker/
│   │   └── rabbitmq.yml             # RabbitMQ для событий
│   ├── cache/
│   │   └── redis.yml                # Redis для кэширования
│   └── monitoring/
│       ├── prometheus.yml
│       ├── grafana/
│       └── jaeger.yml               # Трейсинг
│
├── docker-compose.yml                # Общий compose для всех сервисов
├── docker-compose.dev.yml            # Для разработки
├── docker-compose.prod.yml           # Для продакшена
├── kubernetes/                       # K8s манифесты (опционально)
│   ├── auth-service/
│   ├── product-service/
│   ├── order-service/
│   └── payment-service/
└── README.md
```

## 🛠️ Технологический Стек

- **API Gateway**: Kong / Nginx
- **Backend Services**: FastAPI (Python 3.11+)
- **База данных**: PostgreSQL 15+ (отдельная БД для каждого сервиса)
- **ORM**: SQLAlchemy 2.0
- **Миграции**: Alembic
- **Message Broker**: RabbitMQ / Apache Kafka
- **Cache**: Redis
- **Аутентификация**: JWT токены
- **Валидация**: Pydantic v2
- **Тестирование**: pytest
- **Контейнеризация**: Docker + Docker Compose
- **Оркестрация**: Kubernetes (опционально)
- **Мониторинг**: Prometheus + Grafana
- **Трейсинг**: Jaeger

## 🎯 Принципы Микросервисной Архитектуры

### 1. Database per Service
Каждый сервис имеет собственную базу данных:
- `auth-service` → `auth_db`
- `product-service` → `products_db`
- `order-service` → `orders_db`
- `payment-service` → `payments_db`

### 2. Service Communication
**Синхронное общение** (HTTP/REST):
- Запросы пользовательских данных
- Валидация товаров при создании заказа
- Проверка статуса платежей

**Асинхронное общение** (Events via RabbitMQ):
- `UserRegistered` → отправка welcome email
- `OrderCreated` → создание платежа
- `PaymentCompleted` → обновление статуса заказа
- `ProductPurchased` → отправка товара покупателю

### 3. API Gateway Pattern
- Единая точка входа для всех клиентов
- Маршрутизация запросов к сервисам
- Аутентификация и авторизация
- Rate limiting
- Кэширование ответов

### 4. Event-Driven Architecture
```python
# Пример event flow:
User creates order → OrderService
  ↓ publishes OrderCreated event
PaymentService receives event → creates payment
  ↓ publishes PaymentCompleted event  
OrderService receives event → updates order status
  ↓ publishes ProductPurchased event
NotificationService receives event → sends confirmation
```

## 📊 Основные Микросервисы

### 1. Auth Service (Порт 8001)
**Ответственность**: Аутентификация, авторизация, управление пользователями

**Модели данных**:
```python
# User Model
class User:
    id: UUID (Primary Key)
    email: str (Unique)
    username: str (Unique) 
    password_hash: str
    full_name: str
    avatar_url: Optional[str]
    is_verified: bool = False
    is_seller: bool = False
    rating: float = 0.0
    total_sales: int = 0
    created_at: DateTime
    updated_at: DateTime
```

**API эндпоинты**:
- `POST /auth/register` - Регистрация
- `POST /auth/login` - Вход
- `POST /auth/refresh` - Обновление токена
- `GET /users/{user_id}` - Получение профиля
- `PUT /users/me` - Обновление профиля

### 2. Product Service (Порт 8002)
**Ответственность**: Управление товарами и категориями

**Модели данных**:
```python
# Product Model  
class Product:
    id: UUID (Primary Key)
    seller_id: UUID  # Ссылка на User из Auth Service
    category_id: UUID
    title: str
    description: text
    price: Decimal
    game_title: str
    server: str
    images: List[str]
    stock_quantity: int
    is_active: bool = True
    is_auto_delivery: bool = False
    delivery_data: JSON
    created_at: DateTime
    updated_at: DateTime

# Category Model
class Category:
    id: UUID (Primary Key)
    name: str
    slug: str (Unique)
    description: str
    icon_url: str
    parent_id: Optional[UUID]
    is_active: bool = True
```

**API эндпоинты**:
- `GET /products` - Список товаров (с фильтрами)
- `POST /products` - Создание товара
- `GET /products/{id}` - Детали товара
- `PUT /products/{id}` - Обновление
- `GET /categories` - Категории

### 3. Order Service (Порт 8003)
**Ответственность**: Управление заказами и логика покупки

**Модели данных**:
```python
# Order Model
class Order:
    id: UUID (Primary Key)
    buyer_id: UUID   # Ссылка на User
    seller_id: UUID  # Ссылка на User
    product_id: UUID # Ссылка на Product
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    status: OrderStatus # pending, paid, completed, cancelled, refunded
    delivery_data: Optional[text]
    notes: Optional[text]
    created_at: DateTime
    completed_at: Optional[DateTime]

# OrderStatus Enum
class OrderStatus(Enum):
    PENDING = "pending"
    PAID = "paid" 
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
```

**API эндпоинты**:
- `POST /orders` - Создание заказа
- `GET /orders` - Список заказов
- `GET /orders/{id}` - Детали заказа
- `PUT /orders/{id}/status` - Обновление статуса
- `POST /orders/{id}/deliver` - Отметка о доставке

### 4. Payment Service (Порт 8004)
**Ответственность**: Обработка платежей, кошельки, балансы

**Модели данных**:
```python
# Payment Model
class Payment:
    id: UUID (Primary Key)
    user_id: UUID
    order_id: Optional[UUID]  # Может быть пополнение баланса
    amount: Decimal
    currency: str = "RUB"
    payment_method: PaymentMethod
    payment_system_id: str  # ID в платежной системе
    status: PaymentStatus
    created_at: DateTime
    completed_at: Optional[DateTime]

# Wallet Model (balance)
class Wallet:
    id: UUID (Primary Key)
    user_id: UUID (Unique)
    balance: Decimal = 0.00
    currency: str = "RUB"
    updated_at: DateTime
```

**API эндпоинты**:
- `POST /payments` - Создание платежа
- `GET /payments/{id}` - Статус платежа
- `POST /payments/{id}/confirm` - Подтверждение
- `GET /wallet` - Баланс кошелька
- `POST /wallet/deposit` - Пополнение

### 5. Notification Service (Порт 8005)
**Ответственность**: Отправка уведомлений (email, Telegram, push)

**API эндпоинты**:
- `POST /notifications/email` - Отправка email
- `POST /notifications/telegram` - Telegram сообщение
- `GET /notifications/{user_id}` - История уведомлений

## 🚀 Быстрый Старт

### 1. Клонирование и Настройка

```bash
git clone <repository-url>
cd lokkitc-sell

# Копирование конфигурации
cp .env.example .env

# Редактирование переменных окружения
notepad .env  # для Windows
```

### 2. Запуск всех сервисов с Docker Compose

```bash
# Запуск всей инфраструктуры
docker-compose up -d

# Проверка статуса сервисов
docker-compose ps

# Просмотр логов всех сервисов
docker-compose logs -f

# Просмотр логов конкретного сервиса
docker-compose logs -f auth-service
```

### 3. Применение миграций для всех сервисов

```bash
# Миграции для auth-service
docker-compose exec auth-service alembic upgrade head

# Миграции для product-service  
docker-compose exec product-service alembic upgrade head

# Миграции для order-service
docker-compose exec order-service alembic upgrade head

# Миграции для payment-service
docker-compose exec payment-service alembic upgrade head
```

### 4. Проверка работы API

```bash
# Проверка API Gateway
curl http://localhost:8000/health

# Проверка микросервисов
curl http://localhost:8001/health  # auth-service
curl http://localhost:8002/health  # product-service  
curl http://localhost:8003/health  # order-service
curl http://localhost:8004/health  # payment-service
curl http://localhost:8005/health  # notification-service
```

## 🔌 Маршрутизация API Gateway

```yaml
# Маршруты через API Gateway (http://localhost:8000)

# Аутентификация
POST /api/v1/auth/*     →  auth-service:8001
GET  /api/v1/users/*    →  auth-service:8001

# Товары и категории
GET  /api/v1/products/* →  product-service:8002
POST /api/v1/products/* →  product-service:8002
GET  /api/v1/categories →  product-service:8002

# Заказы
GET  /api/v1/orders/*   →  order-service:8003
POST /api/v1/orders/*   →  order-service:8003

# Платежи
GET  /api/v1/payments/* →  payment-service:8004
POST /api/v1/payments/* →  payment-service:8004
GET  /api/v1/wallet/*   →  payment-service:8004
```

## 📑 Event-Driven Communication

### Примеры событий (RabbitMQ)

```python
# События auth-service
class UserRegistered(BaseEvent):
    user_id: UUID
    email: str
    username: str
    
class UserProfileUpdated(BaseEvent):
    user_id: UUID
    rating: float
    total_sales: int

# События order-service  
class OrderCreated(BaseEvent):
    order_id: UUID
    buyer_id: UUID
    seller_id: UUID
    product_id: UUID
    total_price: Decimal
    
class OrderCompleted(BaseEvent):
    order_id: UUID
    buyer_id: UUID
    seller_id: UUID
    
# События payment-service
class PaymentCompleted(BaseEvent):
    payment_id: UUID
    order_id: UUID
    user_id: UUID
    amount: Decimal
    
class BalanceUpdated(BaseEvent):
    user_id: UUID
    old_balance: Decimal
    new_balance: Decimal
```

### Message Flow Example
```
1. User creates order → OrderService publishes OrderCreated
2. PaymentService receives OrderCreated → creates payment record
3. User pays → PaymentService publishes PaymentCompleted  
4. OrderService receives PaymentCompleted → updates order status to 'paid'
5. Seller delivers → OrderService publishes OrderCompleted
6. NotificationService receives OrderCompleted → sends email to buyer
7. AuthService receives OrderCompleted → updates seller rating
```

## 🔧 Разработка отдельного сервиса

### Пример: Auth Service

```bash
# Переход в папку сервиса
cd services/auth-service

# Создание виртуального окружения
python -m venv venv
venv\Scripts\activate  # Windows

# Установка зависимостей
pip install -r requirements.txt

# Копирование конфигурации
cp .env.example .env

# Применение миграций
alembic upgrade head

# Запуск сервиса
uvicorn app.main:app --reload --port 8001
```

## 🔍 Мониторинг и Логирование

### Prometheus Metrics
```python
# Метрики каждого сервиса
from prometheus_client import Counter, Histogram, Gauge

# Пример для order-service
orders_created_total = Counter('orders_created_total', 'Total orders created')
order_processing_duration = Histogram('order_processing_seconds', 'Order processing time')
active_orders = Gauge('active_orders', 'Number of active orders')
```

### Структурированное логирование
```python
import structlog

logger = structlog.get_logger()

# Логи с контекстом
logger.info(
    "Order created", 
    order_id=order.id,
    user_id=user.id,
    total_price=order.total_price,
    service="order-service",
    trace_id=request.headers.get("X-Trace-ID")
)
```

### Health Checks
```python
# Каждый сервис должен иметь
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "auth-service",
        "version": "1.0.0",
        "database": await check_database_connection(),
        "timestamp": datetime.now().isoformat()
    }

@app.get("/ready")
async def readiness_check():
    # Проверка готовности к обслуживанию запросов
    return {"status": "ready"}
```

## 📚 API Эндпоинты

### Аутентификация
```
POST /api/v1/auth/register     # Регистрация
POST /api/v1/auth/login        # Вход
POST /api/v1/auth/refresh      # Обновление токена
POST /api/v1/auth/logout       # Выход
```

### Пользователи
```
GET    /api/v1/users/me        # Профиль текущего пользователя
PUT    /api/v1/users/me        # Обновление профиля
GET    /api/v1/users/{user_id} # Публичный профиль
POST   /api/v1/users/balance   # Пополнение баланса
```

### Товары
```
GET    /api/v1/products        # Список товаров (с фильтрами)
POST   /api/v1/products        # Создание товара
GET    /api/v1/products/{id}   # Детали товара
PUT    /api/v1/products/{id}   # Обновление товара
DELETE /api/v1/products/{id}   # Удаление товара
```

### Заказы
```
GET    /api/v1/orders          # Список заказов пользователя
POST   /api/v1/orders          # Создание заказа
GET    /api/v1/orders/{id}     # Детали заказа
PUT    /api/v1/orders/{id}     # Обновление статуса заказа
```

### Категории
```
GET    /api/v1/categories      # Список категорий
POST   /api/v1/categories      # Создание категории (админ)
```

## 🗄️ Работа с Базой Данных

### Создание Миграции
```bash
# Автогенерация миграции
alembic revision --autogenerate -m "Add new table"

# Ручное создание миграции
alembic revision -m "Custom migration"
```

### Применение Миграций
```bash
# Обновление до последней миграции
alembic upgrade head

# Обновление до конкретной миграции
alembic upgrade <revision_id>

# Откат миграции
alembic downgrade -1
```

## 🔧 Конфигурация

### Основные Настройки (.env)
```env
# База данных
DATABASE_URL=postgresql://user:password@localhost:5432/lokkitc_sell

# Безопасность
SECRET_KEY=your-super-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email (для уведомлений)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Платежные системы
QIWI_SECRET_KEY=your-qiwi-secret
YOOMONEY_CLIENT_ID=your-yoomoney-client-id

# Файловое хранилище
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=5242880  # 5MB
```

## 🧪 Тестирование

```bash
# Запуск всех тестов
pytest

# Запуск с покрытием
pytest --cov=app

# Запуск конкретного теста
pytest tests/test_auth.py::test_register_user
```

## 📦 Развертывание

### Production Настройки
```bash
# Установка gunicorn
pip install gunicorn

# Запуск с gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Production
```dockerfile
# Оптимизированный Dockerfile для продакшена
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

## 🔒 Безопасность

- JWT аутентификация с refresh токенами
- Хэширование паролей с bcrypt
- Валидация данных с Pydantic
- Rate limiting для API
- CORS настройки
- SQL инъекции защита через SQLAlchemy ORM
- Валидация файлов загрузки

## 📈 Мониторинг и Логирование

```python
# Структурированные логи
import structlog

logger = structlog.get_logger()
logger.info("Order created", order_id=order.id, user_id=user.id)
```

## 🔧 Конфигурация Микросервисов

### Общие переменные окружения
```env
# Общие настройки
ENVIRONMENT=development
DEBUG=true

# Message Broker (RabbitMQ)
RABBITMQ_URL=amqp://guest:guest@localhost:5672/

# Cache (Redis)
REDIS_URL=redis://localhost:6379/0

# JWT Settings
SECRET_KEY=your-super-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Monitoring
PROMETHEUS_PORT=9090
JAEGER_ENDPOINT=http://localhost:14268/api/traces
```

### Auth Service (.env)
```env
# Database
DATABASE_URL=postgresql://auth_user:password@localhost:5432/auth_db

# Service Settings
SERVICE_NAME=auth-service
SERVICE_PORT=8001

# Email Settings
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=noreply@lokkitc.com
SMTP_PASSWORD=your-app-password
```

### Product Service (.env)
```env
# Database
DATABASE_URL=postgresql://product_user:password@localhost:5432/products_db

# Service Settings
SERVICE_NAME=product-service
SERVICE_PORT=8002

# File Storage
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=5242880  # 5MB
ALLOWED_IMAGE_TYPES=jpg,jpeg,png,webp

# External Services
AUTH_SERVICE_URL=http://auth-service:8001
```

### Order Service (.env)
```env
# Database
DATABASE_URL=postgresql://order_user:password@localhost:5432/orders_db

# Service Settings
SERVICE_NAME=order-service
SERVICE_PORT=8003

# External Services
AUTH_SERVICE_URL=http://auth-service:8001
PRODUCT_SERVICE_URL=http://product-service:8002
PAYMENT_SERVICE_URL=http://payment-service:8004
```

## 🤝 Участие в Разработке

1. Fork проекта
2. Создайте feature ветку (`git checkout -b feature/amazing-feature`)
3. Commit изменения (`git commit -m 'Add amazing feature'`)
4. Push в ветку (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📞 Контакты

- **Email**: lokkitcdev@gmail.com
- **Telegram**: @lokkitc
- **GitHub**: github.com/lokkitc

## 📄 Лицензия

Этот проект лицензирован под MIT License - см. файл [LICENSE](LICENSE) для деталей.

---

*Создано с ❤️ для сообщества геймеров*
