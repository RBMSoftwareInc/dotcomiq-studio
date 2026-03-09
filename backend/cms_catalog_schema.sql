
-- File: cms_catalog_schema.sql – PostgreSQL DDL for cms_publishing schema

CREATE SCHEMA IF NOT EXISTS cms_publishing;

-- Catalogs
CREATE TABLE cms_publishing.catalogs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    dynamic_attributes JSONB DEFAULT '{}',
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    version_id INTEGER,
    live_version INTEGER,
    working_version INTEGER,
    status VARCHAR(30) DEFAULT 'draft',
    is_head BOOLEAN DEFAULT FALSE,
    parent_version_id INTEGER,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    project_id INTEGER,
    locked_by VARCHAR(100)
);

-- Categories
CREATE TABLE cms_publishing.categories (
    id SERIAL PRIMARY KEY,
    catalog_id INTEGER REFERENCES cms_publishing.catalogs(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    dynamic_attributes JSONB DEFAULT '{}',
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    version_id INTEGER,
    live_version INTEGER,
    working_version INTEGER,
    status VARCHAR(30) DEFAULT 'draft',
    is_head BOOLEAN DEFAULT FALSE,
    parent_version_id INTEGER,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    project_id INTEGER,
    locked_by VARCHAR(100)
);

-- Products
CREATE TABLE cms_publishing.products (
    id SERIAL PRIMARY KEY,
    category_id INTEGER REFERENCES cms_publishing.categories(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    rating FLOAT DEFAULT 0.0,
    popularity INTEGER DEFAULT 0,
    dynamic_attributes JSONB DEFAULT '{}',
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    version_id INTEGER,
    live_version INTEGER,
    working_version INTEGER,
    status VARCHAR(30) DEFAULT 'draft',
    is_head BOOLEAN DEFAULT FALSE,
    parent_version_id INTEGER,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    project_id INTEGER,
    locked_by VARCHAR(100)
);

-- SKUs
CREATE TABLE cms_publishing.skus (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES cms_publishing.products(id),
    sku_code VARCHAR(100) NOT NULL,
    price FLOAT,
    stock INTEGER,
    dynamic_attributes JSONB DEFAULT '{}',
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    version_id INTEGER,
    live_version INTEGER,
    working_version INTEGER,
    status VARCHAR(30) DEFAULT 'draft',
    is_head BOOLEAN DEFAULT FALSE,
    parent_version_id INTEGER,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    project_id INTEGER,
    locked_by VARCHAR(100)
);

-- Pricing
CREATE TABLE cms_publishing.pricing (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES cms_publishing.products(id),
    sku_id INTEGER REFERENCES cms_publishing.skus(id),
    price FLOAT NOT NULL,
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    discount_percentage FLOAT DEFAULT 0.0,
    dynamic_attributes JSONB DEFAULT '{}',
    CONSTRAINT price_scope CHECK (
        (product_id IS NOT NULL AND sku_id IS NULL) OR
        (product_id IS NULL AND sku_id IS NOT NULL)
    )
);

-- Images
CREATE TABLE cms_publishing.images (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES cms_publishing.products(id),
    sku_id INTEGER REFERENCES cms_publishing.skus(id),
    url VARCHAR(255) NOT NULL,
    alt_text VARCHAR(255),
    is_primary BOOLEAN DEFAULT FALSE,
    dynamic_attributes JSONB DEFAULT '{}',
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    version_id INTEGER,
    live_version INTEGER,
    working_version INTEGER,
    status VARCHAR(30) DEFAULT 'draft',
    is_head BOOLEAN DEFAULT FALSE,
    parent_version_id INTEGER,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    project_id INTEGER,
    locked_by VARCHAR(100)
);

-- Promotions
CREATE TABLE cms_publishing.promotions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    discount_percentage FLOAT DEFAULT 0.0,
    min_purchase FLOAT,
    max_discount FLOAT,
    applicable_to_product_ids JSONB,
    applicable_to_sku_ids JSONB,
    dynamic_attributes JSONB DEFAULT '{}',
    version_id INTEGER,
    live_version INTEGER,
    working_version INTEGER,
    status VARCHAR(30) DEFAULT 'draft',
    is_head BOOLEAN DEFAULT FALSE,
    parent_version_id INTEGER,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    project_id INTEGER,
    locked_by VARCHAR(100),
    CONSTRAINT valid_discount CHECK (
        discount_percentage >= 0 AND discount_percentage <= 100
    )
);
