-- Create the database
CREATE DATABASE storefront_config_db;
\c storefront_config_db;

-- Store Types Table
CREATE TABLE store_types (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE, -- e.g., 'Business to Consumer', 'Business to Business'
    description TEXT
);

-- Insert predefined store types
INSERT INTO store_types (name, description) VALUES
('Business to Consumer', 'B2C store type for businesses selling to consumers'),
('Business to Business', 'B2B store type for businesses selling to other businesses'),
('Direct to Consumer', 'D2C store type for brands selling directly to consumers'),
('Consumer to Consumer', 'C2C store type for consumers selling to other consumers'),
('Business to Government', 'B2G store type for businesses selling to government entities'),
('Consumer to Business', 'C2B store type for consumers selling to businesses');

-- Stores Table (to associate configurations with a store and its type)
CREATE TABLE stores (
    id SERIAL PRIMARY KEY,
    store_type_id INTEGER NOT NULL REFERENCES store_types(id),
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Configurations Table (to store all configurations for a store)
CREATE TABLE storefront_configs (
    id SERIAL PRIMARY KEY,
    store_id INTEGER NOT NULL REFERENCES stores(id),
    theme JSONB NOT NULL,           -- Store styling and branding
    layout_config JSONB NOT NULL,   -- Layout and widgets
    cart_config JSONB NOT NULL,     -- Cart settings
    checkout_config JSONB NOT NULL, -- Checkout settings
    seo_config JSONB NOT NULL,      -- SEO and analytics settings
    catalog_config JSONB NOT NULL,  -- Catalog and browse settings
    profile_config JSONB NOT NULL,  -- User profiles settings
    misc_config JSONB NOT NULL,     -- Miscellaneous settings (About Us, Contact Us, etc.)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Catalogs Table (to store catalog data)
CREATE TABLE catalogs (
    id SERIAL PRIMARY KEY,
    store_id INTEGER NOT NULL REFERENCES stores(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Selected Catalogs Junction Table (to associate stores with selected catalogs)
CREATE TABLE store_catalogs (
    store_id INTEGER NOT NULL REFERENCES stores(id),
    catalog_id INTEGER NOT NULL REFERENCES catalogs(id),
    PRIMARY KEY (store_id, catalog_id)
);

-- Create an index for faster lookups
CREATE INDEX idx_storefront_configs_store_id ON storefront_configs(store_id);
CREATE INDEX idx_catalogs_store_id ON catalogs(store_id);