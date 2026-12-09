# GPU Lecture 10 — 2026-12-08（FlashAttention 與 Mamba：parallel reduction、scan、monoid operator）

> 來源：transcript（Teams 自動逐字稿 `transcript.vtt`，1797 cues，約 00:00:05–02:36:05，約 2 小時 36 分；錄影檔 `Weekly Live Lecture-20261208_183034-Meeting Recording.mp4`，錄影 18:30 開始，SHA-256 已比對）、slides（`L10_FlashAttention_Mamba_v3.pdf`，Canvas file 157308252，42 頁，文字在 `slides.txt`）。閱讀章節：Reading Set #6 = PMPP 4th ed. Ch10 Reduction、Ch11 Prefix sum (scan)（Canvas「Weekly Reading Sets」頁面原文寫明「useful for understanding FlashAttention and Mamba selective scan algorithms (L10)」；講義 p42 也列 Ch10–11）。逐字稿是自動產生，專有名詞可能聽錯。
>
> 常見誤聽對照：Tree Dow → Tri Dao；who and Dow → Gu and Dao（Albert Gu、Tri Dao）；Hill of Steel / Hill Steel → Hillis–Steele；Koji Stone → Kogge–Stone；Blowlock / Block → Blelloch；Brent \*\*\*\* → Brent–Kung（逐字稿把 Kung 遮掉了）；gem → GEMM；into row / into call → im2row / im2col；Momba / Mama → Mamba；communicative → commutative；asymptonic → asymptotic；Pragline roles → `#pragma unroll`；non-matmol → non-matmul；massed → masked；states-based / stage-based model → state space model；daive → naive；bluff → BLUF（bottom line up front）；Lun → lane；Sukran → （聽不清，應該是 scan）；Schnee → （聽不清）。

這是 **本學期最後一堂課**。老師人在 San Diego 出差、在飯店連線，說會講短一點（[00:01:02]）。實際：[00:04]–[00:11] 專題發表與報告說明；[00:11]–[01:31] reduction／scan 基礎；[01:31]–[01:42] 休息（沒有 pop quiz）；[01:42]–[02:18] FlashAttention（[02:12]–[02:18] 在 VS Code 走過 `flash_fwd_teaching`）；[02:18]–[02:34] Mamba（快速帶過，selective scan 的程式碼沒講）；[02:35] 結束。

## 重點摘要

1. **全課主軸（講義 p6）**：FlashAttention 和 Mamba 是「同樣四個決定做了兩次」：
   1. **Fuse 讓資料留在晶片上**：大的中間矩陣不寫回 HBM（FA 的 P、Mamba 的 h）。
   2. **找出 associative operator**：看起來是 sequential 的依賴，換對 operator 就變成 reduction 或 scan。Softmax 背後是 commutative operator（m, ℓ, O），linear recurrence 背後是 non-commutative operator（a, b）。
   3. **選對 parallel 軸**：FA-2 一個 block 負責一個 Q tile；Mamba 一個 block 負責一個 (sequence, channel)。
   4. **Backward 重算**：只存 O(N) 的統計量（FA 存 L = m + log ℓ；Mamba 什麼都不存，重跑 scan），不存 O(N²) 或 O(LDN) 的中間值。
   老師說兩個演算法 90% 以上的 FLOPs 都是 matmul，但真正讓它們能平行化的是 reduction 和 scan（[00:14:05]）。

2. **Reduction 與 scan 的定義**（p7）：reduction 是 n 個值變成 1 個；inclusive scan 是 running total；exclusive scan 從 identity 開始，等於 inclusive 往右移一格。用 π 的前 8 位 `3 1 4 1 5 9 2 6`：inclusive `3 4 8 9 14 23 25 31`，exclusive `0 3 4 8 9 14 23 25`。Inclusive 的最後一個元素就是 reduction 的結果。Exclusive scan 的典型用途是算 memory offset（stream compaction、radix sort）。

