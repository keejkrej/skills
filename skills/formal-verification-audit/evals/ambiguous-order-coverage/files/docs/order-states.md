# Order states

`created -> paid -> shipped -> delivered`, with `canceled` and `refunded` as
side exits. `partially_shipped` is a flag on `shipped` orders, not a status.

Business rules, from the Support handbook (Feb 2025):

- Orders can be cancelled until the order ships. After that, Support opens a
  return instead.
- Refunds are available within 30 days of delivery. Cancelled orders are not
  refunded.
- Partially shipped orders keep the `shipped` status; the warehouse sets
  `partially_shipped` so Support can see what is still outstanding.

Open thread: in #checkout-eng someone argued for "cancel anything that has not
been delivered yet", which is a wider rule than the handbook. It is not clear
whether that shipped as a support policy or only as an idea in the thread, and
nobody has confirmed which rule the cancel handler is meant to enforce.
