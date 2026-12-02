{{ 
    config(
        materialized='view'
    )
}}

with source as (
    select * from {{ source('raw', 'stg_users') }}
),

renamed as (
    select 
        user_id,
        full_name,
        email,
        phone, 
        gender,
        age,
        height_cm,
        weight_kg,
        blood_group,
        street,
        city,
        state,
        state_code,
        postal_code,
        country,
        latitude,
        longitude
    from source
)

select * from renamed