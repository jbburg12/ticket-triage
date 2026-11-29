# The product: Fernwork

The tickets in `data/` were written for "a software-as-a-service product" without saying which one. This page fixes that. It's the single source of truth for the fictional product: the knowledge base in `kb/` is written from it, and no article may contradict it.

It was built backwards from the 55 existing tickets, so every ticket still makes sense and keeps its label. Where a ticket implies a fact (a price, a feature, a bug), that fact is here.

Fernwork, its company, customers and URLs are invented. All web addresses use the reserved `.example` domain.

## One line

**Fernwork is a project and billing workspace for small agencies:** plan client work, track it, and invoice the client from the same place.

## The story

Fernwork was started in 2021 in Lisbon by Inês Rocha and Tom Hale, who had run a 12-person design studio together. Their studio managed projects in one tool, tracked time in a second and sent invoices from a third, and every month someone re-typed hours into invoices by hand. Fernwork puts the three in one place.

By late 2026 the company has about 35 employees and about 9,000 paying workspaces. Customers are mostly design studios, marketing agencies, consultancies and freelancers in Europe and North America, typically 2 to 50 people. That's why tickets mention client presentations, client feedback and invoices with line items: customers use Fernwork to bill *their own* clients.

It's a small company, and it shows. Support is a team of six. Some long-requested features (dark mode, CSV import) still haven't shipped. The November 2026 release (4.12) replaced the sync engine and has caused a few problems.

## Who uses it

| Persona | Typical workspace | What they care about |
|---|---|---|
| Freelancer | Solo plan, 1 user | Invoicing, time tracking, cheap |
| Small studio | Pro or Team, 3–15 users | Projects, client invoices, reports |
| Agency | Business, 20–50 users | SSO, audit log, priority support, seats |

## Plans and pricing

Prices are per month, billed monthly or yearly (yearly saves about 15%). Prices are the same number in USD and EUR. EU business customers with a valid VAT number aren't charged VAT (reverse charge).

| Plan | Price | Users | Notable limits and extras |
|---|---|---|---|
| Free | $0 | up to 2 | 3 active projects, no invoicing, 1 GB storage |
| Solo | $29 / €29 | 1 | Invoicing, time tracking, 20 GB storage |
| Pro | $49 / €49 | up to 3 | Everything in Solo, reports, 100 GB storage |
| Team | $12 / €12 per seat | 3+ seats | Unlimited projects, 1 TB storage, scheduled reports |
| Business | $24 / €24 per seat | 3+ seats | SSO (SAML), audit log, priority support |

- **Trial.** Every new workspace gets a 14-day Team trial. When it ends without a plan, the workspace drops to Free: projects beyond the first 3 become read-only and invoices are hidden until you upgrade. (This is what confused the customer in h24.)
- **Seats.** Team and Business bill for seats, not for active users. Removing a user frees a seat but doesn't reduce the seat count. An admin must lower it under Billing → Seats. (This explains t016: 12 seats, 8 users.)
- **Plan changes.** Upgrades take effect immediately and are prorated. Downgrades take effect at the next renewal.
- **Cancelling.** Cancel under Billing → Plan. The workspace stays on the paid plan until the end of the period, then drops to Free. Cancelling never deletes data.
- **Refund policy.** Duplicate charges and charges after a completed cancellation are refunded in full, usually within 5–10 business days after billing confirms them. Yearly plans can be refunded within 14 days of purchase. There are no partial refunds for unused time on monthly plans.
- **Failed payments.** After a failed renewal Fernwork retries for 7 days, then the workspace becomes read-only. It never blocks signing in.

## What the product does

| Area | What exists |
|---|---|
| Projects and tasks | Projects, tasks, subtasks, due dates, **one assignee per task**, labels, archive (one task at a time, or a whole project) |
| Collaboration | Comments with @mentions and file attachments (paperclip button), activity feed |
| Views | List, board, calendar, dashboard |
| Time tracking | Timers and manual entries, billable or not |
| Invoicing | Client invoices built from tracked time or line items, PDF download, company details and logo on the invoice |
| Reports | "Generate report" on web and mobile, scheduled reports (Team and up) |
| Files | Uploads up to 2 GB per file, Google Drive links |
| Export | CSV export (projects, tasks, time entries), PDF export (reports, invoices) |
| API | Public REST API, docs at `developers.fernwork.example` |
| Sign-in | Email and password, 2FA by authenticator app or SMS, 10 single-use backup codes, SAML SSO on Business (Okta, Microsoft Entra ID, Google Workspace) |
| Notifications | Email and in-app |
| Apps | Web (latest two versions of Chrome, Firefox, Safari, Edge), iOS and Android |
| Languages | Interface in English, Spanish, Portuguese, French and German. Support answers in any language, via translation |

### What it doesn't do (as of November 2026)

These are all feature requests in the tickets, so they must stay missing:

- dark mode
- Slack notifications
- Google Calendar sync
- Excel export
- CSV import (only export)
- deleting tasks in bulk
- more than one assignee per task
- recurring tasks
- keyboard shortcuts for moving tasks
- an Italian (or Japanese) interface

