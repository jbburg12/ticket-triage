---
id: sso-login-loop
title: SSO sign-in loops back to the login page
section: sign-in-and-security
plans: business
updated: 2026-08-12
---
If clicking **Sign in with SSO** takes you to your identity provider and then straight back to Fernwork's sign-in page, the SAML connection isn't completing. It usually affects everyone in the workspace at once.

## Common causes

- **The app isn't assigned.** In Okta or Entra ID, the Fernwork app must be assigned to the users or groups who sign in. This is often missed when a company moves to a new identity provider.
- **Wrong or old settings.** After a move to a new identity provider, Fernwork still has the old provider's metadata. Update it under **Settings → Security → Single sign-on**.
- **Email mismatch.** The email your provider sends must match the email on the Fernwork account.
- **An expired certificate.** Providers rotate signing certificates. Refresh the metadata in Fernwork after a rotation.

## Getting back in while it's fixed

The workspace owner can sign in with the **owner bypass link** saved during setup, then update the SSO settings or switch SSO from required to optional.

## Still stuck

Business plans have priority support. Contact support with your workspace name, your identity provider, and roughly when it stopped working (see [Contacting support](contact-support)).
