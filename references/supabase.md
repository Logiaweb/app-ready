# Pass 2: Supabase setup

## Connect

Pick the first that works, and say which in one line:

1. **The Supabase MCP server** (`https://mcp.supabase.com/mcp`). If it's connected, use it to create the project, apply migrations (`apply_migration`), run SQL, read the advisors, generate types and search the docs. If it isn't, offer to add it: `claude mcp add --transport http supabase https://mcp.supabase.com/mcp`, then the person signs in once in the browser. Ask before adding it.
2. **The Supabase CLI** (`npx supabase ...`): `npx supabase login`, `npx supabase init`, `npx supabase link --project-ref <ref>`, `npx supabase db push` to apply migrations, `npx supabase gen types typescript --linked > src/lib/database.types.ts`.

If they don't have a Supabase account yet: they sign up at supabase.com (free plan), create an organization, and you create the project (or they do, and give you its reference id). Name it after the app, with `-dev` at the end: the live app gets its own project in pass 11. Pick the region closest to their users.

## Keys

Create `.env.local` with the names and empty values, then ask the person to paste the values from the project's API settings themselves:

```
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY=
SUPABASE_SECRET_KEY=
```

(Older projects call them the `anon` key and the `service_role` key: same roles.) The publishable key is safe in the browser because the security rules protect the data. The secret key bypasses every rule: server code only, never `NEXT_PUBLIC_`, never in the chat. Check `.env.local` is in `.gitignore`. For Vite apps the public names start with `VITE_` instead.

## Tables

Write the approved data map as one migration, `supabase/migrations/<timestamp>_initial_schema.sql`:

- Enums for fixed lists (`create type stage as enum (...)`).
- Tables in dependency order, `id uuid primary key default gen_random_uuid()`, `created_at timestamptz not null default now()`, `owner_id uuid not null references auth.users (id) on delete cascade default auth.uid()` on every user-owned table.
- Foreign keys with `on delete` chosen on purpose (cascade a project's events with the project; restrict deleting a client that still has projects).
- Money as integer cents (`amount_cents integer not null check (amount_cents >= 0)`), dates as `date`, times as `timestamptz`.
- An index on every foreign key and on `owner_id`.
- `alter table ... enable row level security;` on every table, in the same migration (the rules themselves come in pass 3).
- A `profiles` table created automatically for each new user by a trigger on `auth.users`.

Apply it, then generate the TypeScript types into the project.

## Seed data

Turn the app's sample data into `supabase/seed.sql` for local development, and keep the sample data file in the app for the "Load sample data" button if the person chose it. A new real account starts empty unless they chose otherwise.

## The client

Install `@supabase/supabase-js` (and `@supabase/ssr` for Next.js). Create one browser client and one server client in `src/lib/supabase/`, following Supabase's current Next.js guide (the session is refreshed in middleware, `proxy.ts` in Next.js 16). One place creates clients; screens never call `createClient` themselves.

Warn the person in one line: free projects pause after a week without activity (they wake up from the dashboard), and have no daily backups. The report says when a paid plan is worth it.
