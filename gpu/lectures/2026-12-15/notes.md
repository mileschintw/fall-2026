# GPU 專題發表 Day 1 — 2026-12-15（8 組 ResNet-18 inference engine 發表）

> 來源：transcript（Teams 自動逐字稿 `transcript.vtt`，1829 cues，00:00:03–02:23:11，約 2 小時 23 分；錄影檔 `Weekly Live Lecture-20261215_183130-Meeting Recording.mp4`，錄影 18:31 開始，SHA-256 已比對）。slides：無，這天是學生專題發表，不是講課，Canvas 上沒有對應的講義，各組投影片也沒有公開，所以沒有 `slides.txt`。閱讀章節：無（Weekly Reading Sets 只排到 L10）。逐字稿是自動產生，專有名詞可能聽錯。學生講的數字（images/s、ms、%）也是逐字稿聽出來的，可能有誤，以 leaderboard 為準。
>
> 常見誤聽對照：resonate 18 / Retina's 18 / Resonant 18 → ResNet-18；NVDR libraries → NVIDIA libraries；Jing kernels / Gen / jam / junk kernel / gem → GEMM；inside compute / anti-compute / on-site compute / N site → Nsight Compute；inside system → Nsight Systems；image 2 column / IM2 call / M2 call / into call / empty call / M2 Colin → im2col；image to row / into row → im2row；WMA / WMNA → WMMA；MMA doc sync → `mma.sync`；HMNA → HMMA；CMT → SIMT；TensorCrow / sensor core / 10s across → Tensor Core；field stem / few stem / fuse stem → fused stem；lunch → launch；logics → logits；Kublast → cuBLAS；Pragman roll / Pragmon role → `#pragma unroll`；MIO3 toll / IMIO → MIO throttle；FP 13 / 15 bit → FP16；flow 4 / float for → `float4`；flobs → FLOPs；Colonel Craft → Kernel Craft（Team 3 的隊名）；Team XV → Team 15；Telecom cluster → Tillicum（推測，UW 的 Hopper H200 cluster）；SAS → SASS；brancha conflict / back conflict / bad conflict → bank conflict；pending / painted → padding；test flow → Tensor Core（推測）。

這天是 **專題發表第 1 晚**（共 3 晚，12/15–12/17），講評的是老師本人。**本組 Team 13 排在 Day 2＝12/16（三）6:30 PM**，不在這天。順序與時間：

| 時間 | 組別 | 最高成績（口述） |
|---|---|---|
| [00:00]–[00:18] | Team 16（Brian、Daniel、Andre） | FP32 T5 1,042 img/s（board 上 FP32 T5 第一）；FP16 2,748（重交，等重評） |
| [00:18]–[00:37] | Team 3「Kernel Craft」（Lucas、Eric 等） | 本機 ~640（T4 board 只有 418） |
| [00:37]–[00:56] | Team 2（Hariharan、Gautam、Rayaan） | T3 ~800（口述；T2 送錯 tier 沒被評到） |
| [00:56]–[01:18] | Team 5（Rachel 等 3 人） | 本機 RTX 4050 ~600；T4 board 418（FP32 T4） |
| [01:18]–[01:34] | Team 11（Philip、Morris、Michelle） | FP32 T3 945；FP16 約 134×（board 上量到的是 1,453，已重交） |
| [01:34]–[01:50] | Team 22（Wenjie、Sheng Lin 等） | FP32 T3 ~1,000；FP16 T4 1,847 |
| [01:50]–[02:03] | Team 15「XV」（Allen、Mingzhen、Yulo） | FP16 T4 2,942.7（board 上 FP16 T4 第一） |
| [02:03]–[02:21] | Team 9（Ryan Ho、Jade 等） | FP16 T4 ~1,550 |
| [02:22]–[02:23] | 老師收尾 | — |

前面幾組超時，休息時間直接被吃掉（[01:17:04]），從 Team 11 開始老師請各組跳過 T0 和背景介紹。

## 重點摘要

1. **每一組的優化路線幾乎相同**，就是 starter kit 規定的 tier 階梯：T0 naive direct conv（~18.5–19 img/s）→ T1 im2col＋shared-memory tiled GEMM（~140–170）→ T2 implicit GEMM，不再寫 im2col buffer（stage 1、batch 64 時這個 buffer 約 462 MB，好幾組都報了這個數字）→ T3 register tiling（~800–1,100）→ T4 Tensor Core（FP16，~1,500–3,000）→ T5 fusion＋per-layer tuning。差別在每一步做得多深。

