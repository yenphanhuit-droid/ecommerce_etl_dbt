import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ingest.extract import fetch_resource, save_raw


class FakeResponse:
    """Giả lập đối tượng response của requests, chỉ cần .json() và .raise_for_status()"""

    def __init__(self, payload: dict):
        self._payload = payload

    def json(self) -> dict:
        return self._payload

    def raise_for_status(self) -> None:
        return None


@pytest.fixture
def fake_api(monkeypatch):
    """Thay requests.get bằng hàm giả, nhớ các tham số skip/limit đã dùng"""
    calls: list[dict] = []

    def fake_get(url, params=None, timeout=None):
        params = params or {}
        calls.append(dict(params))
        skip = params.get("skip", 0)
        limit = params.get("limit", 100)
        total = 250
        end = min(skip + limit, total)
        records = [{"id": i} for i in range(skip, end)]
        return FakeResponse({"products": records, "total": total})

    monkeypatch.setattr("ingest.extract.requests.get", fake_get)
    return calls


def test_fetch_resource_gom_dung_so_ban_ghi(fake_api):
    records = fetch_resource("products", page_size=100)

    assert len(records) == 250


def test_fetch_resource_goi_dung_so_trang(fake_api):
    fetch_resource("products", page_size=100)

    assert len(fake_api) == 3


def test_fetch_resource_truyen_dung_skip(fake_api):
    fetch_resource("products", page_size=100)

    assert [call["skip"] for call in fake_api] == [0, 100, 200]


def test_fetch_resource_mot_trang(fake_api):
    records = fetch_resource("products", page_size=500)

    assert len(records) == 250
    assert len(fake_api) == 1


def test_save_raw_ghi_file_json(tmp_path, monkeypatch):
    monkeypatch.setattr("ingest.extract.RAW_DIR", tmp_path)

    path = save_raw("products", [{"id": 1}, {"id": 2}])

    assert path == tmp_path / "products.json"
    assert path.exists()
    assert len(path.read_text(encoding="utf-8")) > 0
