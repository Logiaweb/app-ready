---
name: app-ready
description: Makes a finished web app real and takes it live. For apps built on sample data (data kept in the browser, a pretend sign-in, simulated payments and emails), it saves a version, lists everything fake, shows a data map page to approve (tables, links between them, who sees what, a few decisions to pick, then a prompt to copy back), then connects Supabase - tables saved as migration files, row level security on every table and proven with a second account, real sign-in by email code or link with Resend for the emails, optionally a team and clients (invite people by email, roles like owner, admin, member and client, permissions enforced by the database, clients who see only their own project), screens swapped from sample data to Supabase one by one, uploads in Supabase Storage, Stripe in test mode when the app takes money - then runs the checks, shows a report and walks to a live app on Vercel with analytics, and stops once it's live. Use when someone says their web app is done, wants to connect a backend or database, add real sign-in or accounts, save data for real, connect Supabase or Stripe, invite team members or clients, add roles or permissions, or put their app online. For websites and landing pages, use launch-ready instead.
---

# App ready

For web apps (products with accounts, screens and data). For a website or landing page, use launch-ready instead.

The app looks finished but runs on sample data. This skill makes it real with Supabase, then takes it live on Vercel, and stops there. Work in plain English with the person: they may never have used a database. Say what you're about to do in one line before each pass, and never paste error logs at them: find the problem, explain it simply, fix it.

## The passes

| # | Pass | Read |
|---|------|------|
| 0 | Save and scan | below |
| 1 | Data map (shown, then approved) | `references/data-map.md` |
| 2 | Supabase setup | `references/supabase.md` |
| 3 | Security on every table | `references/security.md` |
| 4 | Real sign-in | `references/auth.md` |
| 5 | Team and clients: invites, roles, permissions (optional, only if the data map chose it) | `references/team.md` |
| 6 | Swap the sample data, screen by screen | `references/data-swap.md` |
| 7 | File uploads | `references/storage.md` |
| 8 | Payments in Stripe test mode (only if the app takes money) | `references/payments.md` |
| 9 | Checks | `references/checks.md` |
| 10 | Report | `references/report.md` |
| 11 | Go live, then stop | `references/go-live.md` |

Read each reference when you reach its pass, not before. If the person asks for one thing only ("just add sign-in"), run pass 0, the data map for what that touches, then that pass and a short report.

## 0. Save and scan

1. **Save a version.** If the project uses Git, commit everything and tag it `before-app-ready`. If it doesn't, run `git init`, commit, and tag. Say in one line that they can always come back to this point.
2. **Scan.** From the app's folder (the one with `package.json`):
   `python3 .claude/skills/app-ready/scripts/scan.py .`
   (use the skill's real folder if it's installed elsewhere). It is read-only. It lists the framework, where data is kept in the browser, sample data files, simulated actions (payments, emails, payouts, sign-in), the data types it can find, whether Supabase, Stripe or Resend are already installed, and the `.env` files. Confirm each finding by reading the file before you rely on it.
3. **Read the project docs** if there are any (`AGENTS.md`, `project.md`, the strategy, the plan): they say what the product promises, which decides who may see what.

Then go to pass 1. Change nothing in the app before the data map is approved.

## Rules for every pass

- **Never read or print secret keys.** Ask the person to paste keys into `.env.local` themselves (create the file with empty lines for them). The `service_role` key never goes in the browser, in client code, or in a `NEXT_PUBLIC_` variable.
- **Every database change is a migration file** in `supabase/migrations/`, so the whole setup can be rebuilt from the project.
- **Keep the app working at every step.** After each pass, run the type check and the build, open the screens it touched in the browser, and fix what broke before moving on.
- **Keep the sample data** as seed data, so the app never looks empty in development.
- **Commit after each pass** with a plain message ("Real sign-in with email codes").
- Supabase's and Stripe's docs change: when a step doesn't match what you see, check their current docs (or the Supabase MCP server's docs search) before guessing.

## Done when

- The data map was approved and the build follows it.
- Every table has row level security, and the second-account test passed (and the role test, if pass 5 ran).
- Sign-in, the app's data and its uploads are real; anything still simulated is listed in the report.
- The report page is shown, with the "Needs you" list.
- The app is live on Vercel with analytics on, or the person chose to stop before that.

Keep your to-do list to the passes above, one item each.

The pages use the Logiaweb look. The Inter Tight font is by The Inter Project Authors, under the SIL Open Font License (assets/OFL.txt).
