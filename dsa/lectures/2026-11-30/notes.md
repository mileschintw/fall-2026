# DSA Class 15 — 2026-11-30（週一，Module 8 Graphs 1：graph 詞彙、adjacency matrix vs. adjacency list、dict of dicts 實作、BFS 開頭）

> 來源：transcript（Panopto 自動字幕 `transcript.srt`，845 cues，00:01:10–01:44:25，約 103 分鐘；session `34df1ed6-9179-4f96-9de8-b51300315f01`，標題「Graphs [Mon, Class 15]」）。slides：`EE590a_Class_2026-11-30_Mon_graphs_1_representations_and_BFS_student_copy.pdf`（7 頁，Canvas file 156855538，掛在 Module 8: Graphs；是老師的上課大綱＋程式＋答案，不是投影片）。這週一**改成線上上課**（老師提到天氣很差、強風、往西雅圖的交通很塞 [00:02:10]），週三照常線上，**下週一 12/7 回教室** [01:43:00]–[01:44:00]。老師在手寫板上畫圖（手寫辨識一直出問題、鏡頭一直斷），後半段現場寫 Python。
>
> 閱讀：Canvas Module 8 標的是「Reading: Chapter 7, Djikstra's Algorithm」→ Grokking Algorithms Ch 7（Dijkstra，週三才講）。今天的 graph 入門和 BFS 對應 Grokking **Ch 6 Breadth-first Search**（自行對照）。逐字稿是自動產生，專有名詞可能聽錯。
>
> 常見誤聽對照：Soto → SoDo；Y district / New district / NU District / U, District → U District；CTAG → SeaTac（推測，老師想加一個沒有邊的孤立點，又說「maybe I should put Bainbridge」）；Jemarie → Joan Marie（同學 Joan Marie Villalon Tubungbanua）；dick / dicks → dict；Of the dust / Dust → `dest`；breath → `graph`（推測）；HazEdge → `has_edge`；Valerie → Ballard；wait → weight；pass → path；sell → cell；Stove 1 / 「O ,」（字幕把括號吃掉）→ O(1)；Kota U District → go to U District；Peace? → `.keys()`（推測）；531 → 5:31（下課休息的時間點）；unidirectional → undirected（老師口誤）；Rudy → 同學 Rudy Garcia。

## 重點摘要

1. **為什麼 graph 放在最後**（[00:03:06]–[00:05:04]）
   - 這是本學期最後一個主題，只剩這週和下週。
   - graph 會用到前面幾乎所有東西：用 stack / queue 走訪、用 dict（hash table）儲存、Dijkstra 用 heap（講義 p1 補充：BFS 用 queue、DFS 用 stack 或 recursion、Dijkstra 用 A6 的 updatable priority queue）。
   - 本週規劃：今天講概念、詞彙、表示法、一點程式；週三講用 graph 解問題的方法和更多程式（講義 p1：週三是 DFS、connected components、Dijkstra；最後一堂課收尾 graph 並複習）。

2. **Graph 的例子：「stuff connected to stuff」**（[00:06:07]–[00:10:01]）
   - 社群網路：朋友是雙向，follow 是單向。學術網路（一起修課、合寫論文）。
   - 硬體 / 通訊網路；地圖（地點＋道路，邊可以代表距離或時間）；航班（機場＋航線，邊可帶價格、時間、距離）。
   - 講義另列：網頁與連結、課程先修關係（講義 p1）。
   - **本學期所有 tree（fault tree、BST、AVL）都是 graph**：tree = 沒有 cycle 的 connected graph [00:10:01]。

3. **課堂範例：7 個西雅圖社區**（[00:10:01]–[00:13:10]；講義 p1–p3）
   - 頂點：Ballard、Fremont、U District、Capitol Hill、Downtown、SoDo、West Seattle；V = 7、E = 9（講義 p2）。
   - 邊（加上週三才用的旅行時間，分鐘；講義 p3 的 matrix）：
     Ballard–Downtown 25、Ballard–Fremont 8、Capitol Hill–Downtown 9、Capitol Hill–U District 12、Downtown–Fremont 15、Downtown–SoDo 6、Downtown–West Seattle 20、Fremont–U District 10、SoDo–West Seattle 12。
   - Downtown 的鄰居：Ballard、Fremont、Capitol Hill、SoDo、West Seattle；West Seattle 只有 Downtown 和 SoDo [00:12:11]。

