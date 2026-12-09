# DSA Class 17 — 2026-12-07（週一，期末總複習：PQ vs heap、parent 回推路徑、Dijkstra 手算、hash table 與 collision、bubble up/down、heapify）

> 來源：transcript（Panopto 自動字幕 `transcript.srt`，1024 cues，00:06:44–01:48:19，錄影 Duration 6500 秒約 108 分鐘；session `eb7d8853-96bd-405d-bb5e-b51a002fe6d3`，標題「Review [Monday, Class 17]」，Canvas Module 9 item「Review [Monday, Class 17]」）。slides：Module 9 有兩個檔案——`EE 590a Final exam review cheat sheet.pdf`（file 157242058，17 頁）→ `slides.txt`；`Review_scribbles.pdf`（file 157242705，8 頁，課堂手寫板書，文字辨識幾乎不能讀）→ `scribbles.txt`。下面標「講義 pN」的是 cheat sheet 頁碼，標「板書 pN」的是 scribbles 頁碼。回到教室上課，Zoom 同步。
>
> 閱讀：Grokking Algorithms Ch 7 Dijkstra's algorithm、Ch 5 Hash tables（自行對照；heap 書上沒有專章）。逐字稿是自動產生，專有名詞可能聽錯。
>
> 常見誤聽對照：Dykstra → Dijkstra；minheep / menu → min-heap；MacSafe → max-heap；heat / tapes / seed / fee → heap；EEPHY / HEPA 5 / HEPA-fi / Keepify / FEPA file → heapify；single store shortest path → single source shortest path（SSSP）；linear addressing → linear probing（老師自己口誤後更正）；Visual Algo → VisuAlgo；Greater → grader；cannabis → Canvas；clot / cloud → Claude；dive shop → Dijkstra；swats with the faculty → swaps；「We'll log in And over to the H plus 1. times 8」→ Σ_{h=0}^{log n} n / 2^{h+1} · h；Todd Factor（板書）→ load factor；Handling Canyons（板書）→ handling collisions。

## 重點摘要

1. **期末範圍**（[00:11:00]–[00:12:03]）
   - 主要考**後半學期**：heaps、hash tables、graphs 三大塊。前半學期的東西（Big-O、tree、list…）會因為後面建立在它上面而一起出現。
   - Heap = 特殊的 tree；hash table = Python 的 dict；graph = 更一般化的 tree。
2. **Priority queue 和 heap 的差別**（[00:13:03]–[00:17:10]）
   - **Priority queue 是 ADT**（抽象資料型別）：只規定介面——放東西進去，取出時一定給你最重要（priority 最高）的那個。**不規定實作，也不保證時間**。
   - **Heap 是具體的資料結構**：complete binary tree，min-heap 每個節點比它的 children 小（max-heap 反過來，可以把正負號翻過來做）。
   - Heap 剛好很適合拿來實作 PQ，所以常常一起講；但 PQ 也可以用 BST 或 list 實作，只是比較慢。
3. **Graph traversal 的 `parent`**（[00:18:01]–[00:24:11]）
   - 寫 traversal 程式的難處：要記錄**拜訪過誰**，也要記錄**從誰走到這個節點**。
   - 課堂程式用另一個 dict `parent`（key = 節點，value = 第一次走到它時的前一個節點）。
   - 也可以把 node 寫成 dict（`{'name': 'A', 'neighbors': [...], 'parent': None}`，板書 p1），traversal 時填 `parent` 欄位。一個節點在圖上可能有好幾個「可能的 parent」，`parent` 記的只是這次 traversal 實際走的那條。
4. **Dijkstra 手算示範**（[00:24:11]–[00:36:01]）
   - SSSP（single source shortest path）：給起點，算到**每個**節點的最短距離。
   - 範例圖（老師中途加上箭頭，所以是有向圖）：A→B 2、A→C 4、B→C 1、B→D 6、C→D 2，起點 A。
   - 表格：一開始 A = 0，其他都是 ∞。每次挑**目前距離最小、還沒拜訪**的節點，用它更新鄰居：新距離 = 自己的距離 + 邊權重，比較小才更新。
     - 拜訪 A：B = 2、C = 4
     - 拜訪 B：C 從 4 降到 3（2+1），D = 8（2+6）
     - 拜訪 C：D 從 8 降到 5（3+2）
     - 拜訪 D：沒有出邊，結束
   - 結果：A 0、B 2、C 3、D 5。
   - 「相信表格，不要相信圖」[00:29:10]：人看圖會有偏見，要照表格挑下一個。
   - **路徑回推**：每次更新距離時同時記 parent（B←A，C 先是 A 後改成 B，D 先是 B 後改成 C）。要去 D：D←C←B←A，反過來就是 A→B→C→D。
