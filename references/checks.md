# Pass 9: Checks

1. **Supabase advisors**, security and performance (MCP `get_advisors`, or the Advisors page). Fix every security warning. Fix performance warnings that matter now (missing indexes on foreign keys, policies calling `auth.uid()` per row).
2. **Secrets:** search the code and the built output for `service_role`, `sb_secret_`, `sk_test_`, `sk_live_` and the secret env names: they must only appear in server files and `.env.local`. `.env*` is in `.gitignore`, and no key was ever committed (check `git log -p` for key patterns; if one was, it must be rolled in the dashboard, not just deleted).
3. **The RLS test from pass 3 again**, now through the real app: sign in as B and open A's project address directly. The app shows "not found", never A's data. If pass 5 ran, repeat its role table through the real app too (client, member, outsider).
4. **Forms:** the server checks every input again (amounts, emails, lengths), not only the browser.
5. **Errors:** no screen shows a raw database error; each says what happened in one line and offers a retry.
6. **Launch-ready's app checks:** if the launch-ready skill is installed, run its mobile, speed and accessibility passes on the app's screens (`references/mobile.md`, `performance.md`, `accessibility.md` there). If it isn't, at least check the main screens on a phone width: no sideways scroll, tap targets of 44px, readable text.
7. **Private pages stay out of search:** the app's private screens send `noindex` (or the app lives on its own subdomain with a robots file that blocks it). The public pages, if any, keep their SEO.
8. **Build:** type check, lint and the production build pass.
