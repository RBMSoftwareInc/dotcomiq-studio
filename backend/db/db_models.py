from extensions import db
from sqlalchemy.dialects.postgresql import JSON

from datetime import datetime


class UserConfig(db.Model):
    __tablename__ = 'user_configs'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128))
    email = db.Column(db.String(128), unique=True)
    company = db.Column(db.String(128))
    company_size = db.Column(db.String(64))
    purpose = db.Column(db.Text)

    store_type = db.Column(db.String(128))
    country = db.Column(db.String(64))
    currency = db.Column(db.String(32))
    timezone = db.Column(db.String(64))

    delivery_profile = db.Column(db.String(128))  # E.g. 'Fast', 'Balanced'
    product_size_behavior = db.Column(db.String(128))  # E.g. 'Large Items'
    ai_focus_areas = db.Column(db.ARRAY(db.String))  # ['ETA', 'Personalization']

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ImageEntry(db.Model):
    __tablename__ = 'images'
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    filepath = db.Column(db.String(300), nullable=False)
    embedding = db.Column(JSON, nullable=False)


class VSSLog(db.Model):
    __tablename__ = 'vss_logs'
    id = db.Column(db.Integer, primary_key=True)
    uploaded_filename = db.Column(db.String(200))
    top_matches = db.Column(JSON)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())


from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB
from typing import Optional
from datetime import datetime

Base = declarative_base()


class Session(Base):
    __tablename__ = 'sessions'

    token = Column(String(36), primary_key=True)  # UUID as string
    user_info = Column(JSONB)  # Stores user details (e.g., name, preferences)
    store_type = Column(String(50))  # e.g., "Online", "Marketplace"
    country = Column(String(50))  # User’s location for shipping/tax
    currency = Column(String(10), default='USD')  # e.g., "USD", "EUR"
    created_at = Column(DateTime, default=datetime.now)
    expires_at = Column(DateTime)  # When the session expires

    orders = relationship("Order", back_populates="session")
    interactions = relationship("Interaction", back_populates="session")


class Interaction(Base):
    __tablename__ = 'interactions'

    id = Column(Integer, primary_key=True)
    query = Column(String)  # User’s input (e.g., "place order with red shirt")
    action = Column(String)  # e.g., "order_placed", "search", "payment"
    sku_id = Column(Integer, ForeignKey('skus.id'))  # Optional SKU link
    product_id = Column(Integer, ForeignKey('products.id'))  # Optional product link
    session_token = Column(String(36), ForeignKey('sessions.token'))
    details = Column(JSONB)  # Additional data (e.g., {"risk_score": 0.8})
    timestamp = Column(DateTime, default=datetime.now)

    session = relationship("Session", back_populates="interactions")
    sku = relationship("SKU")
    product = relationship("Product")