3. **Operator 要滿足的性質**（p8）：
   - **Associative**：所有 parallel reduction／scan 都需要（可以重新分組）。
   - **Commutative**：演算法本身不需要，但有些快的實作偷偷假設了。
   - **Identity**：padding、exclusive scan 的第一格、沒有資料的 thread 都靠它。
   - 有 associative operator 加 identity 的型別叫 **monoid**。減法和「兩數平均」都不是 associative；字串串接、矩陣乘法是 associative 但不是 commutative。

4. **Parallel reduction 是一棵樹**（p9）：work 仍是 n−1，depth 降到 log₂ n。**兩層形狀**：n ≫ p 時，每個 processor 先 sequential fold n/p 個元素（在 register 裡，最便宜），再對 p 個 partial 做樹，總共約 n/p + log₂ p 步。之後的 thread／warp／block／grid 每一層都是這個形狀。

5. **Shared memory 的 block reduction**（p10）：先 grid-stride loop fold，再用 stride `blockDim/2, …, 1` 的樹，每層一個 `__syncthreads()`。這種寫法會 **打亂順序**（thread 0 算的是 ((x0+x4)+(x2+x6))+…），所以要求 commutative。保持順序的寫法（stride 1, 2, 4…）會讓活著的 thread 散在各個 warp，occupancy 和 divergence 都變差。

6. **Warp shuffle**（p11–p12）：`__shfl_down_sync`（從 lane i+off 拿）、`__shfl_up_sync`（從 lane i−off 拿）、`__shfl_xor_sync`（從 lane i XOR k 拿）。沒有對應 lane 時拿自己的值（xor 永遠有對應）。`warp_sum` 用 offset 16, 8, 4, 2, 1，五個指令、不用 shared memory、不用 barrier。三種 pattern：
   | pattern | offsets | 誰拿到結果 | operator 要求 |
   |---|---|---|---|
   | shfl_down 遞減 | 16…1 | lane 0 | associative + commutative |
   | shfl_down 遞增 | 1…16 | lane 0 | 只要 associative → Mamba 的 LinRec |
   | shfl_xor butterfly | 1…16 | 每個 lane（免費 broadcast） | associative + commutative → FA 的 row max／row sum |

7. **用 warp reduction 組 block reduction**（p13）：每個 warp 先 `warp_sum`，lane 0 寫進 `warp_total[warp]`，**整個函式只有一個 barrier**，再由 warp 0 對 ≤32 個 partial 做一次 `warp_sum`。warp 0 裡多出來的 lane 要填 identity。跨 block：第二個 kernel、atomic（只能用在 commutative，且 float 每次結果的 bit 可能不同），或「last block done」counter（老師說 production 用這個，省一次 kernel launch，[01:10:00]）。

8. **Scan 的兩種樹**（p14–p15）：
   - **Hillis–Steele（Kogge–Stone）**：第 k 步和左邊 2^k 的元素合併，inclusive，work ≈ n log₂ n，depth log₂ n，只要 associative。適合在 warp 內（n = 32，5 次 shuffle，多做的 work 等於免費）。
   - **Blelloch（Brent–Kung，exclusive 輸出）**：up-sweep 就是 reduction 樹，然後把最右邊設成 identity 做 down-sweep；work efficient，要 associative + identity。適合 block 或整個 array 這種 work 主導的情況。

9. **GPU 上的 scan：thread → warp → block → grid**（p16–p17）：每個 thread 先 sequential scan 自己的 K 個元素，warp 對 thread total 做 shuffle scan（`__shfl_up_sync`，`if (lane >= off) v = left + v`，左運算元放前面），再由 warp 0 scan 各 warp 的 total，最後把前面的 carry 加回去。跨 grid 有三種做法：三個 kernel（教學用）、single-pass decoupled look-back（CUB DeviceScan，Merrill & Garland 2016）、一個 block 依序帶 carry（Mamba 用，因為有 B×D 個獨立的 scan）。**每一層都由左到右合併**，所以 non-commutative operator 也能用。

