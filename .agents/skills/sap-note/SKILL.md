---
name: sap-note
description: Read, search, summarize, or download SAP Notes and KBAs from SAP for Me. Use for a known Note or KBA number or when the user asks which SAP Note addresses an error, dump, transaction, or component.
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
4. Save Markdown with the YAML keys below and use the headings `繁中摘要`, `Symptom`, `Other Terms`, `Reason and Prerequisites`, `Solution`, `Validity`, and `References` for the available material. Preserve the original wording of any relevant SAP excerpts. Use `fetched` for the date of a successful SAP retrieval. Label an incomplete preview or user-provided excerpt and leave `fetched` unset. If a complete local `note.md` already exists, keep it and deliver the excerpt separately. Keep unknown metadata empty.

```yaml
---
number: <number>
title: <title>
type: <SAP Note or SAP Knowledge Base Article>
version: <version>
released: <YYYY-MM-DD>
component: <component>
priority: <priority>
url: <SAP Note URL>
fetched: <YYYY-MM-DD>
pdf: <note.pdf or not saved>
---
```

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
