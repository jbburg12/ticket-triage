---
id: known-issues
title: Known issues
section: help-and-contact
plans: all
updated: 2026-11-20
---
These are problems we know about and are working on. When a fix ships, it's removed from this page. We can't give dates for fixes.

Don't see your problem here? Check the [status page](status-page), then [report it](reporting-a-bug).

## CSV export ignores the date format setting

**Affects:** CSV exports of projects, tasks and time entries.

Exported dates always use the US order (month/day/year), whatever is set under **Profile → Date format**.

**Workaround:** in Excel, select the date column and use **Data → Text to Columns**, choosing the MDY date format. In Google Sheets, set the spreadsheet's locale to the United States before importing.

## Large CSV exports are cut off at 1,000 rows

**Affects:** large CSV exports.

Exports with more than 1,000 rows are cut off at 1,000 rows, with no warning.

**Workaround:** export in smaller date ranges, for example one week at a time, and combine the files.

## Accented characters in PDF exports show as question marks

**Affects:** PDF exports of reports and invoices.

Characters such as ä, ö, ü, ß, ñ, é and ç appear as "?" in exported PDFs. They show correctly on screen.

**Workaround:** open the report or invoice, use your browser's print function, and choose **Save as PDF**.

## Saving a long invoice can crash the page

**Affects:** client invoices with over 50 lines.

The page can stop responding when you save, and unsaved changes are lost.

**Workaround:** save often while you work, and split very long invoices into two.

## "Generate report" does nothing in the mobile apps

**Affects:** iOS and Android apps, version 4.12.

Tapping **Generate report** has no effect.

**Workaround:** generate the report on the web. Saved reports still open in the apps.

## Large uploads can be very slow

**Affects:** files over about 200 MB, on some networks.

Uploads can take more than 10 minutes.

**Workaround:** upload very large files to Google Drive and paste the link into Fernwork.

## The Fernwork logo looks blurry on high-resolution screens

**Affects:** the logo at the top left, on Retina and other high-density displays.

It's cosmetic only. Nothing else is affected.

## Help center search returns nothing for some short terms

**Affects:** searches for short terms, such as "API".

**Workaround:** browse the help center by section instead of searching.
