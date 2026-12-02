select 
    user_id as customer_id,
    full_name as customer_name,
    email,
    gender,
    age,
    city,
    state,
    country,
    latitude,
    longitude
from {{ ref('stg_users') }}