CREATE TABLE catalogs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    catalog_id INTEGER REFERENCES catalogs(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    category_id INTEGER REFERENCES categories(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    rating FLOAT,
    popularity INTEGER,
    embedding VECTOR(384),
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE skus (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    sku_code VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2),
    stock INTEGER,
    embedding VECTOR(384),
    dynamic_attributes JSONB DEFAULT '{}'
);

-- Indexes
CREATE INDEX ON categories USING GIN (dynamic_attributes);
CREATE INDEX ON products USING ivfflat (embedding vector_l2_ops);
CREATE INDEX ON products USING GIN (dynamic_attributes);
CREATE INDEX ON skus USING ivfflat (embedding vector_l2_ops);
CREATE INDEX ON skus USING GIN (dynamic_attributes);


-- Existing tables remain as defined earlier
CREATE TABLE pricing (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    sku_id INTEGER REFERENCES skus(id),
    price DECIMAL(10, 2) NOT NULL,
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    discount_percentage DECIMAL(5, 2),
    dynamic_attributes JSONB DEFAULT '{}', -- e.g., {"promo_code": "SAVE10"}
    CONSTRAINT price_scope CHECK ((product_id IS NOT NULL AND sku_id IS NULL) OR (product_id IS NULL AND sku_id IS NOT NULL))
);

CREATE TABLE images (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    sku_id INTEGER REFERENCES skus(id),
    url VARCHAR(255) NOT NULL,
    alt_text VARCHAR(255),
    is_primary BOOLEAN DEFAULT FALSE,
    dynamic_attributes JSONB DEFAULT '{}', -- e.g., {"angle": "front", "quality": "HD"}
    CONSTRAINT image_scope CHECK ((product_id IS NOT NULL AND sku_id IS NULL) OR (product_id IS NULL AND sku_id IS NOT NULL))
);

-- Indexes
CREATE INDEX ON pricing (product_id, sku_id);
CREATE INDEX ON images (product_id, sku_id);
CREATE INDEX ON pricing USING GIN (dynamic_attributes);
CREATE INDEX ON images USING GIN (dynamic_attributes);


CREATE TABLE promotions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    discount_percentage DECIMAL(5, 2),
    min_purchase DECIMAL(10, 2),
    max_discount DECIMAL(10, 2),
    applicable_to_product_ids INTEGER[],
    applicable_to_sku_ids INTEGER[],
    dynamic_attributes JSONB DEFAULT '{}', -- e.g., {"type": "seasonal", "target": "new_users"}
    CONSTRAINT valid_discount CHECK (discount_percentage >= 0 AND discount_percentage <= 100)
);

CREATE INDEX ON promotions USING GIN (dynamic_attributes);


CREATE TABLE promotions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    start_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_date TIMESTAMP,
    discount_percentage DECIMAL(5, 2),
    min_purchase DECIMAL(10, 2),
    max_discount DECIMAL(10, 2),
    applicable_to_product_ids INTEGER[],
    applicable_to_sku_ids INTEGER[],
    dynamic_attributes JSONB DEFAULT '{}', -- e.g., {"type": "seasonal", "target": "new_users"}
    CONSTRAINT valid_discount CHECK (discount_percentage >= 0 AND discount_percentage <= 100)
);

CREATE INDEX ON promotions USING GIN (dynamic_attributes);