10. **Operator 變成 template 參數**（p18）：struct 帶 `op()` 和 `identity()`。`Sum`；`ArgMax`（值相同時取 index 小的）；`MeanParts`：平均本身不是 associative，改存 (sum, count) 就是 associative，最後再除。struct 用 `shfl_down_any` 一個 word 一個 word地 shuffle。

11. **Attention 的成本**（p20–p21）：S = QKᵀ、P = softmax(S)、O = PV。N = 4096、d = 64、一個 head、A100：FLOPs 約 14 μs，HBM 傳輸約 90 μs，整體 arithmetic intensity ≈ 32 FLOP/byte，遠低於 ridge point 約 200，所以 **瓶頸是 byte 不是 FLOP**。S、P 每個 head 32 MB；N = 32,768 時一個 head 一個矩陣就 2 GB，是「quadratic memory」限制了 context length。

12. **Online softmax：(m, ℓ) 變成 (m, ℓ, O)**（p22–p23）：softmax 要整列的 max 和 sum，乍看無法分 tile。解法是一個 associative + commutative 的 operator，identity 是 (−∞, 0, 0)。每看一個 tile：
    ```
    m_new = max(m, rowmax(S_ij));  alpha = exp(m - m_new)
    P~ = exp(S_ij - m_new);  l = alpha*l + rowsum(P~);  O = alpha*O + P~ @ V_j;  m = m_new
    ```
    最後 O / ℓ 只除一次。worked example 兩個 key 一組，修正係數 e^{2−4} = 0.1353，得到和一次算完相同的 (1.6118, 1.5568)，tile 1 不用重看。

13. **FlashAttention v1 → v2**（p24、p26）：v1 外圈 K/V tile、內圈 Q tile，HBM 流量約 Θ(N²d²/M)，以 N=4096 的例子約少 4 倍。v2 三個改變（數學相同）：(1) 減少 non-matmul 工作（A100 matmul 312 TFLOP/s 對 FP32 scalar 19.5，一個 scalar op 相當於 16 個 matmul FLOP），O 不正規化、最後才除；(2) **迴圈對調**：外圈 Q、內圈 K/V，grid = Q tiles × heads × batch，causal mask 直接跳過一半；(3) warp 按 row 切而不是按 key 切，不用跨 warp reduction。結果約 2× 快於 v1（A100 225 TFLOP/s）。

14. **`flash_fwd_teaching`**（p27–p28，[02:12]–[02:18] 在 VS Code 示範）：一個 thread 負責一個 query row；`q[D]`、`o[D]`、`m`、`l` 全程在 register；`Ks`、`Vs` 在 shared memory；S 和 P 不存在任何地方。sm_75、D = 32 時 143 registers/thread、0 spill，occupancy 受 register 限制（講義 p27）。`m_new == -INFINITY` 的 guard 避免全被 mask 的 row 算出 NaN（講義 p28）。

15. **Mamba**（p29–p39，快速帶過）：
    - 為什麼要看 attention 以外：attention 是 4N²d；recurrent model 每 token O(1)，沒有 KV cache。RNN 當年輸是因為 sequential 無法平行訓練，而且固定大小的 state 會遺忘（講義 p29）。
    - SSM 等於 RC low-pass filter（老師：「since we're all EEs」，[02:20:00]）。離散化後 Ā = e^{ΔA}、B̄ ≈ ΔB。Δ 是 gate：小 → 保留 state、忽略輸入；大 → 清掉 state、載入輸入。
    - S4 是 time-invariant → 可以寫成 convolution（FFT）。Mamba 讓 Δ、B、C 依 token 而變（selection），就不再是 convolution，又回到 recurrence h_t = a_t h_{t−1} + b_t。
    - 這個 recurrence 是一個 **LinRec scan**：(a₁, b₁) ⊕ (a₂, b₂) = (a₁a₂, a₂b₁ + b₂)，associative 但 **不 commutative**（p34 的反例）。
    - Fused kernel：discretize → scan → readout 全在 register/shared memory，B·L·D·N 的 state（L=2048、D=5120、N=16 時每個 sequence 671 MB）從不寫回，流量約少 N 倍；paper 量到 fused scan 比 naive 快 20–40 倍（講義 p36）。
    - GPU mapping：grid = (B, D)，一個 block 一個 (sequence, channel)，沒有跨 block carry；每 thread K 步；chunk 之間在 shared memory 帶 (a, b) carry；只能用保序的 scan（CUB BlockScan + SSMScanOp），**不能用 butterfly**；scan 用 32-bit，0 < a_t < 1 讓 prefix product 衰減不會 overflow（講義 p37）。
    - `selective_scan_teaching` 程式碼（p38–p39）沒有在課堂講。

