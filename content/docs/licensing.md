---
slug: licensing
order: 8
category: Account & Licensing
title: Licensing & Offline Access
summary: Ed25519 offline machine certificates, 30-day validation window, Personal & Corporate seats, and non-destructive Read-Only fallback.
---

# Licensing & Offline Access

Cabinet uses a local-first licensing model built on signed **Ed25519 offline machine certificates** (`KEYGEN-004A`), shared in architecture with Sambafied's desktop licensing system.

## Licence modes

- **Personal Portal:** Sign in through the Cabinet Licence Portal (`licence.cabinet.directory`) to activate and manage your personal seats.
- **Corporate / Key Activation:** Enter a licence key directly in the Licence dialog for studio or managed deployments.
- **Legacy v1.0 JSON bridge:** Existing v1.0 signed JSON licence files remain supported during migration.

## 30-day offline window and Refresh Online

Once activated, Cabinet stores a cryptographically signed Ed25519 machine certificate bound to your device fingerprint in the OS credential store (Windows DPAPI or Linux/macOS keyring).

- You can work completely offline for up to **30 days** without contacting the licence server.
- A local monotonic clock-floor check prevents clock-rollback tampering.
- Click **Refresh Online** at any time when connected to extend the 30-day offline certificate window.

{{illustration:licence-active}}

## Two-step Deactivate and non-destructive Read-Only mode

Deactivating a seat from the Licence dialog requires a deliberate two-step confirmation so you can move a seat to another machine cleanly.

If a seat is deactivated or an offline certificate expires past its 30-day window, Cabinet enters **non-destructive Read-Only mode**:

- Your SQLite vaults, photos, audit trails, and reports remain **100% readable and exportable** (CSV, JSON, and `VACUUM INTO` backups continue to work).
- Write operations pause cleanly until you reactivate a seat or refresh online.

> **Offline deactivation note:** Deactivating a device while offline marks the local machine as Read-Only immediately; online seat release completes when the portal is contacted or the 30-day certificate expires.

{{illustration:licence-readonly}}
