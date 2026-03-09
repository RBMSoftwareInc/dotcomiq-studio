from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, ForeignKey, CheckConstraint, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy import TypeDecorator, types
from extensions import db
import json

Base = declarative_base()


# Custom Vector type for pgvector
class Vector(TypeDecorator):
    impl = types.String

    def __init__(self, dimension):
        super(Vector, self).__init__()
        self.dimension = dimension

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        # Convert list to PostgreSQL vector string format
        return "[" + ",".join(map(str, value)) + "]"

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        # Convert PostgreSQL vector string back to list
        return json.loads(value)

    def copy(self, **kw):
        return Vector(self.dimension)


class Catalog(db.Model):
    __tablename__ = 'catalogs'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    dynamic_attributes = Column(JSONB, default={})

    categories = relationship("Category", back_populates="catalog")


class Category(db.Model):
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True)
    catalog_id = Column(Integer, ForeignKey('catalogs.id'))
    name = Column(String(100), nullable=False)
    description = Column(String)
    dynamic_attributes = Column(JSONB, default={})

    catalog = relationship("Catalog", back_populates="categories")
    products = relationship("Product", back_populates="category")


class Product(db.Model):
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey('categories.id'))
    name = Column(String(100), nullable=False)
    description = Column(String)
    rating = Column(Float, default=0.0)
    popularity = Column(Integer, default=0)
    embedding = Column(Vector(384))  # Use custom Vector type
    dynamic_attributes = Column(JSONB, default={})

    category = relationship("Category", back_populates="products")
    skus = relationship("SKU", back_populates="product")
    pricing = relationship("Pricing", back_populates="product", uselist=False)
    images = relationship("Image", back_populates="product")


class SKU(db.Model):
    __tablename__ = 'skus'

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    sku_code = Column(String(100), nullable=False)
    price = Column(Float)  # Maps to DECIMAL(10, 2)
    stock = Column(Integer)
    embedding = Column(Vector(384))  # Use custom Vector type
    dynamic_attributes = Column(JSONB, default={})

    product = relationship("Product", back_populates="skus")
    pricing = relationship("Pricing", back_populates="sku", uselist=False)
    images = relationship("Image", back_populates="sku")


class Pricing(db.Model):
    __tablename__ = 'pricing'

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    sku_id = Column(Integer, ForeignKey('skus.id'))
    price = Column(Float, nullable=False)  # Maps to DECIMAL(10, 2)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime)
    discount_percentage = Column(Float, default=0.0)  # Maps to DECIMAL(5, 2)
    dynamic_attributes = Column(JSONB, default={})

    __table_args__ = (
        CheckConstraint('(product_id IS NOT NULL AND sku_id IS NULL) OR (product_id IS NULL AND sku_id IS NOT NULL)',
                        name='price_scope'),
    )

    product = relationship("Product", back_populates="pricing")
    sku = relationship("SKU", back_populates="pricing")


class Image(db.Model):
    __tablename__ = 'images'
    __table_args__ = (
        CheckConstraint('(product_id IS NOT NULL AND sku_id IS NULL) OR (product_id IS NULL AND sku_id IS NOT NULL)',
                        name='image_scope'),
        {'extend_existing': True}
    )
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    sku_id = Column(Integer, ForeignKey('skus.id'))
    url = Column(String(255), nullable=False)
    alt_text = Column(String(255))
    is_primary = Column(Boolean, default=False)
    dynamic_attributes = Column(JSONB, default={})

    product = relationship("Product", back_populates="images")
    sku = relationship("SKU", back_populates="images")


class Promotion(db.Model):
    __tablename__ = 'promotions'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String)
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime)
    discount_percentage = Column(Float, default=0.0)  # Maps to DECIMAL(5, 2)
    min_purchase = Column(Float)  # Maps to DECIMAL(10, 2)
    max_discount = Column(Float)  # Maps to DECIMAL(10, 2)
    applicable_to_product_ids = Column(ARRAY(Integer))
    applicable_to_sku_ids = Column(ARRAY(Integer))
    dynamic_attributes = Column(JSONB, default={})

    __table_args__ = (
        CheckConstraint('discount_percentage >= 0 AND discount_percentage <= 100', name='valid_discount'),
    )
