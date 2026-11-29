---
id: export-csv
title: Exporting to CSV
section: reports-files-data
plans: all
updated: 2026-11-20
---
You can export projects, tasks and time entries to a CSV file, to open in Excel, Google Sheets or Numbers.

## Exporting

1. Open the project, or **My work** for tasks across projects, or **Time** for time entries.
2. Click **⋯ → Export → CSV**.
3. Choose the columns and the date range, then click **Export**.

The file downloads straight away. Large exports are emailed to you as a link instead.

## Dates, numbers and characters

- Dates use the date format set under **Profile → Date format**.
- Durations are exported in decimal hours, for example 1.5 for 1 h 30 min.
- Files are UTF-8. If accented characters look wrong in Excel, use **Data → From Text/CSV** and choose UTF-8.

## Current problems

There are two known problems with CSV export: the date format setting isn't always applied, and exports can stop at 1,000 rows. Both have workarounds on [Known issues](known-issues).

## Excel files

Fernwork exports CSV, not Excel (.xlsx) files. Excel opens CSV files directly. Native Excel export is on the [public roadmap](feature-requests-roadmap) as "under consideration".

## Importing

Fernwork doesn't import CSV files. See [Importing data](importing-data).
