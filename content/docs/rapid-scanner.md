---
slug: rapid-scanner
order: 3
category: Core Workspace
title: Rapid Scanner
summary: USB-HID barcode wedge, camera scanning, QR bin-location switching, and Stocktake mode.
---

# Rapid Scanner

The **Rapid Scanner** workspace turns a USB-HID barcode scanner, QR label printer, or desktop camera into a high-speed intake and audit station.

## Three scanning modes

Switch between three purpose-built modes at the top of the Rapid Scanner workspace:

- **Rapid Intake:** Scan UPC, EAN, SKU, or custom asset barcodes to create or increment items directly into the active target location.
- **Quick Lookup:** Scan any item or bin label to inspect its current record, location, condition, and audit history without modifying quantities.
- **Stocktake:** Walk through a shelf or storage bin and scan every item present; Cabinet records live count reconciliations and highlights variances.

{{illustration:scanner-intake}}

## QR bin-location auto-switching

Every Location in Cabinet has a unique QR code (for example, `LOC-GARAGE-RACK1-BIN4`). Scanning a Location QR label in **Rapid Intake** or **Stocktake** automatically switches your active target location so you can scan ten items in a row without touching the mouse.

{{illustration:scanner-lookup}}

## Unlabeled items and visual ID

When an item has no barcode (such as vintage loose collectibles or custom parts), trigger a **Visual ID Snap** from the scanner bar to capture a photo into the Media Library and pre-populate draft item details for review before saving.

{{illustration:scanner-stocktake}}
