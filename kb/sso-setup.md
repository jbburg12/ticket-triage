---
id: sso-setup
title: Setting up single sign-on (SSO)
section: sign-in-and-security
plans: business
updated: 2026-02-26
---
On the Business plan, your team can sign in to Fernwork with your company's identity provider using SAML. Fernwork supports **Okta**, **Microsoft Entra ID** and **Google Workspace**.

Only workspace owners can set up SSO.

## Setting it up

1. In Fernwork, go to **Settings → Security → Single sign-on** and click **Set up SSO**.
2. Copy the **ACS URL** and **Entity ID** shown there.
3. In your identity provider, add Fernwork as a SAML app (Okta and Entra ID have it in their app catalogues), and paste the two values.
4. **Assign the app to the people or groups** who should use Fernwork.
5. Copy the provider's metadata URL back into Fernwork and click **Test connection**.
6. When the test works, choose whether SSO is **optional** or **required** for everyone.

## Before making SSO required

- Make sure every member is assigned the app in your identity provider.
- Make sure their email addresses match in both systems.
- Keep the **owner bypass link** that Fernwork shows you. It lets the owner sign in with a password if SSO breaks.

## Problems signing in with SSO

See [SSO sign-in loops back to the login page](sso-login-loop).
