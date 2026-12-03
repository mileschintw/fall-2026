# DSA Class 16 — 2026-12-02（週三，Module 8 Graphs 2：BFS 實作與 parent 回推路徑、DFS、connected components / DAG / topological sort、Dijkstra）

> 來源：transcript（Panopto 自動字幕 `transcript.srt`，908 cues，00:04:35–01:55:46，約 111 分鐘；session `f3e364bc-582a-4668-8ce8-b515003371b0`，標題「Graphs, Djikstra [Wed, Class 16]」）。slides：**講義尚未發布**（12/3 10:10 AM PT 查 Canvas Module 8 只有週一的 `EE590a_Class_2026-11-30_Mon_graphs_1_representations_and_BFS_student_copy.pdf`，沒有這堂的檔案），本篇只根據逐字稿。週三照常線上上課；老師在手寫板畫圖，中段現場寫 Python，畫面分享中途斷過一次 [01:23:01]。
>
> 閱讀：Canvas Module 8 標「Reading: Chapter 7, Djikstra's Algorithm」→ Grokking Algorithms **Ch 7 Dijkstra's algorithm**；前半段 BFS 對應 **Ch 6 Breadth-first Search**（自行對照）。逐字稿是自動產生，專有名詞可能聽錯。
>
> 常見誤聽對照：Soto / SOTO → SoDo；New district / you district → U District；Chapel Hill / Cap Hill → Capitol Hill；Val / Ballad → Ballard；cue / Q → queue；breath-first → breadth-first；Tubble is not callable → `'tuple' object is not callable`；Poles Bowl / Polesbo → Poulsbo；Bain Bridge → Bainbridge；graft / Raph → graph；DAG, a DAG → DAG；Djikstra（Canvas 拼錯）→ Dijkstra；8:15 → 8 + 15（兩條邊的權重，不是時間）；craft → graph；「It starts with an 8」→ starts with an **h**（heap）；mid… at the final exam → final exam。

## 重點摘要

1. **BFS 手動走一遍**（[00:04:35]–[00:16:05]）
   - 同一張西雅圖地圖：Ballard、Fremont、Downtown、U District、Capitol Hill、SoDo、West Seattle。從 Ballard 出發。
   - 用 **queue** 存「還沒拜訪」的節點；拜訪一個節點 = 把它的鄰居照字母順序放進 queue。
   - 這次的寫法是「先放進去、取出時再檢查」：同一個節點可以在 queue 裡出現好幾次（Fremont 出現兩次、Ballard 被放回去），取出時看到已經拜訪過（橘色星號）就忽略。
   - 拜訪順序：Ballard → Downtown → Fremont → Capitol Hill → SoDo → West Seattle → U District。
   - 另一種寫法：放進 queue 之前先檢查有沒有拜訪過。老師說兩種都可以，**要一致** [00:16:05]。
2. **Graph 比 tree 多出來的 bookkeeping**（[00:16:05]–[00:18:06]）
   - Tree 沒有 cycle，不用記錄拜訪過誰；graph 有 cycle，**一定要記錄已拜訪的節點**，否則會在 cycle 裡繞不出來。
   - 記法不限：節點上的屬性、另外一個 list / set 都可以。
3. **BFS 程式**（[00:19:01]–[00:31:01]）
   - Graph 是 dict of dicts（接續週一的 `Graph`）。補齊所有邊：Ballard–Fremont、Ballard–Downtown、Fremont–Downtown、Fremont–U District、U District–Capitol Hill、Downtown–Capitol Hill、Downtown–SoDo、Downtown–West Seattle（逐字稿沒唸到 SoDo–West Seattle，但後面 Dijkstra 用到這條邊）。
   - Queue 用 `collections.deque`，`popleft()` 取出最前面。
   - `already_visited` 用 list：同時記錄「拜訪過」和「拜訪順序」。鄰居用 `sorted(...)` 讓順序固定。
   - 結果和手動版一樣：Ballard, Downtown, Fremont, Capitol Hill, SoDo, West Seattle, U District。
4. **用 `parent` dict 回推路徑**（[00:32:07]–[00:43:00]、[01:05:29]–[01:09:04]）
   - BFS 走完只知道順序，不知道「從 Ballard 怎麼走到 SoDo」。加一個 `parent = {start: None}`，記錄每個節點是從誰那裡被發現的，再寫 helper 從終點一路查 parent 回到起點。
   - 課堂上第一次跑出 **無窮迴圈**。老師下課時修好：問題在節點會被重複放進 queue，每放一次就覆寫一次 parent，parent 鏈最後繞成 cycle。
   - 修法：**節點只能進 queue 一次**（放進去之前檢查是否已看過），parent 只在第一次發現時設定。
   - Ballard → West Seattle 的 BFS 路徑：West Seattle 的 parent 是 Downtown，Downtown 的 parent 是 Ballard。
