---
name: sap-software
description: Find SAP Software Center files for a product release, platform, and patch level. Use to compare support packages, kernel patches, SPAM/SAINT, add-ons, or installation media, or to add or remove files in the SAP Download Basket.
---

# SAP Software Center

Reply in Taiwan Traditional Chinese. Preserve SAP product names, file names, and version strings. This skill looks up software and manages Download Basket entries. The user downloads the software later with SAP Download Manager.

## Get access and identify the target

- Use the available interactive browser. In ChatGPT Work or Codex desktop, use the signed-in `@Chrome` session when available. In ChatGPT Work web, use its cloud browser and separate SAP login when supported. In Antigravity CLI use `/browser`. In Gemini use interactive browsing, such as Auto Browse in Chrome, when available in this task.
- Open [SAP Software Center](https://me.sap.com/softwarecenter). If SAP asks for sign-in, pause for the user to enter their S-user credentials and MFA in the browser. Resume after the expected page loads.
- If interactive access is unavailable, use any SAP rows, screenshots, or exported list the user already supplied. Otherwise give the Software Center or [Download Basket](https://me.sap.com/softwarecenter/basket) link and ask for the relevant rows. Compare and explain candidates or guide the user through the SAP controls. Report whether the basket change was performed and verified.
- For search or add, identify the product and release, item type, and SP, FPS, or patch level (or “latest”). Resolve OS, architecture, and database when they affect the choice. For removal, use the exact basket file names. Ask about missing details only if they affect which rows to choose.

## Find the files

1. Search in Software Center. Use the **Categories / Files** switch if it helps to narrow the result. Open the matching component by following its result link. For broad searches use Software Center's Installations & Upgrades, Support Packages & Patches, Databases, or A–Z index.
2. On the component page, set the platform filter where applicable and read back its selected value. Use the table to confirm the component, release, patch level, platform, file name, size, and release date. For a kernel patch, resolve the applicable kernel release and variant before comparing patch levels. If multiple tracks fit the product release, use the installed kernel release and variant or confirm the target track with the user.
3. Show file name, description, version or patch, OS/DB where applicable, size, and release date. Mark the best match and explain why. For a lookup, return the candidates with their source. Before adding any items, get explicit confirmation of the exact rows.

## Update and verify the Download Basket

- **Add** — After confirmation, select only the confirmed rows and click **Add to Download Basket**. Use the basket toolbar and leave the direct **Download** links for the user. If the toolbar action remains disabled, report it.
- **Remove** — Open the basket and show the exact rows proposed for removal. Ask the user to confirm those rows before selecting them and clicking **Delete selected items**. SAP applies that action immediately. If the rows change before the action, confirm the new selection before proceeding.
- After either action, check the basket at `https://me.sap.com/softwarecenter/basket`. Verify all confirmed files are present after an add or absent after a removal. If the action outcome is unclear, read the basket before considering any retry. Report the verified file names, sizes and total when available, and any unresolved items.
