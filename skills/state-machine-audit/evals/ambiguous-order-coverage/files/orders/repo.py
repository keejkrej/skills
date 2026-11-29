"""In-memory order store used by the API layer and the tests."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Optional


@dataclass
class Order:
    id: str
    status: str = "created"
    created_at: Optional[datetime] = None
    paid_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    canceled_at: Optional[datetime] = None
    refunded_at: Optional[datetime] = None
    # Warehouse sets this when only part of the order has left the building.
    partially_shipped: bool = False
    refund_window_days: int = 30


class OrderRepo:
    def __init__(self) -> None:
        self.orders: Dict[str, Order] = {}

    def get(self, order_id: str) -> Optional[Order]:
        return self.orders.get(order_id)

    def save(self, order: Order) -> None:
        self.orders[order.id] = order
