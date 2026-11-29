import { orders } from "../db";

const PENDING_TTL_MS = 30 * 60 * 1000;
const PAID_TTL_MS = 24 * 60 * 60 * 1000;

// Runs every five minutes. Written before machine.ts existed and never moved
// over, so it assigns state directly.
export async function sweep(now: number) {
  const abandoned = await orders.findUpdatedBefore(now - PENDING_TTL_MS);
  for (const order of abandoned) {
    if (order.state === "pending_payment") {
      order.state = "cancelled";
      order.updatedAt = new Date(now).toISOString();
      await orders.save(order);
    }
  }

  const unfulfilled = await orders.findUpdatedBefore(now - PAID_TTL_MS);
  for (const order of unfulfilled) {
    if (order.state === "paid") {
      order.state = "cancelled";
      order.updatedAt = new Date(now).toISOString();
      await orders.save(order);
    }
  }
}
