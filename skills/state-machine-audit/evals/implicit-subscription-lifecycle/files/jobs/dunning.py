"""Daily dunning run: retry failed renewals, then give up.

Scheduled once a day by the platform scheduler; it may also be run by hand
after an incident.
"""

MAX_ATTEMPTS = 3


def run(db, repo, gateway, now) -> None:
    for sub_id, sub in list(db.subscriptions.items()):
        if sub.status != "past_due":
            continue

        attempts = db.dunning_attempts.get(sub_id, 0)
        if attempts >= MAX_ATTEMPTS:
            repo.set_status(sub_id, "canceled")
            continue

        # No idempotency key and no check for a payment that already landed,
        # so a retry after a gateway timeout charges the card again.
        result = gateway.charge(
            customer_id=sub.customer_id,
            amount_cents=sub.amount_due_cents,
        )
        if result.ok:
            db.payments.append(
                {"subscription_id": sub_id, "amount_cents": sub.amount_due_cents}
            )
            repo.set_status(sub_id, "active")
            db.dunning_attempts.pop(sub_id, None)
        else:
            db.dunning_attempts[sub_id] = attempts + 1