16. **對照表**（講義 p40）與 **Takeaways**（p41）：同一組 `warp_reduce`／`block_reduce`／`block_scan` 可以服務所有 monoid；遞增 offset 的 shuffle 保序，butterfly 和遞減 offset 需要 commutative；兩個 kernel 都是 bandwidth-bound，所以都用 FLOPs 換 bytes。

## 名詞解釋

- **Reduction**：用一個 operator 把 n 個值合成 1 個（sum、max、dot product、norm、softmax 的分母）。
- **Inclusive / exclusive scan（prefix sum）**：每個位置的 running 結果；inclusive 含自己，exclusive 不含（從 identity 開始）。
- **Associative / commutative / identity**：可重新分組／可交換順序／e ⊕ a = a。
- **Monoid**：有 associative operator 和 identity 的型別；老師說「just a fancy math term」，他自己也是剛學到（[00:38:01]）。
- **Work / depth**：總運算次數／關鍵路徑長度（平行步數）。
- **Two-level reduction**：先每個 thread sequential fold，再樹狀合併；約 n/p + log₂ p 步。
- **Grid-stride loop**：`for (i = blockIdx.x*blockDim.x + tid; i < n; i += blockDim.x*gridDim.x)`。
- **Warp shuffle（`__shfl_*_sync`）**：warp 內 lane 之間直接交換 register 值，不經過 shared memory；mask `0xffffffff` 表示 32 個 lane 都要執行這個呼叫。
- **Butterfly（`__shfl_xor_sync`）**：每一步和 lane i XOR k 交換，最後每個 lane 都有總和。
- **Hillis–Steele / Kogge–Stone scan**：每步和左邊 2^k 合併，n log n work、log n depth。
- **Blelloch / Brent–Kung scan**：up-sweep + down-sweep，O(n) work、2 log n depth，輸出 exclusive。
- **Decoupled look-back**：single-pass 的 grid 級 scan，每個 block 發布 total／prefix 和狀態旗標，後面的 block 往回看（CUB DeviceScan）。
- **Last-block-done counter**：用 global atomic 計數，最後完成的 block 負責加總 partial，省第二個 kernel。
- **Online softmax**：把 softmax 拆成可逐 tile 合併的 (m, ℓ, O) 三元組；Milakov & Gimelshein 2018。
- **LogSumExp**：L = m + log ℓ，FA 存給 backward 用的每列一個數。
- **IO-aware**：以 HBM 讀寫量為主要成本設計演算法（FlashAttention paper 的用語）。
- **State space model（SSM）**：h'(t) = A h(t) + B x(t)，y = C h；離散化後 h_t = Ā h_{t−1} + B̄ x_t。
- **Zero-order hold（ZOH）**：Ā = e^{ΔA} 的離散化方式；Mamba 保留精確的 Ā，B̄ 用 Euler 近似 ΔB。
- **Selection（selective SSM）**：Δ、B、C 由當下 token 算出來，讓模型決定記住或忘掉什麼。
- **LinRec operator**：(a, b) 代表 affine map h ↦ a h + b，合併就是函數合成；associative、identity (1, 0)、不 commutative。
- **Causal mask**：j > i 的 score 設成 −∞；FA-2 直接跳過這些 tile。

