# LampFactory - Интернет-магазин лампочек

Микросервисная архитектура для интернет-магазина LampFactory.

## Микросервисы

### 1. Product Service (порт 8081)
Управление товарами (товары, категории, остатки).

**Документация:** [product-service/README.md](./product-service/README.md)

### 2. Order Service (порт 8082)
Управление заказами (создание, статусы, доставка).

**Документация:** [order-service/README.md](./order-service/README.md)

## Быстрый старт

### 1. Запуск Product Service
```bash
cd product-service
pip install -r requirements.txt
python main.py
```

### 2. Запуск Order Service (в отдельном терминале)
```bash
cd order-service
pip install -r requirements.txt
python main.py
```

## Тестирование API

Используйте Postman коллекции:
- `product-service/Product Service API.postman_collection.json`
- `order-service/Order Service API.postman_collection.json`

## База данных

Каждый сервис использует SQLite:
- `product-service/products.db`
- `order-service/orders.db`
