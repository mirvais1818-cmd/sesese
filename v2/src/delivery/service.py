from delivery.models import DeliveryType, OrderRecord, OrderRequest
from delivery.repository import OrderRepository
from delivery.strategies import TARIFF_REGISTRY, TariffStrategy

VIP_DISCOUNT_RATE = 0.15
VAT_RATE = 0.12
PROMO_DISCOUNTS: dict[str, float] = {
    "SALE10": 0.10,
    "WELCOME": 0.05,
}


class DeliveryService:
    """Core business logic for delivery cost calculation."""

    def __init__(
        self,
        repository: OrderRepository | None = None,
        tariffs: dict[DeliveryType, TariffStrategy] | None = None,
    ) -> None:
        self._repository = repository or OrderRepository()
        self._tariffs: dict[DeliveryType, TariffStrategy] = (
            tariffs if tariffs is not None else TARIFF_REGISTRY
        )

    def _get_strategy(self, order_request: OrderRequest) -> TariffStrategy:
        strategy = self._tariffs.get(order_request.delivery_type)
        if strategy is None:
            raise ValueError(f"Unsupported delivery type: {order_request.delivery_type}")
        return strategy

    def calculate_order(self, order_request: OrderRequest) -> OrderRecord:
        """Validate, compute cost with discounts and VAT, and persist the order."""
        order_request.validate()
        strategy = self._get_strategy(order_request)

        subtotal = strategy.calculate_base_cost(
            weight_kg=order_request.weight_kg,
            distance_km=order_request.distance_km,
        )

        cost_after_discount = subtotal
        if order_request.is_vip:
            cost_after_discount -= cost_after_discount * VIP_DISCOUNT_RATE

        if order_request.promo_code:
            promo_rate = PROMO_DISCOUNTS.get(order_request.promo_code.upper(), 0.0)
            cost_after_discount -= cost_after_discount * promo_rate

        discount_amount = round(subtotal - cost_after_discount, 2)
        tax_amount = round(cost_after_discount * VAT_RATE, 2)
        total_cost = max(0.0, round(cost_after_discount + tax_amount, 2))

        record = OrderRecord(
            request=order_request,
            subtotal=round(subtotal, 2),
            discount_amount=discount_amount,
            tax_amount=tax_amount,
            total_cost=total_cost,
        )
        self._repository.save(record)
        return record
