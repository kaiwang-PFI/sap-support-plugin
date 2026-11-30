---
name: sap-software
description: SAP Software Center on SAP for Me through the user's Chrome — find support packages, kernel patches, SPAM/SAINT, add-ons or installation media and add them to the Download Basket. Use when the user asks to find, queue or prepare SAP software downloads.
---

# SAP Software → Download Basket

The job ends with the right files **in the user's Download Basket**. The user downloads them later with SAP Download Manager; this skill queues and leaves the download itself to them.

Before any SAP page, run the session steps in [`../../references/browser-session.md`](../../references/browser-session.md) — Chrome check, login gate, readiness, cleanup.

Reply to the user in 繁體中文 (台灣用語), keeping product names, file names and version strings in their original form.

## 1. Pin down the target

Collect every attribute that decides which file is right:

- product and release (e.g. SAP S/4HANA 2023, SAP NetWeaver 7.50)
- item type: support package / feature package stack, kernel, SPAM/SAINT, add-on, installation media, tool (SWPM, SUM, SAPCAR…)
- level: SP / FPS / patch level, or "latest"
- OS + architecture (e.g. Linux on x86_64, Windows on x64) and database (HANA, Oracle, MSSQL…) when the item is OS/DB-dependent

Ask the user for any attribute that is missing and matters; a kernel or SWPM without OS/DB is ambiguous.

## 2. Find candidates

Pages (verified 2026-11):

- Search: `https://me.sap.com/softwarecenter/search/<URL-encoded query>` — e.g. `/search/SAPCAR`. Results list components (e.g. `SAPCAR 7.53`, type "Maintenance Software Component"); a **Categories / Files** toggle switches to individual files. The home page `https://me.sap.com/softwarecenter` also offers tabs Installations & Upgrades / Support Packages & Patches / Databases and an A–Z index when search is too broad.
- Component page (opened by clicking a result; its URL is long and opaque — navigate by clicking, never by building it): a file table with columns Name, Patch Level, File Type, File Size, Release Date, Change Date, Actions; a **platform combobox** above the table (e.g. `LINUX ON X86_64 64BIT`, `UNIX ON AIX 64BIT`) that filters the files; each row has a checkbox; the toolbar has **Add to Download Basket** (enabled once a row is checked). The row's own **Download** link is the direct download.

Pass the login gate, wait for readiness, search, open the matching component, set the platform combobox to the user's OS (read it back with `find` / zoom to confirm the value), then read the file table.

## 3. Confirm

Show the candidates as a table: file name, description, version / patch level, OS/DB, size, release date. Mark the one you believe matches with ⭐ and say why in one line (e.g. "latest PL for 7.93 on Linux x86_64 / HANA").

Wait for the user to confirm which rows to add. Add only confirmed rows.

## 4. Add to basket

Tick the checkbox of each confirmed row, then click the toolbar's **Add to Download Basket**. Success shows the toast "Selected items were successfully added to your download basket". The row's **Download** link is the user's to click; if Add to Download Basket stays disabled, stop and tell the user.

## 5. Verify

Navigate to `https://me.sap.com/softwarecenter/basket` and list its rows with `javascript_tool`:

```js
[...document.querySelectorAll('tr, [role=row]')].map(r => r.innerText.replace(/\s+/g, ' ').trim()).filter(Boolean)
```

Each row reads `<file name> <component> Available to download … <size> <requested on> Download`. Check every confirmed file is listed.

## Removing from the basket

When the user asks to remove items: list the basket rows, confirm with the user exactly which files go, then tick those rows and click the toolbar's **Delete selected items** (the ✕ next to Download). SAP deletes immediately with no confirmation dialog — the toast reads "Selected items were successfully deleted" — so the user's confirmation in chat is the only safeguard. Re-list the basket to verify. Report: files added (name, size), total size, anything that failed, and a one-line reminder that SAP Download Manager downloads the basket.
