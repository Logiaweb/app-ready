# Pass 11: Go live, then stop

The live app gets its own Supabase project, so real users never share a database with test data.

1. **A production Supabase project**, named after the app (without `-dev`), same region. Apply every migration to it (`npx supabase link` to the new project, then `npx supabase db push`, or MCP `apply_migration` on the new project). No seed data. Set up the same SMTP (Resend) and email templates.
2. **Vercel.** Import the GitHub repo at vercel.com/new (or `npx vercel` from the folder). In Settings, Environment Variables, the person pastes the production values: the Supabase URL and keys of the production project, and the Stripe test keys if the app takes money (live keys only when they decide to go live with payments). Deploy.
3. **Auth URLs.** In the production Supabase project, Authentication, URL configuration: the site URL is the live address, plus its redirect URLs (and `https://*-<team>.vercel.app/**` if they want preview deployments to sign in).
4. **Stripe webhook.** In Stripe's test dashboard, add an endpoint `https://<live address>/api/stripe/webhook` for the events the app handles, and put its signing secret in Vercel as `STRIPE_WEBHOOK_SECRET`. Redeploy.
5. **Domain.** If they have one, add it in Vercel (Settings, Domains) and follow the DNS records it shows; then update the Supabase site URL and the Stripe webhook to it.
6. **Try it live.** Sign up with a real inbox, create something, reload, sign out and in, open a public link signed out, and run one test payment if there are payments.
7. **Analytics, last.**
   - Visits: in Vercel, the Analytics tab, Enable, then install `@vercel/analytics` and add `<Analytics />` to the root layout.
   - What people do inside the app: PostHog (free plan), with `posthog-js` and its Next.js setup. Identify signed-in users by their Supabase user id only, never their email. Track the few actions that matter (signed up, created the first item, paid) rather than everything.
   - Redeploy and check that a visit and an event show up.

Then say, in one line: "Your app is live at <address>." List anything left on the "Needs you" list, and stop. Don't start new work unless they ask.

If pass 5 ran: set the site URL used in invite links to the live address, send yourself a real invite from the live app, accept it in a private window, and check it opens the right workspace or project.
