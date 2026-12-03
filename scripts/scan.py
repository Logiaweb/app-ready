#!/usr/bin/env python3
"""Read-only inventory of what is still fake in a web app, before connecting a backend.

Usage: python3 scan.py [app folder]

Lists the framework, where data is kept in the browser, sample data files, simulated actions,
the data types it can find, which backend packages are installed, and the .env files (names only,
never their values). Changes nothing.
"""
import json
import pathlib
import re
import sys

SKIP = {"node_modules", ".next", ".git", "dist", "build", ".turbo", ".vercel", "out", ".svelte-kit", "coverage", ".app-ready"}
CODE = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".vue", ".svelte", ".astro"}

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()


def files():
    for p in root.rglob("*"):
        if any(part in SKIP for part in p.relative_to(root).parts):
            continue
        if p.is_file() and p.suffix in CODE and not p.name.endswith(".d.ts"):
            yield p


def rel(p):
    return str(p.relative_to(root))


pkg = {}
if (root / "package.json").exists():
    try:
        pkg = json.loads((root / "package.json").read_text())
    except ValueError:
        pass
deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

framework = next((name for key, name in [("next", "Next.js"), ("@sveltejs/kit", "SvelteKit"), ("nuxt", "Nuxt"), ("astro", "Astro"),
                                         ("@remix-run/react", "Remix"), ("react-router", "React Router"), ("vite", "Vite")] if key in deps), "unknown")
print(f"App: {root.name}")
print(f"Framework: {framework}" + (f" {deps.get('next', '')}" if framework == "Next.js" else ""))

storage, sample, simulated, types = [], [], [], []
STORE = re.compile(r"\b(localStorage|sessionStorage|indexedDB)\b")
FAKE = re.compile(r"simulat|\bfake\b|pretend|\bmock(ed)?\b|\bdemo\b|not real|nothing is (sent|charged)|any (six|6) digits", re.I)
ACTION = re.compile(r"pay|charge|stripe|email|send|payout|release|refund|sign.?in|sign.?up|log.?in|otp|code|password|upload|invite|notif", re.I)
TYPE = re.compile(r"^export\s+(interface|type)\s+(\w+)")
SAMPLE_NAME = re.compile(r"(seed|sample|mock|fixture|demo|dummy|fake)", re.I)

for f in files():
    try:
        lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        continue
    r = rel(f)
    hits = [i + 1 for i, l in enumerate(lines) if STORE.search(l)]
    if hits:
        storage.append(f"{r} (lines {', '.join(map(str, hits[:6]))})")
    if SAMPLE_NAME.search(f.stem) and len(lines) > 20:
        sample.append(f"{r} ({len(lines)} lines)")
    for i, l in enumerate(lines):
        if FAKE.search(l) and ACTION.search(l):
            simulated.append(f"{r}:{i + 1}  {l.strip()[:110]}")
        m = TYPE.match(l.strip())
        if m and "components/" not in r and ("/lib/" in "/" + r or "type" in f.stem or "model" in f.stem or "schema" in f.stem):
            types.append(f"{m.group(2)} ({r})")


def section(title, items, empty="none found", limit=40):
    print(f"\n{title}")
    if not items:
        print(f"  {empty}")
    for it in items[:limit]:
        print(f"  - {it}")
    if len(items) > limit:
        print(f"  ... and {len(items) - limit} more")


section("Data kept in the browser", storage)
section("Sample data files", sample)
section("Simulated actions (check each one)", simulated, limit=30)
section("Data types", sorted(set(types)), limit=60)

print("\nBackend packages")
for key, label in [("@supabase/supabase-js", "Supabase"), ("@supabase/ssr", "Supabase SSR"), ("stripe", "Stripe (server)"),
                   ("@stripe/stripe-js", "Stripe (browser)"), ("resend", "Resend"), ("posthog-js", "PostHog"),
                   ("@vercel/analytics", "Vercel Analytics"), ("prisma", "Prisma"), ("drizzle-orm", "Drizzle"), ("firebase", "Firebase")]:
    print(f"  - {label}: {'installed ' + deps[key] if key in deps else 'not installed'}")
print(f"  - supabase/ folder: {'yes' if (root / 'supabase').exists() else 'no'}"
      + (f", {len(list((root / 'supabase' / 'migrations').glob('*.sql')))} migrations" if (root / 'supabase' / 'migrations').exists() else ""))

envs = sorted(p.name for p in root.glob(".env*") if p.is_file())
print("\n.env files (names only)")
print("  " + (", ".join(envs) if envs else "none"))
gi = (root / ".gitignore").read_text(errors="ignore") if (root / ".gitignore").exists() else ""
ignored = bool(re.search(r"^\.env", gi, re.M))
print("  .env files ignored by Git: " + ("yes" if ignored else "NO - add .env* to .gitignore"))