2. **T2 本身常常不快**：Team 11 說 DRAM throughput 從 57% 掉到 6%，但多出來的 index 計算把好處吃掉，整體幾乎沒變（[01:20]–[01:21]）。Team 22 說 DRAM 流量降了 70–90%，但速度只多約 3%，「DRAM 從來不是問題」，瓶頸是每個 FMA 要兩次 shared load、warp 卡在 MIO throttle（[01:37]）。所以 **T3 的 register tiling 才是 FP32 最大的一步**，各組數字都是從 ~250 跳到 ~800+。

3. **T3 的典型做法**：每個 thread 算 8×8（或 4×8、16 個）outputs，用 `float4` 從 shared memory 讀，shared loads per FMA 從 2 降到 0.25（Team 22，[01:38]）；padding 或 XOR swizzle 消 bank conflict（Team 11 說 shared store bank conflict 降了 98% 以上，[01:22]）；double buffering。Team 3 只做了 1D register tiling，停在 ~375 img/s，自己分析 2D 會好很多（[00:29]–[00:30]）。

4. **Per-layer tile 選擇**（T3/T5）：ResNet-18 前面的 layer pixel 多、channel 少，後面相反；stage 4 只有 7×7，用 128×128 tile 只有 100 個 block，T4 有 40 個 SM，填不滿 wave（Team 15，[01:55]）。各組做法：Team 16 對每種 layer 形狀實測存 lookup table（T4 上 FP32 +16%、FP16 +27%，[00:11]）；Team 11 用 shape＋block 數自動選，比最好的固定 tile 快 9.6%（[01:23]）；Team 15 選「仍有 ≥160 blocks 的最大 tile」，816 → 901.5（[01:55]–[01:56]）；Team 22 調 batch 讓 stage 3/4 剛好填滿 wave（[01:40]）。

5. **T4 Tensor Core 常見的坑**：
   - 第一版 Tensor Core kernel 常比 FP16 T3 還慢（Team 3，[00:31]；Team 15 generic WMMA 只有 724，[01:57]）。
   - Team 15 最大的一步是把 3×3 conv 的 index 計算特化，約 2×，因為 generic gather 的時間都花在整數除法/取餘（[01:57]–[01:58]）。Team 22 也把「index 計算太貴」列為下一步（[01:47]）。
   - 共同結論：Tensor Core 版本的瓶頸是把資料送進去的速度（gather、latency、L1/tex），不是 DRAM bandwidth。Team 9 量到 Tensor Core 利用率 44%、L1/tex throughput 接近 90%（[02:18]）；Team 15 Tensor pipe 活動從 6% 升到 28%（[01:58]）。

6. **FP16 top-5 順序被打亂，至少三組遇到**：有一張 debug image 的兩個 top-5 logits 只差 0.0017，FP16 rounding 會讓它們對調，連 starter 的 FP16 也一樣；dev-set error 跟 reference 相同，但 grader 的 per-layer check 要求 top-5 順序完全一致，所以被判不合格（Team 16，[00:14]）。解法：
   - Team 16：layer 3–4 的 activation 保持 FP32，把每個 operand 拆成 FP16 high＋low 兩份，Tensor Core 做兩次乘法，保住接近 FP32 的精度；layer 1–2 仍用純 FP16。第一次交的 4,167 img/s 被退，重交 2,748（[00:03]、[00:14]–[00:15]）。
   - Team 9：拆成 high＋scaled low，做 3 次 WMMA（hi·hi＋兩個 correction 項，省略 lo·lo）（[02:16]）。老師說應該可以不用三次，次數減少會更快（[02:21]）。
   - Team 11：出問題的那部分不用 Tensor Core，改用自己的 kernel（[01:32]–[01:33]）。

7. **T5 fusion**：Team 16 把 normalize（uint8 → float）、7×7 stem conv、3×3 maxpool 融成一個 kernel；修掉 register spill 後從 600+ µs 降到 ~281 µs（RTX 3050 量的，[00:10]）。全部 conv 的 epilogue 都帶 bias＋residual＋ReLU，整個 forward 錄成一個 CUDA Graph。Team 11 的 stride-2 3×3 conv 和 1×1 shortcut 共用輸入，融合後讀一次輸入、兩個 accumulator（[01:31]）。Team 11 量過 maxpool fusion 和 CUDA Graph 只有約 2% 和 <0.5%，為了穩定就沒放（[01:33]）。

8. **最後時間花在哪（Team 16，[00:13]–[00:14]）**：FP32 版 stride-1 3×3 conv 約佔 forward 的 3/4；FP16 版 conv 夠快之後，fused stem 佔 14%，成為下一個目標；avgpool＋FC＋top-5 合起來只有 ~1%。Team 3 的 stem 佔 47%（[00:33]）。

