---
slug: backup-and-recovery
order: 9
category: Operations
title: Backup, Export & Recovery
summary: SQLite WAL + FTS5 storage, consistent VACUUM INTO backups, CSV/JSON exports, valuation reports, and local-first privacy.
---

# Backup, Export & Recovery

Your collection data belongs on your own disk in open, inspectable formats. Cabinet is engineered so you can back up, export, and restore your vaults without vendor lock-in.

## Reports and valuation exports

Open the **Reports** workspace to review total collection valuation, insured vs. uninsured value, serialized vs. fungible breakdowns, and low-stock summaries. Export full inventory tables to **CSV** or active-profile snapshots to **JSON** at any time.

{{illustration:reports-overview}}

## Consistent SQLite backups (`VACUUM INTO`)

Because Cabinet runs SQLite in **WAL (Write-Ahead Logging)** mode, copying a live `.db` file with a plain file copy can miss uncommitted WAL frames. Instead, use **Setup & Settings → Storage → Create Backup**, which executes SQLite's transactional `VACUUM INTO` command to produce a single, self-contained, consistent snapshot file.

- **Store backups outside the app folder:** Keep upgrade and rollback backups on an external drive or cloud-synced backup folder outside the extracted Cabinet directory.
- **Restore workflow:** Close active writes, select a verified backup snapshot in **Setup & Settings**, and verify item counts and media paths after restore.

{{illustration:settings-workspace}}

## Local-first diagnostics and privacy

- Remote diagnostics are **disabled by default**. All runtime logs and activity diagnostics stay local unless you explicitly opt in and configure an endpoint.
- In-app **Give feedback on this screen** deep links carry only the screen enum, capture ID, PNG SHA-256, and app version — never your vault items, photos, credentials, or personal notes.
