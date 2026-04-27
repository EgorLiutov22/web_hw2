# Order Service

Микросервис управления заказами для интернет-магазина LampFactory.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python main.py
```

Сервис будет доступен по адресу: http://localhost:8082

**Важно:** Для полной работы требуется запущенный Product Service на порту 8081.

## API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| POST | `/api/v1/orders` | Создать заказ |
| GET | `/api/v1/orders` | Получить все заказы |
| GET | `/api/v1/orders/:id` | Получить заказ по ID |
| PATCH | `/api/v1/orders/:id/status` | Обновить статус заказа |
| DELETE | `/api/v1/orders/:id` | Отменить заказ |

## Статусы заказов

- `new` - Новый
- `processing` - В работе
- `shipped` - Отправлен
- `delivered` - Доставлен
- `cancelled` - Отменён

## Примеры запросов

### Создать заказ
```bash
curl -X POST http://localhost:8082/api/v1/orders \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name":"Иван Иванов",
    "customer_phone":"+79991234567",
    "delivery_address":"г. Москва, ул. Ленина, 25",
    "city":"Москва",
    "street":"Ленина",
    "building":"25",
    "entrance":"3",
    "floor":"5",
    "apartment":"42",
    "delivery_method":"courier",
    "payment_method":"card",
    "items":[{"product_id":1,"quantity":2},{"product_id":2,"quantity":1}],
    "comment":"Позвонить за час"
  }'
```

### Получить все заказы
```bash
curl http://localhost:8082/api/v1/orders
```

### Получить заказ по ID
```bash
curl http://localhost:8082/api/v1/orders/1
```

### Обновить статус заказа
```bash
curl -X PATCH http://localhost:8082/api/v1/orders/1/status \
  -H "Content-Type: application/json" \
  -d '{"status":"processing"}'
```

### Отменить заказ
```bash
curl -X DELETE http://localhost:8082/api/v1/orders/1
```

## Промокоды

- `SALE10` - скидка 10%
- `SALE20` - скидка 20%

**Бесплатная доставка** при заказе от 1000₽.
