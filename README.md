# app-ready

A Claude skill to run once your web app is designed and built on sample data. It makes it real with Supabase and takes it live on Vercel:

1. Saves a version and lists everything that is still fake (data kept in the browser, the pretend sign-in, simulated emails and payments).
2. Shows a **data map page** to approve: the tables, how they link, who sees what, which screens use them, and a few decisions to pick. You copy the prompt back into the chat.
3. Sets up Supabase: tables saved as migration files, row level security on every table, proven with a second test account.
4. Real sign-in by email code or link, with Resend sending the emails.
5. Swaps every screen from sample data to Supabase, one at a time, with loading, empty and error states.
6. File uploads in Supabase Storage.
7. Payments in Stripe test mode, if the app takes money. Anything complex (escrow, payouts to others) stays simulated and is flagged.
8. Checks (Supabase advisors, secrets, forms, mobile, speed, accessibility), then a **report page**.
9. Goes live: a production Supabase project, Vercel, auth URLs, the Stripe webhook, then analytics (Vercel and PostHog). Stops once it's live.

For websites and landing pages, use launch-ready instead.

## Install

Copy this folder into your project's `.claude/skills/` folder (or `~/.claude/skills/`), then tell Claude "my app is done, let's make it real".

## Requirements

Python 3, Node.js, a Supabase account (free plan is fine), and for payments a Stripe account in test mode. The Supabase MCP server (`claude mcp add --transport http supabase https://mcp.supabase.com/mcp`) makes setup smoother but isn't required.

## Font

The pages use the Logiaweb look. The Inter Tight font is by The Inter Project Authors, under the SIL Open Font License (`assets/OFL.txt`).
