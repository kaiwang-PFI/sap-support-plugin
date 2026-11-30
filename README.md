# sap-support

查詢 SAP for Me 的 SAP Notes／KBA，儲存 Markdown 與 PDF，以及管理 Software Center 的 Download Basket。支援 Claude Code 原生 plugin，以及 ChatGPT、Gemini 和 Antigravity 共用的 skills。

| Skill | 做什麼 |
|---|---|
| `sap-note` | 給 Note 或 KBA 號碼即可查詢、摘要或存檔。也可以描述問題，讓 skill 搜尋並閱讀最相關的 3 筆。預設只存 Markdown，明確說要 PDF（例如「下載 PDF」）才會取得 SAP PDF，包括已有 Markdown 快取的情況。Security Notes 會先查 SAP Security Patch Day 公告，再依公告下載對應的 note。 |
| `sap-software` | 找 support package / kernel / SPAM/SAINT 等 → 列候選讓你確認 → 加進 Download Basket（不直接下載）；也能確認後從 basket 刪除 |

## Claude Code（Windows／macOS）

1. 安裝 Claude Code（desktop app 或 CLI 都可以）。
2. Chrome 安裝 **Claude in Chrome** extension，用同一個 Claude 帳號登入。
3. 在 Claude Code 輸入：

   ```
   /plugin marketplace add kaiwang-PFI/sap-support-plugin
   /plugin install sap-support@sap-support
   ```

4. 第一次使用時，在 Chrome 跳出的分頁用 S-user 登入 SAP for Me（Claude 不會幫你輸入密碼）。

更新：`/plugin marketplace update sap-support`。

## ChatGPT、Gemini 和 Antigravity

共用版本有兩份獨立指引：[sap-note](.agents/skills/sap-note/SKILL.md) 和 [sap-software](.agents/skills/sap-software/SKILL.md)。

| 平台 | 使用方式 |
|---|---|
| ChatGPT Work | 在開放 Skills 的工作區，從 **Plugins → Skills → Add** 分別匯入，或在編輯器建立兩個 skill 並貼上對應指引。桌面版可選本機執行並用 `@Chrome` 操作已登入的 SAP。網頁版可在支援時使用雲端瀏覽器，SAP 需在該瀏覽器另行登入。 [Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) · [Chrome](https://learn.chatgpt.com/docs/chrome-extension) · [雲端瀏覽器](https://help.openai.com/en/articles/20001280-using-cloud-browser-in-chatgpt) |
| Gemini 網頁版 | 在 **Customize → Skills → Create → Upload** 分別上傳兩份 `SKILL.md`。若該工作階段有互動式瀏覽器，可操作 SAP。也可傳入 SAP 頁面文字、截圖或 PDF，讓 Gemini 整理內容或比對候選檔。 [Gemini 匯入說明](https://support.google.com/gemini/answer/18977944?hl=en-GB) |
| Codex／Antigravity CLI | 從此專案啟動即可載入 `.agents/skills/` 下的兩個 skill。Codex 桌面版用 `@Chrome`，Antigravity CLI 用 `/browser` 操作本機 Chrome。 [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Antigravity skills](https://antigravity.google/docs/skills) · [Antigravity 瀏覽器](https://antigravity.google/docs/browser) |

## 使用範例

- 「幫我看 SAP Note 2000000」
- 「下載 note 3089413 的 PDF」
- 「SM21 出現 xxx 錯誤，SAP 有沒有相關 note？」
- 「11 月 Patch Day CVSS 9 以上的 Security Notes」
- 「幫我把 S/4HANA 2023 FPS02 的 SPAM 加到 download basket」

## 檔案位置

各平台統一使用 `~/SAP_Notes/<號碼>/note.md` 和 `~/SAP_Notes/<號碼>/note.pdf`。Windows 的根目錄為 `%USERPROFILE%\SAP_Notes`。可存取本機的工作階段會驗證檔案已寫入此處。若平台沒有本機檔案權限，請把產出的 `note.md` 或 SAP PDF 另存到同一個編號資料夾。

30 天內的 Markdown 快取可以共用。「重抓」會更新 Markdown。明確說「下載 PDF」時，即使有快取也會開啟 SAP 的 PDF 下載流程。共用版會透過瀏覽器工具處理 SAP 頁面和可直接下載的檔案。若 SAP 開啟列印頁或原生 PDF 檢視器，請在 Chrome 選擇「另存為 PDF」或「下載」，skill 會再核對本機檔案。`sap-software` 只管理 Download Basket，安裝媒體由 SAP Download Manager 下載。

## note.md 格式

每份 `note.md` 是 SAP 頁面的原文複本，加上一段繁中摘要：

1. Front matter：`number`、`title`、`type`（SAP Note／SAP Knowledge Base Article／SAP Security Note）、`version`、`released`、`category`、`component`、`priority`、`url`、`fetched`、`pdf`。Security Note 另加 `cvss`、`cve`、`first_released`、`patch_day`。
2. `## 繁中摘要`：問題／原因／解法／適用／相關 note；Security Note 另加 CVSS／CVE／修正點。**全檔只有這一段是中文。**
3. SAP 原本的段落（照 SAP 的標題與順序），英文逐字照抄，不翻譯、不節錄。
4. 固定結尾段落（有內容才寫）：Validity、Support Packages & Patches、Correction Instructions、Manual Activities、References、Attachments。

跨多篇的彙整（例如每月 Security Patch Day 總表）放在 `~/SAP_Notes/_reports/`，可用中文。

可在本機執行的工作階段，存檔後會跑 `scripts/validate_note.py` 檢查格式（需要 Python 3）：

```
python3 .agents/skills/sap-note/scripts/validate_note.py ~/SAP_Notes/*/note.md
```

`plugins/sap-support/skills/sap-note/scripts/validate_note.py` 與 `.agents/skills/sap-note/scripts/validate_note.py` 是同一支腳本的兩份副本，兩份 `SKILL.md` 中的「note.md format」與「Security Notes」段落也是相同文字，修改時要同步。

## License

MIT
