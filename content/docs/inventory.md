---
slug: inventory
order: 2
category: Core Workspace
title: Inventory & Dual Serialized / Fungible Stock
summary: Nested locations, Smart Filters, Shelf Grid vs. Dense Table, Inspector editing, and all 6 lifecycle actions.
---

# Inventory & Dual Serialized / Fungible Stock

Cabinet's Inventory workspace manages two fundamentally different stock models side by side without forcing compromises on either.

## Serialized items vs. fungible stock

- **Serialized items** represent unique individual pieces (for example, a numbered 1:18 AUTOart model or a Seiko watch). Each item tracks its own **Item type**, **Condition** (from that item type's configured condition scale), **Packaging grade** (boxed, sealed, loose), serial or grading certificate number, insured status, and valuation history.
- **Fungible stock** represents countable quantities (such as Eneloop AA packs, DeWalt batteries, or spare NVMe SSDs) with **on-hand quantity**, **minimum reorder threshold**, and automatic **Low Stock** alerts.

{{illustration:inventory-table}}

## Nested locations and Smart Filters

The left pane combines a nested **Location tree** (with live item counts and materialized paths) and one-click **Smart Filters**:

- **Low Stock:** Fungible stock items at or below their reorder threshold.
- **Checked Out:** Items currently loaned or checked out to a person or project.
- **Serialized:** Unique graded or numbered collectibles.
- **Fungible Stock:** Countable consumables and spare parts.
- **Uninsured > $250:** High-value items missing insurance coverage.
- **Sold / Disposed:** Archived historical records preserved for provenance and tax reporting.

{{illustration:inventory-low-stock}}

## Shelf Grid, Dense Table, and Right Split Inspector

Toggle between **Dense Table** (keyboard navigation with `j`/`k` and multi-select bulk actions) and **Shelf Grid** (`g`) for visual browsing.

{{illustration:inventory-grid}}

Selecting any row or card opens the **Right Split Inspector**, where you can edit condition, packaging, valuation, insurance status, and notes inline, inspect the item's QR/barcode label, and review its append-only **Audit Trail**.

## All 6 lifecycle actions

Every inventory change writes an immutable event to the vault's `lifecycle_events` ledger:

1. **Add (Quick Intake):** Create a serialized or fungible record with initial location, taxonomy, and valuation.
2. **Locate:** Jump directly to the item's physical bin or shelf in the Location tree.
3. **Move / Transfer:** Reassign an item (or partial quantity of fungible stock) to another location.
4. **Stocktake / Count:** Reconcile physical counts against expected on-hand quantities.
5. **Check-Out / Return:** Track who borrowed an item, when it left, and when it returned.
6. **Sell / Dispose:** Record sale proceeds, fees, buyer notes, or disposal without losing historical provenance.

{{illustration:quick-intake}}
