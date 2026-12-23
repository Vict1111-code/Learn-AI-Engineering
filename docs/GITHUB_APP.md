# Learners' own GitHub accounts

Every learner can connect their GitHub account in **Settings** and have their solutions saved to a repository they choose.
It needs one GitHub App, created once by the owner. Until then, members get a button that opens GitHub's website with the file filled in.

## Switch it on (owner, once)

1. Sign in to the **live** site as the owner and open **Settings > Let learners connect their own GitHub**. The link there opens GitHub's form with every setting filled in:
   contents *read and write*, no webhook, public, and `https://<your site>/api/github/callback` as both callback and setup address.
2. On the app's page, copy the **Client ID**, generate a **client secret** and generate a **private key** (`.pem`).
3. Set on the server: `GITHUB_APP_CLIENT_ID`, `GITHUB_APP_CLIENT_SECRET`, `GITHUB_APP_PRIVATE_KEY` (the whole file; real line breaks and `\n` both work).
4. Apply `supabase/migrations/0003_github_links.sql`, then deploy.

The code can be deployed before steps 2 to 4: the new table is not read until all three settings are present.
For local work, add `http://localhost:5173/api/github/callback` to the app's callback addresses and set `GITHUB_APP_CALLBACK_URL` to it.

## How it works

1. **Whose account is it?** The learner signs in on GitHub. The `state` value is signed and names the learner, and the page finishes the connection as that learner, so nobody can attach an account to someone else's profile. The token from this step reads one thing, the account name, and is revoked.
2. **What may we use?** The learner installs the app on their own account and picks repositories. The server asks GitHub for the installation with the app's key. It never trusts an id from a web address, and it compares the numeric account id, because login names can change hands.
3. **Saving.** For each save the server makes a token for that one repository with write access. It lasts an hour at most and is not stored.
4. **Private projects.** When a submitted project is in the learner's own account and they allowed that repository, the auditor reads it with a read-only token.

The database holds ids and names only, no tokens. Disconnecting uninstalls the app; files already saved stay. Organisation accounts are not supported.

Files go to `<course>/<module>/<exercise>/solution.py` or `.sh`, so one repository can hold every course. The learner is the author of each commit.
