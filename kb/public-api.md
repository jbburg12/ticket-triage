---
id: public-api
title: The Fernwork public API
section: reports-files-data
plans: solo, pro, team, business
updated: 2026-02-10
---
Fernwork has a public REST API for building integrations and scripts. It's available on all paid plans.

## Documentation

The full reference, with examples, is at **developers.fernwork.example**. It covers projects, tasks, comments, time entries, clients and invoices.

## Getting an API key

1. Go to **Settings → API**. Only workspace admins see this page.
2. Click **New key**, give it a name, and copy it. It's shown only once.
3. Send it in the `Authorization` header as `Bearer <your key>`.

Treat API keys like passwords. Never paste one into a support ticket. If a key leaks, delete it under **Settings → API** and create a new one.

## Limits

- 120 requests per minute per workspace
- Responses are paginated, 100 items per page

## Webhooks

Webhooks notify your server when tasks, comments or invoices change. Set them up under **Settings → API → Webhooks**.

## Finding this page

The help center search sometimes returns nothing for short terms like "API". Browse to **Reports, files and data** instead, or go straight to the developer site.