5. **Heap 在 Dijkstra 裡的角色**（[00:38:14]–[00:39:03]）
   - 「下一個去距離最小的節點」就是 priority queue，priority = 目前已知的路徑長（不知道就是 ∞），用 heap 實作。
   - 沒有 heap 也行：每次掃一遍 list 找最小，只是比較慢，runtime 會不同。資料結構給你的是選擇。
6. **Hash table**（[00:41:02]–[00:56:01]）
   - 平均 O(1) insert / lookup。「平均」是因為有時要 resize、有 collision。
   - 原理：array 只要知道 index 就能 O(1) 存取；hash function 把 key 變成 index。
   - 課堂範例都假設 **key = value**，純粹為了少寫一點、畫圖簡單；實際上存的是 (key, value)，value「跟著走」[00:45:07]–[00:48:04]。VisuAlgo 之類的視覺化也只畫 key。
   - **好的 hash function**：快、**deterministic**（同樣輸入永遠同樣輸出，不然找不回存進去的東西）、**well distributed**（減少 collision）。反例：`h(x) = 1` 又快又 deterministic，但全部撞在一起 [00:50:07]。
   - Collision = 不同 key 算出同一個 index。一定會發生，只能減少。Collision 越多越慢（chaining 時 list 變長）。
   - index = hash(key) **mod** 桶數：hash function 不需要知道 table 有多大 [00:55:02]。
7. **處理 collision**（[00:57:02]–[01:11:04]）
   - **Open addressing / linear probing**：mod 10 的 table 放 6、12、26——26 mod 10 = 6 撞到，就往下一格放（slot 7）。get(26) 也要從 slot 6 開始往下找，直到找到 key 26。key 擠在一起時插入、刪除都很麻煩。
     - 也有 quadratic probing 等不同的找空位順序。
     - Table 會滿（10 格就只能放 10 個），所以 load factor 大約 **0.75** 就 resize [01:04:04]。
     - **Linear probing 不考** [01:06:13]。
   - **Resize**：每次 insert 後算 load factor，超過這張表設定的門檻就 resize——通常**容量加倍**，所有 key **重新 hash**，因為桶數變了，位置也會變 [01:06:13]–[01:07:04]。
   - **Chaining**：array of lists（bucket），撞到同一格就放進同一個 list。目標 load factor 大約 **3**（大於 1，桶才有用到；每個 list 3–5 個還很快，10、20、7000 就慢了）[01:08:02]–[01:09:00]。
   - **Load factor α = 元素個數 / 桶（slot）數**；chaining 時 α 就是每個 bucket 平均有幾個元素，也就是找一個 key 平均要掃幾個 [01:10:05]–[01:11:04]。
   - 學生問「所以 access 其實是 O(α) 不是 O(1)？」老師說這樣講沒錯，等於 O(n/k)（k = 桶數），只是 k 會隨時間變 [01:12:02]。
8. **Bubble up / bubble down 手算**（[01:15:06]–[01:25:05]，板書 p6–p7）
   - Insert：放到最後一格，bubble up。Remove：取出 root，把最後一個搬到 root，bubble down。
   - `[2, 4, 3, 8, 5, 1]` 是不是 min-heap？不是：3 的 child 1 比它小。考試可能直接給 list 形式 [01:17:07]。
   - 把 1 插入 `[2, 4, 3, 8, 5, 6]`，**每次 swap 後寫出 list**：
     - `[2, 4, 3, 8, 5, 6, 1]` → `[2, 4, 1, 8, 5, 6, 3]` → `[1, 4, 2, 8, 5, 6, 3]`
   - 接著 remove min：拿出 1，3 搬到 root：
     - `[3, 4, 2, 8, 5, 6]` → 跟**較小的 child** 2 swap → `[2, 4, 3, 8, 5, 6]`；3 的 child 6 比較大，停。
   - 老師的建議：把 list 畫成 tree 做比較，再把 list 寫回來 [01:25:05]。
9. **Heapify（build heap）**（[01:26:03]–[01:38:00]，板書 p8）
   - Heapify = 重新排列 list 的值，把它變成 heap；Python 有 `heapq.heapify`。
   - 慣用做法：**往回走、bubble down**。從中間開始，因為後半都是 leaf，沒地方往下沉；起點是第一個非 leaf。
   - `[9, 7, 5, 3, 1, 8]`：
     - 5：child 8 比較大，不動
     - 7：children 3、1，跟較小的 1 swap → 7 到底了
     - 9：跟 1 swap，再跟 3 swap
     - 結果 `[1, 3, 5, 9, 7, 8]`
