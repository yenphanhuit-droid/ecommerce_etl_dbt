[English](README.en.md) | Tiếng Việt
# E-commerce ETL + dbt Warehouse

Pipeline ETL hoàn chỉnh cho dữ liệu ecommerce: kéo dữ liệu từ API DummyJSON,
làm phẳng bằng pandas, nạp vào DuckDB, rồi dựng mô hình phân tích bằng dbt.

## Kiến trúc

DummyJSON API
→ **extract.py** → `data/raw/*.json` (giữ bản gốc)
→ **transform.py** → `data/clean/stg_*.csv` (làm phẳng bằng pandas)
→ **load.py** → `data/warehouse/analytics.duckdb` (nạp bằng DuckDB)
→ **dbt** → `main_staging` → `main_intermediate` → `main_marts`

## Cấu trúc thư mục

```text
ecommerce_etl_dbt/
├── ingest/
│   ├── extract.py       # gọi API, lưu JSON thô
│   ├── transform.py     # làm phẳng, ghi CSV
│   └── load.py          # nạp CSV vào DuckDB
├── tests/               # pytest: 22 test
│   ├── test_extract.py
│   ├── test_transform.py
│   └── test_load.py
├── dbt_project/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
│       ├── staging/     # 4 view stg_*
│       ├── intermediate/# int_order_items
│       └── marts/       # fct_orders, dim_customers, dim_products
├── data/                # sinh ra từ pipeline (không commit)
├── pyproject.toml
├── README.md
└── PROGRESS.md
```

## Mô hình dữ liệu

| Tầng          | Model             | Materialization | Mô tả                                                                  |
|---------------|-------------------|-----------------|------------------------------------------------------------------------|
| staging       | `stg_carts`       | view            | Mỗi dòng = 1 sản phẩm trong 1 giỏ hàng                                 |
| staging       | `stg_users`       | view            | 1 dòng = 1 khách hàng, địa chỉ tách thành cột                          |
| staging       | `stg_products`    | view            | 1 dòng = 1 sản phẩm                                                    |
| staging       | `stg_reviews`     | view            | 1 dòng = 1 đánh giá                                                    |
| intermediate  | `int_order_items` | view            | Join carts + products + users, tính `discount_amount`, `discount_rate`   |
| marts         | `fct_orders`      | table           | Bảng fact đơn hàng (mỗi dòng = 1 dòng chi tiết đơn)                    |
| marts         | `dim_customers`   | table           | Dimension khách hàng                                                   |
| marts         | `dim_products`    | table           | Dimension sản phẩm                                                     |

## Yêu cầu

- Python >= 3.9
- DuckDB, dbt-core + dbt-duckdb, pandas, requests
- pytest, ruff (dev)

## Cài đặt

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Chạy pipeline

```bash
# 1. Tải dữ liệu thô từ API
python ingest/extract.py

# 2. Làm phẳng -> CSV
python ingest/transform.py

# 3. Nạp CSV vào DuckDB
python ingest/load.py

# 4. Dựng mô hình dbt
cd dbt_project && dbt run && dbt test && cd ..
```

Kết quả mong đợi:

```text
products: 194 ban ghi
carts: 208 ban ghi
users: 208 ban ghi
stg_carts: 800 dong
stg_users: 208 dong
stg_products: 194 dong
stg_reviews: 582 dong
dbt run  -> 8 model PASS
dbt test -> 13 test PASS
```

## Kiểm thử

```bash
pytest              # 22 test
ruff check .        # lint
```

Test không gọi network thật và không ghi đè dữ liệu thật:

- `tests/test_extract.py` — `monkeypatch` thay `requests.get` bằng hàm giả.
- `tests/test_transform.py` — fixture dữ liệu mẫu, `monkeypatch` trỏ `RAW_DIR`/`CLEAN_DIR` sang thư mục tạm.
- `tests/test_load.py` — DuckDB `:memory:` và file CSV trong `tmp_path`.

## Truy vấn mẫu

Doanh thu theo danh mục:

```sql
select
    category,
    sum(net_revenue) as revenue,
    sum(discount_amount) as discount
from main_marts.fct_orders
group by category
order by revenue desc;
```

10 khách hàng chi nhiều nhất:

```sql
select
    customer_id,
    customer_name,
    count(*) as order_lines,
    sum(net_revenue) as total_spent
from main_marts.fct_orders
group by customer_id, customer_name
order by total_spent desc
limit 10;
```

## Ghi chú

- `dbt_project/profiles.yml` trỏ DuckDB tới `../data/warehouse/analytics.duckdb`.
- Schema trong DuckDB: `main` (raw) → `main_staging` → `main_intermediate` → `main_marts`.
- Thư mục `data/` bị `.gitignore` bỏ qua vì là dữ liệu sinh ra.
- Cảnh báo `NotOpenSSLWarning` của urllib3 là do macOS dùng LibreSSL, không ảnh hưởng kết quả.