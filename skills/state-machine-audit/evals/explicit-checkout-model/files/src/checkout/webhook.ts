import { orders } from "../db";
import type { Order } from "./types";

// Provider webhook. It runs on a separate deploy from the checkout API, which
// is why it does not go through machine.ts yet (see TODO PAY-1188).
export async function handleProviderWebhook(req: any, res: any) {
  const event = req.body;

  const order: Order | null = await orders.findByPaymentIntent(
    event.data?.object?.payment_intent,
  );
  if (!order) {
    return res.status(404).end();
  }

  switch (event.type) {
    case "payment_intent.succeeded": {
      order.state = "paid";
      order.updatedAt = new Date().toISOString();
      await orders.save(order);
      break;
    }
    case "charge.refunded": {
      order.state = "refunded";
      order.updatedAt = new Date().toISOString();
      await orders.save(order);
      break;
    }
    default:
      break;
  }

  return res.status(200).end();
}
