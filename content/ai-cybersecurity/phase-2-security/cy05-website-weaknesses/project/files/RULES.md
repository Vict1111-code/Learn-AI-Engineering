# The rules of Hope Clinic

Mrs. Bello and the nurses wrote these rules together with you. The review compares the site with them.

1. **Who may do what.** Without signing in, there are only `/login`, `/forgot` and `/reset`. Everything else sends you to `/login`.
   Nurses see, add and change the bookings of their own house. Managers can also delete them, and download `/export`, of their own house. Nobody can do anything with the other house.
   Something that is not yours answers 404, as if it did not exist. If your *role* is not enough for something in your own house, the answer is 403.
2. **My page.** People change their own phone number and website, and nothing else. A website begins with `http://` or `https://`, or it is empty. Otherwise: 400.
3. **Every name can be found.** Also Mrs. O'Brien, and "50% Ltd". The list can be sorted by `day` and `patient`. Everything unknown means `day`.
4. **What people type is only text**, on every page.
5. **Cards.** PNG, JPEG or PDF, up to 2,000,000 bytes. Otherwise: 400 or 413. Two people can send files with the same name. A card can be seen by its owner and by the manager of the same house. For everybody else: 404.
6. **Signing in.** A wrong attempt answers 401, and the answer never tells whether the name exists. After 5 wrong attempts for a name within 5 minutes, the answer is 429 for this name, whether it exists or not, until the 5 minutes are over. After signing in, people come back to the page they wanted, but only on our own site.
7. **Forgotten passwords.** The page says the same for every name, with status 200. The link works once, for 30 minutes, and cannot be guessed or found in the database. A new password has at least 15 characters. Otherwise: 400, and the link still works. After the change, everybody who was signed in with this account is signed out.
8. **Only our own forms.** Every form has the hidden field `csrf`. A change without the right value: 400. Nothing is changed by a link.
9. **When something breaks**, visitors see one friendly sentence, with status 500, and no details. The details are in the log.
10. **Settings.** The secret key comes from `BOOKING_SECRET`, or is new and random at each start. No debug mode. The session cookie is `HttpOnly` and `SameSite=Lax`. Every answer has `Content-Security-Policy` (with `default-src 'self'`, `object-src 'none'`, `base-uri 'none'`, `frame-ancestors 'none'`, and without `unsafe-inline`), `X-Content-Type-Options: nosniff` and `Referrer-Policy: same-origin`.
