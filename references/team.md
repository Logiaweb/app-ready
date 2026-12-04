# Pass 5: Team and clients (optional)

Some apps are used by one person. Others are used by a team, or shared with clients: a studio invites its designers, a freelancer invites a client to review and approve. This pass adds that: invitations by email, roles, and permissions the database enforces.

**Run it only if the data map's "Who uses the app?" decision is anything other than "Only you".** If it is "Only you", skip this pass and say in one line that it can be added later with "add team members to my app".

Explain it to the person with a picture they know: it works like sharing a Google Doc. There's an owner, people you invite by email, and each person gets a role that says what they can do.

## The roles

Start from these four. Rename them in the app's own words (a studio might say "Designer" for member), and drop the ones the app doesn't need.

| Role | Can do | Can't do |
|---|---|---|
| Owner | Everything, including billing and deleting the workspace | Leave while they're the only owner |
| Admin | Invite and remove people, change roles (except the owner's), see and edit all work | Delete the workspace, touch billing |
| Member | See and edit all the workspace's work | Invite people, change roles |
| Client | See only the projects shared with them, and do what the app lets clients do there (comment, approve, pay) | See other projects, other clients, the team list or any money that isn't theirs |

A person can belong to several workspaces (a freelancer working with two studios). Keep it simple unless the app needs more: one role per person per workspace.

## What changes in the data map (pass 1)

When this pass is chosen, the data map shows these tables and the "who sees what" lines use roles instead of "only the account that created it":

- `workspaces`: `id`, `name`, `created_by`, `created_at`. The shared space (a studio, a company). New accounts get their own workspace automatically, so a solo user never sees the word.
- `workspace_members`: `workspace_id`, `user_id`, `role` (enum: `owner`, `admin`, `member`, `client`), `created_at`, unique on (`workspace_id`, `user_id`).
- `invitations`: `id`, `workspace_id`, `email`, `role`, `token_hash`, `invited_by`, `project_id` (only for client invites, the one project they get), `expires_at` (7 days), `accepted_at`, `revoked_at`.
- `project_access` (only if there are clients): `project_id`, `user_id`, `created_at`. Which projects each client can open.
- The app's own tables get `workspace_id` instead of (or as well as) `owner_id`. Keep `created_by` where the screens show who made something.

Add the decision to the data map, with your recommendation first, based on what the product is:

- "Who uses the app?" Options: "Only you", "You and your team, with roles", "You and your clients (each client sees only their own project)", "Your team and your clients". Recommend from the strategy and screens: an app with a client page, approvals or a "share" button points to clients; words like studio, agency, team or seats point to a team.

## The security rules (written in pass 3)

Membership decides everything, and the database enforces it, not the screens.

1. Two helper functions in a migration, `security definer`, `stable`, with `set search_path = ''`, in a private schema (not exposed by the API):
   - `private.is_member(ws uuid, roles text[] default null)`: true if the signed-in user is in that workspace (with one of those roles, if given).
   - `private.can_see_project(p uuid)`: true for owner, admin and member of the project's workspace, and for a client listed in `project_access` for that project.
   Use them in policies as `(select private.is_member(workspace_id))`, so they run once per query. They also avoid the classic trap: a policy on `workspace_members` that reads `workspace_members` loops forever.
2. Workspace tables: select, insert, update for members (`owner`, `admin`, `member`); delete for `owner` and `admin` unless the data map says otherwise.
3. Project tables and their children: select through `can_see_project`. Clients can only insert or update what the data map gives them (their comments, an approval), never the project itself.
4. `workspace_members`: members see the list; only `owner` and `admin` insert, update or delete, and nobody can change or remove the last owner (check it in the server action and in a trigger).
5. `invitations`: only `owner` and `admin` of that workspace see and create them. Accepting goes through a server function, never through a policy that lets an invited person read the table.
6. Money and billing tables: `owner` only (and `admin` if the data map says so). Clients see only their own payments.

## Inviting someone

Build it with the app's own components and look (the component library first), in the screens the app already has:

1. **A Team page** in the settings: the members with their role (a picker for owner and admin, plain text for others), a Remove button, an invite form (email + role), and the pending invitations with Resend and Cancel. Members and clients don't see the invite form at all.
2. **"Share with client"** on a project (only if the app has clients): an email field that sends a client invite for that one project.
3. **Sending:** a server action checks the inviter's role, makes a long random token (`crypto.randomBytes(32)`), stores only its hash, and sends the email through Resend: who invited them, to what, one button. The link is `<site URL>/invite/<token>`. Never put the role or the workspace id in the link.
4. **Accepting:** the invite page signs the person in first (the same email code as pass 4; a new person gets an account on the way). Then a server function checks: the token's hash matches, it isn't expired, revoked or used, and the signed-in email is the invited email. It adds the membership (and the `project_access` row for a client) and marks the invite accepted, in one transaction. Then it opens the workspace, or the shared project for a client. A wrong email gets a plain message: "This invite was sent to another email. Sign in with that one, or ask for a new invite."
5. **Switching:** if a person belongs to more than one workspace, a small switcher in the menu. If they belong to one, no switcher.
6. **Removing:** removing a member or a client takes effect at once (their next request is refused by the database). Say so in the confirm dialog.

If Resend isn't set up yet (no domain), invites still work in development: show the invite link on screen to copy, and put "Send invites by email" on the "Needs you" list.

## Prove it works

Extend the two-account test from pass 3 into a role test. Make four test accounts: owner, member, client (with one shared project) and an outsider. Then check, through the real app and by SQL as each role:

| Try | Owner | Member | Client | Outsider |
|---|---|---|---|---|
| Open the shared project | yes | yes | yes | no |
| Open a project not shared with the client | yes | yes | no | no |
| See the team list | yes | yes | no | no |
| Invite someone | yes | no | no | no |
| Change a role | yes | no | no | no |
| See billing / money tables | yes | no | only their own | no |

Then the invite edge cases: an expired invite, a used invite, a cancelled invite and an invite opened with another email all fail; removing the client cuts their access on the next page load; the last owner can't be removed or demoted.

Write the results as one short table in the chat. Any leak is fixed before the next pass. Add the role rows to the report's security table (pass 10), for example `["projects (as client)", "Only the shared project", "Nothing"]`.

## Out of scope (goes on the "Needs you" list if the person asks)

Single sign-on for companies (SAML), paying per seat, audit logs, custom roles built by the user. Each is a project of its own; say so plainly.