## 老師強調的地方（附逐字稿時間戳 [hh:mm:ss]）

**期末專題（發表與報告）**
- 發表 **每組 15 分鐘 slot，講 10 分鐘、留時間問答**；順序在上週 L9 已公布、已經鎖定（[00:04:05]–[00:05:03]）。
- 發表要講：交了哪些 tier、kernel 設計與結構的 code review／重點程式碼、怎麼 optimize、用了哪些 profiling metric 引導優化並驗證改進（例：occupancy、bank conflict、global memory access、sectors per request、coalescing；register tiling 這類進階技巧「of great interest」）（[00:05:03]–[00:06:01]）。
- 沒解決的問題、還在做的、或最後放棄的，都可以講，老師想聽（[00:06:01]）。
- Final report 是發表的書面、較完整版本；**要附一份 manifest：每個 tier 交了哪個 kernel source 檔**（[00:07:00]）。講義 p4 另外要求寫實作的優點與可再改進處（講義 p4）。
- 老師說 leaderboard「I think on Sunday」（12/6）更新過，有些較高 tier 的大幅進步（但公開 board 顯示的還是 12/4 那次，見「還要釐清」第 1 點）；有一筆 tier 可能交錯了，老師還沒修。**特別快的會去檢查 kernel 實際做什麼、是否放在正確 tier**（[00:08:05]）。
- 老師這幾天在 San Diego，**下次 leaderboard 更新是週五（12/11），再來週日（12/13），最後週二（12/15）**（[00:08:05]–[00:09:01]）。
- **Code submission 週二 5 PM 關閉**（12/15），之後出最終 leaderboard，可能週二晚上或週三（[00:09:01]）。
- 發表 **週二、三、四**（12/15–12/17），用同一個或另行公告的 Teams 連結，任何人都可以旁聽（[00:09:01]–[00:10:06]）。
- 「截至上次更新，還沒看到任何人交 FP16 結果」，希望有人交 Tensor Core FP16 實作（[00:10:06]）。→ 見「還要釐清」第 1 點。
- **Final report 週四（12/17）當天結束前交**；成績繳交期限很趕（[00:10:06]）。

**Reduction / scan**
- 往年 reduction 和 scan 各有一整堂課，這次只介紹到能理解 FA 和 Mamba 的程度；之後兩個 quarter 會再回來（[00:01:02]–[00:02:02]）。
- 下個 quarter 會用 **Hopper**，有非同步引擎可以邊搬 global→shared 邊算（double buffering），目標是真的打到 roofline 的 compute-bound 區（[00:21:01]–[00:22:00]）。
- 非 2 的次方就用 identity 補齊（[00:42:00]）。
- 兩層形狀是 FA 和 Mamba 都在用的關鍵（[00:43:02]–[00:44:01]）。
- Shared memory 樹讓元素順序被打亂，**所以這棵樹要求 commutative**；保序的版本會讓 thread 散在多個 warp（[00:51:04]–[00:52:00]）。
- Warp shuffle reduction「沒有 shared memory、沒有 barrier，全在 register」，非常快（[01:01:03]）。遞增 offset 的 pattern 老師說跳過，留給大家自己推（[01:01:03]）。
- 老師的偏好：一般用 butterfly XOR，除非 operator 要求保序（[01:05:00]）。
- Block reduction 只有一個 barrier（[01:09:02]）；production 用 last-block-done atomic counter，不另開 kernel（[01:10:00]–[01:11:00]）。
- 「樹是平行 reduce 和 scan 最快的方式」（[01:11:00]）。
- Blelloch 的 down-sweep 輸出 exclusive；最後一個元素加上原始最後一個值就變回 inclusive（[01:19:02]）。
- `MeanParts`：平均不是 associative，拆成 sum 和 count 就是（[01:29:01]–[01:30:03]）。

