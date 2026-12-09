# DSA 學習進度

> 每次上課結束更新。時間用 Pacific。掌握程度：⬜ 未學、🟨 看過但不穩、🟩 能自己解釋並做對題目。

## 目前位置
- 下一步：期末衝刺（12/9 三 4:30 PM PST 實體）。學生自己用 [DSA Final Sprint](https://claude.ai/artifact/GHNxFtfqTVXNadKPFuyNQM)（`modules/final-sprint.html`）由上往下讀：考點清單 → Heap tracer → A6 PQ → Hash tracer → Graph tracer → 成本表 → 必背 code（勾「遮住程式」手寫）→ 模擬題 49 題（前 15 題是 cheat sheet 原題）。學生回來時先問模擬題做到第幾題、哪幾題按了「不會」，從那幾題的節開始講。
- 12/7 複習課已整合（Panopto delivery 是 `eb7d8853-96bd-405d-bb5e-b51a002fe6d3`，晨報記的 `1186d202-…` 是 Canvas 的 id，Panopto 不認）。重點：linear probing 不考（[01:06:13]）、build heap 的級數推導不考（[01:40:12]）、Dijkstra 圖約 5–6 個點（[00:37:11]）、同一間教室 4:30、100 分換算成 120。老師在找去年期末考，Piazza／Canvas 出現就拿來做。
- 練習檔：`learn/dsa/exercises/01-heap.py`、`02-hash.py`、`03-graph.py`、`04-pq.py`（skeleton＋測試＋紙上題＋解釋題）。學生 12/8 說 A6 程式「基本沒碰」，建議順序 01 → 03 → 02 → 04。學生說「改 0N」時：跑該檔、讀 EXPLAIN 和學生的程式，批改錯的測試和解釋題，錯誤模型記進下面的表。
- ANALYSIS §6 那筆錯誤不一定是學生自己做的（A6 可能多半由 AI 完成），還沒向學生確認；確認前不要當成學生的錯誤模型。
- 模擬題現在 50 題；標「probing 不考」的 4 題（9、10、26、28）放最後。
- 期末之後：問長期目標。
- 上次上課：2026-12-08 19:47 PT 期末練習檔（0 分鐘互動）
- 累計上課分鐘：30

## 模組
| # | 模組 | 狀態 | Artifact | 最後上課 |
|---|---|---|---|---|
| 2026-11-09 | 插入 1,3,2 後 node 3 的 BF | −1 | 只有左 child 的 node 誤算成負的（BF = 左高 − 右高，左邊有東西應為正）；講了「z 與 child BF 同號單旋、異號雙旋」 | 講解後未再測 |
| 1 | Array vs linked list | ⬜（未診斷） | 衝刺頁 §Array / Linked list | — |
| 2 | Stack 實作、unittest | ⬜ | 衝刺頁 §必背 code | — |
| 3 | Dynamic array、amortized | ⬜ | 衝刺頁 §Dynamic array | — |
| 4 | Stack／queue ADT、deque | ⬜ | 衝刺頁 §Stack / Queue | — |
| 5 | Tree、traversal | ⬜ | 衝刺頁 §Tree / Traversal | — |
| 6 | BST | 🟨（學生自評：A5 part 1 做完，delete 會了） | 衝刺頁 §BST | 2026-11-09 |
| 7 | AVL | 🟨 | 衝刺頁 §AVL | 2026-11-09 |
| 8 | Big-O | ⬜ | 衝刺頁 §Big-O | — |
| 9 | Heap、priority queue、A6 position dict | ⬜ | 期末衝刺頁 §Heap、§A6 PQ | — |
| 10 | Hash table（chaining、linear probing、load factor、resize、tombstone） | ⬜ | 期末衝刺頁 §Hash table | — |
| 11 | Graph（表示法、BFS、DFS、components、Dijkstra） | ⬜ | 期末衝刺頁 §Graph | — |

## 觀念掌握（細項）
| 觀念 | 狀態 | 證據 |
|---|---|---|
| AVL 單旋轉 RR/LL | 🟩 | 11/9：1,2,3 → BF −2,−1,0、左旋成 2 1 3；20,10,30,5,15,3 → z=20 BF+2、LL、結果 level order 10 5 20 3 15 30（15 掛到 20 左邊）全對 |
| AVL 雙旋轉 LR/RL | 🟨 | 11/9：1,3,2 判斷 RL、旋轉步驟對，但 3 的 BF 算成 −1 |

## 錯題與錯誤觀念
| 日期 | 題目 | 學生的答案 | 背後的錯誤模型 | 是否已修正 |
|---|---|---|---|---|
| 2026-12（A6 交件前） | A6 `ANALYSIS.md` §6 step 2 的 position dict | r: 9 | position dict 寫成 priority，應為 index（r: 5）；學生自己在 ANALYSIS 裡記下 | 衝刺頁 §A6 PQ 和模擬題 24 再練 |

## 待複習
- A6 position dict 存 index 不是 priority（模擬題 24）
- Dijkstra 一列完成一個點的表格（模擬題 14、35）
- 只有單邊 child 的 node 算 BF 的正負號
- AVL 的 N(h) 最少 node 數、AVL delete（考前沒講到）

## 上課紀錄
- 2026-12-08 18:14 PT，0 分鐘互動：期末考前一天盤點材料。Canvas 抓到 4 份 repo 沒有的 PDF（期末 cheat sheet 157242058、Review_scribbles 157242705、期中解答 156382779、Class 11 講義 155891168），12/7 複習課逐字稿因 Panopto 登入過期沒抓到。做期末衝刺頁並發布：heap／hash／graph 三個逐步 tracer（node 驗證過 cheat sheet 答案）、必背 code、49 題模擬題。
- 2026-11-09 PT，約 30 分鐘：學生說 AVL 從沒學過。從高度／BF／z／rotate 定義教起，練 1,2,3（RR）、1,3,2（RL）、20,10,30,5,15,3（LL 含子樹搬移），單旋轉都對，雙旋轉 BF 正負號錯一次。
- 2026-11-08 18:32 PT：Canvas 重新登入，確認 Class 11 notes 和 scribbles 都在鎖住的 Module 7（到 11/16），衝刺頁的缺漏說明改成這件事。
- 2026-11-08 18:25 PT，0 分鐘互動：考前一天盤點材料（Class 1–11 notes 都在；缺 Class 11 notes 和 scribbles，Canvas 登入過期），做期中衝刺頁並發布。
