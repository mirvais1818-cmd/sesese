import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from delivery.models import DeliveryType, OrderRequest
from delivery.repository import OrderRepository
from delivery.service import DeliveryService


@pytest.fixture
def service(tmp_path: Path) -> DeliveryService:
    repo = OrderRepository(tmp_path / "orders.jsonl")
    return DeliveryService(repository=repo)


def test_standard_delivery_basic(service: DeliveryService) -> None:
    req = OrderRequest("Ali", "Almaty", "Abay 10", DeliveryType.STANDARD, 5.0, 10.0)
    record = service.calculate_order(req)
    # 300 + 5*120 + 10*15 = 1050; VAT 12% = 126; total = 1176
    assert record.subtotal == 1050.0
    assert record.tax_amount == 126.0
    assert record.total_cost == 1176.0


def test_standard_heavy_weight_surcharge(service: DeliveryService) -> None:
    req = OrderRequest("Ali", "Almaty", "Abay 10", DeliveryType.STANDARD, 25.0, 10.0)
    record = service.calculate_order(req)
    # 300 + 25*120 + 10*15 + 500 = 3950
    assert record.subtotal == 3950.0


def test_express_delivery_with_vip_and_promo(service: DeliveryService) -> None:
    req = OrderRequest(
        "Dana",
        "Astana",
        "Mangilik El 5",
        DeliveryType.EXPRESS,
        10.0,
        20.0,
        is_vip=True,
        promo_code="SALE10",
    )
    record = service.calculate_order(req)
    # base = 700 + 2000 + 600 = 3300
    # after VIP (-15%) = 2805; after SALE10 (-10%) = 2524.5
    # VAT (12%) = 302.94; total = 2827.44
    assert record.subtotal == 3300.0
    assert record.discount_amount == 775.5
    assert record.tax_amount == 302.94
    assert record.total_cost == 2827.44


def test_overnight_boundary_weight(service: DeliveryService) -> None:
    req_exact = OrderRequest("Nurlan", "Almaty", "Dostyk 1", DeliveryType.OVERNIGHT, 15.0, 10.0)
    req_over = OrderRequest("Nurlan", "Almaty", "Dostyk 1", DeliveryType.OVERNIGHT, 15.1, 10.0)
    actual_diff = (
        service.calculate_order(req_over).subtotal - service.calculate_order(req_exact).subtotal
    )
    assert actual_diff == pytest.approx(1530.0)


def test_fragile_multiplier(service: DeliveryService) -> None:
    req = OrderRequest("Aida", "Almaty", "Satpayev 22", DeliveryType.FRAGILE, 2.0, 4.0)
    record = service.calculate_order(req)
    # (500 + 360 + 100) * 1.25 = 1200
    assert record.subtotal == 1200.0


def test_cold_long_distance_surcharge(service: DeliveryService) -> None:
    req = OrderRequest("Timur", "Shymkent", "Tauke Khan 3", DeliveryType.COLD, 5.0, 120.0)
    record = service.calculate_order(req)
    # 900 + 1250 + 4800 + 1000 = 7950
    assert record.subtotal == 7950.0


@pytest.mark.parametrize("bad_weight", [0, -1, -10.5])
def test_invalid_weight_raises(service: DeliveryService, bad_weight: float) -> None:
    req = OrderRequest("Ali", "Almaty", "Abay 10", DeliveryType.STANDARD, bad_weight, 10.0)
    with pytest.raises(ValueError, match="Weight"):
        service.calculate_order(req)


@pytest.mark.parametrize("bad_distance", [0, -5.0])
def test_invalid_distance_raises(service: DeliveryService, bad_distance: float) -> None:
    req = OrderRequest("Ali", "Almaty", "Abay 10", DeliveryType.STANDARD, 5.0, bad_distance)
    with pytest.raises(ValueError, match="Distance"):
        service.calculate_order(req)


def test_empty_customer_name_raises(service: DeliveryService) -> None:
    req = OrderRequest("   ", "Almaty", "Abay 10", DeliveryType.STANDARD, 5.0, 10.0)
    with pytest.raises(ValueError, match="Customer name"):
        service.calculate_order(req)


def test_repository_persists_records(tmp_path: Path) -> None:
    file_path = tmp_path / "persisted.jsonl"
    repo = OrderRepository(file_path)
    service = DeliveryService(repository=repo)
    req = OrderRequest("Mira", "Almaty", "Rozybakiev 5", DeliveryType.STANDARD, 1.0, 1.0)
    service.calculate_order(req)

    assert len(repo.list_all()) == 1
    assert file_path.exists()
    assert "Mira" in file_path.read_text(encoding="utf-8")


def test_promo_code_is_case_insensitive(service: DeliveryService) -> None:
    req_upper = OrderRequest(
        "Ali", "Almaty", "Abay 10", DeliveryType.STANDARD, 5.0, 10.0, promo_code="SALE10"
    )
    req_lower = OrderRequest(
        "Ali", "Almaty", "Abay 10", DeliveryType.STANDARD, 5.0, 10.0, promo_code="sale10"
    )
    assert (
        service.calculate_order(req_lower).total_cost
        == service.calculate_order(req_upper).total_cost
    )


def test_welcome_promo_discount(service: DeliveryService) -> None:
    req = OrderRequest(
        "Asel", "Astana", "Turan 1", DeliveryType.STANDARD, 5.0, 10.0, promo_code="WELCOME"
    )
    record = service.calculate_order(req)
    # base = 1050; WELCOME (-5%) = 997.5; discount = 52.5; VAT (12%) = 119.7; total = 1117.2
    assert record.discount_amount == 52.5
    assert record.tax_amount == 119.7
    assert record.total_cost == 1117.2


def test_unsupported_delivery_type_raises() -> None:
    service = DeliveryService(tariffs={})
    req = OrderRequest("Ali", "Almaty", "Abay 10", DeliveryType.STANDARD, 5.0, 10.0)
    with pytest.raises(ValueError, match="Unsupported delivery type"):
        service.calculate_order(req)


def test_repository_list_all_returns_copy() -> None:
    repo = OrderRepository()
    service = DeliveryService(repository=repo)
    req = OrderRequest("Mira", "Almaty", "Rozybakiev 5", DeliveryType.STANDARD, 1.0, 1.0)
    service.calculate_order(req)

    snapshot = repo.list_all()
    snapshot.clear()
    assert len(repo.list_all()) == 1
