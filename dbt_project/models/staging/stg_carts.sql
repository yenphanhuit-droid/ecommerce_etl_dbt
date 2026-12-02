{{
    config(
        materialized = 'view'
    )
}}

with source as (
    select * from {{ source('raw', 'stg_carts') }}
),

renamed as (
    select
        cart_id,
        user_id,
        product_id,
        product_title,
        quantity,
        unit_price,
        line_total,
        line_total_after_discount
    from source
)

select * from renamed