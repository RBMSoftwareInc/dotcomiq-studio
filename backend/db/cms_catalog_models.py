# File: cms_catalog_models.py

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean, ForeignKey,
    CheckConstraint, Text, MetaData
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, declarative_base

CMSBase = declarative_base(metadata=MetaData(schema="publishing"))


# ------------------ CMS Catalog Models ------------------

class CMSCatalog(CMSBase):
    __tablename__ = 'catalogs'
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    dynamic_attributes = Column(JSONB, default={})
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    version_id = Column(Integer)
    live_version = Column(Integer)
    working_version = Column(Integer)
    status = Column(String(30), default='draft')
    is_head = Column(Boolean, default=False)
    parent_version_id = Column(Integer)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    project_id = Column(Integer)
    locked_by = Column(String(100))

    categories = relationship("CMSCategory", back_populates="catalog")


class CMSCategory(CMSBase):
    __tablename__ = 'categories'
    id = Column(Integer, primary_key=True)
    catalog_id = Column(Integer, ForeignKey("publishing.catalogs.id"))
    name = Column(String(100), nullable=False)
    description = Column(String)
    dynamic_attributes = Column(JSONB, default={})
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    version_id = Column(Integer)
    live_version = Column(Integer)
    working_version = Column(Integer)
    status = Column(String(30), default='draft')
    is_head = Column(Boolean, default=False)
    parent_version_id = Column(Integer)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    project_id = Column(Integer)
    locked_by = Column(String(100))

    catalog = relationship("CMSCatalog", back_populates="categories")
    products = relationship("CMSProduct", back_populates="category")


class CMSProduct(CMSBase):
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey("publishing.categories.id"))
    name = Column(String(100), nullable=False)
    description = Column(String)
    rating = Column(Float, default=0.0)
    popularity = Column(Integer, default=0)
    dynamic_attributes = Column(JSONB, default={})
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    version_id = Column(Integer)
    live_version = Column(Integer)
    working_version = Column(Integer)
    status = Column(String(30), default='draft')
    is_head = Column(Boolean, default=False)
    parent_version_id = Column(Integer)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    project_id = Column(Integer)
    locked_by = Column(String(100))

    category = relationship("CMSCategory", back_populates="products")
    skus = relationship("CMSSku", back_populates="product")
    images = relationship("CMSImage", back_populates="product")


class CMSSku(CMSBase):
    __tablename__ = 'skus'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("publishing.products.id"))
    sku_code = Column(String(100), nullable=False)
    price = Column(Float)
    stock = Column(Integer)
    dynamic_attributes = Column(JSONB, default={})
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    version_id = Column(Integer)
    live_version = Column(Integer)
    working_version = Column(Integer)
    status = Column(String(30), default='draft')
    is_head = Column(Boolean, default=False)
    parent_version_id = Column(Integer)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    project_id = Column(Integer)
    locked_by = Column(String(100))

    product = relationship("CMSProduct", back_populates="skus")
    images = relationship("CMSImage", back_populates="sku")


class CMSImage(CMSBase):
    __tablename__ = 'images'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("publishing.products.id"))
    sku_id = Column(Integer, ForeignKey("publishing.skus.id"))
    url = Column(String(255), nullable=False)
    alt_text = Column(String(255))
    is_primary = Column(Boolean, default=False)
    dynamic_attributes = Column(JSONB, default={})
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    version_id = Column(Integer)
    live_version = Column(Integer)
    working_version = Column(Integer)
    status = Column(String(30), default='draft')
    is_head = Column(Boolean, default=False)
    parent_version_id = Column(Integer)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    project_id = Column(Integer)
    locked_by = Column(String(100))

    product = relationship("CMSProduct", back_populates="images")
    sku = relationship("CMSSku", back_populates="images")


class CMSPricing(CMSBase):
    __tablename__ = 'pricing'
    __table_args__ = (
        CheckConstraint(
            '(product_id IS NOT NULL AND sku_id IS NULL) OR (product_id IS NULL AND sku_id IS NOT NULL)',
            name='price_scope'
        ),
        {'schema': 'publishing'}
    )

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("publishing.products.id"), nullable=True)
    sku_id = Column(Integer, ForeignKey("publishing.skus.id"), nullable=True)
    price = Column(Float, nullable=False)
    discount_percentage = Column(Float, default=0.0)
    dynamic_attributes = Column(JSONB, default={})

    # Publishing/versioning control
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    version_id = Column(Integer)
    live_version = Column(Integer)
    working_version = Column(Integer)
    status = Column(String(30), default='draft')
    is_head = Column(Boolean, default=False)
    parent_version_id = Column(Integer)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    project_id = Column(Integer)
    locked_by = Column(String(100))

    product = relationship("CMSProduct", backref="pricing")
    sku = relationship("CMSSku", backref="pricing")


class CMSPromotion(CMSBase):
    __tablename__ = 'promotions'
    __table_args__ = (
        CheckConstraint('discount_percentage >= 0 AND discount_percentage <= 100', name='valid_discount'),
        {'schema': 'publishing'}
    )

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(String)
    discount_percentage = Column(Float, default=0.0)
    min_purchase = Column(Float)
    max_discount = Column(Float)
    applicable_to_product_ids = Column(JSONB)
    applicable_to_sku_ids = Column(JSONB)
    dynamic_attributes = Column(JSONB, default={})

    # Publishing/versioning control
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    version_id = Column(Integer)
    live_version = Column(Integer)
    working_version = Column(Integer)
    status = Column(String(30), default='draft')
    is_head = Column(Boolean, default=False)
    parent_version_id = Column(Integer)
    created_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    project_id = Column(Integer)
    locked_by = Column(String(100))