4. **詞彙**（[00:11:05]–[00:26:08]）
   - **vertex / node**：兩個詞通用 [00:11:05]。**edge**：兩個 node 之間的連線，意義看你建模的是什麼 [00:13:10]。
   - **neighbor / adjacent**：有一條 edge 相連。
   - **degree**：鄰居數。Downtown 5、Fremont 3、其他都是 2 [00:13:10]–[00:14:01]。講義 p2 補充：所有 degree 加起來 = 18 = 2 × 9，因為每條 edge 有兩端，永遠成立。
   - degree 高低反映 graph 有多「忙」；edge 相對 node 越多，演算法通常越慢 [00:15:00]。
   - **path**：用 edge 串起來的一串 node，例：Ballard → Downtown → SoDo → West Seattle [00:16:07]。講義 p2：path 長度 = edge 數。
   - **cycle**：回到起點的 path，課堂例 Ballard → Downtown → Fremont → Ballard [00:17:01]（講義 p2 用 Downtown → SoDo → West Seattle → Downtown）。
   - **connected**：任兩個 node 之間都有 path。加一個沒有任何 edge 的新 node（老師說 SeaTac / Bainbridge）就變成 **disconnected**，graph 分成多個 **connected component** [00:18:03]–[00:19:03]。
   - **directed vs. undirected edge**：單向（follow）vs. 雙向（朋友）[00:20:07]–[00:21:02]。
   - **weighted vs. unweighted**：weight 可以是時間、英里、公里、價格；也可以不在乎 weight，只在乎有沒有關係 [00:21:02]–[00:22:08]。
   - **sparse vs. dense**：sparse 是 |E| 接近 |V|；dense 是 |E| 接近 |V|²（老師一開始寫錯，[00:25:05] 更正成 |V|²）。越 dense 計算越重 [00:25:05]。講義 p2：真實世界大多是 sparse，一個路口大概只接 3–4 條路。
   - **G = (V, E)**：graph 是一對集合，V 是 vertex 集合、E 是 edge 集合；|E| 表示 edge 數 [00:23:01]–[00:24:14]。

5. **Adjacency matrix**（[00:30:01]–[00:44:07]；講義 p2–p3）
   - V × V 的表，row 和 column 都是 node，cell 表示兩點之間有沒有 edge。Python 裡就是 list of lists / list of arrays [00:33:04]。
   - cell 可以放 true/false（只表示有沒有 edge）[00:34:10]，或放 weight、沒有 edge 就空著 [00:35:05]–[00:36:04]。
   - undirected graph 的 matrix 是**對稱**的（Ballard→Downtown 25，Downtown→Ballard 也是 25）[00:38:02]–[00:39:10]。
   - 若邊代表行車時間，兩個方向可能不同（例：進城 25、出城 20），這時就是 directed，matrix 不對稱 [00:40:07]。
   - 對角線 = self-loop（Ballard→Ballard）：通常忽略，空著或填 0；有沒有意義看 graph 代表什麼 [00:41:00]–[00:42:06]。
   - **空間永遠是 O(|V|²)**，跟 edge 數無關，沒 edge 的 cell 也佔位置 [00:43:02]–[00:44:07]、[00:55:01]–[00:56:05]。講義 p3：7 個點要 49 格，只用 18 格。
   - 老師的定位：概念簡單、實務上 clunky、不太用，本課只帶過；需要時你自己會做 [00:30:01]–[00:31:09]。

6. **Adjacency list**（[00:44:07]–[00:58:11]）
   - 延伸 tree node 的想法：tree node 是 data＋left＋right（因為 binary tree 只有兩個 child），graph node 的鄰居數不固定，所以每個 node 存一個**鄰居清單** [00:45:15]–[00:46:05]（回答 Rudy 的問題 [00:27:00]–[00:28:12]）。
   - 外層可以是 node 的 list，也可以是 dict（key = node 名稱、value = 鄰居）；做法不只一種 [00:57:00]–[00:58:11]。
   - 空間：每個 node 一份＋每條 edge 一份 → **O(|V| + |E|)**；edge 越多用越多空間 [00:51:04]、[00:54:04]–[00:55:01]（逐字稿在 [00:51:04] 聽成「size of E plus size of E」，從老師的解釋和講義 p3 看應是 |V| + |E|）。

