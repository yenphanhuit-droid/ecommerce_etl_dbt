{{
    config(
        materialized='view'
    )
}}

with source as (
    select * from {{ source('raw', 'stg_reviews') }}
),
 
renamed as (
    select 
        product_id,
        reviewer_name,
        reviewer_email,
        review_rating,
        review_comment,
        review_date
    from source
)

select * from renamed