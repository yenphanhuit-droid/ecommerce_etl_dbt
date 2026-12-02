from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"
DB_DIR = PROJECT_ROOT / "data" / "warehouse"
DB_PATH = DB_DIR / "analytics.duckdb"

CLEAN_FILES = {
    "stg_carts": "stg_carts.csv",
    "stg_users": "stg_users.csv",
    "stg_products": "stg_products.csv",
    "stg_reviews": "stg_reviews.csv"
}

def load_table(con: duckdb.DuckDBPyConnection, table: str, csv_path: Path) -> int:
    """Nap du lieu tu CSV vao mot bang trong DuckDB, tra ve so dong da nap"""
    con.execute(
        f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM read_csv_auto('{csv_path}')"
    )
    return con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]

def main() -> None:
    """Nap tat ca bang staging tu CSV vao DuckDB"""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH))
    try:
        for table, filename in CLEAN_FILES.items():
            csv_path = CLEAN_DIR / filename
            count = load_table(con, table, csv_path)
            print(f"{table}: {count} dong -> {DB_PATH}")
    finally:
        con.close()

if __name__ == "__main__":
    main()
