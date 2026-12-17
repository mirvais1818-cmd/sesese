from abc import ABC, abstractmethod

from delivery.models import DeliveryType


class TariffStrategy(ABC):
    """Base strategy for calculating base delivery cost."""

    @abstractmethod
    def calculate_base_cost(self, weight_kg: float, distance_km: float) -> float:
        """Calculate cost before discounts and taxes."""


class StandardTariff(TariffStrategy):
    BASE_FEE = 300.0
    RATE_PER_KG = 120.0
    RATE_PER_KM = 15.0
    HEAVY_WEIGHT_THRESHOLD_KG = 20.0
    HEAVY_WEIGHT_SURCHARGE = 500.0

    def calculate_base_cost(self, weight_kg: float, distance_km: float) -> float:
        cost = self.BASE_FEE + weight_kg * self.RATE_PER_KG + distance_km * self.RATE_PER_KM
        if weight_kg > self.HEAVY_WEIGHT_THRESHOLD_KG:
            cost += self.HEAVY_WEIGHT_SURCHARGE
        return cost


class ExpressTariff(TariffStrategy):
    BASE_FEE = 700.0
    RATE_PER_KG = 200.0
    RATE_PER_KM = 30.0
    HEAVY_WEIGHT_THRESHOLD_KG = 20.0
    HEAVY_WEIGHT_SURCHARGE = 800.0

    def calculate_base_cost(self, weight_kg: float, distance_km: float) -> float:
        cost = self.BASE_FEE + weight_kg * self.RATE_PER_KG + distance_km * self.RATE_PER_KM
        if weight_kg > self.HEAVY_WEIGHT_THRESHOLD_KG:
            cost += self.HEAVY_WEIGHT_SURCHARGE
        return cost


class OvernightTariff(TariffStrategy):
    BASE_FEE = 1200.0
    RATE_PER_KG = 300.0
    RATE_PER_KM = 50.0
    HEAVY_WEIGHT_THRESHOLD_KG = 15.0
    HEAVY_WEIGHT_SURCHARGE = 1500.0

    def calculate_base_cost(self, weight_kg: float, distance_km: float) -> float:
        cost = self.BASE_FEE + weight_kg * self.RATE_PER_KG + distance_km * self.RATE_PER_KM
        if weight_kg > self.HEAVY_WEIGHT_THRESHOLD_KG:
            cost += self.HEAVY_WEIGHT_SURCHARGE
        return cost


class FragileTariff(TariffStrategy):
    BASE_FEE = 500.0
    RATE_PER_KG = 180.0
    RATE_PER_KM = 25.0
    FRAGILE_MULTIPLIER = 1.25

    def calculate_base_cost(self, weight_kg: float, distance_km: float) -> float:
        raw_cost = self.BASE_FEE + weight_kg * self.RATE_PER_KG + distance_km * self.RATE_PER_KM
        return raw_cost * self.FRAGILE_MULTIPLIER


class ColdTariff(TariffStrategy):
    BASE_FEE = 900.0
    RATE_PER_KG = 250.0
    RATE_PER_KM = 40.0
    LONG_DISTANCE_THRESHOLD_KM = 100.0
    LONG_DISTANCE_SURCHARGE = 1000.0

    def calculate_base_cost(self, weight_kg: float, distance_km: float) -> float:
        cost = self.BASE_FEE + weight_kg * self.RATE_PER_KG + distance_km * self.RATE_PER_KM
        if distance_km > self.LONG_DISTANCE_THRESHOLD_KM:
            cost += self.LONG_DISTANCE_SURCHARGE
        return cost


TARIFF_REGISTRY: dict[DeliveryType, TariffStrategy] = {
    DeliveryType.STANDARD: StandardTariff(),
    DeliveryType.EXPRESS: ExpressTariff(),
    DeliveryType.OVERNIGHT: OvernightTariff(),
    DeliveryType.FRAGILE: FragileTariff(),
    DeliveryType.COLD: ColdTariff(),
}