10. **Heapify 是 O(n)**（[01:38:00]–[01:43:03]）
    - 看起來是 n/2 個節點 × 每個 bubble down O(log n) = O(n log n)，這是對的上界但不夠緊。
    - 越靠近底層節點越多、但能往下沉的層數越少；靠近 root 節點少、才可能沉 log n 層。加總是 O(n)。
    - Σ_{h=0}^{log n} n/2^{h+1} · h 的推導**不考** [01:40:12]。
11. **行政**（[01:43:03]–[01:48:10]）
    - Grader 正在改 A5。A2 的成績老師一直在檢查，會直接放出來。
    - 會把 cheat sheet 放上 Canvas：是她請 **Claude** 讀她的 notes 產生的，她「不太喜歡但內容都在」[01:44:07]–[01:46:04]。今天的 scribbles 也會放。
    - 正在找**去年的期末考**電子檔，在另一台電腦上、不在 Canvas，找到就分享 [01:46:04]。
    - 期末考：**週三，同一間教室，同樣 4:30**，學期最後一堂課 [01:46:04]–[01:47:04]。
    - 範圍：主要後半學期，前半會因為相關而涵蓋到。
    - Canvas 上是 120 分：考卷如果是 100 分，會換算成 120 [01:47:04]–[01:48:10]。

## 名詞解釋

- **ADT（abstract data type）**：只定義操作和行為，不定義怎麼做。Priority queue、stack、queue、dict 都是 ADT。
- **Priority queue**：取出時一定拿到 priority 最高（min-PQ 是最小）的元素。
- **Heap（binary heap）**：complete binary tree，min-heap 的每個節點 ≤ 它的 children。用 list 存：parent `(i-1)//2`，children `2i+1`、`2i+2`。
- **Bubble up / sift up**：新元素和 parent 比，比較小就交換，一路往上。
- **Bubble down / sift down**：和**較小的 child** 比，比較大就交換，一路往下。
- **Heapify / build heap**：從 `n//2 - 1` 往回對每個 index bubble down，O(n)。
- **SSSP（single source shortest path）**：從一個起點到所有節點的最短距離；Dijkstra 是一種解法（不能有負權重）。
- **parent（dict）**：traversal 時記錄「從誰第一次／最佳地走到這個節點」，用來回推路徑。
- **Hash function**：把 key 變成整數；要快、deterministic、well distributed。index = hash(key) mod m。
- **Collision**：兩個 key 算出同一個 index。
- **Chaining**：每個 slot 是一個 list（bucket），撞到的都放進去。
- **Open addressing / linear probing**：撞到就往下一格找空位（quadratic probing 換一種跳法）。
- **Load factor α**：n / m（元素數 / slot 數）。Open addressing 約 0.75、chaining 約 3 就 resize。
- **Resize / rehash**：容量加倍，所有 key 重新算位置。

## 老師強調的地方

- [00:11:00] 期末主要考後半學期（heaps、hash tables、graphs），前半會因為相關而涵蓋。
- [00:13:03]–[00:14:05] Priority queue 是 ADT，只講介面；heap 是具體實作。
- [00:17:10] PQ 介面的重點只有「永遠給你最重要的」，沒有時間保證。
- [00:20:00] Graph traversal 寫成程式時難在：要記拜訪過誰，也要記怎麼走到的。
- [00:29:10] Dijkstra 要「相信資料」，照表格挑下一個，不要被圖誤導。
- [00:31:08] 怎麼回推路徑是 Dijkstra 的 tricky 部分，一定要用某種方式記 parent。
- [00:37:11] **考試會要你做剛剛這種 Dijkstra 手算**，圖可能比 4 個點多一兩個，不會大太多。
- [00:38:14] Heap 在 Dijkstra 裡就是 priority queue，priority = 目前路徑長。
- [00:39:03] 也可以用 list 每次掃最小值，只是 runtime 不同。
- [00:44:04] Hash table 的 O(1) 來自 array 的 index 存取 + hash function。
- [00:46:11] 範例裡 key = value 只是為了簡單；實際上 value 跟著 key 走。
- [00:49:04] Hash function 一定要 deterministic，不然找不回存進去的東西。
- [00:51:02] 要 well distributed，才能減少 collision。
- [00:53:02] Collision 讓 chaining 的 list 變長，runtime 變差。
- [00:55:02] 用 mod 把 hash 值變成 index，hash function 不必知道 table 大小。
- [01:04:04] Open addressing 的 load factor 大約 0.75 就 resize；這只是經驗值，了解資料後可以調。
- [01:06:13] 原話「I will not put linear probing on the test」。
- [01:06:13] 每次 insert 後算 load factor，超過門檻就容量加倍、全部 rehash。
- [01:08:02] Chaining 的 load factor 大約 3。
- [01:10:05] Load factor = 元素數 / slot 數。
- [01:17:07] 考試題目可能直接給 list 形式的 heap，問是不是 min-heap。
- [01:20:05] 「Insert 1 into this heap. Show list after each swap.」——老師說考試看到這種題目她會先畫 tree。
- [01:24:01] Bubble down 要跟**較小的 child** 換。
- [01:25:05] 把 list 畫成 tree 比較不容易亂。
- [01:33:02] Heapify 的慣用做法：往回走、bubble down。
- [01:34:00] 從一半開始，因為一半的節點是 leaf。
- [01:38:00]–[01:39:01] Heapify 看起來是 O(n log n)，其實是 O(n)。
- [01:40:12] 級數推導不考（「This is not for the test」）。
- [01:46:04] 在找去年的期末考，找到就分享。
- [01:47:04] 週三同一間教室 4:30 考；100 分會換算成 120。

