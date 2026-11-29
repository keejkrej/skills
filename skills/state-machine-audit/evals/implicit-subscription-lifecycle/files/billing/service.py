"""Subscription lifecycle: trial start, activation, cancellation, resumption."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

VALID_STATUSES = {"trialing", "active", "past_due", "canceled"}


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Subscription:
    id: str
    customer_id: str
    status: str
    amount_due_cents: int
    current_period_end: datetime
    cancel_at_period_end: bool = False
    canceled_at: Optional[datetime] = None


class SubscriptionRepository:
    def __init__(self, db):
        self.db = db

    def get(self, sub_id: str) -> Optional[Subscription]:
        return self.db.subscriptions.get(sub_id)

    def save(self, sub: Subscription) -> None:
        self.db.subscriptions[sub.id] = sub

    def set_status(self, sub_id: str, status: str) -> None:
        """Low-level writer. Every caller is responsible for guarding it."""
        assert status in VALID_STATUSES, status
        sub = self.db.subscriptions[sub_id]
        sub.status = status
        if status == "canceled" and sub.canceled_at is None:
            sub.canceled_at = _now()
        self.save(sub)


class SubscriptionService:
    def __init__(self, repo: SubscriptionRepository, gateway):
        self.repo = repo
        self.gateway = gateway

    def start_trial(self, customer_id: str) -> Subscription:
        sub = Subscription(
            id=f"sub_{customer_id}",
            customer_id=customer_id,
            status="trialing",
            amount_due_cents=0,
            current_period_end=_now() + timedelta(days=14),
        )
        self.repo.save(sub)
        return sub

    def activate_after_trial(self, sub_id: str) -> None:
        sub = self.repo.get(sub_id)
        if sub is None or sub.status != "trialing":
            return
        self.repo.set_status(sub_id, "active")

    def cancel(self, sub_id: str, immediate: bool = False) -> None:
        sub = self.repo.get(sub_id)
        if sub is None or sub.status == "canceled":
            return
        if immediate:
            self.repo.set_status(sub_id, "canceled")
        else:
            sub.cancel_at_period_end = True
            self.repo.save(sub)

    def resume(self, sub_id: str) -> None:
        """Undo a pending cancellation. Support also uses it to restart."""
        sub = self.repo.get(sub_id)
        if sub is None or sub.status == "active":
            return
        sub.cancel_at_period_end = False
        self.repo.set_status(sub_id, "active")

    def mark_past_due(self, sub_id: str) -> None:
        sub = self.repo.get(sub_id)
        if sub is None or sub.status == "canceled":
            return
        self.repo.set_status(sub_id, "past_due")
