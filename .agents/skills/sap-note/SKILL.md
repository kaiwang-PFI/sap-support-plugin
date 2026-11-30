---
name: sap-note
description: Read, search, summarize, or download SAP Notes, KBAs and Security Notes from SAP for Me. Use for a known Note or KBA number, when the user asks which SAP Note addresses an error, dump, transaction, or component, or when the user asks about SAP Security Notes or a Security Patch Day.
---

# SAP Notes and KBAs

Reply in Taiwan Traditional Chinese. Preserve SAP terminology, transaction codes, error text, and version strings.

## Browser and storage

- Use the available interactive browser for live SAP work. In ChatGPT Work or Codex desktop, use the signed-in `@Chrome` session when available. In ChatGPT Work web, use its cloud browser and separate SAP login when supported. In Antigravity CLI use `/browser`. In Gemini use interactive browsing, such as Auto Browse in Chrome, when available in this task. Start with SAP for Me (`me.sap.com`) and follow SAP's own login or PDF links.
- If SAP asks for sign-in, pause for the user to enter their S-user credentials and MFA in the browser. Resume after confirming the expected SAP content has rendered. If live access is unavailable, use any SAP material the user already supplied. Otherwise give the SAP link and ask for the relevant text or a PDF. A public preview is only evidence for the portion it shows.
- The local destination is `~/SAP_Notes/<number>/note.md` and `~/SAP_Notes/<number>/note.pdf` on the user's computer. Resolve the user's home folder (`%USERPROFILE%` on Windows), create the numbered folder when needed, and use it for both reading the cache and saving files. Cloud task storage and browser Downloads do not count as this destination.
- When local writes are unavailable, return any generated Markdown as a downloadable `note.md` if supported and link to the SAP page for the PDF. Give the same numbered folder as the Save As destination. Report local file paths as saved only after verifying them on the user's computer.

## Read a known number

1. Normalize the Note or KBA number to digits without leading zeros. PDF is off by default: run **Download the PDF** only when the request names the PDF (e.g. 「下載 PDF」「要 PDF」). `下載` / `存` / `抓` a Note without the word PDF means Markdown only; end the answer with one line offering the PDF. If local `note.md` has the matching number and a valid `fetched` date within the last 30 days, reuse it unless the user said `重抓` or asked to refresh the content. On a cache hit, answer from the file or go straight to **Download the PDF** when requested. A request with both refresh and PDF goes through a fresh read followed by the PDF workflow.
2. For a cache miss or refresh, open `https://me.sap.com/notes/<number>` and confirm that the displayed number matches. Wait for the page content to render after navigation. Report access denied, an unreleased Note, or a page that failed to load as shown by SAP. Use a browser snapshot, page text, or permitted rendered DOM inspection to read the Note. Open the Description, Products, References, Attributes, and Available Languages tabs when their text is not already visible.
3. Record the title, Note or KBA type, number, version, release date (`DD.MM.YYYY` in SAP), component, priority, symptoms, cause, solution, applicable releases, related Notes, corrections, support packages, and attachment names when present. Distinguish missing or image-only information from text you read. Report the relevant fix and affected releases with the SAP link.
4. Save `note.md` following **note.md format** below and validate it as that section says. Use `fetched` for the date of a successful SAP retrieval. Label an incomplete preview or user-provided excerpt and leave `fetched` unset. If a complete local `note.md` already exists, keep it and deliver the excerpt separately.

Set `pdf` according to whether `note.pdf` is present alongside the Markdown on the user's computer. Preserve cached content and its `fetched` value when only the PDF status changes.

## Download the PDF

Limit PDF automation to the browser integration's web-page or download tools and local file tools. The user handles the browser's native PDF viewer, print preview, and Save As dialogs.

