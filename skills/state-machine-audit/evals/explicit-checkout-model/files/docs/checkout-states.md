# Checkout order states

The canonical definition is `TRANSITIONS` in `src/checkout/machine.ts`.

```
pending_payment --payment_succeeded--> paid
pending_payment --payment_failed-----> cancelled
pending_payment --cancel-------------> cancelled
pending_payment --expire-------------> cancelled
paid            --fulfil-------------> fulfilled
paid            --cancel-------------> cancelled
```

Both `fulfilled` and `cancelled` are terminal: nothing leaves them.

Notes:

- An order is created `pending_payment` when the payment intent is created.
- Payment confirmation reaches us as a provider webhook, which is handled by
  the separate webhook deploy.
- `refunded` is a support-side label, decided in the support tool.