7. **現場寫 Python：dict of dicts**（[01:00:07]–[01:16:00]；講義 p3 的程式碼）
   - `create_graph()` 回傳 `{}`；`add_vertex(graph, v)`：`v` 不在 graph 才放進一個空 dict [01:02:00]–[01:03:06]。
   - `add_edge(graph, src, dest, weight=1, directed=False)`：先對兩端各呼叫 `add_vertex`（它可以重複呼叫、很安全）[01:04:03]，再 `graph[src][dest] = weight` [01:05:05]。
   - 第一版沒處理 `directed`，加 Ballard–Fremont、Ballard–Downtown、Fremont–Downtown 後印出來，Downtown 沒有任何出邊；畫回圖才看出變成單向 [01:07:02]–[01:13:04]。
   - 修正：`if not directed: graph[dest][src] = weight` [01:15:01]，之後三個點互相都有邊 [01:15:01]–[01:16:00]。
   - 老師要求能**從 dict 表示法畫回圖** [01:08:07]。
   - 慣例：`u`, `v` 代表 source / destination，寫 `src`, `dest` 也可以，比較清楚 [01:01:02]。

8. **has_edge 與 neighbors 的 runtime**（[01:18:03]–[01:35:04]）
   - 第一版 `return graph[src][dest]`：有邊時回傳 `1`（是 weight，不是 True）[01:22:01]、[01:24:02]–[01:25:04]；問 Ballard–U District（沒邊）時丟 `KeyError` [01:23:00]、[01:28:00]。
   - Rudy 提議用 if/else 包成 True/False，但沒邊時一樣會 `KeyError`，因為 Ballard 的內層 dict 根本沒有 U District 這個 key [01:27:08]–[01:28:00]。
   - 最終版：`src not in graph` → False（老師說嚴謹一點應該 raise error）；`dest not in graph[src]` → False；否則 True [01:29:11]–[01:30:05]。
   - runtime：兩次 dict 查詢都是 O(1)（hash 一次就直接到 bucket），所以 `has_edge` 是 **O(1)** [01:30:05]–[01:32:05]。
   - `neighbors(graph, node)`：取 `graph[node]`（的 keys），取 node 是 O(1)，列出鄰居是 **O(degree)** [01:32:05]–[01:35:04]。
   - 講義 p3 的比較表：

     | | adjacency matrix | adjacency list（dict of dicts） |
     |---|---|---|
     | 空間 | O(V²) | O(V + E) |
     | u–v 有沒有邊 | O(1) | O(1) 平均 |
     | 列出 u 的鄰居 | O(V)（掃整個 row） | O(degree(u)) |
     | 加一條邊 | O(1) | O(1) 平均 |

     例：一百萬個路口、每個約 3 條路，matrix 要 10¹² 格，list 只存約 4 百萬個東西（講義 p3）。

9. **BFS（只講到一半，週三在程式裡收尾）**（[01:36:07]–[01:43:00]）
   - 目標：從 Ballard 找到 West Seattle 的路。之前在 tree 上做過 BFS [01:38:02]。
   - 手動走：Ballard 一步可到 Fremont、Downtown（都不是 West Seattle）；再一步，從 Fremont 到 U District，從 Downtown 到 Capitol Hill、SoDo、West Seattle，找到了 [01:38:02]–[01:40:02]。
   - 跟 tree 的 BFS 一樣用 queue 記錄下一個要看的 node [01:40:02]–[01:41:04]。
   - 老師邊講邊修正：看到目的地時應該直接回報，不用再把它放進 queue [01:42:06]；已經 visited 的 node（例如 Ballard）不用再回去 [01:42:06]。
   - 時間不夠，老師說週三把 BFS 寫成程式，並講兩點之間的 shortest path（Dijkstra）[01:42:06]–[01:43:00]。
   - 講義 p4–p6 有完整版本（課堂沒講到，見下面「講義才有的內容」）。