1. Open the live Note if needed and select **PDF Version** using the browser integration. If the site offers a PDF file through a download link or browser download event, save it as `~/SAP_Notes/<number>/note.pdf` or move the downloaded file there when both locations are accessible. If live access is unavailable, use an original SAP PDF the user supplied or give the official Note link.
2. When **PDF Version** opens SAP's print page, leave the tab open and ask the user to select **Print → Save as PDF**. When it opens a PDF viewer without a browser download tool, ask the user to select **Download**. Give the exact `note.pdf` path and wait for the user to finish. If they saved elsewhere, use the path they provide or the identifiable file from this download. Verify that it is the requested Note before moving it to the numbered folder.
3. Verify `note.pdf` at the destination and update only the `pdf` field of any existing `note.md`. Preserve the cache's `fetched` date and contents. If the new file cannot be verified, preserve any older PDF and report the current download outcome. When the download is available only as an artifact, provide it and the exact local Save As destination.

## Search by problem

1. Use the exact error, message ID, dump, or transaction first, then the product or component to form an English query. Search SAP for Me under Support for Notes and KBAs. Collect up to ten relevant results with numbers, titles, and components. If the search fails to load, distinguish that from a completed search with no matches.
2. Read the three most relevant results, using the same cache and save rules. Compare symptom, component, and release against the user's system. Run the PDF workflow only for results whose PDF the user explicitly asked for.
3. Lead with the conclusion and supporting Note numbers, then list the candidates. If none resolves the issue, summarize the three reads and offer to read the next three results, search again with a specific new query, or summarize the evidence so far.

## Security Notes

Use this branch when the user asks about SAP Security Notes by month or Patch Day, by CVSS or priority threshold, or by affected product. The **SAP Security Patch Day bulletin is the first source**: decide which notes to download from it, then download each note from SAP for Me.

### 1. Open the bulletin

The bulletin is public (no login). Index: `https://support.sap.com/en/my-support/knowledge-base/security-notes-news.html` — its "Dates for <year>" list links each Patch Day (second Tuesday of the month) to

```
https://support.sap.com/en/my-support/knowledge-base/security-notes-news/<month>-<year>.html
```

with the English month in lowercase, e.g. `november-2026.html`. Earlier years are under `security-patch-day-archives.html`. When the user names no month, use the latest Patch Day on or before today.

### 2. Read the bulletin table

The page has one intro sentence (e.g. "35 new security notes and 4 GitHub security advisories … 3 updates to previously released security notes") and one table with columns `Note#`, `Title`, `Priority`, `CVSS`. The Title cell holds `[CVE-…] <title>`, then `Product - …` and `Version(s) - …`. Where the browser can run JavaScript, this returns every row:

```js
[...document.querySelector('table').rows].slice(1).map(r => [...r.cells].map(c => c.innerText.replace(/\s+/g, ' ').trim()).join(' | '))
```

Classify every row:

- **new** — numeric `Note#`.
- **update** — the title starts with `Update to Security Note released on <Month Year> Patch Day`.
- **GitHub advisory** — `Note#` starts with `GHSA-`. It is not an SAP Note: list it with `https://github.com/advisories/<GHSA id>` and write no `note.md`.

### 3. Select

Apply the user's filter (CVSS / priority / product / component / new vs update) to the bulletin rows and show the selection as a table: Note#, CVSS, Priority, Product, Version(s), 新／更新. More than 10 notes selected → confirm with the user before downloading them all.

### 4. Download

For each selected numeric note, run **Read** with its number (cache rules apply). Save it as `type: SAP Security Note` with `patch_day` set to the bulletin's date. `cvss` and `priority` come from the note page; when they differ from the bulletin, keep the note page's values and report the difference to the user.

### 5. Coverage

The bulletin lists Patch Day releases only. Notes released out-of-band, or revised between Patch Days without a bulletin row, are missing from it. When the user asks for all security notes of a period, say so and offer SAP for Me's security notes list (`https://me.sap.com/securitynotes`, login required) as a second source; label rows found only there `out-of-band` (front matter `patch_day: out-of-band`).

### 6. Report

Write `~/SAP_Notes/_reports/<YYYY-MM>-security-patch-day.md` (繁體中文 allowed): bulletin URL and intro counts, the filter used, the selection table with each note linked to `../<number>/note.md`, the GitHub advisories, and any out-of-band notes. Answer with the conclusion first, then the table.

