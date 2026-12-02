import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ingest import load as load_module
from ingest.load import load_table


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    """Tạo một file CSV nhỏ trong thư mục tạm của pytest"""
    csv_path = tmp_path / "stg_carts.csv"
    csv_path.write_text(
        "cart_id, user_id, product_id, quantity\n"
        "10,5,100,2\n"
        "10,5,101,1\n",
        encoding="utf-8",
    )
    return csv_path


@pytest.fixture
def con():
    """DuckDB in-memory, tự động đóng kết nối khi test xong"""
    connection = duckdb.connect(":memory:")
    yield connection
    connection.close()


def test_load_table_tao_bang_va_tra_ve_so_dong(con, sample_csv):
    count = load_table(con, "stg_carts", sample_csv)

    assert count == 2

def test_load_table_du_lieu_co_trong_bang(con, sample_csv):
    load_table(con, "stg_carts", sample_csv)

    rows = con.execute("SELECT cart_id, user_id, product_id FROM stg_carts ORDER BY product_id").fetchall()

    assert rows == [(10, 5, 100), (10, 5, 101)]


def test_load_table_giu_dung_ten_cot(con, sample_csv):
    load_table(con, "stg_carts", sample_csv)

    columns = [row[0] for row in con.execute("DESCRIBE stg_carts").fetchall()]

    assert columns == ["cart_id", "user_id", "product_id", "quantity"]


def test_load_table_thay_the_bang_cu(con, sample_csv):
    load_table(con, "stg_carts", sample_csv)
    load_table(con, "stg_carts", sample_csv)

    count = con.execute("SELECT count(*) FROM stg_carts").fetchone()[0]

    assert count == 2


def test_load_table_bang_rong(con, tmp_path):
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("cart_id,user_id\n", encoding="utf-8")

    count = load_table(con, "stg_empty", empty_csv)

    assert count == 0


def test_load_main_tao_bang_trong_duckdb(tmp_path, monkeypatch):
    clean_dir = tmp_path / "clean"
    clean_dir.mkdir()
    """ Tạo đủ 4 file CSV vì main() nạp cả 4 bảng"""
    for table, columns in [
        ("stg_carts", "cart_id, user_id, product_id, quantity"),
        ("stg_users", "user_id, email"),
        ("stg_products", "product_id, title"),
        ("stg_reviews", "product_id, reviewer_name"),
    ]:
        (clean_dir / f"{table}.csv").write_text(
        f"{columns}\n10,5,100,2\n",
        encoding="utf-8"
        )

    monkeypatch.setattr("ingest.load.CLEAN_DIR", clean_dir)
    monkeypatch.setattr("ingest.load.DB_DIR", tmp_path / "warehouse")
    monkeypatch.setattr("ingest.load.DB_PATH", tmp_path / "warehouse" / "t.duckdb")

    load_module.main()

    con = duckdb.connect(str(tmp_path / "warehouse" / "t.duckdb"))
    try:
        count = con.execute("SELECT COUNT(*) FROM stg_carts").fetchone()[0]
    finally:
        con.close()

    assert count == 1
