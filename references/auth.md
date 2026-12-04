# Pass 4: Real sign-in

Use Supabase Auth. Keep the app's own sign-in screens and make them real; don't swap in a different design.

## The method

What the data map decided, usually **an emailed code or link, no password** (`signInWithOtp`). If the app already shows a 6-digit code step, keep it: change the email template to show `{{ .Token }}` and verify with `verifyOtp`. Otherwise use the magic link. Google sign-in is an extra, only if the data map chose it (it needs a Google Cloud OAuth client; walk them through it).

- Sign up and sign in can be the same screen: the code creates the account the first time.
- Pass the person's name as user metadata on sign-up, so the profiles trigger can fill it in.
- After sign-in: send new accounts to onboarding, returning ones to the app's home.
- Sign out clears the session and goes to the sign-in screen.
- Protect every private page: the middleware (`proxy.ts` in Next.js 16) refreshes the session and sends signed-out visitors to sign-in. Check on the server too; hiding a link isn't protection.
- Public pages (sign-in, public links, the marketing pages if they're in the same app) stay open.

## Emails through Resend

Supabase's built-in email sender only sends a few emails an hour and is meant for testing. Before real users arrive, send through Resend:

1. The person creates a Resend account, adds their domain and the DNS records Resend shows (free plan: 3,000 emails a month).
2. In Supabase: Authentication, then SMTP settings: host `smtp.resend.com`, port 465, user `resend`, the Resend API key as password, a sender like `hello@theirdomain.com`.
3. Rewrite the email templates (confirm, magic link or code) in the app's voice: one line, the code or button, one line on why they got it.

If they have no domain yet, keep the built-in sender for now and put Resend on the "Needs you" list.

## URLs

In Authentication, URL configuration: the site URL is `http://localhost:3000` for now, plus the redirect URLs the app uses. Pass 11 adds the live address.

## Check

Sign up with a real inbox, sign out, sign in again, open a private page while signed out (it must send you to sign-in), and open a public link while signed out (it must work).
