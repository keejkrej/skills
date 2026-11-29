import type { CheckoutEvent, CheckoutState, Order } from "./types";

/**
 * Authoritative transition table for an order. A state change that is not
 * listed here is meant to be a bug, and `apply` throws for it.
 */
export const TRANSITIONS: Record<
  CheckoutState,
  Partial<Record<CheckoutEvent, CheckoutState>>
> = {
  pending_payment: {
    payment_succeeded: "paid",
    payment_failed: "cancelled",
    cancel: "cancelled",
    expire: "cancelled",
  },
  paid: {
    fulfil: "fulfilled",
    cancel: "cancelled",
  },
  fulfilled: {},
  cancelled: {},
};

export function next(
  state: CheckoutState,
  event: CheckoutEvent,
): CheckoutState | null {
  return TRANSITIONS[state][event] ?? null;
}

export function apply(order: Order, event: CheckoutEvent): Order {
  const target = next(order.state as CheckoutState, event);
  if (target === null) {
    throw new Error(`illegal transition ${order.state} --${event}-->`);
  }
  order.state = target;
  order.updatedAt = new Date().toISOString();
  return order;
}