9. **老師收尾（[02:22]–[02:23]）**：還有兩晚，有幾組 leaderboard 領先的隊伍還沒講，鼓勵大家回來聽；祝期末報告順利。**冬季班（winter quarter）會用 Hopper 的 cluster**（逐字稿是「Hopper and Telecom cluster」，推測是 UW 的 Tillicum），難度會再往上，但說不會太難。

## 名詞解釋

- **Implicit GEMM**：conv 轉成 GEMM，但 A 矩陣（im2col 的展開）不寫到 global memory，而是在載入 shared-memory tile 時由 output 座標算出 input 座標直接 gather，padding 區補 0。
- **Register tiling（2D）**：每個 thread 在 register 裡累積一塊 TM×TN 的 outputs，每次從 shared memory 讀 TM 個 A、TN 個 B，做 TM·TN 次 FMA，提高每次 load 的 FMA 數。
- **MIO throttle**：Nsight Compute 的 warp stall 原因之一，memory I/O 指令佇列（shared memory、special math 等）塞滿。T1/T2 每個 FMA 要兩次 shared load，就是典型的 MIO throttle。
- **Tail wave／wave quantization**：block 數不是 SM 可同時容納 block 數的整數倍時，最後一 wave 只有部分 SM 在工作。stage 4 這種小 layer 特別明顯。
- **Hi/lo split（FP16 補償精度）**：x ≈ hi＋lo，hi = fp16(x)，lo = fp16(x − hi)（可再縮放），a·b ≈ hi_a·hi_b＋hi_a·lo_b＋lo_a·hi_b，用 Tensor Core 多做幾次乘法換回接近 FP32 的精度。
- **WMMA vs `mma.sync`**：WMMA 是 CUDA C++ 的 warp-level fragment API；`mma.sync` 是 PTX 層的指令，控制更細。老師說 WMMA 在新一代卡上已經不是正確做法（[01:27]）。
- **Hotspot**：執行時間佔比最高的 routine，優化優先順序依此決定（老師對 Team 2、Team 5 的評語）。
- **Nsight Systems**：系統層的 timeline profiler，看整個應用哪裡花時間；老師說下學期會教（[01:01]–[01:02]）。
- **SASS**：GPU 實際執行的機器碼；`#pragma unroll` 有沒有生效、有沒有用到 HMMA，要看 SASS（Team 15 有看，[01:56]–[01:57]）。

## 老師強調的地方（附逐字稿時間戳 [hh:mm:ss]）

- **先找 hotspot，看 ROI**：對 Team 3 說要看每一層佔總計算量的比例；花大量時間調一個佔比很小的 layer 效益不大。除了 runtime，也要看每層的 FLOPs，FLOPs 多的 layer 可能本來就 compute-bound，有天生上限（[00:36:01]–[00:37:01]）。
- 對 Team 2 優化 avgpool：用 Amdahl's law 解釋，avgpool 佔總時間很小，就算無限加速也幫不了多少；不是白費功夫，但上班或做產品時要先處理最花時間的 routine（[00:47:02]–[00:48:02]）。對 Team 5 優化 avgpool 也說了一樣的話（[00:59:03]、[01:01:05]）。
- **Occupancy 不是唯一指標**：Team 3 的 1D register tiling occupancy 較低但更快，老師說這和 SGEMM 例子中 1D/2D register tiling 的情況一樣，每個 thread 做更多事時可以犧牲 occupancy（[00:31:02]–[00:32:00]）。Team 9 也自己得出同樣結論（[02:14]）。
- **layer 之間差很多**：有些 memory-bound、有些 compute-bound，會影響 profiling 的解讀（[00:20:04]–[00:21:00]）。
- **Strided global access 會讓 cache 表現更差**：每個 request 都跨出 cache line；理想是每一層記憶體都用好（[00:51:01]–[00:52:00]）。
- **`#pragma unroll` 要求 loop bound 在編譯時是常數**（[00:59:03]）。不確定有沒有生效，就在 Nsight Compute 打開 SASS／source 對照看；要加 line info 的編譯旗標（老師當下想不起名字，應該是 `-lineinfo`）（[01:05:00]–[01:06:01]）。compiler 常常自動做了優化，所以手動改不一定看得到差別（[01:02:03]）。
- **WMMA 已經過時**：問 Team 11 用的是 WMMA 還是 `mma.sync`，說 Tensor Core 那堂講過，新一代 NVIDIA 卡上 WMMA 不是該走的路，下學期會再談（[01:27:01]）。
- **Tensor Core 應該快很多**：對 Team 22 說，T3 每個 loop 64 FMA，Tensor Core 1024，FMA throughput 就差 16×，FP16 結果卻不到 T3 的兩倍，表示還有限制要找（[01:48:03]–[01:50:02]）。
- 對 Team 15：照目前 board 是 FP16 T4 第一，但最後一次重評前還可能變；離裝置的 compute 上限還很遠（[02:02:01]–[02:03:05]）。
- 對 Team 9 的三次 WMMA：做法有趣，但應該可以避免，減少 WMMA 次數會更快；最重要的還是準確度（[02:20:03]–[02:21:00]）。
- **不同硬體表現差很多**（對 Team 5，本機 4050 和 T4 數字不同）：不同 compute capability、SM 數、各種 memory 大小都會影響；NVIDIA 的 cuBLAS 裡為不同裝置編了好幾百個 kernel 版本（[01:16:01]–[01:17:04]）。
- **成績重點不在名次**：數字不破紀錄沒關係，重點是投入、分析和實作，有學到東西（[01:11:01]）。
- **團隊協作的成本**：要花時間同步誰做了什麼，這就是真實專案的樣子，是很好的練習，不是浪費時間（[00:55:03]）。
- 對 Team 16：投影片涵蓋很好，請在 final report 多寫一點細節（[00:17:06]）。
- 老師自己的 leaderboard 流程：最後一次評分是 12/15 早上；12/15 5 PM lock 之後還會再重評一次，才貼最終結果，有幾組早上之後交的版本還沒評到（[00:16:03]、[00:35:04]、[02:02:01]）。

