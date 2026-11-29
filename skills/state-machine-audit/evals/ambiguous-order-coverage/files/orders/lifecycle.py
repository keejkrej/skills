"""Order status transitions.

Not every status write lives here: the API layer sets a few directly, and the
warehouse webhook is in a different service entirely.
"""

from datetime import datetime, timezone

STATUSES = ("created", "paid", "shipped", "delivered", "canceled", "refunded")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def mark_paid(order) -> None:
    if order.paid_at is not None:
        return
    order.status = "paid"
    order.paid_at = _now()


def mark_shipped(order, partial: bool = False) -> None:
    order.status = "shipped"
    order.shipped_at = order.shipped_at or _now()
    if partial:
        order.partially_shipped = True


def cancel(order) -> None:
    # Unpaid orders are cancelled here; paid ones are cancelled by the API
    # handler with its own check.
    if order.status not in ("created", "paid"):
        raise ValueError(f"cannot cancel an order in status {order.status}")
    order.status = "canceled"
    order.canceled_at = _now()


def mark_refunded(order) -> None:
    # Deliberately unconditional: the caller decides whether a refund is
    # allowed, this only records it.
    if order.refunded_at is not None:
        return
    order.status = "refunded"
    order.refunded_at = _now()
