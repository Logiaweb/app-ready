# Pass 10: Report

Write `.app-ready/report.json` and build the page in the same command:

`python3 .claude/skills/app-ready/scripts/report.py .app-ready/report.json .app-ready/report.html`

Fields:

- `app`: the app's name.
- `summary`: 2 or 3 short lines (for example "Sign-in, projects and client pictures are real, in Supabase." "Payments run in Stripe test mode.").
- `real`: `[area, one line]` for everything that became real (Data, Sign-in, Emails, Uploads, Payments).
- `simulated`: `[what, why]` for everything still fake. Empty if nothing is.
- `security`: `[table, what another account saw, what a visitor saw]` from the pass 3 test, for example `["projects", "Nothing", "Nothing"]`.
- `needs_you`: `[what, where, what I need from you, steps]`. `steps` is a list of short click-by-click steps (3 to 7), shown in a panel the person opens with the arrow. Write them for someone who has never used the service: the exact page, the button names, what to paste where, a full https:// address when there's one (it becomes a link), and how to check it worked. Never put a secret key in a step; say where to paste it instead. The most important part: keys to add in production, a domain for Resend, Stripe live mode or Connect, a paid Supabase plan for backups and no pausing, anything legal. Empty means "Nothing: it's ready."
- `costs`: `[service, plan, when to upgrade]`, for example `["Supabase", "Free", "Pro ($25/month) before real users: daily backups, no pausing after a week"]`, `["Resend", "Free, 3,000 emails/month", "When you send more"]`, `["Vercel", "Hobby", "Pro if it's a business"]`. Check current prices on their pricing pages before writing them.

It's the Logiaweb look, nothing to design. Publish it if the Artifact tool is available (or open it), and also give the short version in the chat. End with: "Next: let's put it online." Then go to pass 11, unless the person wants to stop here.
