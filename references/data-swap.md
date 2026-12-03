# Pass 5: Swap the sample data, screen by screen

The goal: every screen reads and writes Supabase, and looks exactly as it did.

## How

1. **Keep the app's data functions, change what's inside them.** If the app has a store (`store.ts`, a context, hooks like `useProjects`), keep its names and shapes and replace the browser storage with Supabase calls. Screens then barely change. Map database rows to the app's existing types in one place (`amount_cents` to `amount`, `client_id` to `clientId`).
2. **One screen at a time**, in the order a new user meets them: onboarding, the home screen, the detail screen, the create form, then the rest. After each one, open it in the browser, use it, reload the page (the data must still be there), and commit.
3. **Reads:** on the server where the framework allows it (Next.js server components), otherwise in the client with the browser client. Select only the fields the screen shows.
4. **Writes:** server actions or route handlers in Next.js, or the browser client protected by RLS. Show the change straight away and roll it back with a short message if the save fails.
5. **Actions that touch money, other people or many rows** (release a payment, send an email, delete an account) go through a server route or a database function, never only the browser.
6. **States:** every screen gets a loading state (the app's skeletons if it has them), an empty state (the app's own, with its one action), and an error state with a retry. Test each once.
7. **Live updates** only where the data map asked for them (Supabase Realtime); most apps don't need them.
8. **Sample data:** if the person chose "Load sample data", that button inserts the sample rows for the signed-in account through one server action. Remove "this is a demo" notes that are no longer true, and keep the ones that still are (payments in test mode).

When every screen is done, search the code for the browser storage key and the sample data imports: only the sample data button may still use them.