講義（cheat sheet）有、課堂沒講的重點：
- 期末會考三種題型：手動 trace、寫短函式、說出操作成本並給一句理由（講義 p1）。
- Trace 題要**寫出每個中間狀態**，部分分數在中間步驟（講義 p1）。
- 程式要用課堂風格：dict 和 list（node dict、heap list、graph dict of dicts）（講義 p1）。
- Graph trace 的慣例：除非題目另外說，**鄰居照字母順序**（講義 p1、p14）。
- BFS：加入 queue 時就標記 visited，不是取出時（講義 p10）。
- Dijkstra 用 heap 是 O((V + E) log V)，不能有負權重的理由和反例（講義 p11–p12）。
- A6 的 updatable PQ：entry、position dict（講義 p7）。
- Open addressing 刪除要用 tombstone，否則 search 會提早停（講義 p16）。
- p14–p17 有 15 題範例題附解答，heap 那幾題就是課堂上的 `[2,4,3,8,5,1]`、insert 1、remove min、heapify `[9,7,5,3,1,8]`。

## 和作業 / 考試的關聯

- **Final Exam：12/9（三）4:30 PM PST，同一間教室，實體紙筆** [01:47:04]。Canvas 的 Final Exam（New Quizzes）只代表時段。
- 配分：Canvas 120 分；考卷 100 分會換算 [01:47:04]–[01:48:10]。
- 最可能的題型（課堂示範 + 講義）：
  - Dijkstra 表格，5–6 個點，記得 parent 和回推路徑 [00:37:11]
  - 判斷 list 是不是 min-heap；insert 並寫出每次 swap 後的 list；remove min；heapify
  - Hash function 的性質、load factor 計算、chaining vs open addressing、resize 門檻
  - PQ（ADT）vs heap（資料結構）
- 不考：linear probing [01:06:13]、heapify O(n) 的級數推導 [01:40:12]。
- **A6**（updatable PQ）：截止已延到 12/11（見 2026-12-02 notes 和 `dsa/assignments.md`）；講義 p7 把 A6 的 position dict 列進複習範圍。
- A5 在改，A2 成績即將公布 [01:43:03]–[01:44:07]。
- 期末衝刺頁 `learn/dsa/modules/final-sprint.html` 和練習檔 `learn/dsa/exercises/` 已經把這堂的考點整合進去。

## 還要釐清的問題

- 去年的期末考：老師說找到會分享，考前看 Canvas／Piazza 有沒有出現 [01:46:04]。
- 板書 p1 的文字辨識出現「Final Tues」，但逐字稿明講週三考 [01:46:04]–[01:47:04]，依逐字稿為準（板書是手寫，辨識不可靠）。
- 講義 p1 留著一行「Open question: [final exam date, time and room]」，是 Claude 產生的模板殘留，不是老師要回答的問題。
- 講義說 graph trace 鄰居照字母順序，但 12/2 課堂 Dijkstra 是先把所有節點放進 heap（不是 lazy insertion）；考試用表格手算時兩者結果一樣，寫程式題要寫哪一版沒講。
- Open addressing 的 tombstone 只在講義 p16 出現，課堂沒提；linear probing 已說不考，tombstone 應該也不考，但不能完全確定。
