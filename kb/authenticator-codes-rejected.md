---
id: authenticator-codes-rejected
title: Authenticator app codes are rejected
section: sign-in-and-security
plans: all
updated: 2026-04-16
---
If Fernwork says your authenticator code is invalid, the most common cause is that **your phone's clock is slightly wrong**. Authenticator codes depend on the exact time, so a clock a minute or two off creates codes that don't match.

## Fixing it

- **Android:** Settings → System → Date & time → turn on **Set time automatically**. In Google Authenticator, you can also use **Settings → Time correction for codes → Sync now**.
- **iPhone:** Settings → General → Date & Time → turn on **Set Automatically**.

Then wait for a fresh code and try again.

## Other things to check

- **The right account.** If your authenticator app has several Fernwork entries, for example from an old account, try each one.
- **A fresh code.** Enter the code soon after it appears, not in its last few seconds.
- **Too many attempts.** After several wrong codes, sign-in is paused for 30 minutes. See [Account locked after too many attempts](account-locked).

## Still rejected

Use a backup code to sign in, then set up 2FA again. If you don't have backup codes, see [Lost your phone or 2FA device](lost-2fa-device).
