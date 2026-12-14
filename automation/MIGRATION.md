# 換 claude.ai 帳號時的遷移步驟

> 對象：換帳號之後，在**新帳號**的 Claude desktop app 開一個 session，工作目錄設為 `D:\Repos\fall-2026`，權限模式選 **Bypass permissions**（排程任務會沿用建立時 session 的模式）。然後說「照 automation/MIGRATION.md 遷移」。
> 綁帳號的設定只有一處：`courses.yaml` 的 `hub` 段。讀取用 `python scripts/hub_config.py <key>`。

## 哪些東西會跟著換帳號、哪些不會

| 東西 | 存在哪裡 | 換帳號後 |
|---|---|---|
| repo（筆記、逐字稿、報告、state、腳本、prompt） | `D:\Repos\fall-2026` + GitHub `mileschintw/fall-2026` | 不受影響 |
| `.env`（ICS 網址） | 本機，gitignore | 不受影響 |
| `gh` 登入 | 本機 | 不受影響（和 claude.ai 帳號無關） |
| 記憶檔 | `~/.claude/projects/D--Repos-fall-2026/memory/` | 不受影響 |
| 排程的 prompt 檔 | `~/.claude/scheduled-tasks/<taskId>/SKILL.md`（只有一行，指向 `automation/<prompt>`） | 檔案還在，但新帳號的排程表看不到 |
| **排程表**（cron、開關、cwd、權限模式） | `%APPDATA%\Claude\claude-code-sessions\<帳號 ID>\<組織 ID>\scheduled-tasks.json` | **要重建**（第 1 步） |
| **dashboard**（claude.ai artifact） | 舊帳號名下，網址記在 `hub.dashboard_url` | **要重建**（第 2 步）；資料和頁面原始碼都在 repo |
| Playwright 的 UW / Microsoft / Piazza 登入 | 本機 `~/.fall-2026/`（`pw-profile/`、`uw-state.json`） | 不受影響（和 claude.ai 帳號無關）；過期才要重新登入（第 3 步） |
| 舊的 session 紀錄 | 舊帳號 | 留在舊帳號，不遷移 |

## 第 1 步：重建排程任務

1. 列出要建的任務：`python scripts/hub_config.py scheduled_tasks`。每一筆有 `id`、`title`、`cron`、`prompt`、`description`。
2. 舊的 `~/.claude/scheduled-tasks/<id>/` 資料夾可能讓同名 taskId 建立失敗。先整個移到 `~/.claude/scheduled-tasks-old/`（**移動，不要刪除**）。
3. 每一筆用 `mcp__scheduled-tasks__create_scheduled_task` 建立：`taskId` = `id`、`title`、`cronExpression` = `cron`、`description`，`prompt` 用下面的範本。`<prompt>` 換成該筆的檔名，`<任務名>` 換成該筆 `title` 去掉「Fall 2026 」的部分（晨報、週規劃、截止提醒、上課筆記、作業說明）：
   ```
   工作目錄 D:\Repos\fall-2026。讀 D:\Repos\fall-2026\automation\<prompt>，照它的內容執行（這是 Fall 2026 學期中樞的<任務名>任務；prompt 的正本放在 repo 裡）。檔案讀不到就停下，回報「automation/<prompt> 不存在」。
   ```
   截止提醒的最後一句改成：「檔案讀不到就用 PushNotification 推播『automation/deadline-alert.md 不存在』。」
4. 確認建立結果有寫「saved in Bypass permissions mode」。這台電腦的時區是 Pacific，cron 用本機時間，所以不用換算。
5. 驗證：`run_scheduled_task` 跑一次 `fall-2026-deadline-alert`。完成後檢查兩件事：
   - `digests/INDEX.md` 最上面多一列。
   - 用 `mcp__ccd_session_mgmt__get_session` 看那次 run，`cwd` 要是 `D:\Repos\fall-2026`。

   dashboard 還沒重建的話，這一列會是 ⚠️「dashboard 沒更新」，這是正常的。做完第 2 步再跑一次。

## 第 2 步：重建 dashboard

> 2026-12-13 起改用 `claude-artifacts` MCP server 的工具（舊的 `Artifact`／`ArtifactData` 工具已經不存在）。這一段用新工具重寫過，但還沒實際從頭跑過一次：每一步都以工具回傳的說明為準，對不上就停下來問使用者。工具通常是 deferred，先用 ToolSearch 載入（`+claude-artifacts`）。

