from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, CheckConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from datetime import datetime

Base = declarative_base()


# Existing models (Catalog, Category, Product, SKU, Session, Interaction) remain

class Order(Base):
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    session_token = Column(String(36), ForeignKey('sessions.token'), nullable=False)
    user_id = Column(String(36))
    order_number = Column(String(50), unique=True, nullable=False)
    store_type = Column(String(50))
    catalog_type = Column(String(50))
    currency = Column(String(10), default='USD')
    subtotal = Column(Float, nullable=False)
    shipping_cost = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    total_discount = Column(Float, default=0.0)
    total_amount = Column(Float, nullable=False)
    order_status = Column(String(50))
    created_at = Column(DateTime, default=datetime.now)
    submitted_at = Column(DateTime)
    payment_status = Column(String(50))
    shipment_initiated_at = Column(DateTime)
    shipment_completed_at = Column(DateTime)
    estimated_delivery_timestamp = Column(DateTime)
    shipping_method = Column(String(50))
    origin_location = Column(String(100))
    destination_location = Column(String(100))
    billing_address = Column(JSONB)
    shipping_address = Column(JSONB)
    tax_jurisdiction = Column(String(50))
    dynamic_attributes = Column(JSONB, default={})

    session = relationship("Session", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
    payments = relationship("Payment", back_populates="order")
    refunds = relationship("Refund", back_populates="order")
    shipments = relationship("Shipment", back_populates="order")
    discounts = relationship("Discount", back_populates="order")


class OrderItem(Base):
    __tablename__ = 'order_items'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    sku_id = Column(Integer, ForeignKey('skus.id'))
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    subtotal = Column(Float, nullable=False)
    item_discount = Column(Float, default=0.0)
    tax_amount = Column(Float, default=0.0)
    total_amount = Column(Float, nullable=False)
    dynamic_attributes = Column(JSONB, default={})

    order = relationship("Order", back_populates="items")
    sku = relationship("SKU")
    product = relationship("Product")
    discounts = relationship("Discount", back_populates="order_item")


class Payment(Base):
    __tablename__ = 'payments'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    payment_method = Column(String(50))
    payment_gateway = Column(String(50))
    payment_gateway_score = Column(Float, default=0.0)
    transaction_id = Column(String(100))
    amount = Column(Float, nullable=False)
    currency = Column(String(10))
    status = Column(String(50))
    created_at = Column(DateTime, default=datetime.now)
    captured_at = Column(DateTime)
    failed_at = Column(DateTime)
    dynamic_attributes = Column(JSONB, default={})

    order = relationship("Order", back_populates="payments")
    refunds = relationship("Refund", back_populates="payment")


class Refund(Base):
    __tablename__ = 'refunds'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    payment_id = Column(Integer, ForeignKey('payments.id'))
    refund_amount = Column(Float, nullable=False)
    return_reason = Column(String(255))
    return_status = Column(String(50))
    refund_initiated_at = Column(DateTime, default=datetime.now)
    refund_accepted_at = Column(DateTime)
    refund_rejected_at = Column(DateTime)
    refund_settled_at = Column(DateTime)
    dynamic_attributes = Column(JSONB, default={})

    order = relationship("Order", back_populates="refunds")
    payment = relationship("Payment", back_populates="refunds")


class Shipment(Base):
    __tablename__ = 'shipments'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    carrier = Column(String(50))
    tracking_number = Column(String(100))
    shipping_method = Column(String(50))
    origin_location = Column(String(100))
    destination_location = Column(String(100))
    shipment_status = Column(String(50))
    initiated_at = Column(DateTime)
    estimated_delivery_at = Column(DateTime)
    delivered_at = Column(DateTime)
    dynamic_attributes = Column(JSONB, default={})

    order = relationship("Order", back_populates="shipments")


class Discount(Base):
    __tablename__ = 'discounts'
    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False)
    order_item_id = Column(Integer, ForeignKey('order_items.id'))
    discount_type = Column(String(50))
    discount_code = Column(String(50))
    discount_amount = Column(Float, nullable=False)
    applied_at = Column(DateTime, default=datetime.now)
    dynamic_attributes = Column(JSONB, default={})

    order = relationship("Order", back_populates="discounts")
    order_item = relationship("OrderItem", back_populates="discounts")