10. **講義才有、課堂沒講到的內容**（講義 p4–p7）
    - BFS 的兩個工具：**queue**（FIFO，照發現順序處理）和 **visited set**（程式裡是 `hops` dict），沒有 visited 會在 cycle 裡無限循環（講義 p4）。
    - 從 Ballard 出發的完整 trace（鄰居照字母序）：visit 順序 Ballard、Downtown、Fremont、Capitol Hill、SoDo、West Seattle、U District；hops：Ballard 0；Downtown、Fremont 1；其他全部 2。U District 雖然是 2 hops 卻最後才 visit，因為它是從排在 Downtown 後面的 Fremont 發現的（講義 p4–p5）。
    - 程式：`deque` + `hops` + `parent` + `order`，`for v in sorted(graph[u])`，`if v not in hops` 才記 hops、parent 並 enqueue（講義 p5–p6）。
    - 用 `deque.popleft()` 而不是 `list.pop(0)`：後者 O(n)，跟 A2 queue 同樣道理（講義 p6）。
    - **在 enqueue 時就標記 visited，不是 dequeue 時**，否則同一個 node 會被加好幾次（講義 p6）。
    - `path_to(parent, target)`：沿 `parent` 倒著走回起點再反轉；Ballard → West Seattle = `['Ballard', 'Downtown', 'West Seattle']`（講義 p6）。
    - 成本：每個 node 進 queue 一次 O(V)、每條 edge 從兩端各看一次 O(E)，合計 **O(V + E)**；用 matrix 的話列鄰居每次 O(V)，BFS 變 O(V²)（講義 p6）。
    - **BFS 找的是 edge 最少，不是時間最短**：Ballard → Downtown → West Seattle 是 2 條路、25 + 20 = 45 分鐘；週三會找到一條 4 條路、41 分鐘的路線（講義 p6；推算是 Ballard → Fremont → Downtown → SoDo → West Seattle = 8 + 15 + 6 + 12 = 41）。
    - 練習題（directed graph，兩人一組，考試形式；圖在 PDF 裡，文字版看不到）：(1) 從 A 做 BFS，寫 visit 順序和 hops；(2) 用 parent 寫 A 到 G 的 path；(3) 從 E 做 BFS，哪些到得了、哪些到不了、為什麼。答案：A 出發順序 A, B, C, D, E, F, G，hops A0 / B,C 1 / D,E 2 / F 3 / G 4，path A, B, D, F, G；E 出發順序 E, F, G, C, D（hops 0–4），A、B 到不了，因為 directed graph 裡能從 A 到 E 不代表能回去（講義 p6–p7）。

## 名詞解釋

| 名詞 | 意思 |
|---|---|
| graph, G = (V, E) | 由 vertex 集合 V 和 edge 集合 E 組成的結構 |
| vertex / node | graph 裡的點（課堂例：一個社區） |
| edge | 連接兩個 vertex 的線（課堂例：一條路） |
| adjacent / neighbor | 兩個 vertex 之間有 edge |
| degree | 一個 vertex 的鄰居數；所有 degree 加總 = 2E（undirected） |
| path | 用 edge 連起來的一串 vertex；長度 = edge 數 |
| cycle | 起點等於終點的 path |
| connected / disconnected | 任兩點之間都有 path / 至少有一點到不了 |
| connected component | disconnected graph 裡彼此相連的一塊 |
| directed / undirected | edge 單向（follow、先修、網頁連結）/ 雙向（朋友、道路） |
| weighted / unweighted | edge 帶數值（時間、距離、價格）/ 只表示有沒有關係 |
| sparse / dense | E 接近 V / E 接近 V² |
| self-loop | 從一個 node 連回自己的 edge，matrix 的對角線 |
| adjacency matrix | V × V 的表，cell 放 true/false 或 weight；空間 O(V²) |
| adjacency list | 每個 node 存自己的鄰居；Python 用 dict of dicts（`{u: {v: weight}}`）；空間 O(V + E) |
| BFS（breadth-first search） | 用 queue 一層一層往外擴（像石頭丟進水裡的漣漪），找到 edge 數最少的 path |
| BFS tree / `parent` | 每個 node 第一次被發現時走的那條 edge；沿 `parent` 倒推可得 path |
| tree（graph 觀點） | 沒有 cycle 的 connected graph |

## 老師強調的地方（附逐字稿時間戳 [hh:mm:ss]）

