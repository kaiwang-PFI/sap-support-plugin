---
name: sap-note
description: SAP Note / KBA lookup on SAP for Me through the user's Chrome. Use when the user gives an SAP Note or KBA number, asks to read, download or save a note, or asks whether SAP has a note/KBA for an error, dump, transaction or component.
---

# SAP Note

Two branches: **Read** (the user names a note/KBA number) and **Search** (the user describes a problem). SAP Notes and KBAs share one number space and one page; treat them alike.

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

Write `~/SAP_Notes/<number>/note.md` with the template below — the English original verbatim under the headings, a 繁中 summary on top.

```markdown
---
number: <number>
title: <title>
type: <SAP Note | SAP Knowledge Base Article>
version: <version>
released: <YYYY-MM-DD>
component: <component>
priority: <priority>
url: https://me.sap.com/notes/<number>
fetched: <today YYYY-MM-DD>
pdf: <note.pdf if already present | not saved>
---

# <number> - <title>

## 繁中摘要
- 問題：<one line>
- 原因：<one line>
- 解法：<one to three lines, incl. SP level / correction / workaround>
- 適用：<component + releases>
- 相關 note：<numbers>

## Symptom
...
## Other Terms
...
## Reason and Prerequisites
...
## Solution
...
## Validity
...
## References
...
```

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
