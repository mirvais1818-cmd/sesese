from pathlib import Path

from delivery.models import DeliveryType, OrderRequest
from delivery.repository import OrderRepository
from delivery.service import DeliveryService


def _read_request() -> OrderRequest:
    """Collect and parse order data from interactive CLI input."""
    customer_name = input("Customer name: ")
    city = input("City: ")
    address = input("Address: ")
    raw_type = input("Type (standard/express/overnight/fragile/cold): ").strip().lower()
    weight_kg = float(input("Weight (kg): "))
    distance_km = float(input("Distance (km): "))
    is_vip = input("VIP customer? (y/n): ").strip().lower() == "y"
    promo_code = input("Promo code (optional): ").strip() or None

    return OrderRequest(
        customer_name=customer_name,
        city=city,
        address=address,
        delivery_type=DeliveryType(raw_type),
        weight_kg=weight_kg,
        distance_km=distance_km,
        is_vip=is_vip,
        promo_code=promo_code,
    )


def main() -> None:
    """CLI entry point decoupled from business logic."""
    print("=== Delivery Cost Calculator v2 ===")
    try:
        request = _read_request()
        service = DeliveryService(repository=OrderRepository(Path("data/orders_v2.jsonl")))
        record = service.calculate_order(request)
    except ValueError as exc:
        print(f"Input error: {exc}")
        raise SystemExit(1) from exc
    print(f"Order complete! Total cost: {record.total_cost:.2f} KZT")


if __name__ == "__main__":
    main()
