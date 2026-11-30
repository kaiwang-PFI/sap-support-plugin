---
name: sap-note
description: SAP Note / KBA / Security Note lookup on SAP for Me through the user's Chrome. Use when the user gives an SAP Note or KBA number, asks to read, download or save a note, asks whether SAP has a note/KBA for an error, dump, transaction or component, or asks about SAP Security Notes or a Security Patch Day.
---

# SAP Note

Three branches: **Read** (the user names a note/KBA number), **Search** (the user describes a problem) and **Security Notes** (a Patch Day, CVSS threshold or affected product). Every saved file follows **note.md format** at the end of this skill. SAP Notes and KBAs share one number space and one page; treat them alike.

Before any SAP page, run the session steps in [`../../references/browser-session.md`](../../references/browser-session.md) — Chrome check, login gate, readiness, cleanup, storage root.

Reply to the user in 繁體中文 (台灣用語), keeping SAP terms, transaction codes and error text in their original form.

## Read

### 1. Cache

Normalise the number (digits only, leading zeros dropped). Look for `~/SAP_Notes/<number>/note.md`.

- Present, `fetched` in its front matter is within 30 days, and the user did not say 重抓 / refresh → reuse the Markdown. If the user explicitly asked for the PDF, open the note using step 2, then go directly to step 5. Otherwise go to step 6 without opening the note.
- Otherwise continue.

### 2. Open

Navigate to `https://me.sap.com/notes/<number>`, pass the login gate, wait for readiness. A "document not found / not released" message means the number is wrong or the user lacks access — report that and stop.

### 3. Extract

Page layout (SAP for Me, verified 2026-11): a header line like `SAP Knowledge Base Article, Version: 146, Released On: 13.11.2026`, then Component / Priority / Category / Release Status, then tabs **Description**, **Products**, **References**, **Attributes**, **Available Languages**. Dates are `DD.MM.YYYY`.

Read the page with `javascript_tool`, which returns the whole note — header, Description, and the Products, References, Attributes and Available Languages sections — with no tab clicks. Return it as an array of 900-character chunks; a single long string comes back `[TRUNCATED]` after ~1,000 characters:

```js
const t = document.body.innerText; const i = t.indexOf('<number> - ');
const s = t.slice(i, i + 20000); const out = [];
for (let k = 0; k < s.length; k += 900) out.push(s.slice(k, k + 900)); out
```

The last chunk ends with `Was this KBA helpful? Yes No` (KBA) or the Available Languages list (Note). If the text continues past 20,000 characters, run it again from `i + 20000`, and so on until it ends. `i === -1` means the content has not rendered yet: wait and retry once. `get_page_text` is unreliable here — it returns "No text content found" on some notes. Screenshots and images inside the note are not captured; say so in the saved file when the note relies on them.

Capture every field present:

- number, title, type (SAP Note / SAP Knowledge Base Article), version, released on, language
- component, priority, category
- Symptom, Other Terms, Reason and Prerequisites (KBA: Environment, Reproducing the Issue, Cause), Solution, See Also / Keywords
- References: related notes (number + title)
- Validity: software component, from/to release
- Correction instructions / support packages, attachments (names only)

### 4. Save

Write `~/SAP_Notes/<number>/note.md` following **note.md format** below, then validate it as that section says.

### 5. PDF

PDF is off by default. Run this step only when the user's request names the PDF (e.g. 「下載 PDF」「要 PDF」「note.pdf」), including when the Markdown came from cache. 下載 / 存 / 抓 a note without the word PDF means the Markdown only. Otherwise end the answer with one line offering the PDF and continue to step 6. The **PDF Version** button opens the PDF in a new tab (`userapps.support.sap.com/.../notes/print/...`, tab title like `2000000_E_20261130`) inside Chrome's PDF viewer, which the extension cannot operate. The user completes the download in Chrome.

1. Click **PDF Version** (`find "PDF Version"`) and confirm the new tab appeared with `tabs_context_mcp`.
2. Tell the user: 「PDF 已在 Chrome 新分頁打開，請按右上角的下載鍵，存好回覆『好了』。」
3. On their reply, locate the completed `.pdf` created or updated in Downloads after opening the PDF tab. Match the Note number in the file name (e.g. `2000000_E_20261130.pdf`) or verify the file if multiple downloads are plausible. Move the verified file to `~/SAP_Notes/<number>/note.pdf`, replacing the previous copy if present (Windows: `Move-Item -Force`; macOS: `mv`). Close the PDF tab.
4. Check whether `note.pdf` exists at the destination. Update only the `pdf` field in `note.md` to `note.pdf` when the file exists or `not saved` when absent. Keep the cached content and its `fetched` date. If the current download could not be moved or verified, tell the user and distinguish any existing PDF from the current download.

### 6. Answer

Give the 繁中 summary, the note's version and release date, and the saved path(s). Quote the original English sentence when the user's decision depends on exact wording (e.g. which SP level fixes it).

## Search

### 1. Query

Turn the user's problem into an English query: exact error text / message ID / dump name / transaction first, then component or product. Keep the user's original terms when they are already English.

### 2. Search

Navigate straight to the search URL — the path segment is URL-encoded JSON; `"tab":"Support"` limits results to SAP Notes, KBAs and Support Portal pages:

```
https://me.sap.com/knowledge/search/<encodeURIComponent(JSON.stringify({q: "<query>", tab: "Support"}))>
```

Pass the login gate, wait for readiness, then collect the top 10 results with `javascript_tool`:

```js
[...document.querySelectorAll('a')].filter(a => /\/notes\/\d+/.test(a.href)).slice(0, 10)
  .map(a => (a.closest('li') || a.parentElement?.parentElement?.parentElement || a).innerText.replace(/\s+/g, ' ').slice(0, 400))
```

Each entry reads `<number> - <title> <DD.MM.YYYY> · <snippet> … <type badge> <component>`. Results are sorted by relevance; an empty array after two readiness waits means no hits — say so and go to the not-answered options.

### 3. Read the top 3

Run **Read** steps 1–4 on the three most relevant results (each gets its own `~/SAP_Notes/<number>/note.md`). Run **PDF** step 5 only for results whose PDF the user explicitly asked for. Judge each against the user's problem: does it match the symptom, the release, the component?

### 4. Answer

- **Answered** → the conclusion first, citing the note numbers that support it, then the top-10 list as a table.
- **Not answered** after the top 3 → say so plainly, list what each of the three covered in one line, and offer exactly these three options with your pick marked ⭐:
  1. 繼續讀這批結果的下 3 筆
  2. 換關鍵字重搜（list the new query you would use）
  3. 停止，整理目前讀過的內容

  Wait for the user's choice. Each further round follows the same rule: three more reads, then answer or offer again.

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
