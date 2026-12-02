with carts as (
    select * from {{ ref('stg_carts') }}
),

products as (
    select * from {{ ref('stg_products') }}
),

users as (
    select * from {{ ref('stg_users') }}
),

joined as (
    select 
        carts.cart_id,
        carts.user_id,
        users.full_name as customer_name,
        users.city as customer_city,
        users.country as customer_country,
        carts.product_id,
        carts.product_title,
        products.category,
        products.brand_name,
        carts.quantity,
        carts.unit_price,
        carts.line_total,
        carts.line_total_after_discount,
        carts.line_total - carts.line_total_after_discount as discount_amount,
        case 
            when carts.line_total > 0
            then carts.line_total_after_discount / carts.line_total
            else 0
        end as discount_rate
    from carts 
    left join products on carts.product_id = products.product_id
    left join users on carts.user_id = users.user_id
)

select * from joined