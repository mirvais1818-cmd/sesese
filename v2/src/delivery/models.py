from dataclasses import dataclass, field
from enum import Enum


class DeliveryType(str, Enum):
    """Supported delivery tariff types."""

    STANDARD = "standard"
    EXPRESS = "express"
    OVERNIGHT = "overnight"
    FRAGILE = "fragile"
    COLD = "cold"


@dataclass(frozen=True)
class OrderRequest:
    """Input data for a delivery calculation."""

    customer_name: str
    city: str
    address: str
    delivery_type: DeliveryType
    weight_kg: float
    distance_km: float
    is_vip: bool = False
    promo_code: str | None = None

    def validate(self) -> None:
        """Validate order parameters."""
        if not self.customer_name.strip():
            raise ValueError("Customer name must not be empty.")
        if self.weight_kg <= 0:
            raise ValueError("Weight must be greater than 0.")
        if self.distance_km <= 0:
            raise ValueError("Distance must be greater than 0.")


@dataclass(frozen=True)
class OrderRecord:
    """Persisted result of a processed delivery order."""

    request: OrderRequest
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_cost: float
    tags: tuple[str, ...] = field(default_factory=tuple)