For a single Security Note given by number, run **Read** directly and fill `patch_day` from the bulletin of its release month when that bulletin lists it.

## note.md format

Every `note.md` follows this format exactly. It is a **copy** of the SAP page plus one Chinese summary: the only 繁體中文 in the file is the `## 繁中摘要` section; everything else is SAP's English, word for word.

### Front matter

YAML between `---` lines, keys in this order. Leave a value empty when SAP does not show it; never drop a key.

```yaml
---
number: <digits, no leading zeros; equals the folder name>
title: <title exactly as SAP shows it>
type: <SAP Note | SAP Knowledge Base Article | SAP Security Note>
version: <version>
released: <YYYY-MM-DD — the header's "Released On", i.e. the current version>
category: <Category>
component: <Component>
priority: <Priority>
url: https://me.sap.com/notes/<number>
fetched: <YYYY-MM-DD of this successful retrieval>
pdf: <note.pdf | not saved>
---
```

`type: SAP Security Note` adds four keys right after `priority`:

```yaml
cvss: <CVSS base score from the note, e.g. 9.9>
cve: <CVE IDs from the title, comma-separated>
first_released: <YYYY-MM-DD — "First Released On" when SAP shows it>
patch_day: <YYYY-MM-DD of the Patch Day bulletin that lists the note | out-of-band>
```

SAP shows dates as `DD.MM.YYYY`; write them as `YYYY-MM-DD`.

### Body

1. `# <number> - <title>`
2. `## 繁中摘要` — these bullet lines, in this order, one to three sentences each; write `SAP 未說明` when the note does not say:
   - `- 問題：`
   - `- 原因：`
   - `- 解法：`
   - `- 適用：`
   - `- 相關 note：`

   A Security Note adds three more lines after `相關 note`:
   - `- CVSS：<score>（<priority>）`
   - `- CVE：`
   - `- 修正點：` (support package / patch level / correction instructions to apply)
3. **SAP's own sections**, using SAP's headings exactly as the page shows them, in page order — e.g. SAP Note: `## Symptom`, `## Other Terms`, `## Reason and Prerequisites`, `## Solution`; KBA: `## Symptom`, `## Environment`, `## Reproducing the Issue`, `## Cause`, `## Resolution`, `## See Also`, `## Keywords`.
4. **Fixed tail sections**, these names in this order, each only when SAP shows content for it: `## Validity` (Products / Software Components), `## Support Packages & Patches`, `## Correction Instructions`, `## Manual Activities`, `## References`, `## Attachments`.

### Verbatim rules (every section after 繁中摘要)

- Copy SAP's English text completely and word for word: every sentence, every list item, every table row. Translation, paraphrase, shortening ("13 組 Correction Instructions") and "SAP 原文節錄" excerpts are all format violations.
- Formatting changes are fine: SAP tables become Markdown tables with the same columns and rows; lists become Markdown lists; trace output, code and parameter lines go in fenced code blocks; related-note numbers may become `https://me.sap.com/notes/<n>` links.
- `## References` is a table `| Note | Component | Title |`, one table for "This document refers to" and one for "This document is referenced by", as SAP lists them.
- Where the page shows an image, write `(image not captured)`. Where text could not be read, write `(not captured: <reason in English>)`.
- Notes and analysis of your own go in the reply to the user or a report, never into `note.md`.

Cross-note material (monthly overviews, comparisons) goes to `~/SAP_Notes/_reports/<name>.md`; reports may be written in 繁體中文.

### Validate

After writing a `note.md`, run the validator when Python 3 and a local shell are available (`python3` on macOS/Linux; `py -3` or `python` on Windows):

```
python3 <this skill's folder>/scripts/validate_note.py ~/SAP_Notes/<number>/note.md
```

Fix every `ERROR` line and run it again until it prints `OK`. Without Python or a local shell, check the file against this section yourself before reporting it saved.
