"""Source headers and conversion types in dependency order."""

TABLES = {
    "customers": {
        "customer_id": "id",
        "customer_unique_id": "id",
        "customer_zip_code_prefix": "zip",
        "customer_city": "text",
        "customer_state": "text",
    },
    "sellers": {
        "seller_id": "id",
        "seller_zip_code_prefix": "zip",
        "seller_city": "text",
        "seller_state": "text",
    },
    "products": {
        "product_id": "id",
        "product_category_name": "text",
        "product_name_lenght": "integer",
        "product_description_lenght": "integer",
        "product_photos_qty": "integer",
        "product_weight_g": "integer",
        "product_length_cm": "integer",
        "product_height_cm": "integer",
        "product_width_cm": "integer",
    },
    "product_category_name_translation": {
        "product_category_name": "text",
        "product_category_name_english": "text",
    },
    "geolocation": {
        "geolocation_zip_code_prefix": "zip",
        "geolocation_lat": "numeric",
        "geolocation_lng": "numeric",
        "geolocation_city": "text",
        "geolocation_state": "text",
    },
    "marketing_qualified_leads": {
        "mql_id": "id",
        "first_contact_date": "date",
        "landing_page_id": "id",
        "origin": "text",
    },
    "orders": {
        "order_id": "id",
        "customer_id": "id",
        "order_status": "text",
        "order_purchase_timestamp": "timestamp",
        "order_approved_at": "timestamp",
        "order_delivered_carrier_date": "timestamp",
        "order_delivered_customer_date": "timestamp",
        "order_estimated_delivery_date": "timestamp",
    },
    "closed_deals": {
        "mql_id": "id",
        "seller_id": "id",
        "sdr_id": "id",
        "sr_id": "id",
        "won_date": "timestamp",
        "business_segment": "text",
        "lead_type": "text",
        "lead_behaviour_profile": "text",
        "has_company": "boolean",
        "has_gtin": "boolean",
        "average_stock": "text",
        "business_type": "text",
        "declared_product_catalog_size": "decimal_integer",
        "declared_monthly_revenue": "numeric",
    },
    "order_items": {
        "order_id": "id",
        "order_item_id": "integer",
        "product_id": "id",
        "seller_id": "id",
        "shipping_limit_date": "timestamp",
        "price": "numeric",
        "freight_value": "numeric",
    },
    "order_payments": {
        "order_id": "id",
        "payment_sequential": "integer",
        "payment_type": "text",
        "payment_installments": "integer",
        "payment_value": "numeric",
    },
    "order_reviews": {
        "review_id": "id",
        "order_id": "id",
        "review_score": "integer",
        "review_comment_title": "text",
        "review_comment_message": "text",
        "review_creation_date": "timestamp",
        "review_answer_timestamp": "timestamp",
    },
}


def csv_filename(table: str) -> str:
    """Return the original filename for a destination table."""
    if table == "product_category_name_translation":
        return "product_category_name_translation.csv"
    return f"olist_{table}_dataset.csv"
