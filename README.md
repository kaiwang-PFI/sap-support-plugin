# sap-support

Claude Code plugin：用你自己已登入 SAP for Me 的 Chrome 查 SAP Note / KBA、存成 Markdown（+ PDF），以及把 Software Center 的檔案加進 Download Basket。

| Skill | 做什麼 |
|---|---|
| `sap-note` | 給 note 號碼 → 讀內容、存 `~/SAP_Notes/<號碼>/note.md`；說「下載」會打開 PDF 分頁，你按一下下載鍵，Claude 再把檔案搬進同一個資料夾；描述問題 → 搜尋 Notes/KBA，讀前 3 筆給結論 |
| `sap-software` | 找 support package / kernel / SPAM/SAINT 等 → 列候選讓你確認 → 加進 Download Basket（不直接下載）；也能確認後從 basket 刪除 |

## 新電腦安裝（Windows / macOS 相同）

1. 安裝 Claude Code（desktop app 或 CLI 都可以）。
2. Chrome 安裝 **Claude in Chrome** extension，用同一個 Claude 帳號登入。
3. 在 Claude Code 輸入：

   ```
   /plugin marketplace add kaiwang-PFI/sap-support-plugin
   /plugin install sap-support@sap-support
   ```

4. 第一次使用時，在 Chrome 跳出的分頁用 S-user 登入 SAP for Me（Claude 不會幫你輸入密碼）。

更新：`/plugin marketplace update sap-support`。

## 使用範例

- 「幫我看 SAP Note 2000000」
- 「下載 note 3089413」
- 「SM21 出現 xxx 錯誤，SAP 有沒有相關 note？」
- 「幫我把 S/4HANA 2023 FPS02 的 SPAM 加到 download basket」

## 檔案位置

`~/SAP_Notes/<號碼>/note.md`、`note.pdf`（Windows：`C:\Users\<你>\SAP_Notes`）。30 天內抓過的 note 直接讀本地，說「重抓」會重新抓。

## License

MIT
