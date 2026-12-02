# Biến dùng chung
PYTHON := python
DBT_DIR := dbt_project

.PHONY: help extract transform load dbt dbt-run dbt-test test lint all clean

help:  ## Hien thi danh sach lenh
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}'

extract:  ## Tai du lieu tho tu DummyJSON API
	$(PYTHON) ingest/extract.py

transform:  ## Lam phang du lieu, ghi CSV
	$(PYTHON) ingest/transform.py

load:  ## Nap CSV vao DuckDB
	$(PYTHON) ingest/load.py

dbt-run:  ## Dung mo hinh dbt
	cd $(DBT_DIR) && dbt run

dbt-test:  ## Chay data test cua dbt
	cd $(DBT_DIR) && dbt test

dbt: dbt-run dbt-test  ## Chay ca dbt run va dbt test

test:  ## Chay pytest
	$(PYTHON) -m pytest

lint:  ## Kiem tra code bang ruff
	ruff check .

all: extract  ## Chay toan bo pipeline
all: transform
all: load
all: dbt
all: test
	@echo "Pipeline hoan tat."

clean:  ## Xoa du lieu sinh ra va file build cua dbt
	rm -rf data/clean/*.csv data/raw/*.json data/warehouse/*.duckdb
	rm -rf $(DBT_DIR)/target $(DBT_DIR)/logs
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -rf .pytest_cache .ruff_cacheS