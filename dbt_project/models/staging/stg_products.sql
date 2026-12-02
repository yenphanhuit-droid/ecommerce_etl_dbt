{{
    config(
        materialized='view'
    )
}}

with source as (
    select * from {{ source('raw', 'stg_products')}}
),

renamed as (
    select 
        product_id,
        title,
        description,
        category,
        brand_name,
        sku,
        list_price,
        discount_pct,
        rating,
        stock_qty,
        weight_kg,
        min_order_qty,
        availability_status,
        return_policy,
        thumbnail,
        width_cm,
        height_cm,
        depth_cm
    from source
)

select * from renamed