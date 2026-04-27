# Product Service

Микросервис управления товарами для интернет-магазина LampFactory.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python main.py
```

Сервис будет доступен по адресу: http://localhost:8081

## API Endpoints

### Публичные endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | `/api/v1/products` | Получить все активные товары |
| GET | `/api/v1/products/:id` | Получить товар по ID |

**Параметры фильтрации для GET /api/v1/products:**
- `skip` - пропуск (пагинация)
- `limit` - лимит (макс. 1000)
- `category` - категория
- `base_type` - тип цоколя (E27, E14, GU10)
- `min_power` / `max_power` - диапазон мощности
- `min_price` / `max_price` - диапазон цен
- `in_stock` - только товары в наличии

### Административные endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| POST | `/api/v1/admin/products` | Создать товар |
| PUT | `/api/v1/admin/products/:id` | Обновить товар |
| DELETE | `/api/v1/admin/products/:id` | Удалить товар (деактивировать) |
| GET | `/api/v1/admin/products` | Получить все товары (включая неактивные) |

## Примеры запросов

### Создать товар
```bash
curl -X POST http://localhost:8081/api/v1/admin/products \
  -H "Content-Type: application/json" \
  -d '{"sku":"LED-E27-10W","name":"LED лампа E27 10W","description":"Светодиодная лампа","price":199.00,"stock_quantity":500,"category":"LED лампы","base_type":"E27","power":10}'
```

### Получить все товары
```bash
curl http://localhost:8081/api/v1/products
```

### Получить товар по ID
```bash
curl http://localhost:8081/api/v1/products/1
```

### Обновить товар
```bash
curl -X PUT http://localhost:8081/api/v1/admin/products/1 \
  -H "Content-Type: application/json" \
  -d '{"stock_quantity":450}'
```

### Удалить товар
```bash
curl -X DELETE http://localhost:8081/api/v1/admin/products/1
```
