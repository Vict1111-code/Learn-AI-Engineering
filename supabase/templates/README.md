# Sign-in emails

Supabase does not read these files by itself. After changing one, paste it into **Authentication → Emails → Templates** in the Supabase dashboard.

| File | Supabase template | Subject |
|---|---|---|
| `confirm-signup.html` | Confirm sign up | Confirm your email for Learn AI Engineering |
| `reset-password.html` | Reset password | Reset your Learn AI Engineering password |

Keep `{{ .ConfirmationURL }}` and `{{ .Email }}` exactly as written: Supabase fills them in. Turn off link tracking in the SMTP provider, because rewritten links break sign-in.
