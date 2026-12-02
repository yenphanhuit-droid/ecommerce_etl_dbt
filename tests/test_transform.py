import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ingest import transform
from ingest.transform import (
    flatten_carts,
    flatten_products,
    flatten_reviews,
    flatten_users,
    write_clean,
)


@pytest.fixture
def sample_cart() -> dict:
    return {
        "id": 10,
        "userId": 5,
        "products": [
            {
                "id": 100,
                "title": "Sản phẩm A",
                "quantity": 2,
                "price": 10.5,
                "total": 21.0,
                "discountedTotal": 19.0,

            },
            {
                "id": 101,
                "title": "Sản phẩm B",
                "quantity": 1,
                "price": 5.0,
                "total": 5.0,
                "discountedTotal": 5.0,
            },
        ],

    }

@pytest.fixture
def sample_user() -> dict:
    return {
        "id": 5,
        "firstName": "An",
        "lastName": "Nguyễn",
        "email": "an.nguyen@example.com",
        "phone": "+84 900 000 000",
        "gender": "female",
        "age": 29,
        "height": 165.0,
        "weight": 55.0,
        "bloodGroup": "A+",
        "address": {
            "address": "12 Lê Lợi",
            "city": "Hà Nội",
            "state": "Hà Nội",
            "stateCode": "HN",
            "postalCode": "100000",
            "country": "Việt Nam",
            "coordinates": {
                "lat": 21.0278,
                "lng": 105.8342
            },
        },
    }

@pytest.fixture
def sample_product() -> dict:
    return {
        "id": 100,
        "title": "Sản phẩm A",
        "description": "Mô tả sản phẩm A",
        "category": "beauty",
        "sku": "BEA-100",
        "price": 10.5,
        "discountPercentage": 10,
        "rating": 4.5,
        "stock": 30,
        "weight": 0.2,
        "minimumOrderQuantity": 1,
        "availabilityStatus": "In Stock",
        "returnPolicy": "7 ngày",
        "thumbnail": "https://example.com/a.jpg",
        "dimensions": {
            "width": 5.0,
            "height": 10.0,
            "depth": 2.0
        },
    }


def test_flatten_carts_moi_san_pham_than_mot_dong(sample_cart):
    df = flatten_carts([sample_cart])

    assert len(df) == 2
    assert df["cart_id"].tolist() == [10, 10]
    assert df["user_id"].tolist() == [5, 5]
    assert df["product_id"].tolist() == [100, 101]
    assert df["quantity"].tolist() == [2, 1]
    assert df["line_total"].tolist() == [21.0, 5.0]
    assert df["line_total_after_discount"].tolist() == [19.0, 5.0]


def test_flatten_carts_giu_nguyen_thu_tu(sample_cart):
    df = flatten_carts([sample_cart])

    assert df["product_title"].tolist() == ["Sản phẩm A", "Sản phẩm B"]


def test_flatten_carts_rong():
    df = flatten_carts([])

    assert len(df) == 0
    assert "cart_id" in df.columns


def test_flatten_users_tach_dia_chi(sample_user):
    df = flatten_users([sample_user])

    assert len(df) == 1
    row = df.iloc[0]
    assert row["user_id"] == 5
    assert row["full_name"] == "An Nguyễn"
    assert row["email"] == "an.nguyen@example.com"
    assert row["blood_group"] == "A+"
    assert row["city"] == "Hà Nội"
    assert row["state_code"] == "HN"
    assert row["postal_code"] == "100000"
    assert row["latitude"] == 21.0278
    assert row["longitude"] == 105.8342


def test_flatten_users_thieu_address():
    df = flatten_users([{"id":1, "firstName": "B", "lastName": "C", "email": "b@example.com", "phone": "1", "gender": "male", "age": 20, "height": 170.0,
    "weight": 60.0, "bloodGroup": "O"}])

    row = df.iloc[0]
    assert row["city"] is None
    assert row["latitude"] is None


