# Pass 1: Data map

Before touching the app, show the person what the database will hold, as one page they can read in two minutes. They approve it by picking the open decisions and pasting back a prompt. Nothing else changes until that prompt comes back.

## Work it out

From the scan, the app's types (`types.ts`, `models`, the sample data file) and the screens:

1. **Tables.** One per kind of thing the app keeps (clients, projects, invoices). Use the app's own words, in plural snake_case (`projects`, `project_events`). For each one: one line on what it holds, its fields with a type (`text`, `integer`, `numeric`, `boolean`, `timestamptz`, `date`, `uuid`, `jsonb`, an enum) and a short note where it helps ("in cents", "one of: proposal, funded, ..."). Every table that belongs to a user gets `owner_id uuid` pointing to the signed-in user, plus `id` and `created_at`.
2. **What the person themselves is** usually a `profiles` table, one row per account, linked to Supabase's own users table (`auth.users`). Never copy emails or passwords into your own tables beyond what the screens show.
3. **Links.** Which table points to which ("a project belongs to one client"). Keep lists that only exist inside one thing (a project's timeline) as their own table when they grow over time; small fixed lists (a scope of 3 to 6 lines) can stay as a `text[]` or `jsonb` field.
4. **Who sees what.** In plain words per table ("only the account that created it"). This becomes the security rules in pass 3. Watch for **people without an account** who still need to see something (a client opening a shared link, a public profile page): say exactly what they see and how (for example "only the one project behind the link, through a server function that checks the link's token, never the table itself").
5. **Screens.** Which screens read or write each table.
6. **What becomes real, and what stays simulated.** Go through every fake thing from the scan: data in the browser, sign-in, emails, payments, payouts, uploads. Each one either becomes real in a pass of this skill, or stays simulated and goes on the "Needs you" list with the reason.
7. **Decisions.** At most 5, only those that change the build, each with your recommendation first. Typical ones: how people sign in (email code or magic link, recommended; Google sign-in as an extra), whether the sample data is loaded for a new account (recommended: an empty account with a "Load sample data" button), what happens to money (Stripe test mode, recommended), anything about public links, and **who uses the app** (only you, a team with roles, clients who see only their own project, or both). If the answer isn't "Only you", read `references/team.md` now: it adds the workspace, member and invitation tables to this map and changes the "who sees what" lines to roles.

## Build the page

Write `.app-ready/data-map.json` (see `assets/data-map-example.json` for a full real example) and build the page in the same command:

`python3 .claude/skills/app-ready/scripts/datamap.py .app-ready/data-map.json .app-ready/data-map.html`

Fields: `app`, `title` (one word in `*stars*` turns orange, for example "Seal: make it *real*"), `summary` (2 sentences: what it is today, what it becomes), `fake` as `[what, where, becomes]` (`becomes` starts with "Real:" or "Stays simulated:"), `tables` as `{name, about, fields: [[name, type, note]], who, screens: []}`, `links` (one sentence each), `public` (what people without an account see, or empty), `decisions` as `{id, question, options: [], default}`, `promptIntro`, `promptOutro`.

It's the Logiaweb look, nothing to design. If the Artifact tool is available, publish `.app-ready/data-map.html` and give the link; otherwise open it.

## Hand it over

In the chat, give only the link and this line:

"Check the tables, pick an answer for each decision (my recommendation is already selected), then press Copy the prompt and paste it here."

When the prompt comes back, follow it: it's the approved data map. If the person asks for changes instead, update the JSON, rebuild the page and send the link again.