## 和作業 / 考試的關聯

- **本組發表＝今晚 12/16（三）6:30 PM（Day 2，Teams）**，每組約 10 分鐘＋5 分鐘 Q&A，但今天幾乎每組都超時，老師沒時間問問題。今天聽到的評分取向可以直接用在本組投影片：
  - **跳過 T0 和背景**，老師中途明講過（[01:19:00]、[01:34:04]）；時間給 T3–T5。
  - 每個優化都要講 **Nsight Compute 指出什麼瓶頸 → 改了什麼 → 再量**（Team 22、Team 16 的「insight-guided」結構最受好評）。
  - 要有 **各 layer 時間佔比**（hotspot），說明為什麼優化那個 kernel；老師講了四次。
  - 用了 Tensor Core 的話，老師很可能問 **WMMA 還是 `mma.sync`**，以及 **離 Tensor Core peak 多遠、為什麼**。
  - FP16 top-5 near-tie 至少三組都撞到；本組 board 上 FP16 T5 合格（top-5 err 3.20%），被問時要能說明怎麼處理精度。
- **Final Project - Team Presentations**（Canvas id 11965448，25 pts）：12/17（四）9:00 PM PST 截止。
- **Class Project - Final Report**（id 11810633，25 pts）：**12/17（四）11:59 PM PST**，lock 同時，不能延期。老師要 Team 16「在 final report 裡多寫細節」，可見 report 要比投影片更完整：Nsight Compute 分析、per-layer 對照、離 roofline 多遠。
- **Leaderboard**：老師會在 lock 後再評一次才公布最終結果。本組目前 board 記錄（`state/leaderboard_seen.json`，12/16 07:04 PT 存）：FP16 T5 6,573.7 img/s（FP16 整體第 1），FP32 T3 1,049.4（第 4）。
- 冬季班會用 Hopper cluster、Nsight Systems，WMMA → `mma.sync` 也會再談（[01:01:05]、[01:27:01]、[02:22:01]）。

## 還要釐清的問題

- 「Hopper and Telecom cluster」是不是 UW 的 Tillicum（H200）？要等冬季班的課程資訊。
- Team 16 和 Team 15 都提到「FP16 roofline %」（Team 15 說 60.4%，[02:00]），這和 board 的「% roofline」欄位是同一個定義嗎？本組 FP16 T5 是 36.71%，報告裡引用 roofline % 時要統一定義。
- 至少三組遇到 FP16 top-5 near-tie（那張 debug image 兩個 logits 差 0.0017），本組有沒有遇到、怎麼過的？發表時可能被拿來比較，要確認 report 裡有寫。
- 老師說 WMMA 已過時；本組 T4/T5 用的是 WMMA 還是 `mma.sync`？要準備回答。
- Team 2 說 tier 2 交錯成 tier 1、沒有帶參數；老師說還能補交。lock（12/15 5 PM）之後還能補交嗎？逐字稿沒講清楚（[00:41]–[00:42]）。
- 今天沒人講到發表要不要上傳投影片到 Canvas「Team Presentations」作業；要到 Canvas 作業頁確認要交什麼。