-- Existing tables (summarized for context)
CREATE TABLE catalogs (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    catalog_type VARCHAR(50), -- e.g., "Retail", "B2B", "Seasonal"
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    catalog_id INTEGER REFERENCES catalogs(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    category_id INTEGER REFERENCES categories(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    rating FLOAT,
    popularity INTEGER,
    embedding VECTOR(384),
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE skus (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    sku_code VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2),
    stock INTEGER,
    embedding VECTOR(384),
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE sessions (
    token UUID PRIMARY KEY,
    user_info JSONB,
    store_type VARCHAR(50), -- e.g., "Online", "Marketplace", "Physical"
    country VARCHAR(50),
    currency VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP
);

-- New and Updated Tables for Orders
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    session_token UUID REFERENCES sessions(token) ON DELETE CASCADE,
    user_id UUID, -- Optional: Link to a user table if you have one
    order_number VARCHAR(50) UNIQUE NOT NULL, -- e.g., "ORD-2025-12345"
    store_type VARCHAR(50), -- e.g., "Online", "Marketplace"
    catalog_type VARCHAR(50), -- e.g., "Retail", "B2B"
    currency VARCHAR(10) DEFAULT 'USD',
    subtotal DECIMAL(10, 2) NOT NULL, -- Sum of item prices before discounts/taxes
    shipping_cost DECIMAL(10, 2) DEFAULT 0.00,
    tax_amount DECIMAL(10, 2) DEFAULT 0.00, -- Total tax (calculated based on jurisdiction)
    total_discount DECIMAL(10, 2) DEFAULT 0.00, -- Sum of all discounts
    total_amount DECIMAL(10, 2) NOT NULL, -- Final amount after taxes, shipping, discounts
    order_status VARCHAR(50), -- e.g., "Pending", "Processing", "Shipped", "Delivered", "Cancelled"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    submitted_at TIMESTAMP, -- When order is confirmed
    payment_status VARCHAR(50), -- e.g., "Pending", "Authorized", "Captured", "Failed"
    shipment_initiated_at TIMESTAMP,
    shipment_completed_at TIMESTAMP, -- Delivery date
    estimated_delivery_timestamp TIMESTAMP, -- ETA predicted by AI
    shipping_method VARCHAR(50), -- e.g., "Standard", "Express"
    origin_location VARCHAR(100), -- e.g., "Warehouse CA"
    destination_location VARCHAR(100), -- e.g., "Customer NY"
    billing_address JSONB, -- e.g., {"street": "123 Main St", "city": "NY", "country": "USA"}
    shipping_address JSONB, -- Separate from billing for flexibility
    tax_jurisdiction VARCHAR(50), -- e.g., "NY-US", for tax calculation
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
    sku_id INTEGER REFERENCES skus(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL, -- Price per unit at time of order
    subtotal DECIMAL(10, 2) NOT NULL, -- quantity * unit_price
    item_discount DECIMAL(10, 2) DEFAULT 0.00, -- Item-level discount
    tax_amount DECIMAL(10, 2) DEFAULT 0.00, -- Tax for this item
    total_amount DECIMAL(10, 2) NOT NULL, -- After discount and tax
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
    payment_method VARCHAR(50), -- e.g., "card", "paypal"
    payment_gateway VARCHAR(50), -- e.g., "Stripe", "PayPal"
    payment_gateway_score FLOAT DEFAULT 0.0, -- Risk score from gateway
    transaction_id VARCHAR(100), -- Gateway transaction ID
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(10),
    status VARCHAR(50), -- e.g., "Authorized", "Captured", "Failed"
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    captured_at TIMESTAMP,
    failed_at TIMESTAMP,
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE refunds (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
    payment_id INTEGER REFERENCES payments(id),
    refund_amount DECIMAL(10, 2) NOT NULL,
    return_reason VARCHAR(255),
    return_status VARCHAR(50), -- e.g., "Requested", "Processed", "Refunded", "Rejected"
    refund_initiated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    refund_accepted_at TIMESTAMP,
    refund_rejected_at TIMESTAMP,
    refund_settled_at TIMESTAMP,
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE shipments (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
    carrier VARCHAR(50), -- e.g., "FedEx", "UPS"
    tracking_number VARCHAR(100),
    shipping_method VARCHAR(50),
    origin_location VARCHAR(100),
    destination_location VARCHAR(100),
    shipment_status VARCHAR(50), -- e.g., "Initiated", "In Transit", "Delivered"
    initiated_at TIMESTAMP,
    estimated_delivery_at TIMESTAMP,
    delivered_at TIMESTAMP,
    dynamic_attributes JSONB DEFAULT '{}'
);

CREATE TABLE discounts (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
    order_item_id INTEGER REFERENCES order_items(id), -- NULL for order-level discounts
    discount_type VARCHAR(50), -- e.g., "Order", "Item", "Shipping"
    discount_code VARCHAR(50), -- e.g., "SAVE10"
    discount_amount DECIMAL(10, 2) NOT NULL,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    dynamic_attributes JSONB DEFAULT '{}'
);

-- Indexes for Performance
CREATE INDEX ON orders (session_token, created_at);
CREATE INDEX ON orders (order_status, payment_status);
CREATE INDEX ON order_items (order_id, sku_id);
CREATE INDEX ON payments (order_id, status);
CREATE INDEX ON refunds (order_id, return_status);
CREATE INDEX ON shipments (order_id, shipment_status);
CREATE INDEX ON discounts (order_id, discount_type);