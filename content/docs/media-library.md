---
slug: media-library
order: 7
category: Core Workspace
title: Media Library
summary: Standalone photo and evidence library with All, Unlinked, and Linked triage views.
---

# Media Library

Cabinet treats photos, receipts, grading certificates, and condition evidence as first-class assets in a standalone **Media Library** rather than burying images inside individual item forms.

## All, Unlinked, and Linked views

- **All:** Browse every ingested photo and document across the active vault with preview thumbnails, capture timestamp, analysis status, and linkage state.
- **Unlinked:** Isolate photos dropped from desktop folders, captured via Rapid Scanner, or received from Telegram that have not yet been attached to an Inventory or Wishlist record.
- **Linked:** Filter to assets already bound to owned items or purchase records.

{{illustration:media-all}}

## Triage actions on Unlinked assets

Every unlinked image supports two direct workflows:

- **Attach to Item:** Bind the photo as primary image or condition evidence on an existing Inventory item.
- **Create Item:** Launch Quick Intake pre-populated with the photo and any extracted barcode or visual-ID metadata.

Media files are stored locally under your configured vault media path and served through an LRU thumbnail cache so large collector photo libraries stay responsive offline.

{{illustration:media-unlinked}}
