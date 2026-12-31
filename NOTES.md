# 交接記錄（給所有改這個 repo 的 agent）

每次改完，在最上面加一段：日期、commit、改了甚麼、別人要注意甚麼。改之前先 `git pull --rebase`。

## 規矩

- **用家存檔格式（`gs-teams` 等 localStorage）**：改格式時，`TEAM_FMT` 加一，並在 `TEAM_MIG` 加上「舊版→新版」轉換函數。不可以直接改欄位名或刪欄位，否則舊存檔會讀壞。
- 改 `index.html` 或 `data.json` 結構後，行一次 `python3 tools/bump_build.py`。
- `I18N` 可能是 null（中文模式不載入 `i18n.json`）。需要翻譯的新代碼先 call `ensureI18N()`，或者處理 null。
- 網站文字要有中、英、韓三語；中文用書面語。

## 記錄

### 2026-12-30（Claude session）
- 隊伍存檔保護：
  - `TEAM_FMT`／`TEAM_MIG`／`teamsMigrate()`：存檔格式版本號（`gs-teams-v`）和轉換。現在是第 1 版，即現有格式，內容不變。
  - 自動備份：`gs-teams-bak` 保留最近 5 個不同版本。開頁時、雲端資料覆蓋本機前、匯入或還原前後都會備份。
  - 隊伍頁新增「備份及搬遷」：匯出檔案、複製代碼、匯入（加到現有或取代全部）、從自動備份還原（要按兩次確認）。
  - `gs-teams` 讀到不是隊伍陣列時，原始內容另存為 `gs-teams-raw-<時間>`，不會直接丟掉。
  - 雲端同步多存 `tv`（格式版本）。
- commit ae84a98aa：首頁標題；道具列表預設 `cat` 排序（活動道具最尾）；`ensureI18N()` 延遲載入 `i18n.json`。
