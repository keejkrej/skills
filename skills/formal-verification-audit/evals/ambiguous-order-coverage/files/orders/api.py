"""HTTP handlers for the order service."""

from datetime import datetime, timezone

from orders.lifecycle import cancel, mark_refunded


class Conflict(Exception):
    pass


def post_cancel(repo, order_id):
    order = repo.get(order_id)
    if order is None:
        raise KeyError(order_id)
    if order.shipped_at is not None:
        raise Conflict("shipment already exists")
    if order.status == "created":
        order.status = "canceled"
        order.canceled_at = datetime.now(timezone.utc)
        repo.save(order)
        return order
    cancel(order)
    repo.save(order)
    return order


def post_refund(repo, order_id, reason):
    order = repo.get(order_id)
    if order is None:
        raise KeyError(order_id)
    if order.shipped_at is not None:
        raise Conflict("cannot refund a shipped order")
    mark_refunded(order)
    repo.save(order)
    return order


def post_delivered(repo, order_id):
    # Called by the carrier webhook.
    order = repo.get(order_id)
    if order is None:
        raise KeyError(order_id)
    order.status = "delivered"
    order.delivered_at = datetime.now(timezone.utc)
    repo.save(order)
    return order
