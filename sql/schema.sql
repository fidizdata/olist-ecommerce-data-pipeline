CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.customers (
    customer_id varchar(32) NOT NULL,
    customer_unique_id varchar(32) NOT NULL,
    customer_zip_code_prefix varchar(5) NOT NULL,
    customer_city text NOT NULL,
    customer_state text NOT NULL,
    PRIMARY KEY (customer_id)
);

CREATE TABLE IF NOT EXISTS raw.sellers (
    seller_id varchar(32) NOT NULL,
    seller_zip_code_prefix varchar(5) NOT NULL,
    seller_city text NOT NULL,
    seller_state text NOT NULL,
    PRIMARY KEY (seller_id)
);

-- Category translations cover only part of the source data.
CREATE TABLE IF NOT EXISTS raw.products (
    product_id varchar(32) NOT NULL,
    product_category_name text,
    product_name_lenght integer,
    product_description_lenght integer,
    product_photos_qty integer,
    product_weight_g integer,
    product_length_cm integer,
    product_height_cm integer,
    product_width_cm integer,
    PRIMARY KEY (product_id)
);

CREATE TABLE IF NOT EXISTS raw.product_category_name_translation (
    product_category_name text NOT NULL,
    product_category_name_english text NOT NULL,
    PRIMARY KEY (product_category_name)
);

-- A postal prefix identifies multiple observations.
CREATE TABLE IF NOT EXISTS raw.geolocation (
    geolocation_zip_code_prefix varchar(5) NOT NULL,
    geolocation_lat numeric NOT NULL,
    geolocation_lng numeric NOT NULL,
    geolocation_city text NOT NULL,
    geolocation_state text NOT NULL,
    PRIMARY KEY (geolocation_zip_code_prefix, geolocation_lat, geolocation_lng, geolocation_city, geolocation_state)
);

CREATE TABLE IF NOT EXISTS raw.marketing_qualified_leads (
    mql_id varchar(32) NOT NULL,
    first_contact_date date NOT NULL,
    landing_page_id varchar(32) NOT NULL,
    origin text,
    PRIMARY KEY (mql_id)
);

CREATE TABLE IF NOT EXISTS raw.orders (
    order_id varchar(32) NOT NULL,
    customer_id varchar(32) NOT NULL,
    order_status text NOT NULL,
    order_purchase_timestamp timestamp without time zone NOT NULL,
    order_approved_at timestamp without time zone,
    order_delivered_carrier_date timestamp without time zone,
    order_delivered_customer_date timestamp without time zone,
    order_estimated_delivery_date timestamp without time zone NOT NULL,
    PRIMARY KEY (order_id),
    FOREIGN KEY (customer_id) REFERENCES raw.customers (customer_id)
);

-- Seller IDs can refer to sellers absent from the e-commerce dataset.
CREATE TABLE IF NOT EXISTS raw.closed_deals (
    mql_id varchar(32) NOT NULL,
    seller_id varchar(32) NOT NULL,
    sdr_id varchar(32) NOT NULL,
    sr_id varchar(32) NOT NULL,
    won_date timestamp without time zone NOT NULL,
    business_segment text,
    lead_type text,
    lead_behaviour_profile text,
    has_company boolean,
    has_gtin boolean,
    average_stock text,
    business_type text,
    declared_product_catalog_size integer,
    declared_monthly_revenue numeric NOT NULL,
    PRIMARY KEY (mql_id),
    FOREIGN KEY (mql_id) REFERENCES raw.marketing_qualified_leads (mql_id)
);

CREATE TABLE IF NOT EXISTS raw.order_items (
    order_id varchar(32) NOT NULL,
    order_item_id integer NOT NULL,
    product_id varchar(32) NOT NULL,
    seller_id varchar(32) NOT NULL,
    shipping_limit_date timestamp without time zone NOT NULL,
    price numeric NOT NULL,
    freight_value numeric NOT NULL,
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id) REFERENCES raw.orders (order_id),
    FOREIGN KEY (product_id) REFERENCES raw.products (product_id),
    FOREIGN KEY (seller_id) REFERENCES raw.sellers (seller_id)
);

CREATE TABLE IF NOT EXISTS raw.order_payments (
    order_id varchar(32) NOT NULL,
    payment_sequential integer NOT NULL,
    payment_type text NOT NULL,
    payment_installments integer NOT NULL,
    payment_value numeric NOT NULL,
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES raw.orders (order_id)
);

CREATE TABLE IF NOT EXISTS raw.order_reviews (
    review_id varchar(32) NOT NULL,
    order_id varchar(32) NOT NULL,
    review_score integer NOT NULL,
    review_comment_title text,
    review_comment_message text,
    review_creation_date timestamp without time zone NOT NULL,
    review_answer_timestamp timestamp without time zone NOT NULL,
    PRIMARY KEY (order_id, review_id),
    FOREIGN KEY (order_id) REFERENCES raw.orders (order_id)
);
