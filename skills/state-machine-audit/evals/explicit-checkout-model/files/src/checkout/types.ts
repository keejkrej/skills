export type CheckoutState =
  | "pending_payment"
  | "paid"
  | "fulfilled"
  | "cancelled";

export type CheckoutEvent =
  | "payment_succeeded"
  | "payment_failed"
  | "fulfil"
  | "cancel"
  | "expire";

export interface Order {
  id: string;
  state: CheckoutState | string;
  paymentIntentId: string;
  updatedAt: string;
}
