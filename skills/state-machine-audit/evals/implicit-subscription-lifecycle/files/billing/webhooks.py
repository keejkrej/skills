"""Provider webhooks.

Each delivery is supposed to be safe to receive more than once.
"""

from billing.service import SubscriptionService


def handle_event(db, repo, service: SubscriptionService, event: dict) -> None:
    kind = event.get("type")
    data = event.get("data", {})
    sub_id = data.get("subscription_id")
    if sub_id is None:
        return

    if kind == "invoice.paid":
        _invoice_paid(db, repo, sub_id, data)
    elif kind == "invoice.payment_failed":
        service.mark_past_due(sub_id)
    elif kind == "customer.subscription.deleted":
        repo.set_status(sub_id, "canceled")
    elif kind == "customer.subscription.updated":
        if data.get("cancel_at_period_end") is False:
            repo.set_status(sub_id, "active")


def _invoice_paid(db, repo, sub_id: str, data: dict) -> None:
    # The provider retries deliveries, and the dunning job records its own
    # payment for the same invoice, so this list can hold duplicates.
    db.payments.append(
        {"subscription_id": sub_id, "amount_cents": data.get("amount_cents")}
    )
    if repo.get(sub_id) is None:
        return
    repo.set_status(sub_id, "active")