**FlashAttention**
- 老師說過 L10 講義和上週 Tensor Core 課的範例程式（含「pre-production」的 **v5 kernel**）都放在課程網站的 lectures 底下（[01:43:00]）。
- Softmax 需要整列的 max 和 sum，乍看讓 tiling 失效（[01:47:04]–[01:49:03]）；關鍵是它其實是 reduction（[01:49:03]）。
- 兩個 matmul 約佔 97% FLOPs，但 softmax 的 exp 很慢，wall clock 上跟所有 matmul 差不多（[01:55:01]）。
- 整個 attention 是 memory-bound：FLOPs 約 14 μs、記憶體約 90 μs，所以「多算一點」反而划算（[01:56:02]）。
- 「online softmax is the secret」（[01:59:01]）；tile 1 的結果不用重看，只要維護 running max 並乘修正係數（[02:05:05]–[02:06:02]）。
- FA 流程圖：藍色是 tensor core 上的 GEMM，用的就是上週學的 `m16n8k16` 這類 MMA（[02:09:04]）。
- FA-2 約 2× 快，主要是迴圈順序對調；causal mask 等於 early exit，省約 50%（[02:10:04]–[02:11:07]）。
- `flash_fwd_teaching` 到處用 `#pragma unroll`，讓 compiler 展開後做 ILP 重排（[02:12:01]–[02:13:06]）。
- 最後才正規化一次是 v2 加的優化，v1 每圈都正規化，是多餘的 non-matmul 工作（[02:17:03]）。

**Mamba**
- 老師說時間晚了會很快帶過，之後會再回來（[02:18:02]）。
- [02:18]–[02:24] 老師還在分享 VS Code，學生提醒才切回投影片，**SSM 定義、Δ gate 那幾頁（講義 p30–p31）在課堂上畫面沒有出現**（[02:24:03]–[02:25:12]）。
- Time-invariant 的 SSM 可以變 convolution（能用 GEMM），但對 LLM 不行，因為不知道每個 token 的相對重要性；所以要依 token 變化，又變回 recursion（[02:26:00]–[02:27:01]）。
- LinRec operator 讓 recursion 可以用樹 scan，但 **不是 commutative，順序不能換**（[02:28:00]–[02:30:05]）。
- 老師說 Mamba-2「I believe」用的是 **Triton** kernel，track 第三個 quarter 會教 Triton，屆時再回頭看 FA 和 Mamba 的 production 實作（[02:33:01]）。
- Mamba 程式碼沒講，留給大家看剩下的投影片（[02:34:02]）。

## 和作業 / 考試的關聯

- GPU 沒有考試，成績 HW 50%、Final Project 50%（`gpu/assignments.md`）。HW 都已評分。本講內容不直接對應任何剩下的作業，但：
- **Project leaderboard freeze＋code、Final Project Tier Submissions：12/15（二）5:00 PM PST，不能用 late day**。老師口頭說法和 `gpu/assignments.md` 一致（[00:09:01]）。
- **Project 發表：12/15（二）～12/17（四）**，每組 15 分鐘 slot（講 10 分鐘）。投影片 p3 的清單直接就是發表大綱：每個 tier、kernel 設計、關鍵程式碼、NCU metric 怎麼引導優化並驗證、遇到的困難。
- **Project Final Report：12/17（四）11:59 PM PST，不能用 late day**。除了發表內容，要加 **tier → kernel source 檔名的 manifest**，以及實作的優點與可改進處（講義 p4，[00:07:00]）。
- Leaderboard 接下來更新：**12/11（五）、12/13（日）、12/15（二）**，最終結果 12/15 晚上或 12/16。
- 本講和專題的技術連結（自行對照）：ResNet-18 forward pass 最後的 global average pool 就是 reduction（講義 p18 的 `MeanParts` 寫法），分類輸出的 argmax 對應 `ArgMax` operator；兩層 reduction（thread fold → `warp_sum` → `warp_total` → warp 0）可以直接套到這類層。FlashAttention「fuse 讓中間值不寫回 HBM」和專題的 implicit GEMM（不展開 im2col）是同一個想法，發表時可以這樣連結。

