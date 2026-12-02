# E-commerce ETL + dbt Warehouse

Pipeline ETL hoàn chỉnh cho dữ liệu ecommerce: kéo dữ liệu từ API DummyJSON,
làm phẳng bằng pandas, nạp vào DuckDB, rồi dựng mô hình phân tích bằng dbt.

---

# E-commerce ETL + dbt Warehouse

A complete ETL pipeline for e-commerce data: pull from the DummyJSON API,
flatten it with pandas, load it into DuckDB, then model it for analytics with dbt.

## Kiến trúc / Architecture

DummyJSON API
→ **extract.py** → `data/raw/*.json` (giữ bản gốc / keeps the raw source)
→ **transform.py** → `data/clean/stg_*.csv` (làm phẳng bằng pandas / flattened with pandas)
→ **load.py** → `data/warehouse/analytics.duckdb` (nạp bằng DuckDB / loaded into DuckDB)
→ **dbt** → `main_staging` → `main_intermediate` → `main_marts`

## Cấu trúc thư mục / Project structure

```text
ecommerce_etl_dbt/
├── ingest/
│   ├── extract.py       # gọi API, lưu JSON thô / call the API, save raw JSON
│   ├── transform.py     # làm phẳng, ghi CSV / flatten, write CSV
│   └── load.py          # nạp CSV vào DuckDB / load CSV into DuckDB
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
├── data/                # sinh ra từ pipeline (không commit) / generated, not committed
├── pyproject.toml
├── README.md
└── PROGRESS.md
```

## Mô hình dữ liệu / Data model

| Tầng / Layer    | Model             | Materialization | Mô tả / Description                                                    |
|-----------------|-------------------|-----------------|------------------------------------------------------------------------|
| staging         | `stg_carts`       | view            | Mỗi dòng = 1 sản phẩm trong 1 giỏ hàng / One row per product in a cart |
| staging         | `stg_users`       | view            | 1 dòng = 1 khách hàng, địa chỉ tách thành cột / One row per customer, address split into columns |
| staging         | `stg_products`    | view            | 1 dòng = 1 sản phẩm / One row per product                            |
| staging         | `stg_reviews`     | view            | 1 dòng = 1 đánh giá / One row per review                               |
| intermediate    | `int_order_items` | view            | Join carts + products + users, tính `discount_amount`, `discount_rate` / Joins and derives discount fields |
| marts           | `fct_orders`      | table           | Bảng fact đơn hàng / Order fact table (one row per order line)         |
| marts           | `dim_customers`   | table           | Dimension khách hàng / Customer dimension                              |
| marts           | `dim_products`    | table           | Dimension sản phẩm / Product dimension                                |

## Yêu cầu / Requirements

- Python >= 3.9
- DuckDB, dbt-core + dbt-duckdb, pandas, requests
- pytest, ruff (dev)

## Cài đặt / Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Chạy pipeline / Running the pipeline

```bash
# 1. Tải dữ liệu thô từ API / Pull raw data from the API
python ingest/extract.py

# 2. Làm phẳng -> CSV / Flatten into CSV
python ingest/transform.py

# 3. Nạp CSV vào DuckDB / Load CSV into DuckDB
python ingest/load.py

# 4. Dựng mô hình dbt / Build the dbt models
cd dbt_project && dbt run && dbt test && cd ..
```

Kết quả mong đợi / Expected output:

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

## Kiểm thử / Testing

```bash
pytest              # 22 test
ruff check .        # lint
```

Test không gọi network thật và không ghi đè dữ liệu thật.
The tests never hit the real network and never overwrite real data.

- `tests/test_extract.py` — `monkeypatch` thay `requests.get` bằng hàm giả / replaces `requests.get` with a fake.
- `tests/test_transform.py` — fixture dữ liệu mẫu, `monkeypatch` trỏ `RAW_DIR`/`CLEAN_DIR` sang thư mục tạm / sample-data fixtures, `RAW_DIR`/`CLEAN_DIR` redirected to a temp directory.
- `tests/test_load.py` — DuckDB `:memory:` và file CSV trong `tmp_path` / in-memory DuckDB and CSV files in `tmp_path`.

## Truy vấn mẫu / Sample queries

Doanh thu theo danh mục / Revenue by category:

```sql
select
    category,
    sum(net_revenue) as revenue,
    sum(discount_amount) as discount
from main_marts.fct_orders
group by category
order by revenue desc;
```

10 khách hàng chi nhiều nhất / Top 10 customers by spend:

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

## Ghi chú / Notes

- `dbt_project/profiles.yml` trỏ DuckDB tới `../data/warehouse/analytics.duckdb`.
  / `profiles.yml` points DuckDB at `../data/warehouse/analytics.duckdb`.
- Schema trong DuckDB: `main` (raw) → `main_staging` → `main_intermediate` → `main_marts`.
  / Schemas in DuckDB: `main` (raw) → `main_staging` → `main_intermediate` → `main_marts`.
- Thư mục `data/` bị `.gitignore` bỏ qua vì là dữ liệu sinh ra.
  / The `data/` directory is git-ignored because it holds generated data.
- Cảnh báo `NotOpenSSLWarning` của urllib3 là do macOS dùng LibreSSL, không ảnh hưởng kết quả.
  / The urllib3 `NotOpenSSLWarning` comes from macOS using LibreSSL and does not affect results.