- **Graph 會是 final 的重要主題，偏概念、不偏實作**，但還是會講實作 [00:04:13]。
- graph 收尾放在最後，是因為它把整季的資料結構（stack、queue、dict、array、heap）串在一起 [00:04:13]–[00:05:04]。
- 所有 tree 都是 graph，tree 是沒有 cycle 的 connected graph [00:09:03]–[00:10:01]、[00:17:01]。
- 實務上**最難的是把真實問題變成 graph 表示法**（選什麼當 node、什麼當 edge，不要太 sparse 也不要太 dense），但這不在本課範圍；本課要求的是：懂術語、懂演算法、給你一個 graph 會走訪、會找 path [00:25:05]–[00:27:00]。
- 不教 discrete math / set theory，graph 只有一週 [00:29:04]。
- adjacency matrix 概念簡單、實務 clunky，只帶過；本課的 graph 程式都用 adjacency list [00:30:01]–[00:31:09]、[00:44:07]。
- matrix 的空間永遠是 |V|²，跟 edge 數無關；list 會隨 edge 數變大 [00:43:02]–[00:44:07]、[00:55:01]–[00:56:05]。
- 要能從 dict 表示法畫回 graph 圖 [01:08:07]。
- **「has_edge 回傳 1 是什麼意思、為什麼 KeyError、runtime 是多少」這類問題，老師說預期可以出在 final** [01:24:02]；答案：1 是 weight [01:24:02]，KeyError 是內層 dict 沒有那個 key [01:28:00]，用 `in` 檢查後是 O(1)，理由是上週的 hash table [01:30:05]–[01:32:05]。
- 列出鄰居的成本是 O(degree)，這就是 degree 重要的地方 [01:35:04]。
- BFS 時看到目的地就該回報，已 visited 的不要再回去 [01:42:06]。
- 週三（12/2）照常線上，**下週一（12/7）回教室上課** [01:43:00]–[01:44:00]。

## 和作業 / 考試的關聯

- **A6 Heaps**：**12/6（日）11:59 PM PST** 截止（`dsa/assignments.md`；講義 p1 開頭也寫「A6 due Sunday, December 6」，課堂上沒提）。週三的 Dijkstra 會用到 A6 做的 updatable priority queue（講義 p1）。
- **Final Exam**：**12/9（三）4:30 PM PST，實體紙筆，在教室**（`dsa/assignments.md`）。
  - graph 會是重要主題，偏概念 [00:04:13]。
  - 講義 p1：final 會要求在紙上 **trace** 這些演算法，所以每堂課最後都有兩人一組的練習 trace；trace 時鄰居照**字母序**，大家答案才會一樣。
  - 要會的：詞彙（degree、path、cycle、connected、directed、weighted、sparse/dense）；matrix vs. list 的空間與操作成本（上面的表）；dict of dicts 的 `has_edge` / `neighbors` 以及 KeyError 陷阱 [01:24:02]；BFS 的 queue + visited、visit 順序、hops、`parent` 倒推 path、O(V + E)。
- 本週沒有 graph 的作業；A6 是最後一個 assignment（`dsa/assignments.md` 只列到 A6）。

## 還要釐清的問題

1. **BFS 何時標記 visited**：老師在手寫板上的 queue 會把 Ballard、Fremont 這些已經看過的點再放進去，最後才說「已經 visited 就不回去」[01:41:04]–[01:42:06]；講義 p6 明確寫要在 **enqueue 時**標記。考試 trace 以講義為準？週三寫程式時確認。
2. **BFS 找到目的地就停 vs. 走完整個 graph**：老師說看到目的地就該回報 [01:42:06]；講義的 `bfs()` 會走完全部並回傳 `order, hops, parent`。考題問的是哪一種？
3. **Adjacency list 空間**：[00:51:04] 字幕是「size of E plus size of E」，依解釋應是 O(|V| + |E|)，和講義 p3 一致；可對照錄影確認。
4. **matrix 對角線填 0 的意義**：老師先說可以填 0 表示距離 0，接著又說「0 通常表示沒有 edge」[00:41:00]–[00:42:06]；講義 p3 則是沒 edge 就留空。weighted matrix 裡 0 要怎麼解讀，考試前確認。
5. **has_edge 查不存在的 source**：老師先 return False，說嚴謹版應該 raise error [01:30:05]；考試若問會希望哪一種？
6. 講義 p6–p7 的 directed graph 練習題的**圖**在 PDF 裡，文字版看不到；要開 PDF 才能自己 trace（答案已抄在上面第 10 點）。
7. 講義 p3 寫「Monday's hash tables are why this is fast」，但 hash table 是上週（11/23）講的，這是講義沿用的文字，不影響內容。
8. 講義 p1 說週三講 DFS、connected components、Dijkstra，最後一堂（12/7）收尾 graph 並複習；老師今天只說週三講完 BFS 的程式和 shortest path [01:42:06]–[01:43:00]，DFS 會不會講到、會不會考，週三確認。
