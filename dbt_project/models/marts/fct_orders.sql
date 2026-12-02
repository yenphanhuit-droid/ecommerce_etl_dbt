select 
    cart_id as order_id,
    user_id as customer_id,
    product_id,
    product_title,
    category,
    brand_name,
    quantity,
    unit_price,
    line_total as gross_revenue,
    line_total_after_discount as net_revenue,
    discount_amount,
    discount_rate
from {{ ref('int_order_items') }}