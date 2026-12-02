select 
    product_id,
    title as product_title,
    category,
    brand_name,
    list_price,
    discount_pct,
    rating,
    stock_qty
from {{ ref('stg_products') }}