def test_flatten_products_chuan_hoa(sample_product):
    df = flatten_products([sample_product])

    assert len(df) == 1
    row = df.iloc[0]
    assert row["product_id"] == 100
    assert row["title"] == "Sản phẩm A"
    assert row["brand_name"] is None
    assert row["list_price"] == 10.5
    assert row["width_cm"] == 5.0
    assert row["height_cm"] == 10.0
    assert row["depth_cm"] == 2.0


def test_flatten_products_co_brand(sample_product):
    product = {**sample_product, "brand": "Acme"}

    df = flatten_products([product])

    assert df.iloc[0]["brand_name"] == "Acme"


def test_flatten_reviews_tach_phan_tinh(sample_product):
    product = {
        **sample_product,
        "reviews": [
            {
                "reviewerName": "An",
                "reviewerEmail": "a@example.com",
                "rating": 5,
                "comment": "Tốt",
                "date": "2026-01-01",
            },
            {
                "reviewerName": "Bình",
                "reviewerEmail": "b@example.com",
                "rating": 4,
                "comment": "Ổn",
                "date": "2026-01-02"
            },
        ],
    }

    df = flatten_reviews([product])

    assert len(df) == 2
    assert df["reviewer_name"].tolist() == ["An", "Bình"]
    assert df["review_rating"].tolist() == [5, 4]
    assert df["product_id"].tolist() == [100, 100]


def test_flatten_reviews_san_pham_khong_co_danh_gia(sample_product):
    df = flatten_reviews([sample_product])

    assert len(df) == 0


@pytest.fixture
def raw_dir_tam(tmp_path: Path, monkeypatch) -> Path:
    """Trỏ RAW_DIR và CLEAN_DIR về thư mục tạm, không dùng file thật"""
    raw_dir = tmp_path / "raw"
    clean_dir = tmp_path / "clean"
    raw_dir.mkdir()
    monkeypatch.setattr("ingest.transform.RAW_DIR", raw_dir)
    monkeypatch.setattr("ingest.transform.CLEAN_DIR", clean_dir)
    return raw_dir


def test_write_clean_ghi_dung_ten_file(tmp_path, monkeypatch):
    monkeypatch.setattr("ingest.transform.CLEAN_DIR", tmp_path)

    df = flatten_carts([{"id": 1, "userId": 2, "products": []}])
    path = write_clean(df, "stg_carts")

    assert path == tmp_path / "stg_carts.csv"
    assert path.exists()


def test_transform_main_tao_du_4_file_csv(raw_dir_tam, monkeypatch):
    # Bản ghi thô đơn giản
    (raw_dir_tam / "carts.json").write_text(
        json.dumps([{"id": 10, "userId": 5, "products": [
            {"id": 100, "title": "A", "quantity": 1, "price": 10.0, "total": 10.0, "discountedTotal":10.0}
        ]}]),
        encoding="utf-8",
    )

    (raw_dir_tam / "users.json").write_text(
        json.dumps([{"id": 5, "firstName": "An", "lastName": "B", "email": "a@b.com", "phone": "1", "gender": "male", "age": 20, "height": 170.0, "weight": 60.0, "bloodGroup":"O"}]),
        encoding="utf-8",
    )

    (raw_dir_tam / "products.json").write_text(
    json.dumps([{"id": 100, "title": "A", "description": "d", "category": "c",
                "sku": "S1", "price": 10.0, "discountPercentage": 0, "rating": 4.5,
                "stock": 5, "weight": 0.1, "minimumOrderQuantity": 1,
                "availabilityStatus": "In Stock", "returnPolicy": "7 ngày",
                "thumbnail": "t.jpg"}]),
    encoding="utf-8"
    )

    transform.main()

    clean_dir = raw_dir_tam.parent / "clean"
    assert (clean_dir / "stg_carts.csv").exists()
    assert (clean_dir / "stg_users.csv").exists()
    assert (clean_dir / "stg_products.csv").exists()
    assert (clean_dir / "stg_reviews.csv").exists()
