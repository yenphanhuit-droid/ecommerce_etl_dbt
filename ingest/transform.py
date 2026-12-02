import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "clean"

CART_COLUMNS = [
    "cart_id",
    "user_id",
    "product_id",
    "product_title",
    "quantity",
    "unit_price",
    "line_total",
    "line_total_after_discount"
]

REVIEW_COLUMNS = [
    "product_id",
    "reviewer_name",
    "reviewer_email",
    "review_rating",
    "review_comment",
    "review_date"
]

def load_raw(resource: str) -> list[dict]:
    """Doc lai du lieu tho da luu o buoc extract"""
    path = RAW_DIR / f"{resource}.json"
    return json.loads(path.read_text(encoding="utf-8"))

def flatten_carts(carts: list[dict]) -> pd.DataFrame:
    """Moi san pham trong gio hang thanh mot dong rieng"""
    rows: list[dict] = []
    for cart in carts:
        for item in cart["products"]:
            rows.append(
                {
                    "cart_id": cart["id"],
                    "user_id": cart["userId"],
                    "product_id": item["id"],
                    "product_title": item["title"],
                    "quantity": item["quantity"],
                    "unit_price": item["price"],
                    "line_total": item["total"],
                    "line_total_after_discount": item["discountedTotal"],
                }
            )
    return pd.DataFrame(rows, columns=CART_COLUMNS)

def flatten_users(users: list[dict]) -> pd.DataFrame:
    """Tach dia chi long nhau cua nguoi dung thanh cac cot rieng"""
    rows: list[dict] = []
    for user in users:
        address = user.get("address") or {}
        rows.append(
            {
                "user_id": user["id"],
                "full_name": f"{user['firstName']} {user['lastName']}",
                "email": user["email"],
                "phone": user["phone"],
                "gender": user["gender"],
                "age": user["age"],
                "height_cm": user["height"],
                "weight_kg": user["weight"],
                "blood_group": user["bloodGroup"],
                "street": address.get("address"),
                "city": address.get("city"),
                "state": address.get("state"),
                "state_code": address.get("stateCode"),
                "postal_code": address.get("postalCode"),
                "country": address.get("country"),
                "latitude": address.get("coordinates", {}).get("lat"),
                "longitude": address.get("coordinates", {}).get("lng"),
            }
        )
    return pd.DataFrame(rows)

def flatten_reviews(products: list[dict]) -> pd.DataFrame:
    """Tach danh sach danh gia cua san pham thanh bang rieng"""
    rows: list[dict] = []
    for product in products:
        for review in product.get("reviews", []):
            rows.append(
                {
                    "product_id": product["id"],
                    "reviewer_name": review["reviewerName"],
                    "reviewer_email": review["reviewerEmail"],
                    "review_rating": review["rating"],
                    "review_comment": review["comment"],
                    "review_date": review["date"]
                }
            )
    return pd.DataFrame(rows, columns=REVIEW_COLUMNS)

def flatten_products(products: list[dict]) -> pd.DataFrame:
    """Chuan hoa danh muc san pham: doi ten cot, ep kieu so, bo cot long nhau"""
    rows: list[dict] = []
    for product in products:
        dimensions = product.get("dimensions") or {}
        rows.append(
            {
                "product_id": product["id"],
                "title": product["title"],
                "description": product["description"],
                "category": product["category"],
                "brand_name": product.get("brand"),
                "sku": product["sku"],
                "list_price": product["price"],
                "discount_pct": product["discountPercentage"],
                "rating": product["rating"],
                "stock_qty": product["stock"],
                "weight_kg": product["weight"],
                "min_order_qty": product["minimumOrderQuantity"],
                "availability_status": product["availabilityStatus"],
                "return_policy": product["returnPolicy"],
                "thumbnail": product["thumbnail"],
                "width_cm": dimensions.get("width"),
                "height_cm": dimensions.get("height"),
                "depth_cm": dimensions.get("depth")
            }
        )
    return pd.DataFrame(rows)

def write_clean(df: pd.DataFrame, name: str) -> Path:
    """Ghi dataframe da lam phang ra CSV cho dbt doc tiep"""
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    path =  CLEAN_DIR / f"{name}.csv"
    df.to_csv(path, index=False)
    return path

def main() -> None:
    """Chay toan bo phien bien du lieu: doc -> lam phang -> ghi"""
    carts_df = flatten_carts(load_raw("carts"))
    users_df =  flatten_users(load_raw("users"))
    products_df = flatten_products(load_raw("products"))
    reviews_df = flatten_reviews(load_raw("products"))

    for name, df in [
        ("stg_carts", carts_df),
        ("stg_users", users_df),
        ("stg_products", products_df),
        ("stg_reviews", reviews_df)
    ]:
        write_clean(df, name)

if __name__ == "__main__":
    main()