The public roadmap at `fernwork.example/roadmap` lists dark mode and recurring tasks as "planned" and the rest as "under consideration", with no dates. Fernwork never commits to dates publicly.

## Support

- **Channels:** email (`support@fernwork.example`) and in-app chat.
- **Hours:** Monday to Friday, 08:00–20:00 Lisbon time. Business plans get a first reply within 4 business hours.
- **Status page:** `status.fernwork.example`, with incident history and email alerts.
- **Help center:** `help.fernwork.example`, which is the knowledge base in `kb/`. Its search is weak on short technical terms. Searching "API" returns nothing, which is a known bug (h11).
- **Sales and demos:** `sales@fernwork.example`. Press, podcasts and partnerships: `hello@fernwork.example`.
- **Support never asks** for passwords, 2FA or backup codes, or full card numbers.

## Known issues (the help center's list, as of 2026-11-20)

These bugs are acknowledged in the knowledge base. Tickets about them are still bugs, and their labels don't change.

- CSV export ignores the account's date format and always uses MM/DD/YYYY.
- CSV export stops at 1,000 rows. Workaround: export in smaller date ranges.
- PDF export shows accented characters (ä, ö, ü, ñ, é) as question marks. Workaround: the browser's print-to-PDF.
- Saving an invoice with more than 50 line items can crash the page and lose unsaved changes.
- "Generate report" does nothing in the mobile apps (version 4.12). Workaround: generate on the web.
- Uploads over about 200 MB can be very slow on some networks.
- The Fernwork logo looks blurry on high-resolution screens.
- Help center search returns nothing for some short terms, such as "API".

**Not on the list:** some bugs in the tickets are new and unacknowledged, such as the 500 errors (t006), comments lost after the sync (h19) and times an hour off after the clock change (h08). That's on purpose. Some tickets should find nothing specific in the knowledge base.

## Details added by the knowledge base

Writing 49 articles needed smaller operational details that the sections above don't cover. They're listed here so this page stays the single source of truth. A new article may add details like these, and they're then added to this list. It may never contradict anything above.

- **Sign-in:**
  - Passwords are at least 10 characters.
  - Reset links work once and expire after 1 hour. A new request cancels older links.
  - Reset emails usually arrive within 2 minutes, and occasionally take up to 30.
  - Company mail scanners that open links can use a reset link up before the customer clicks it.
  - 10 failed attempts pause sign-in for 30 minutes.
  - "Keep me signed in" lasts 14 days. Business admins can shorten sessions.
- **2FA and SSO:**
  - Team and Business admins can reset a member's 2FA.
  - Support's 2FA recovery takes 1–2 business days, with identity checks.
  - SSO can be optional or required. The owner keeps a bypass link in case SSO breaks.
- **Email senders:** `noreply@fernwork.example` (reset emails) and `security@fernwork.example` (security alerts).
- **Data:**
  - Trash keeps deleted items for 30 days, and backups are kept daily for 30 days.
  - Tasks and comments save as you type. The invoice and report editors save only on **Save**.
  - A full workspace blocks new uploads.
- **Reports:**
  - The types are Time, Budget and Progress.
  - Reports can be saved.
  - Scheduled reports go out weekly or monthly as PDFs by email.
- **Mobile:**
  - Invoicing, settings, billing, exports and SSO setup are web only. Invoices can be viewed on mobile.
  - Fernwork supports the current and previous major app version.
- **Client invoices:**
  - Templates, numbering (INV-0042) and currency and language per client.
  - Existing invoices keep old company details until "Refresh company details".
  - PDFs come in A4 or US Letter.
- **Billing:**
  - After the trial, users beyond the first 2 become read-only.
  - Added seats are prorated. Removed seats leave at renewal.
  - Switching monthly to yearly is immediate, with a credit for the unused part of the month.
  - Yearly Business plans can pay by bank transfer.
  - The statement descriptor is FERNWORK.EXAMPLE LISBON.
  - VAT numbers are checked with VIES. VAT charged wrongly is fixed by reissuing the invoice and refunding the difference.
- **Support:**
  - Non-Business plans get a first reply usually within 1 business day.
  - Sales offers 30-minute demos, and extended trials for teams of 20 or more.
- **API:**
  - Only admins can create keys.
  - The limit is 120 requests per minute per workspace, with 100 items per page.
  - Webhooks are available.
- **Web:** screens 1280 px wide or more. Internet Explorer isn't supported.

## Recent timeline

| Date | Event |
|---|---|
| 2021 | Fernwork founded in Lisbon |
| 2024 | Team and Business plans, SAML SSO |
| 2025 | Mobile apps 4.0, public API |
| 26 Oct 2026 | Clocks change in Europe |
| 2 Nov 2026 | US clocks change |
| 10 Nov 2026 | Release 4.12: new sync engine, mobile reports |
| 20 Nov 2026 | Knowledge base snapshot used in this project |
