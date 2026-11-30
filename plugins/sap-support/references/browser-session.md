# SAP for Me browser session

Shared by `sap-note` and `sap-software`. Run these steps before touching any SAP page; the session is ready when a `me.sap.com` page renders its own content (not a login page).

## 1. Chrome

The browser is **Claude in Chrome** — the user's own Chrome, which holds their S-user session.

1. Load the Chrome tools in one ToolSearch call:
   `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__tabs_close_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__find,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__browser_batch`
2. If the tools are missing, or `tabs_context_mcp` reports no connected browser, **stop** and tell the user (in 繁體中文):
   - 安裝 Chrome extension「Claude in Chrome」並用同一個 Claude 帳號登入
   - 裝好後回覆「好了」
   Stay on Chrome; the built-in app browser is out of scope for this plugin.
3. Call `tabs_context_mcp` with `createIfEmpty: true`, then open a fresh tab with `tabs_create_mcp` for this task.

## 2. Login gate

Navigate to the target `me.sap.com` URL, then check the tab's URL:

- Host `accounts.sap.com` (or the page shows a SAP ID 登入 / Log On form) → **not logged in**. Tell the user:
  「請在 Chrome 那個分頁用你的 S-user 登入 SAP for Me，登入完回覆『好了』。」
  Wait for their reply, then navigate to the target URL again and re-check.
- Host `me.sap.com` with real content → logged in, continue.

Hard guardrail: the user types every credential. Leave the username, password, MFA and passkey fields untouched, even when the user offers their password in chat — tell them to enter it in Chrome themselves.

Cookie banners: choose the option that rejects non-essential cookies.

## 3. Page readiness

SAP for Me is a single-page app and renders after the URL settles. After each navigation, wait ~3 s and confirm the expected content is present (`find`, or `javascript_tool` checking `document.body.innerText`) before reading. If it is still a spinner, wait once more; after two empty waits, take a screenshot and report what is on screen.

## 4. Cleanup

Close every tab you opened with `tabs_close_mcp` before ending the turn, unless the user asked to keep it.

## Storage root

All saved files go under `~/SAP_Notes/`:

| OS | Path |
|---|---|
| Windows | `C:\Users\<user>\SAP_Notes\` (`$env:USERPROFILE\SAP_Notes`) |
| macOS | `/Users/<user>/SAP_Notes/` (`$HOME/SAP_Notes`) |

Resolve the home directory at runtime; create the folder when missing. Chrome saves downloads to the user's Downloads folder (`$env:USERPROFILE\Downloads` on Windows, `~/Downloads` on macOS) unless they changed it.
