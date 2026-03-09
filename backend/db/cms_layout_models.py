from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from extensions import db

# Junction table for Store-CMSCatalog many-to-many relationship
store_catalogs = db.Table(
    'store_catalogs',
    db.Column('store_id', db.Integer, db.ForeignKey('publishing.cms_stores.id'), primary_key=True),
    db.Column('catalog_id', db.Integer, db.ForeignKey('publishing.cms_catalogs.id'), primary_key=True),
    schema='publishing'
)

# Junction table for Layout-PageType many-to-many relationship
layout_page_types = db.Table(
    'layout_page_types',
    db.Column('layout_id', db.Integer, db.ForeignKey('publishing.cms_layouts.id'), primary_key=True),
    db.Column('page_type_id', db.Integer, db.ForeignKey('publishing.cms_page_types.id'), primary_key=True),
    schema='publishing'
)

# Junction table for Layout-DataWidget many-to-many relationship
layout_data_widget_association = db.Table(
    'layout_data_widget_association',
    db.Column('layout_id', db.Integer, db.ForeignKey('publishing.cms_layouts.id'), primary_key=True),
    db.Column('data_widget_id', db.Integer, db.ForeignKey('publishing.cms_data_widgets.id'), primary_key=True),
    schema='publishing'
)


class Store(db.Model):
    __tablename__ = 'cms_stores'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    domain = db.Column(db.String(100), nullable=True, unique=True)
    config = db.Column(JSONB, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    layouts = db.relationship('Layout', backref='store', lazy='dynamic')
    storefront_configs = db.relationship('StorefrontConfig', backref='store', lazy='dynamic')
    catalogs = db.relationship('CMSCatalog', secondary=store_catalogs, backref=db.backref('stores', lazy='dynamic'))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'domain': self.domain,
            'config': self.config,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'layout_ids': [layout.id for layout in self.layouts.all()],
            'storefront_config_ids': [config.id for config in self.storefront_configs.all()],
            'catalog_ids': [catalog.id for catalog in self.catalogs]
        }


class StorefrontConfig(db.Model):
    __tablename__ = 'cms_storefront_configs'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    store_id = db.Column(db.Integer, db.ForeignKey('publishing.cms_stores.id'), nullable=False)
    theme = db.Column(JSONB, nullable=True)
    layout_config = db.Column(JSONB, nullable=True)
    cart_config = db.Column(JSONB, nullable=True)
    checkout_config = db.Column(JSONB, nullable=True)
    seo_config = db.Column(JSONB, nullable=True)
    catalog_config = db.Column(JSONB, nullable=True)
    profile_config = db.Column(JSONB, nullable=True)
    misc_config = db.Column(JSONB, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'store_id': self.store_id,
            'theme': self.theme,
            'layout_config': self.layout_config,
            'cart_config': self.cart_config,
            'checkout_config': self.checkout_config,
            'seo_config': self.seo_config,
            'catalog_config': self.catalog_config,
            'profile_config': self.profile_config,
            'misc_config': self.misc_config,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class CMSCatalog(db.Model):
    __tablename__ = 'cms_catalogs'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


class PageType(db.Model):
    __tablename__ = 'cms_page_types'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    type = db.Column(db.String(50), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    layouts = db.relationship(
        'Layout',
        secondary=layout_page_types,
        back_populates='page_types',
        lazy='dynamic'
    )

    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'description': self.description,
            'category': self.category,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'layout_ids': [layout.id for layout in self.layouts.all()]
        }


class DataWidget(db.Model):
    __tablename__ = 'cms_data_widgets'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    type = db.Column(db.String(50), nullable=False, unique=True)
    config = db.Column(JSONB, nullable=False)
    version = db.Column(db.Integer, nullable=False, default=1)
    is_active = db.Column(db.Boolean, default=True)
    page_types = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    layouts = db.relationship(
        'Layout',
        secondary=layout_data_widget_association,
        back_populates='data_widgets',
        lazy='dynamic'
    )
    fragments = db.relationship('Fragment', backref='widget', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'config': self.config,
            'version': self.version,
            'is_active': self.is_active,
            'page_types': self.page_types.split(',') if self.page_types else [],
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'layout_ids': [layout.id for layout in self.layouts.all()],
            'fragment_ids': [fragment.id for fragment in self.fragments.all()]
        }


class Designer(db.Model):
    __tablename__ = 'cms_designers'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    layouts = db.relationship('Layout', backref='designer', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'layout_ids': [layout.id for layout in self.layouts.all()]
        }


class Layout(db.Model):
    __tablename__ = 'cms_layouts'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    store_id = db.Column(db.Integer, db.ForeignKey('publishing.cms_stores.id'), nullable=False)
    designer_id = db.Column(db.Integer, db.ForeignKey('publishing.cms_designers.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    structure = db.Column(JSONB, nullable=False)
    version = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), nullable=False, default='Draft')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    icon = db.Column(db.String(50), nullable=False)
    tones = db.Column(JSONB, nullable=False)
    store_types = db.Column(JSONB, nullable=False)
    is_custom = db.Column(db.Boolean, nullable=False, default=False)

    page_types = db.relationship(
        'PageType',
        secondary=layout_page_types,
        back_populates='layouts',
        lazy='dynamic'
    )
    data_widgets = db.relationship(
        'DataWidget',
        secondary=layout_data_widget_association,
        back_populates='layouts'
    )
    fragments = db.relationship('Fragment', backref='layout', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'store_id': self.store_id,
            'designer_id': self.designer_id,
            'name': self.name,
            'structure': self.structure,
            'version': self.version,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'icon': self.icon,
            'tones': self.tones,
            'store_types': self.store_types,
            'page_type_ids': [page_type.id for page_type in self.page_types.all()],
            'data_widget_ids': [widget.id for widget in self.data_widgets],
            'fragment_ids': [fragment.id for fragment in self.fragments.order_by(Fragment.order_num).all()],
            'is_custom': self.is_custom
        }


class Fragment(db.Model):
    __tablename__ = 'cms_fragments'
    __table_args__ = {'schema': 'publishing'}

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    layout_id = db.Column(db.Integer, db.ForeignKey('publishing.cms_layouts.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    style = db.Column(JSONB, nullable=False)
    data_widget_id = db.Column(db.Integer, db.ForeignKey('publishing.cms_data_widgets.id'), nullable=True)
    order_num = db.Column(db.Integer, nullable=False, default=0)
    version = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), nullable=False, default='Active')
    is_user_defined = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    data_widget = db.relationship('DataWidget', back_populates='fragments')

    def to_dict(self):
        return {
            'id': self.id,
            'layout_id': self.layout_id,
            'name': self.name,
            'style': self.style,
            'widget': str(self.data_widget_id) if self.data_widget_id is not None else None,
            'order_num': self.order_num,
            'version': self.version,
            'status': self.status,
            'is_user_defined': self.is_user_defined,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
