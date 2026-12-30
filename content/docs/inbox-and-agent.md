---
slug: inbox-and-agent
order: 6
category: Automation
title: Unified Inbox & AI Agent
summary: Threaded intake for email receipts, Telegram bot photos, Stackry notices, and explicit Approve & Execute agent actions.
---

# Unified Inbox & AI Agent

The **Unified Inbox** turns scattered operational signals — email order receipts, Telegram photos, Stackry consolidation notices, low-stock warnings, and overdue check-out reminders — into structured, auditable threads assisted by **Cabinet Agent**.

## Threaded intake and Telegram integration

- **Email & forwarder notices:** Parsed into structured draft actions (create Purchase Order, match Stackry parcel, update tracking).
- **Telegram bot (outbound long polling):** Cabinet connects to Telegram via outbound long polling rather than exposing a public webhook. Store your BotFather token as a write-only profile secret in **Settings → Integrations** and use **Test connection** to verify the bot username. Photos sent to your bot arrive as Inbox threads and Media assets.
- **Vault alerts:** Low-stock thresholds and overdue check-outs surface as actionable threads rather than dismissible toast notifications.

## Cabinet Agent confirmation boundary

Whether you open **Cabinet Agent** from the compact header drawer or expand into a full **Unified Inbox** thread, the same safety rules apply:

- The Agent preserves active vault, route, and selected-record context.
- Every proposed write (creating an item, receiving a PO, moving stock, or linking media) appears as an inspectable **Proposed Action** card.
- Nothing modifies your SQLite vault until you click **Approve & Execute**, and every executed action is recorded in the **Action Timeline** and `lifecycle_events` audit ledger.

{{illustration:inbox-thread}}
