# DSA 課程地圖

> 教材正本：`dsa/lectures/<date>/`（notes.md、slides.txt、transcript.srt）、`dsa/hw/<aN>/`。
> 已涵蓋到：2026-12-02（Class 16）。12/7 Class 17（複習課）還沒有 notes.md。新講次＝`dsa/lectures/` 下日期比這個新、而且有 `notes.md` 的資料夾。
> 期中範圍：Class 1–10（到 AVL）；Class 11 前半的 heap 不考，後半是複習（[00:29:04]、[00:54:01]）。

| # | 模組 | 互動頁點子 | 課程來源 | 作業 |
|---|---|---|---|---|
| 1 | Array vs linked list | pointer 順序逐行追蹤（push bug） | Class 1（9/30）、Class 2（10/5） | A2 |
| 2 | Stack 實作、unittest | array stack／linked stack | Class 3（10/7） | A2、A3 |
| 3 | Dynamic array、amortized、Python list | resize 策略的複製次數 | Class 4（10/12）、Class 5（10/14） | A3 |
| 4 | Stack／queue ADT、deque | postfix 計算、two-stack queue | Class 5、Class 11 後半 | A3 |
| 5 | Tree、recursion、traversal | 五種走法逐步動畫（含 call stack、deque、stack） | Class 6（10/19）、Class 7（10/21） | A5 |
| 6 | BST（search、insert、delete、O(h)） | BST playground | Class 8（10/26） | A5 Part 1 |
| 7 | AVL（BF、rotation、四種 case、N(h)） | AVL playground，自動判斷 case | Class 9（10/28）、Class 10（11/2） | A5 |
| 8 | Big-O（定義、找 c 和 n₀、Θ／Ω） | c 滑桿找 n₀ | Class 9、Class 10 | — |
| 9 | Heap、priority queue、build heap、heapsort、`heapq` | heap tracer（每次 swap） | Class 11（11/4）前半、Class 12（11/16）、Class 13（11/18）前半 | A6 |
| 10 | Hash table（direct addressing、chaining、open addressing、load factor、resize） | hash tracer（probe 順序） | Class 13（11/18）後半、Class 14（11/23） | — |
| 11 | Graph（詞彙、matrix vs list、BFS、DFS、components、Dijkstra） | graph tracer（queue／stack／heap） | Class 15（11/30）、Class 16（12/2） | — |

模組 1–8 目前都濃縮在 `modules/midterm-sprint.html`（期中衝刺頁），模組 9–11 濃縮在 `modules/final-sprint.html`（期末衝刺頁），還沒有逐模組教。
期末範圍：整學期，偏重 heap、hash table、graph（12/2 [01:55:00]）；DAG／topological sort 不考（12/2 [01:16:00]）。
