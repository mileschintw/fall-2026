# 動手練習

每個檔案 `NN-slug.py` 都能單獨用 `python NN-slug.py` 執行，檔頭註解寫要改哪裡、預期看到什麼。

## 期末練習（12/8 做，12/9 期末考用）

| 檔案 | 內容 | 程式題 | 紙上題 | 解釋題 |
|---|---|---|---|---|
| `01-heap.py` | bubble_up / bubble_down / insert / remove_min / build_heap / is_min_heap / top_k | 13 項測試（含 off-by-one、單一元素、只有 left child） | P1–P6：cheat sheet Q1–Q5 的 trace、成本 | 4 |
| `02-hash.py` | chaining 的 put / get / contains / delete / resize、load factor | 8 項 | H1–H7：bucket 分布、α、resize、門檻、成本 | 5 |
| `03-graph.py` | add_edge / has_edge / neighbors / bfs / path_to / dfs（遞迴、stack）/ count_components / dijkstra | 9 項 | G1–G11：BFS queue、DFS 順序、Dijkstra 表格、資料結構、成本、KeyError 題 | 5 |
| `04-pq.py` | A6 的 position dict：_swap / _sift_up / _sift_down / insert / remove_min / change_priority | 7 項（含隨機 3000 步檢查 position） | Q1–Q4 | 4 |

- 做法：先在紙上寫，再打進檔案跑。全部 ✓ 才算可以上考場。
- 紙上題要手 trace，不要跑程式算。答錯時測試會印出正確答案。
- 解釋題寫在 `EXPLAIN` 字串裡，跟 Claude 說「改 01」（或 02、03、04）就會批改。
- 建議順序：01 → 03 → 02 → 04（04 先做紙上題和解釋題，程式有時間再寫）。
- 想重來：`git checkout learn/dsa/exercises/01-heap.py`
- 參考解答沒有放在 repo 裡；程式可以對照衝刺頁的「必背 code」。測試在 12/8 用參考解答驗證過全部通過，也確認抓得到 `< len - 1` 和 swap 漏更新 position 這兩個 bug。
