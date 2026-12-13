# GPU Final Project：Class Project - Final Report（期末書面報告）

> 原文：[spec.md](spec.md)（[Canvas assignment 11810633](https://canvas.uw.edu/courses/1917398/assignments/11810633)）。專題 spec §10「Final report with code analysis」也有一段要求，見 [project_spec.txt](../final-project-tier-submissions/project_spec.txt) 第 501 行起（下面寫「spec §10」就是指它）。L10（12/8）講義 p4 是同一份清單的另一個版本。摘要由排程「作業說明」整理，有疑問以原文為準。

| 項目 | 內容 |
|---|---|
| 截止 | **2026-12-17（四）11:59 PM PST**（Canvas `due_at` 2026-12-18T07:59:59Z，lock 同時，過了就交不了）；`gpu/assignments.md` 一致，也和 L7 講義 p53、spec §1 相同。標 *，**不能用 late day** |
| 分數 | 25 pts（Canvas）。和 Team Presentations（25）一樣，符合 11/10 說的 code／presentation／report 比重相同（`gpu/assignments.md`） |
| 繳交方式 | Canvas（原文沒寫 submission type；照格式要求應該是 online upload）。一組交一份，全組拿分（L8 [00:11:00]） |
| 要交的東西 | 一份 **PDF 或 Word 文件**（spec.md「Project Final Reports format: PDF or Word document」）。原文沒寫頁數上限 |

## 學習目標
- 把發表內容寫成完整的書面版本（L10 講義 p4：「essentially a written/formatted version of your team's oral presentation」）。
- 用 Nsight Compute 證據分析 freeze 時交的程式碼：每個 kernel 為什麼快、被什麼限制、離 roofline 還差多少、差在哪（L8 [02:26:04]：**NCU 分析是 final report 評分的重點**）。
- 回頭對照 design spec：當初的 tuning matrix 和 T0 baseline，最後量出來怎樣（L9 講義 p3：design spec 的 T0 baseline 要拿來和 T1 以上比較）。

## 要做什麼
依 Canvas 原文的順序（spec.md「Final Report Requirements」）：

| # | 部分 | 原文要求 | 補充 |
|---|---|---|---|
| 1 | 所有 tier 的總覽 | Summary of all tiers submitted | L10 講義 p4 和口述：**要附 manifest，列出每個 tier 交的是哪個 kernel source 檔**（[00:07:00]）。本組交件清單見 [tier submissions 的繳交紀錄](../final-project-tier-submissions/README.md#繳交紀錄) |
| 2 | 最終分工 | Description of final work breakdown between project team members | spec §10 也要求「the final work breakdown across the team」；proposal 有原本的分工表（[../final-project-proposal/README.md](../final-project-proposal/README.md)） |
| 3 | 每個 tier 的討論 | 逐 tier 討論 | |
| 3a | Kernel 的 code review | 描述 kernel 的設計和結構；講關鍵程式碼段落；**實作的優點和還可以改進的地方** | 優點／改進是 report 比發表多的一項（L10 講義 p4） |
| 3b | Tuning／optimization matrix 的結果 | Design Specification 裡列的 tuning／optimization matrix，實際跑出來的結果 | Design spec 的 matrix 見 [../project-design-specifications/README.md](../project-design-specifications/README.md)「要做什麼」第 3 部分 |
| 4 | 怎麼做最佳化 | Discuss how you performed optimization | |
| 5 | Nsight Compute 結果 | 秀出並討論 NCU 結果；講幾個關鍵 metric，說明它們怎麼（a）引導你的最佳化、（b）量測結果怎麼確認原本的目標 | L10 口述舉的 metric：occupancy、bank conflict、global memory access、sectors per request、coalescing（[00:05:03]–[00:06:01]） |
| 6 | 技術困難 | 遇到的技術困難：解決了的話怎麼解決；沒解決的話結果或現況如何，說明怎麼嘗試處理 | |

### 專題 spec §10 對 report 的要求（和 Canvas 重疊但多幾項，兩邊都寫最保險）
分析的對象是 **freeze（12/15 5:00 PM）時交的程式碼**，內容：
- 每個 kernel 的設計。
- **每個 kernel、每個 tier 的 NCU 報告和 roofline 圖**。
- **Tier → images/s 的 ablation table**。
- **逐層時間分解（per-layer time breakdown）的前後對照**。
- 離 roofline 還剩多少差距、差距從哪裡來。
- **明白寫出哪些 kernel 還是 starter 的**。
- 最終的組內分工。

## 注意事項
- **截止 12/17 11:59 PM，lock 同時、不能用 late day**；成績繳交期限很趕，老師要當天交（L10 [00:10:06]；spec §1）。
- 格式只能是 **PDF 或 Word**（spec.md）。
- Report 分析的是 **12/15 5 PM freeze 時的程式碼**（spec §10）；freeze 之後只寫分析，不能再改 code（L9 [00:11:02]）。
- **NCU 分析是評分重點**（L8 [02:26:04]–[02:27:03]）。每個 tier 都要有 NCU 數據（L6 [00:39:03]），NCU 要在 T4 上跑才和 grader 一致，會用到 AWS WorkSpaces 時數（每週 15 小時，`digests/2026-12-06-weekly.md`）。
- 要附 **tier → kernel source 檔名的 manifest**（L10 [00:07:00]、講義 p4）。
- `--tier` 是自己宣告的，staff 會**對照 design spec 和 report 驗證，可能改判**（spec §8）；特別快的提交會被檢查 kernel 實際做什麼（L10 [00:08:05]）。report 裡每個 tier 的實作要能對上 spec §9 的 tier 定義。
- 一組交一份，一個人交全組拿分（L8 [00:11:00]）。

## 和上課內容的關聯
- **Report 大綱**：L10（12/8）講義 p4；[`gpu/lectures/2026-12-08/notes.md`](../../lectures/2026-12-08/notes.md)「期末專題（發表與報告）」與第 146 行。
- **Design spec 的 baseline 要拿來比**：L9（12/1）講義 p3，[`gpu/lectures/2026-12-01/notes.md`](../../lectures/2026-12-01/notes.md) 第 193 行。
- **NCU 是評分重點**：L8（11/24）[`gpu/lectures/2026-11-24/notes.md`](../../lectures/2026-11-24/notes.md) 第 91、142 行。
- **Roofline、analysis-driven optimization**：L4/L5（10/27）[`gpu/lectures/2026-10-27/notes.md`](../../lectures/2026-10-27/notes.md)；bank conflict：L6（11/10）[`gpu/lectures/2026-11-10/notes.md`](../../lectures/2026-11-10/notes.md)；NCU 訣竅：L7 notes 重點摘要 16。
- **reduction（avgpool、top-5）**：L10 notes 第 148 行，T5 的 warp-shuffle avgpool／top-5 可以引用。
- 素材：design spec（[../project-design-specifications/README.md](../project-design-specifications/README.md)）、tier submissions（[../final-project-tier-submissions/README.md](../final-project-tier-submissions/README.md)）、發表（[../final-project-team-presentations/README.md](../final-project-team-presentations/README.md)），以及 engine repo 的 `notes/T1.md`–`notes/T5.md`（mileschintw/Au26_GPU_FinalProject_ResNet18）。

## 還不確定的地方
1. **Canvas 原文和 L10 講義 p4、spec §10 三份清單不完全一樣**：Canvas 多了「最終分工」「tuning matrix 的結果」；講義 p4 多了「對應的 kernel source 檔名」（manifest）；spec §10 多了 roofline 圖、ablation table、per-layer breakdown 前後對照、哪些 kernel 還是 starter 的。原文沒說以哪份為準，三份的聯集都寫最保險。
2. **「Results for tuning/optimization matrices included in Design Specification」的範圍**：是要把 design spec 列的每一個組態都跑出結果，還是只寫實際採用的組態，原文沒說清楚。
3. **頁數、rubric**：原文沒有頁數限制，也沒有評分 rubric。Leaderboard 名次 bonus 怎麼算還沒公布（L6 [00:47:03]）。
4. **Submission type**：原文只寫格式是 PDF 或 Word，沒寫是 Canvas online upload（`canvas.js` 只抓 metadata）。到 Canvas 作業頁確認上傳方式。

## 改版紀錄
| 日期 | 變動 |
|---|---|
| 2026-12-13 | 第一次整理 |

GPU 課禁止用 AI 產生作業解答