5. **DFS**（[00:43:00]–[00:53:00]）
   - 和 tree 一樣，BFS 和 DFS 只差在存「待拜訪」的資料結構：DFS 用 **stack**，Python 就是 list 的 `append` / `pop()`。程式其他部分完全不變。
   - 第一次的結果：Ballard, Fremont, U District, Capitol Hill, Downtown, West Seattle, SoDo。
   - 鄰居照字母排序後推進 stack，取出順序會**反過來**，所以想照字母順序拜訪就要 `sorted(..., reverse=True)`。改完後：Ballard, Downtown, Capitol Hill, U District, Fremont, SoDo, West Seattle。
   - 改完那次的前半段（Ballard → Downtown → Capitol Hill → U District → Fremont）剛好繞出一個 cycle。
6. **Graph 的常見問題**（[01:09:04]–[01:20:03]，老師說這段只是介紹名詞，**不會考**）
   - **Reachability**：能不能從 A 走到 B（BFS 就能回答）。
   - **Connected components**：在地圖上加 Bainbridge–Poulsbo、Victoria，假設邊代表道路、沒有路連到西雅圖（只有渡輪），就分成好幾個 component；同一個 component 內互相走得到，跨 component 走不到。DFS 可以用來找出 component。
   - **找 cycle**：DFS 也能找 cycle。
   - **DAG（directed acyclic graph）** 與 **topological sort**：沒有 cycle 的有向圖可以把節點排成一列，讓所有箭頭都朝同一個方向，例如課程先修關係或資料處理的相依順序。這種排法通常不只一種。如果代表限制條件的圖裡出現 cycle，代表限制本身互相矛盾、不可能達成。
7. **Dijkstra：Single Source Shortest Path（SSSP）**（[01:20:03]–[01:44:02]）
   - BFS 只保證**邊數最少**，不管權重。加上權重後：BFS 給的 Ballard → Downtown → West Seattle 是 25 + 20 = **45**，但 Ballard → Fremont → Downtown → SoDo → West Seattle 是 8 + 15 + 6 + 12 = **41**，更短。
   - 權重（老師說像是分鐘數，圖沒按比例畫）：Ballard–Fremont 8、Ballard–Downtown 25、Fremont–Downtown 15、Fremont–U District 10、U District–Capitol Hill 12、Downtown–Capitol Hill 9、Downtown–SoDo 6、Downtown–West Seattle 20、SoDo–West Seattle 12。
   - 演算法：表格記錄「從起點出發目前已知的最短時間」，起點 0、其他 ∞。重複執行：選**還沒完成、目前時間最小**的節點，對每個鄰居算 `time[u] + w(u, v)`，比原本小就更新，然後把 u 標成完成。
   - 走一遍（括號是更新）：
     | 步驟 | 完成的節點 | 更新 |
     |---|---|---|
     | 1 | Ballard (0) | Fremont ∞→8、Downtown ∞→25 |
     | 2 | Fremont (8) | Downtown 25→23、U District ∞→18 |
     | 3 | U District (18) | Capitol Hill ∞→30 |
     | 4 | Downtown (23) | Capitol Hill 32 不比 30 好、SoDo ∞→29、West Seattle ∞→43 |
     | 5 | SoDo (29) | West Seattle 43→41 |
     | 6 | Capitol Hill (30) | 無 |
     | 7 | West Seattle (41) | 無 |
   - 最終表：Ballard 0、Fremont 8、U District 18、Downtown 23、SoDo 29、Capitol Hill 30、West Seattle 41。這張表給出從單一起點到**每一個**節點的最短時間；要知道實際路徑，一樣要記 parent 再回推。
8. **三個演算法是同一個骨架**（[01:45:25]–[01:51:02]）
   - 取出一個節點 → 拜訪 → 把鄰居放進資料結構 → 重複到資料結構空了。
   - DFS 用 **stack**，BFS 用 **queue**，Dijkstra 用 **heap（priority queue）**：每次取出目前時間最小的節點。老師覺得這點「pretty magical」。
   - 課堂上沒時間寫 Dijkstra 的程式，老師說程式碼會放在 notes 裡。

## 名詞解釋

