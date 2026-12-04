# Pass 3: Security on every table

Row level security (RLS) is what lets the publishable key live in the browser: the database itself refuses rows that aren't yours. A table without it is readable by anyone who opens the browser's developer tools. This pass is not optional.

## Write the rules

One migration, `supabase/migrations/<timestamp>_security.sql`. For each table, from the "who sees what" line of the data map:

- Owned by one account: four policies (select, insert, update, delete) `to authenticated`, each `using ((select auth.uid()) = owner_id)` (and `with check` on insert and update). Write `(select auth.uid())`, not `auth.uid()`: it's evaluated once per query instead of once per row.
- Child tables (a project's events) check the parent: `using (exists (select 1 from projects p where p.id = project_id and p.owner_id = (select auth.uid())))`, or carry their own `owner_id`, which is simpler and faster.
- `profiles`: each user reads and updates only their own row.
- No policy for `anon` unless the data map says something is public.
- **Public links** (a client paying or approving without an account): never open the table to `anon`. Use a server route or a `security definer` function that takes the link's token, checks it, and returns or changes only that one row, with exactly the fields the public page shows. Tokens are long and random (`encode(gen_random_bytes(24), 'hex')`), never the short reference people see.

If the data map chose a team or clients, write the role-based rules from `references/team.md` (section "The security rules") instead of the owner-only ones.

## Prove it works

Don't trust the rules, test them:

1. Sign up two test accounts, A and B (in the app, or by SQL in the dev project).
2. As A, create a row in every table.
3. As B (a client signed in as B, or SQL with `set local role authenticated; set local request.jwt.claims = '{"sub":"<B id>"}';`), try to select, update and delete A's rows. Every attempt must return nothing or fail.
4. As a visitor with no account (`anon`), try the same. Nothing.
5. If there are public links: with A's link, the public route shows that one project; with a made-up token, nothing.

Write the results in one short table in the chat (table, what B saw, what a visitor saw). Any leak is fixed before the next pass.

Then run Supabase's security advisor (MCP `get_advisors` with type security, or the Advisors page in the dashboard) and fix everything it flags.
