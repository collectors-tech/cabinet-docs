---
slug: getting-started
order: 1
category: Start Here
title: Getting Started
summary: First launch, local SQLite vaults, primary hierarchy setup, themes, and keyboard navigation.
---

# Getting Started with Cabinet

Cabinet is a local-first desktop inventory and collection manager built for collectors and studios who manage both unique serialized collectibles and everyday fungible stock in one place.

## First launch and local vaults

Cabinet stores each vault in a local SQLite database configured with Write-Ahead Logging (WAL) and full-text search (FTS5). By default, Cabinet creates a folder-local `data` directory beside the application binary, or uses the path configured in `CABINET_DATA_DIR`.

- **Personal Vault (Home + Collections):** Combines serialized collectibles (such as graded 1:18 diecast models and watches) with fungible home or garage stock (batteries, power-tool packs, spare NVMe drives).
- **Studio Stockroom:** Keeps studio equipment, consumables, and workshop assets isolated in a separate vault with its own locations, valuation metrics, and audit trail.

Switch vaults at any time from the header vault selector without restarting the application.

{{illustration:studio-stockroom}}

## Setup Wizard and primary hierarchy

Open **Setup & Settings** to choose the primary hierarchy that drives your left navigation tree:

- **Location-First:** Sortly-style nested physical locations (for example, *Home → Study → Display Case A → Shelf 2* or *Garage → Rack 1 → Bin B4*).
- **Collection-First:** Collector sets, series, and thematic buckets across physical rooms.
- **Category-First:** Taxonomic item types such as Diecast, Watches, Trading Cards, Tools, or Electronics.

You can also toggle optional modules (**Rapid Scanner**, **Discoveries**, **Purchases & Stackry**, **Unified Inbox**, **Media Library**, and **Reports**) so the sidebar reflects only the workflows you use.

{{illustration:hierarchy-collection-first}}

## Themes and keyboard navigation

Cabinet ships with five built-in themes accessible from the top-bar **Theme** dropdown: **Archival Light**, **Dark Obsidian**, **Warm Linen**, **Nordic Slate**, and **High Contrast**.

{{illustration:theme-menu}}

Press `Ctrl+K` anywhere in the desktop client to open the **Command Palette** and jump to vaults, smart filters, dialogs, or lifecycle actions without leaving the keyboard.

{{illustration:command-palette}}
