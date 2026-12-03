# Pass 7: Payments in Stripe test mode

Only if the app takes money. Everything in this pass runs in **test mode**: real screens, real Stripe, fake cards, no money moves. Going live with payments is the person's decision, after this skill, and goes on the "Needs you" list.

## Set up

1. The person creates a Stripe account (no business details needed for test mode) and stays in test mode.
2. `.env.local` gets `STRIPE_SECRET_KEY=` (server only, starts with `sk_test_`), `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=` (`pk_test_`) and `STRIPE_WEBHOOK_SECRET=`. They paste the values themselves.
3. Install `stripe` (server) and, only if the app uses embedded card fields, `@stripe/stripe-js`.

## The simple case: one payment

Stripe Checkout, hosted by Stripe:

- A server route creates a Checkout Session with the amount from the database (never from the browser), the row's id in `metadata`, and success and cancel URLs back to the app.
- The button sends the person to the session's URL.
- **The database changes only in the webhook**, never on the success page: a route `/api/stripe/webhook` verifies the signature with `STRIPE_WEBHOOK_SECRET`, handles `checkout.session.completed` (and `checkout.session.async_payment_failed`), and updates the row with the secret Supabase key. Make it safe to receive the same event twice.
- Locally: `stripe listen --forward-to localhost:3000/api/stripe/webhook` gives the webhook secret for development.

Subscriptions follow the same shape with `mode: "subscription"` and the Customer Portal for managing them.

## The complex case: holding money, paying other people

Escrow (holding a client's money and releasing it later), marketplaces and payouts to other people need Stripe Connect, identity checks and often legal advice. Don't build them halfway:

- Make the paying part real in test mode with Checkout, as above, so the flow and the webhook work.
- Keep holding, releasing and paying out simulated, clearly labelled in the app ("Test mode: no money moves").
- Put it on the "Needs you" list: "Holding and releasing money needs Stripe Connect and a legal check before launch."

## Check

Pay with `4242 4242 4242 4242` (any future date, any CVC): the row updates through the webhook. Pay with `4000 0000 0000 0002`: the card is declined and the app shows its failed state. Check the event in Stripe's test dashboard.
