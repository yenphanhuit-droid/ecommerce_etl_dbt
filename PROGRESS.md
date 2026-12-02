# Tiến trình project ecommerce_etl_dbt

Cập nhật: 2026-12-02

## Đã hoàn thành

### Môi trường
- `.venv` nằm ở `/Users/xuanyen/Documents/python_de_learning/.venv` (Python 3.9.6).
- Kích hoạt: `source /Users/xuanyen/Documents/python_de_learning/.venv/bin/activate`
- Có sẵn: dbt-core 1.10.23, dbt-duckdb 1.10.0, duckdb 1.4.5, pandas 2.3.3, requests 2.32.5, pytest 8.4.2, ruff 0.17.6. Không cần cài lại.

### Cấu trúc project
```
ecommerce_etl_dbt/
├── ingest/
│   ├── extract.py       # gọi DummyJSON API, lưu data/raw/*.json
│   ├── transform.py     # làm phẳng, ghi data/clean/stg_*.csv
│   └── load.py          # đưa CSV vào DuckDB (schema main)
├── tests/
│   ├── __init__.py
│   ├── test_extract.py  # 5 test — monkeypatch requests.get, không gọi API thật
│   ├── test_transform.py# 12 test — fixture dữ liệu mẫu + test main()
│   └── test_load.py     # 5 test — DuckDB in-memory + tmp_path
├── data/
│   ├── raw/             # products.json (194), carts.json (208), users.json (208)
│   ├── clean/           # stg_carts (800), stg_users (208), stg_products (194), stg_reviews (582)
│   └── warehouse/analytics.duckdb
└── dbt_project/
    ├── dbt_project.yml
    ├── profiles.yml
    ├── models/
    │   ├── staging/     # sources.yml + 4 model stg_* (view, schema main_staging)
    │   ├── intermediate/# int_order_items.sql (view, schema main_intermediate)
    │   └── marts/       # fct_orders, dim_customers, dim_products (table, schema main_marts)
    │                    # + schema.yml chứa 13 data test
```

### Kết quả chạy (full pipeline từ đầu, 2026-12-02)
- `python ingest/extract.py` → 194 products, 208 carts, 208 users.
- `python ingest/transform.py` → 4 file CSV, số dòng như trên.
- `python ingest/load.py` → 4 bảng trong `main` của DuckDB.
- `dbt debug` → All checks passed.
- `dbt run` → 8 model PASS (4 staging + 1 intermediate + 3 mart).
- `dbt test` → 13 test PASS.
- `pytest tests/` → 22 passed.
- `ruff check tests/ ingest/` → All checks passed.

### Đã sửa trong quá trình làm pytest
- `ingest/transform.py`: thêm `CART_COLUMNS` và `REVIEW_COLUMNS`, dùng `pd.DataFrame(rows, columns=...)` → khi nguồn rỗng, CSV vẫn có header đúng, dbt `read_csv_auto` không lỗi.
- `ingest/load.py`: xoá `import os` và `import pandas as pd` không dùng (ruff F401).
- `dbt_project/models/marts/schema.yml`: đổi `relationships` sang dạng mới có `arguments:` → hết cảnh báo deprecation.

### Kỹ thuật pytest đã dùng
- `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` để import được `ingest.*` từ mọi thư mục.
- Fixture dữ liệu mẫu khai báo inline trong từng file test (không dùng `conftest.py`).
- `monkeypatch` thay `requests.get` bằng hàm giả → test extract không gọi network thật.
- `monkeypatch` trỏ `RAW_DIR`/`CLEAN_DIR`/`DB_DIR`/`DB_PATH` sang thư mục tạm → test `main()` không ghi đè dữ liệu thật.
- `tmp_path` (fixture của pytest) cho file CSV tạm.
- DuckDB `:memory:` cho test `load_table`.
- Test idempotency: gọi `load_table` 2 lần, assert số dòng không nhân đôi.