## 還要釐清的問題

1. 老師說截至 12/6 那次更新「還沒看到 FP16 結果」（[00:10:06]），但我們 T4（12/5 4:00 PM）和 T5（12/6 3:22 AM、12/7 5:05 AM 重交）都是 fp16。要確認 leaderboard 上這幾筆有沒有被評到、有沒有被歸到 FP16 category；可能就是老師說的「有一筆交錯 tier」，或者他那次更新只跑到更早的提交。12/9 寫筆記時跑 `python scripts/leaderboard.py`：公開 board 仍是 **12/04 10:25 PM PST** 那次（44 valid runs、22 隊），沒有任何 FP16 欄位，Team 13 是 FP32 Tier 3 第 1 名（1,049.4 images/s）。也就是說老師口中的「週日更新」還沒出現在公開頁面上，我們 12/5 之後的 T4／T5 fp16 都還沒評。12/11 更新後再查。
2. 老師說會把 tensor core 課的範例程式（含 v5 kernel）和 L10 放在課程網站「lectures」底下（[01:43:00]）。Canvas Files 有 `tc_singlewarp_v1.cu`、`tc_intro_kernels_student.cu`、`tc_t4_gemm_student.cu`（12/2），但沒看到叫 v5 的檔案；要確認 v5 是不是在 Teams／SharePoint，或者就是上面其中一個檔案。`flash_fwd_teaching` 的程式碼老師說「can share」（[02:18:02]），目前只在講義 p27–p28 裡；講義 p13、p27 提到的 `01_reduce_scan_ops.cu`、「demo 04」也還沒看到檔案。
3. 講義 p42 列的兩份課程文件（「Preliminaries: Reductions, Scans, and User-Defined Operators on GPUs」和「FlashAttention and Mamba: From the Papers to the LogSumExp and LinRec Kernels」）在哪裡？Canvas Files 沒看到。
4. 發表時間：`gpu/assignments.md` 寫 12/15–12/17 6–9 PM，每天 8 組。老師這次沒說時間，只說「同一個連結或另行公告的 Teams 連結」；我們組（Project Team 13）是哪一天哪個 slot，要對照 L9 公布的 schedule。
5. 講義的 slide 編號互相參照有錯：p23 說 rowmax／rowsum 是「slide 10 的 warp shuffle」（實際是 p11–p12）；p29 說「by slide 15 the whole sequence of states is a scan」（應該是 p34）；p39 說 padding rule 在「slide 6」（應該是 p9）。看講義時以內容為準。
6. 口述和講義的小差異（以逐字稿為準，但下面這些應該是口誤）：
   - [01:16:01] 老師說 Blelloch 只做「2 log N」；講義 p14 的意思是 Blelloch 是 work-efficient（work 約 2n、depth 約 2 log₂ n），2 log N 是 depth 不是 work。
   - [01:56:02]–[01:57:01] 老師說 FA「recompute 而不用 KV cache」。FA 在 backward 重算的是 S／P（從 Q、K 和 L 算回來），KV cache 是 inference 時的另一件事。講義 p24、p40 寫的是「backward recomputes from Q, K and the row statistic L」。
   - [01:54:01] 老師說 S = QKᵀ 的 AI「in the hundreds」；講義 p21 整體 AI ≈ 32 FLOP/byte。前者只算 matmul 那一步、後者算整個 attention，不矛盾，但要分清楚。
   - [01:05:00] 老師說遞增 offset 的 shuffle「ends up with garbage」；講義 p12 寫 lane 0 是正確的，只有其他 lane 是沒用的值。
7. Mamba 的 SSM 定義（講義 p30–p31）課堂上畫面沒出現，selective scan 程式碼（p38–p39）也沒講；要自己讀 PMPP Ch11 和講義補。
