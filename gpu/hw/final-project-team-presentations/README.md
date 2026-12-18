# GPU Final Project：Team Presentations（期末專題發表）

> 原文：[spec.md](spec.md)（[Canvas assignment 11965448](https://canvas.uw.edu/courses/1917398/assignments/11965448)）。專題 spec §10「Team presentation」也有一段要求，見 [project_spec.txt](../final-project-tier-submissions/project_spec.txt) 第 496 行起（下面寫「spec §10」就是指它）。L10（12/8）講義 p3 的清單和 Canvas 原文幾乎一字不差。摘要由排程「作業說明」整理，有疑問以原文為準。

| 項目 | 內容 |
|---|---|
| 截止 | **2026-12-17（四）9:00 PM PST**（Canvas `due_at` 2026-12-18T05:00:00Z，lock 同時）；`gpu/assignments.md` 一致。這是發表週最後一晚結束的時間，**實際要在本組的發表時段現場講**（12/15–12/17 其中一晚，每天 6:30–8:45 PM，見「還不確定的地方」第 1 點）。spec §1 標 *，**不能用 late day** |
| 分數 | 25 pts（Canvas）。和 Final Report（25）一樣，符合 11/10 說的 code／presentation／report 比重相同（`gpu/assignments.md`） |
| 繳交方式 | **線上現場發表**（Teams，用上課的連結或另行公告的連結，任何人都可以旁聽；L10 [00:09:01]–[00:10:06]）。**Canvas 上不用交東西**：12/17 查 Canvas API，`submission_types` 是 `["none"]`，沒有上傳按鈕，這個作業只是讓老師登發表分數 |
| 要交的東西 | 一場 **10 分鐘的團隊發表＋5 分鐘 Q&A**（每組 15 分鐘 slot；spec §10、L10 [00:04:05]–[00:05:03]）。投影片原文沒要求上傳，但發表要秀 code 和 NCU 結果，實際上需要準備投影片 |

## 學習目標
- 用 10 分鐘把整個專題講清楚：每個 tier 的 kernel 怎麼設計、怎麼一步步變快、NCU 數據怎麼引導每一步。
- 練習用量測結果（images/s、roofline 比例、NCU metric）支持自己的最佳化說法，而不是只講做了什麼。
- 誠實交代沒解決的問題和試過的方法（L10 [00:06:01]：老師想聽）。

## 要做什麼
依 Canvas 原文的順序（spec.md「Canvas 作業說明」），每一項都是發表要涵蓋的主題：

| # | 主題 | 原文要求 | 補充 |
|---|---|---|---|
| 1 | 每個交過的 tier | Discuss each tier you submitted | 本組交了 T0–T5（T5 重交過一次），清單見 [tier submissions 的繳交紀錄](../final-project-tier-submissions/README.md#繳交紀錄) |
| 2 | Kernel 的 code review | 描述 kernel 的設計和結構；講關鍵程式碼段落 | L10 口述：register tiling 這類進階技巧「of great interest」（[00:05:03]–[00:06:01]） |
| 3 | 怎麼做最佳化 | Discuss how you performed optimizations | |
| 4 | Nsight Compute 結果 | 秀 NCU profiling 結果；講幾個關鍵 metric，說明它們怎麼（a）引導你的最佳化、（b）用量測結果確認原本的目標 | L10 口述舉的 metric：occupancy、bank conflict、global memory access、sectors per request、coalescing（[00:05:03]–[00:06:01]） |
| 5 | 技術困難 | 專題中遇到的技術困難：解決了的話怎麼解決；沒解決的話結果或現況如何、試過哪些方法 | 沒解決、還在做、最後放棄的都可以講（L10 [00:06:01]） |

### 專題 spec §10 對發表的要求（和 Canvas 重疊但多幾項）
- 實作的 kernel 的設計。
- 效能：**逐 tier 的進步，用 images/s 和 roofline 比例**兩種方式呈現。
- Profiling 分析：spec §9 的 NCU 證據，每個 kernel 落在 roofline 的哪裡、被什麼限制。
- 主要的困難、問題，以及怎麼解決或繞過。
- **再給一週會做什麼**（Canvas 原文沒有這項）。

## 注意事項
- **時間只有 10 分鐘**，之後 5 分鐘問答（spec §1 時程表、§10；L10 [00:04:05]）。5 個主題 × 6 個 tier 很容易超時，要排練（`digests/2026-12-06-weekly.md` 排了 12/13 組內排練一次）。
- **至少提早 10 分鐘上線測設備**（L9 [00:07:07]–[00:08:00]，`gpu/lectures/2026-12-01/notes.md` 重點摘要）。
- 發表順序在 L9 已公布並鎖定，**和組號無關**（L10 [00:04:05]–[00:05:03]；L7 [00:07:01]）。時段表在 L9 講義 p4（文字擷取不到，要開 PDF 看）。
- **12/15 5:00 PM code freeze 之後不能再改程式碼**，發表講的應該是 freeze 時交的版本；老師的理由是不希望看了別組發表再回去改（L9 [00:11:02]、L6 [00:41:02]）。
- 老師會特別檢查**特別快的提交**：kernel 實際做什麼、是否放在正確的 tier（L10 [00:08:05]）。發表時要能清楚說明每個 tier 的宣告和實作對得上（T5 第一次提交曾經沒做齊 spec §9 的五項，重交後才做齊，見 tier submissions README）。
- 一個人交，全組拿分；發表也以組為單位（L8 [00:11:00]）。
- 最後一次 leaderboard 更新排在 12/15（二），最終 board 可能 12/15 晚上或 12/16 才出（L10 [00:08:05]–[00:09:01]），所以 12/15 發表的話，投影片的數字要用自己量的，不能等 board。

## 和上課內容的關聯
- **發表大綱**：L10（12/8）講義 p3＝Canvas 原文；[`gpu/lectures/2026-12-08/notes.md`](../../lectures/2026-12-08/notes.md)「期末專題（發表與報告）」。L10 notes 第 148 行還建議了可以帶進發表的連結：global avgpool 就是 reduction、FlashAttention 的「fuse 讓中間值不寫回 HBM」和 implicit GEMM 是同一個想法。
- **時段、freeze 規則**：L9（12/1）[`gpu/lectures/2026-12-01/notes.md`](../../lectures/2026-12-01/notes.md) 重點摘要第 1 點；L8（11/24）[`gpu/lectures/2026-11-24/notes.md`](../../lectures/2026-11-24/notes.md) 第 18–22 行（sign-up、每天 8 組 6:30–8:45 PM）。
- **NCU metric**：L4/L5（10/27）analysis-driven optimization、roofline（[`gpu/lectures/2026-10-27/notes.md`](../../lectures/2026-10-27/notes.md)）；L6（11/10）bank conflict（[`gpu/lectures/2026-11-10/notes.md`](../../lectures/2026-11-10/notes.md)）；L7 notes 重點摘要 16 NCU profiling 訣竅；L8 notes 的 MIO throttle、occupancy 取捨。
- **各 tier 對應的講次**：見 [tier submissions README 的 tier 表](../final-project-tier-submissions/README.md#各-tier-內容spec-9正式版本)。
- 素材：本組的 design spec（[../project-design-specifications/README.md](../project-design-specifications/README.md)）的 T0 baseline 和 starter NCU 分析；engine repo 的 `notes/T1.md`–`notes/T5.md`（mileschintw/Au26_GPU_FinalProject_ResNet18）。

## 還不確定的地方
1. **本組的發表日期和時段**：L9 講義 p4 的時段表文字擷取不到，repo 裡沒有記本組（Project Team 13）是哪一天哪個 slot。12/13 晨報只寫了 12/15 6:30 PM 是發表開始時間。要打開 L9 講義 PDF 或 sign-up Google Sheet 確認。另外每天的時間：L8 口述 6:30–8:45 PM（[00:14:18]），spec §1 寫 6–9 PM，依可信度規則採口述。
2. ~~**Canvas 上要不要交東西**~~（12/17 已確認：`submission_types=["none"]`，不用交，發表完就好）：這個作業的原文只列發表主題，沒寫 submission type，也沒說要不要上傳投影片（`canvas.js` 只抓 metadata，`state/deadlines.json` 也記「要交什麼請到 Canvas 確認」）。截止設在最後一晚 9 PM，可能只是讓老師在 Canvas 登分，也可能要上傳投影片。建議到 Canvas 作業頁看有沒有上傳按鈕；保險起見，發表完把投影片 PDF 傳上去。
3. **「Confirm your intended goals and using measured results」**：Canvas 原文這句文法不完整；L10 講義 p3 的版本是「Confirm your measured results」。照意思理解成「用量測結果確認原本設定的目標有沒有達到」（例如 design spec 預測的 roofline 位置 vs 實測）。
4. **評分方式**：原文沒有 rubric；spec 開頭只說 presentation 是評分項目之一。Leaderboard 名次的 bonus 怎麼算也還沒公布（L6 [00:47:03]）。

## 改版紀錄
| 日期 | 變動 |
|---|---|
| 2026-12-13 | 第一次整理 |
| 2026-12-17 | 確認 Canvas submission type 是 none，不用上傳投影片 |

GPU 課禁止用 AI 產生作業解答