- **BFS（breadth-first search）**：用 queue，一層一層往外走。在無權重的圖裡，找到的是邊數最少的路徑。
- **DFS（depth-first search）**：用 stack（或遞迴），一路走到底再退回來。可以用來找 connected components 和 cycle。
- **visited set / `already_visited`**：記錄拜訪過的節點，避免在 cycle 裡繞不出來。Graph traversal 一定要有，tree traversal 不需要。
- **`parent` dict**：記錄每個節點是被哪個節點發現的；從終點沿 parent 往回走就得到路徑（要再反轉成起點到終點）。
- **`collections.deque`**：Python 的 double-ended queue；`append` 放到尾端、`popleft` 從前端取出，兩者都是 O(1)。
- **Reachability**：判斷能不能從某個節點走到另一個節點。
- **Connected component**：一組互相走得到的節點，和其他 component 之間沒有邊。
- **DAG（directed acyclic graph）**：所有邊都有方向而且沒有 cycle 的圖。
- **Topological sort**：把 DAG 的節點排成一列，所有邊都從前面指向後面。代表先修或相依順序，通常有多種合法排法。
- **SSSP（single source shortest path）**：從一個固定起點，求到圖上每個節點的最短路徑。
- **Dijkstra's algorithm**：解 SSSP。每次挑目前距離最小、還沒完成的節點，用它「放鬆」（relax）鄰居的距離。用 heap 挑最小值。（補充，課堂沒講：邊的權重必須**非負**，有負權重要改用 Bellman-Ford。）
- **Heap / priority queue**：能快速取出最小值的資料結構（Module 7 學過）；在 Dijkstra 裡負責決定下一個拜訪誰。

## 老師強調的地方

- **Graph 一定要記錄拜訪過的節點**，因為有 cycle；老師說早期覺得這件事很多餘，但沒有其他辦法 [00:16:05]–[00:18:06]。
- 放進 queue 前檢查或取出後檢查都可以，重點是**一致** [00:16:05]。不過要記 parent 時，節點只能進 queue 一次，否則 parent 會被覆寫，回推時陷入無窮迴圈 [01:06:01]。
- Graph traversal 比 tree traversal 複雜的地方就是多出來的 bookkeeping：visited、parent [01:08:00]–[01:09:04]。
- BFS / DFS 只差資料結構；DFS 推 stack 時要反向排序，才會照字母順序拜訪 [00:50:05]–[00:52:02]。
- DAG、topological sort 這段「not anything that will be on the test」[01:16:00]。
- BFS 只看**邊數**，Dijkstra 看**權重**；Ballard → West Seattle 的例子：BFS 給 45，實際最短 41 [01:24:02]–[01:27:00]。
- Dijkstra、BFS、DFS 是同一個演算法，只換了控制拜訪順序的資料結構：heap / queue / stack [01:49:00]–[01:51:02]。
- **考試**：期末考可能會有 Dijkstra 的題目；要能分辨各種 graph 演算法用的是 stack、queue 還是 heap；要能**手動在一張小圖上跑 Dijkstra**，不會像課堂上這張這麼大 [01:51:02]–[01:52:04]。

## 和作業 / 考試的關聯

- **A7 取消、A6 延期**：下課前老師問大家的負擔，當場決定**不出 A7**，**A6 延到學期最後一天，下週五 12/11** [01:53:05]–[01:54:06]。已記在 `dsa/assignments.md`（12/3 晨報從 Piazza @90 確認）。Canvas 上的 A6 `due_at` 還是 12/6 11:59 PM PST，截止時間以 Piazza @90 為準。
- **Final Exam：12/9（三）4:30 PM PST，實體、在教室考**。老師提醒平常週三線上，但那天**一定要到教室** [01:54:06]。範圍是整個學期，**偏重後半段**（heaps、hashtables、graphs）[01:55:00]。
- **12/7（一）最後一堂**：回教室上課。內容是 graph 收尾（老師覺得 graph 的 runtime 講得不夠，會補）加期末總複習；老師要大家帶問題來 [01:54:06]–[01:55:00]。
- 準備方向：手動跑 BFS / DFS（含 visited、拜訪順序）和小圖上的 Dijkstra 表格；記住三種演算法各用 queue / stack / heap。

## 還要釐清的問題

- 課堂上的 Dijkstra 是先把**所有節點**放進 heap，再隨距離更新 [01:47:00]–[01:49:00]。Python 的 `heapq` 沒有 decrease-key，常見寫法是 lazy insertion（重複 push，pop 出已完成的就跳過）。等老師放出 notes 後，確認他用哪一種。
- Graph 演算法的 runtime（BFS / DFS O(V + E)、Dijkstra 用 binary heap O((V + E) log V)）課堂上沒講，老師說 12/7 會補；確認考試要考到多細。
- 這堂的講義或程式碼（含修好的 BFS parent 版本和 Dijkstra 程式）還沒掛到 Canvas，發布後補 `slides.txt`。
- 逐字稿沒唸到建圖時加 SoDo–West Seattle（12）這條邊，但 Dijkstra 有用到；週一建的圖可能本來就有，看到程式碼後再確認。
- 期末考的題型（選擇、手算、寫程式？）和能不能帶小抄，12/7 複習時問。