1. 建立：先 `guide`（`intent: "other"`），再 `list_types` 找「Dashboard」type（`hub.dashboard_type_url` 是舊帳號時的 type 網址，可以對照標題），`describe_type` 讀它的說明，照說明用 `create_from_type` 建立，title 用 `Fall 2026 學期中樞`。記下回傳的 slug 和網址。
2. 上傳兩個資料檔：一次 `upload_asset`，`files` = `[{name: "deadlines.json", path: "D:\\Repos\\fall-2026\\state\\deadlines.json"}, {name: "runs.json", path: "D:\\Repos\\fall-2026\\state\\runs.json"}]`。記下兩個 asset id，也就是 `/_blob/` 後面那 32 碼。
3. 產生 store 文件，輸出到 scratchpad（傳 id 就好，不要傳 `/_blob/...`，Git Bash 會把開頭的斜線改寫成路徑）：
   ```
   python scripts/dashboard_bundle.py --out <scratchpad>/bundle --deadlines-blob <id> --runs-blob <id> --by "Claude（遷移）"
   ```
4. 用一次 `db_write` 寫入（新文件不用帶 `ifVersion`；`create_from_type` 已經建好的文件要先 `db_get` 拿 version）：
   - `dash/meta` ← `meta.json`
   - `datasets/deadlines` ← `deadlines.json`
   - `datasets/runs` ← `runs.json`
   - `files/index.html` ← `index.html.json`（type 的說明如果說頁面不讀這份文件，就跳過這一份，告訴使用者）
5. 把 `courses.yaml` 的 `hub.dashboard_url` 改成新網址。如果 type 換了，`hub.dashboard_type_url` 也一起改。然後跑 `python scripts/log_run.py --rebuild`，讓 INDEX.md 的連結也更新。
   接著馬上 commit 這兩個檔案：`git -C D:\Repos\fall-2026 add -- courses.yaml digests/INDEX.md`，再 commit。一定要在第 7 步之前做：排程任務收尾時會自己 commit 並 push，但只 stage 它自己的檔案和 INDEX.md。如果 `courses.yaml` 還沒 commit，GitHub 上的 INDEX.md 會是新網址，`courses.yaml` 卻還是舊網址。
6. 用 `pin_artifact` 把新 dashboard pin 到側欄，再把網址給使用者打開看一次。
7. 回到第 1 步的驗證，再跑一次截止提醒，這次應該是 ✅ 或 🆕，不會是 ⚠️。這次執行會把第 5 步的 commit 一起 push 上去。
8. 確認 repo 裡沒有其他地方寫著舊網址：`grep -rn "claude.ai/artifact/" --exclude-dir=.git .`。只有 `courses.yaml` 和自動產生的 `digests/INDEX.md` 會出現網址，其他地方都用 `hub_config.py` 讀。
9. 第 8 步如果有修改，commit 並 push（`git -C D:\Repos\fall-2026 push origin master`）。排程任務每次收尾本來就會 push master，所以不需要另外問使用者。

舊的 dashboard 留在舊帳號，要不要刪由使用者決定。

## 第 3 步：Playwright 的登入

照 `automation/morning-brief.md` 第 2 步 a–e 的五個指令（Canvas、Piazza、GPU SharePoint、Panopto、Teams）各跑一次，輸出寫到 `state/_*.tmp`，看完就刪，不更新 `state/*_seen.json`。exit 3 就是在登入頁。

如果在登入頁（`idp.u.washington.edu`、`login.microsoftonline.com`、Piazza 首頁的登入框），執行 `python scripts/pw_run.py --login`，**請使用者自己在 Chrome 視窗登入**，不代輸入密碼。Panopto 如果出現 Canvas OAuth 確認頁，也要由使用者自己按。使用者說好了之後，執行 `python scripts/pw_run.py --save`。

## 第 4 步：驗收清單
- [ ] 新帳號的 Scheduled 頁面的任務和 `hub.scheduled_tasks` 一筆對一筆（目前五個），時間和 `hub.scheduled_tasks` 一致
- [ ] 截止提醒手動跑一次，INDEX.md 和 dashboard 都多了一列
- [ ] 那次執行有 commit 並 push：`git -C D:\Repos\fall-2026 status -sb` 第一行沒有 `ahead`，GitHub 上也看得到那個 commit
- [ ] dashboard 已 pin，`hub.dashboard_url` 是新網址
- [ ] 五個瀏覽器來源（Canvas、Piazza、GPU SharePoint、Panopto、Teams）都是 exit 0
- [ ] 隔天早上 07:00 的晨報有產生，「資料來源狀態」那一段全部是通
