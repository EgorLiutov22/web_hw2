from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, ForeignKey, Enum, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import enum
import httpx

DATABASE_URL = "sqlite:///./orders.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class OrderStatus(str, enum.Enum):
    new = "new"
    processing = "processing"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, index=True, nullable=False)
    customer_name = Column(String, nullable=False)
    customer_phone = Column(String, nullable=False)
    customer_email = Column(String, nullable=True)
    delivery_address = Column(String, nullable=False)
    city = Column(String, nullable=True)
    street = Column(String, nullable=True)
    building = Column(String, nullable=True)
    entrance = Column(String, nullable=True)
    floor = Column(String, nullable=True)
    apartment = Column(String, nullable=True)
    delivery_method = Column(String, default="courier")
    delivery_cost = Column(Float, default=0.0)
    payment_method = Column(String, default="cash")
    status = Column(String, default=OrderStatus.new.value)
    comment = Column(Text, nullable=True)
    total_amount = Column(Float, default=0.0)
    promo_code = Column(String, nullable=True)
    discount = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, nullable=False)
    product_name = Column(String, nullable=False)
    product_sku = Column(String, nullable=True)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    total = Column(Float, nullable=False)

    order = relationship("Order", back_populates="items")


Base.metadata.create_all(bind=engine)


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int = 1


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    product_sku: Optional[str]
    quantity: int
    price: float
    total: float

    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    customer_name: str
    customer_phone: str
    customer_email: Optional[str] = None
    delivery_address: str
    city: Optional[str] = "Москва"
    street: Optional[str] = None
    building: Optional[str] = None
    entrance: Optional[str] = None
    floor: Optional[str] = None
    apartment: Optional[str] = None
    delivery_method: Optional[str] = "courier"
    payment_method: Optional[str] = "cash"
    items: List[OrderItemCreate]
    comment: Optional[str] = None
    promo_code: Optional[str] = None


class OrderUpdateStatus(BaseModel):
    status: str


class OrderResponse(BaseModel):
    id: int
    order_number: str
    customer_name: str
    customer_phone: str
    customer_email: Optional[str]
    delivery_address: str
    city: Optional[str]
    street: Optional[str]
    building: Optional[str]
    entrance: Optional[str]
    floor: Optional[str]
    apartment: Optional[str]
    delivery_method: str
    delivery_cost: float
    payment_method: str
    status: str
    comment: Optional[str]
    total_amount: float
    promo_code: Optional[str]
    discount: float
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True


app = FastAPI(title="Order Service API", version="1.0.0")

PRODUCT_SERVICE_URL = "http://localhost:8081"


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_order_number(db):
    last_order = db.query(Order).order_by(Order.id.desc()).first()
    if last_order:
        last_num = int(last_order.order_number.split("-")[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"ORD-2026-{new_num:04d}"


async def get_product_from_service(product_id: int):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{PRODUCT_SERVICE_URL}/api/v1/products/{product_id}")
            if response.status_code == 200:
                return response.json()
            return None
    except:
        return None


@app.post("/api/v1/orders", response_model=OrderResponse, status_code=201)
async def create_order(order: OrderCreate):
    db = SessionLocal()
    try:
        order_number = generate_order_number(db)
        
        items_data = []
        total_amount = 0.0
        
        for item in order.items:
            product = await get_product_from_service(item.product_id)
            
            if product:
                price = product.get("price", 0)
                product_name = product.get("name", f"Product {item.product_id}")
                product_sku = product.get("sku", "")
            else:
                db_product = db.query(Product).filter(Product.id == item.product_id).first()
                if db_product:
                    price = db_product.price
                    product_name = db_product.name
                    product_sku = db_product.sku
                else:
                    price = 0
                    product_name = f"Product {item.product_id}"
                    product_sku = ""
            
            item_total = price * item.quantity
            total_amount += item_total
            
            items_data.append({
                "product_id": item.product_id,
                "product_name": product_name,
                "product_sku": product_sku,
                "quantity": item.quantity,
                "price": price,
                "total": item_total
            })
        
        discount = 0.0
        if order.promo_code:
            if order.promo_code.upper() == "SALE10":
                discount = total_amount * 0.1
            elif order.promo_code.upper() == "SALE20":
                discount = total_amount * 0.2
        
        delivery_cost = 0.0 if total_amount - discount >= 1000 else 300.0
        
        final_total = total_amount - discount + delivery_cost
        
        new_order = Order(
            order_number=order_number,
            customer_name=order.customer_name,
            customer_phone=order.customer_phone,
            customer_email=order.customer_email,
            delivery_address=order.delivery_address,
            city=order.city,
            street=order.street,
            building=order.building,
            entrance=order.entrance,
            floor=order.floor,
            apartment=order.apartment,
            delivery_method=order.delivery_method,
            delivery_cost=delivery_cost,
            payment_method=order.payment_method,
            comment=order.comment,
            total_amount=final_total,
            promo_code=order.promo_code,
            discount=discount
        )
        
        db.add(new_order)
        db.commit()
        db.refresh(new_order)
        
        for item_data in items_data:
            order_item = OrderItem(
                order_id=new_order.id,
                **item_data
            )
            db.add(order_item)
        
        db.commit()
        db.refresh(new_order)
        
        return new_order
    finally:
        db.close()


@app.get("/api/v1/orders", response_model=List[OrderResponse])
def get_all_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None
):
    db = SessionLocal()
    try:
        query = db.query(Order)
        if status:
            query = query.filter(Order.status == status)
        orders = query.offset(skip).limit(limit).all()
        return orders
    finally:
        db.close()


@app.get("/api/v1/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int):
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        return order
    finally:
        db.close()


@app.patch("/api/v1/orders/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, status_update: OrderUpdateStatus):
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        valid_statuses = [s.value for s in OrderStatus]
        if status_update.status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Valid values: {valid_statuses}")
        
        order.status = status_update.status
        order.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(order)
        return order
    finally:
        db.close()


@app.delete("/api/v1/orders/{order_id}", status_code=204)
def cancel_order(order_id: int):
    db = SessionLocal()
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        
        order.status = OrderStatus.cancelled.value
        order.updated_at = datetime.utcnow()
        db.commit()
        return None
    finally:
        db.close()


class Product(Base):
    __tablename__ = "products_temp"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, nullable=False, default=0)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8082)