### Lỗi đã gặp và cách sửa (để tránh lặp lại)
- `Path(...).parent[1]` sai, phải là `.parents[1]`.
- DummyJSON dùng `bloodGroup`, tọa độ nằm ở `address.coordinates` với key `lat`/`lng`.
- 92/194 sản phẩm thiếu `brand` → dùng `product.get("brand")` thay vì `product["brand"]`.
- `return` đặt trong vòng lặp làm hàm trả sớm (reviews chỉ ra 3 dòng thay vì 582).
- Các lỗi chính tả khi gõ: `flatten_cards`, `longtitude`, `rable`, `dim_customer` (thiếu s), thụt YAML sai.
- `schema.yml`: `to:`/`field:` phải thụt bên dưới `relationships:`.
- Trong test: `sampe_cart`, `roe`, `lenf`, `oloc`, `revewer_name`, `tranform` (thiếu s), `users,json` (phải là `users.json`), `\\m` thay vì `\n`, `firstname` thay vì `firstName`.
- `pd.DataFrame([])` có 0 cột → cần truyền `columns=` khi muốn DataFrame rỗng vẫn có header.
- `ruff` mặc định KHÔNG enable rule `E402` → comment `# noqa: E402` thừa sẽ bị báo `RUF100`. Không thêm `# noqa` vào file test.
- DummyJSON đôi lúc trả lỗi 520 / timeout → chạy lại `extract.py` là được.

### Deliverable (đã xong 2026-12-02)
- `README.md` — kiến trúc, cấu trúc thư mục, bảng mô hình dữ liệu, cách chạy, truy vấn mẫu.
- `.gitignore` — loại `data/`, `.venv`, `target/`, `logs/`, `__pycache__`, `.pytest_cache`, `.ruff_cache`, `.user.yml`.
- `Makefile` — target `help`, `extract`, `transform`, `load`, `dbt-run`, `dbt-test`, `dbt`, `test`, `lint`, `all`, `clean`. Lưu ý recipe bắt buộc dùng **TAB**, không phải space.
- `pyproject.toml` — dependency + `[tool.ruff]` (select E/F/I/W/UP/B/RUF) + `[tool.pytest.ini_options]`.
- `.github/workflows/ci.yml` — job `lint` + job `test` với matrix Python 3.9/3.11/3.13, runner `ubuntu-24.04` (đã pin cụ thể, không dùng `latest`).
- Git: `git init` + commit `26403fc` trên branch `main`. 27 file được track, `data/` và `target/` bị ignore đúng.

### Lưu ý về Markdown
- Khối code trong Markdown cần **cặp** fence ``` mở/đóng. Thiếu cái đóng → toàn bộ nội dung phía dưới bị nuốt vào code block.
- VS Code: gõ ``` rồi Enter sẽ tự chèn cả cặp. Kiểm tra bằng Cmd+Shift+V (preview).
- `Makefile` không có đuôi file. Tạo bằng `touch Makefile` cho chắc.

## Việc còn làm

1. **Push lên GitHub** để CI thực sự chạy:
   - Tạo repo trên github.com (private nếu anh muốn).
   - `git remote add origin https://github.com/<username>/ecommerce_etl_dbt.git`
   - `git push -u origin main`
   - Kiểm tra tab **Actions** trên GitHub.

2. Có thể thêm:
   - `dbt docs generate` để sinh tài liệu data dictionary.
   - Thêm `filterwarnings` vào `pyproject.toml` để tắt cảnh báo `NotOpenSSLWarning`.
   - Model marts mới (ví dụ `fct_reviews`, `dim_date`).
   - Seed CSV mẫu để demo.

## Lưu ý quan trọng

- Anh muốn **tự gõ code**, em chỉ hướng dẫn từng đoạn nhỏ + giải thích + sửa lỗi. Không tự viết file code thay anh (em từng làm vậy và anh đã nhắc). Ngoại trừ file ghi tiến trình này.
- Comment và docstring trong project viết tiếng Việt **có dấu**.
- Cảnh báo `NotOpenSSLWarning` của urllib3 và dbt deprecated version chỉ là cảnh báo, không ảnh hưởng kết quả.
- Làm việc trong folder `ecommerce_etl_dbt`, không đụng `.venv-pdf`.
