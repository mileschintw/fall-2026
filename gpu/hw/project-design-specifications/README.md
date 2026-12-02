# GPU Final Project：Design Specifications（ResNet-18 inference engine）

> 原文：[spec.md](spec.md)（[Canvas assignment 11810630](https://canvas.uw.edu/courses/1917398/assignments/11810630)）。專題 spec §10 對 design spec 也有一段要求，見 [project_spec.txt](../final-project-tier-submissions/project_spec.txt)（PDF：[Au26_GPUCompute_ResNet18_FinalProject_Spec.pdf](../final-project-tier-submissions/Au26_GPUCompute_ResNet18_FinalProject_Spec.pdf)）。摘要由排程「作業說明」整理，有疑問以原文為準。

| 項目 | 內容 |
|---|---|
| 截止 | **2026-12-06（日）11:59 PM PST**（Canvas `due_at` 2026-12-07T07:59:59Z；12/2 由 12/4 延後；`gpu/assignments.md` 一致）。Canvas lock **12/14（一）11:59 PM PST**（12/2 由 12/15 改，`digests/2026-12-02.md`）。L8 口述是 12/4（[00:15:03]），L7 講義 p53 和專題 spec §1／§10 寫 12/2 11:59 PM，10/6 syllabus 寫 12/1 5:59 PM；Canvas 是最新的改動，採信 12/6 |
| 分數 | **15 pts**（Canvas，12/2 由 21 改）。佔 Final Project 多少比重未定，見「還不確定的地方」 |
| 繳交方式 | Canvas online upload |
| 要交的東西 | 一份 **PDF 或 Word Docx** 文件，內容是下面「要做什麼」的 Canvas 各項，加上專題 spec §10 的項目。原文沒寫頁數上限 |

## 學習目標
- 在 T2 以後的 kernel 動工前，把每個要換掉的 kernel 的設計寫清楚：怎麼切 grid／block／tile、用哪些記憶體、預期落在 roofline 哪裡。
- 建立 baseline：CPU reference、T0 starter kit kernel 的時間，以及 Nsight Compute 對 starter kernel 的分析，之後每個 tier 的進步都拿這份數字比（final report 要有 tier → images/s 的 ablation table，spec §10）。
- 練習交叉比對計時：host timer、CUDA Events、NCU 三種量法的結果有落差時要能解釋（12/2 版新增）。
- 照老師說的「analysis-driven optimization」，從 NCU 自動給的最佳化建議開始調（spec.md 最後一段；`gpu/lectures/2026-10-27/notes.md` 第 10–11 點）。

## 要做什麼
依 Canvas 原文的順序（spec.md「Contents」）：

| # | 部分 | 原文要求 | 補充 |
|---|---|---|---|
| 1 | 每個 kernel variant 的摘要 | 每個打算實作的 kernel variant 寫一段簡短摘要 | 12/2 版**拿掉了「and pseudocode」**；但 L8 老師口頭說要附 pseudo code（見「還不確定的地方」） |
| 2 | 每個 kernel 的描述 | input data type、用到的 GPU memory 資源、特殊的架構功能、用到哪些**上課教過**的 design pattern 和技巧 | 原文舉例：naive／global-memory、shared memory、phased-tiled、privatization、coarsening、register tiling、tensor cores |
| 3 | Tuning／Optimization matrix（表格） | 列出所有打算評估的測試組態和變化 | 依情況列：grid／block launch 大小；各層 tile 大小（SMEM、register）；register 用量、shared memory 大小；其他可調參數（依演算法而定，例如係數放在哪種 GPU memory、L1／L2 cache 用法） |
| 4 | Baseline 效能表 | **T0 starter kit kernel** 的初始（baseline）時間 | 12/2 版從「每個要調的 kernel」改成只要 T0 starter kit 的 kernel |
| 5 | CPU reference 的時間 | 每種 kernel 的 CPU reference verification 版本的計時結果 | **Host 端**：Windows high performance timer API 或 `std::chrono`（`high_resolution_clock`），量不同 dataset 大小的 baseline。**GPU kernel**：CUDA Event timers（12/2 版拿掉了「and Nsight Compute profile results」） |
| 6 | Starter kernel 的 NCU 分析 | Nsight Compute profiling 結果和分析，對象是 **T0 starter kit** 的 `conv_direct.cu`、`conv_im2col.cu` | 列出 NCU 對每個 kernel 給的主要 tuning／optimization 建議，以及它估計的 speedup |
| 7 | 計時比對（12/2 新增） | 把明顯的計時落差，拿去和「Part #3」用 host timer API、CUDA Events 量到的時間比較 | 「Part #3」指哪一段原文沒標號，推測是第 4–5 部分的計時表（見「還不確定的地方」）。也就是 NCU 的 kernel duration 和 host／CUDA Event 時間差很多時，要說明原因 |

專題 spec §10 對 design spec 的要求（和 Canvas 原文重疊但不完全一樣，兩邊都要涵蓋）：對**每個要換掉的 kernel**寫

| 項目 | 內容 |
|---|---|
| Decomposition | grid、block、tile 大小 |
| Data layout 和 index math | 例如 NHWC、implicit GEMM 的 gather index（spec §6：tensor core kernel 會重用 gather index math、epilogue 和 launcher） |
| Epilogue plan | bias → optional residual add → optional ReLU，在 fp32 register 裡做完再 store（spec §2） |
| 預測的 arithmetic intensity 和 roofline 位置 | **每個 shape class** 都要（12 個 class 見 spec §2「Conv shape classes」表） |
| Memory plan | 每個 kernel 用哪些 buffer／記憶體 |
| Risks with fallbacks | 風險和退路 |
| Work breakdown | 和 proposal 比有變就更新 |

背景數字（寫第 4、6、7 部分時用得到）：
- 本組 T0（原封不動的 starter，FP32，batch 32）在 T4 上是 **18.6 images/s，0.83% roofline**；11/28 那輪 leaderboard 是 FP32 Tier 0 第 10 名、overall #15（`digests/2026-12-02.md`）。老師說 T0 分兩批跑、AWS 第二批較快，T0 的數字本身沒有意義（`gpu/lectures/2026-11-24/notes.md` 第 1 點，[00:08:01]–[00:09:01]）。
- 已交的 proposal v2 規劃 **design spec 時做到 Tier 2**、freeze 時做到 Tier 4（[proposal_v2.html](../final-project-proposal/proposal_v2.html)）。目前 leaderboard 上 T2 第一名 269.6 images/s、T1 第一名 229.7 images/s（`digests/2026-12-02.md`）。
- 12 個 conv shape class：stem K = 147、downsample K = 64／128／256 不能被 tile 寬度整除，要做 bounds check；stage 4 每張圖只有 M = 49，要靠 batching 填滿 T4；每個完整 3×3 conv 都是 115.6 MMAC（spec §2）。
- 在 batch 64 下，explicit im2col 每個 stage-1 conv 的 A 矩陣約 462 MB，寫和讀回的時間跟 GEMM 本身差不多；NCU 會看到一個 bandwidth-bound kernel 旁邊一個 compute-bound kernel，這就是 implicit GEMM 的理由（spec §9）。

## 注意事項
- 格式：**PDF 或 Word Docx**（spec.md「Format」）。
- 第 2 部分要點出用了哪些「from class」的技巧（spec.md「Contents」第 2 段），名稱最好跟上課用語一致（naive、phased-tiled、privatization、coarsening、register tiling、tensor cores）。
- 第 4、6 部分的對象指定是 **T0 starter kit** 的 kernel（`conv_direct.cu`、`conv_im2col.cu`），不是自己改過的版本（spec.md，12/2 版特別加上「T0 starter kit」）。
- GPU kernel 計時用 CUDA Event timers（spec.md）；NCU 的結果放第 6 部分，不是當計時用。
- 第 7 部分：有明顯落差才需要比對（原文「Compare any significant timing deviations」）。
- 老師強烈建議從 NCU 自動給的最高優先建議開始調（spec.md 最後一段，原文用 STRONGLY）。但 NCU 有時會報**假的 bank conflict**（L1 和 shared memory 共用硬體造成），用 SASS view 的 L1 Wavefronts Shared Excessive 確認是 0 就跳過，往下一項看（`gpu/lectures/2026-11-24/notes.md` 第 9 點，[00:27:00]–[00:31:00]、[02:40:01]）。
- Profile starter：`--launch-count` 用 20（direct）或 40（explicit im2col 每層 2 個 kernel）；用 debug set、batch 8，**不要在 val set 上 profile**（`gpu/lectures/2026-11-17/notes.md` 第 16 點，[03:21:03]–[03:23:02]）。
- 計時：專題 harness 已經內建 CUDA event timer，要多加 timer 可以用講義 p50–p52 的 `Timer` class；不要用 disable-timing 的 flag（`gpu/lectures/2026-11-17/notes.md` 第 13 點，[03:06:03]）。Engine 的 `timing.json` 只量 compute（從第一個 normalize 到最後一個 top-k），不含 H2D／D2H（spec §6）；和 host timer 比對時這是落差的可能來源之一。
- Grader 只 build sm_75：設計裡別用 T4 沒有的指令（`cp.async`、bf16、m16n8k16 fp16 MMA shape、wgmma、thread-block cluster），也不能用現成的 CUDA 運算函式庫，名字連出現在註解裡都會被擋（spec §8）。寫 design spec 時這些可以當成 risk 列出。
- Register tiling 的 array 索引在展開後都要是編譯期常數，否則會 spill 到 local memory（其實在 global memory）；tile 大小做成 template 參數。Tuning matrix 的 register 用量可以用 `ptxas -v` 看（`gpu/lectures/2026-11-24/notes.md` 第 6、8 點；L8 講義 p26、p54）。
- Final project 不要求 bounds check 和完整錯誤處理，可以假設課程給的尺寸（L8 口述，`gpu/lectures/2026-11-24/notes.md` 第 5 點，[00:43:01]）；但 spec §2 的 shape class 有 K 不整除 tile 的情況，設計時還是要處理。
- `--tier` 是自己宣告的，staff 會拿 design spec 和 final report 驗證，可能改判（spec §8）。所以 design spec 寫的 kernel 設計要和實際提交的 tier 對得上。
- Late days：design spec 在時程表上**沒有**標「*」，可以用 late day（spec §1；每人 7 天，週末算 1 天，`gpu/lectures/2026-10-27/notes.md` [00:10:02]）。Canvas lock 是 12/14 11:59 PM PST。

## 和上課內容的關聯
- **Design Spec 的口頭說明**：L8（11/24），[`gpu/lectures/2026-11-24/notes.md`](../../lectures/2026-11-24/notes.md) 重點摘要第 1–2 點，講義 p3–p4。
- **Conv → GEMM（direct、im2col、explicit／implicit GEMM、arithmetic intensity、roofline、BN folding、epilogue fusion）**：L7（11/17），[`gpu/lectures/2026-11-17/notes.md`](../../lectures/2026-11-17/notes.md) 重點摘要第 3–12 點，講義 p6–p49。D1 direct conv 對應 `conv_direct.cu`，E1／E2＋E3 explicit GEMM 對應 `conv_im2col.cu`，I1／I2 implicit GEMM 對應 T2。L8 補充：starter 的 `conv_im2col` 其實是 im2row（L8 筆記第 11 點）。
- **CUDA Events**：L7 第 13 點，講義 p50–p52。
- **Starter kit 的 NCU demo**（direct conv AI ≈ 67、load 16 sectors/request、「uncoalesced global accesses」提示；im2col transform 沒有 FMA）：L7 第 16 點，[03:24:01]–[03:28:03]。第 6 部分可以直接從這裡開始。
- **Host 計時（`QueryPerformanceCounter`／`QueryPerformanceFrequency`）**：L3（10/20），[`gpu/lectures/2026-10-20/notes.md`](../../lectures/2026-10-20/notes.md) 第 82 行附近（講義 p75–p76），HW2 用過。
- **Occupancy、launch configuration、tiled MMULT 邊界檢查、NCU GUI**：L4（10/27），[`gpu/lectures/2026-10-27/notes.md`](../../lectures/2026-10-27/notes.md) 第 2–5、10–11 點。Tuning matrix 的 block 大小、register／SMEM 用量和 occupancy 的關係在這裡。
- **Shared memory、bank conflict（padding、XOR swizzling）、L1TEX／L2、NCU memory chart**：L6（11/10），[`gpu/lectures/2026-11-10/notes.md`](../../lectures/2026-11-10/notes.md) 第 4–8、11 點。
- **Thread coarsening、1-D／2-D register tiling（K4、K5）、`__launch_bounds__`、occupancy 取捨、MIO throttle**：L8（11/24），[`gpu/lectures/2026-11-24/notes.md`](../../lectures/2026-11-24/notes.md) 重點摘要第 3–10 點，講義 p5–p56。K5 的參數（BM = BN = 128、BK = 8、TM = TN = 8、256 threads）可以直接當 tuning matrix 的起點；老師說 implicit GEMM 以 K5 為起點（第 7 點，[01:46:01]–[01:48:02]）。
- **Tensor cores（T4）**：L9（12/1），講義 `Au26_GPUCompute_L9_TensorCores-T4_v3.pdf`（Canvas Files，另有 `_w_notes` 版），錄影在 SharePoint（`digests/2026-12-02.md`），**筆記還沒整理**。
- 已做過的 tiled GEMM 和 NCU 分析：[HW3](../hw3/README.md)、[HW4](../assignment-4-memory-access-patterns-mmul/README.md)。
- NCU metrics 清單：專題 spec §9「Measure as you go: the Nsight Compute checklist」，proposal 第 4 部分已經列過（[../final-project-proposal/README.md](../final-project-proposal/README.md)）。

## 還不確定的地方
1. **截止日**：Canvas 12/6（日）11:59 PM PST（12/2 才改），L8 口述 12/4，L7 講義 p53 和專題 spec 都是 12/2。Canvas 的改動比 L8 口述晚，採信 12/6；老師還沒在課堂或 Teams 正式宣布延到 12/6（12/1 課堂聊天可能有，晨報沒讀到，`digests/2026-12-02.md`）。
2. **要不要 pseudocode**：12/2 版 Canvas 第 1 項拿掉了「and pseudocode」，但 L8 老師口頭說要附 pseudo code（`gpu/lectures/2026-11-24/notes.md` 第 2 點，[00:19:04]）。依可信度規則課堂口述優先，附上最保險。12/1 課堂聊天有同學問「已經開始寫 pseudocode 還能不能交」，沒有老師回覆（`digests/2026-12-02.md`）。
3. **「Part #3」指哪一段**：Canvas 原文的清單沒有編號。照本摘要的分法第 3 部分是 tuning matrix，不含計時；有 host timer 和 CUDA Events 的是第 4–5 部分。推測原本的編號是把摘要＋描述算一段，「Part #3」就是 baseline／CPU 計時那段。
4. **兩份要求不一樣**：Canvas 原文重在摘要、tuning matrix、T0 baseline 和 CPU timing、starter 的 NCU 分析、計時比對；專題 spec §10 重在 decomposition、index math、epilogue、每個 shape class 的 AI／roofline 預測、memory plan、risks。原文沒說哪份為準，兩邊都寫最保險。
5. **「CPU reference verification versions of each kernel type」**：starter kit 有 `CPU_EMULATION` build 選項，`check.py` 是拿 pack 裡的 reference activations 比對（spec §6）。原文沒說 CPU 版本要自己寫，還是用 CPU emulation build 量就可以；「various dataset sizes」指的是 debug／dev／val set 還是 batch size 也沒說。
6. **Host timer**：原文寫「windows high performance timer API」；AWS T4 的 image 是 Windows（L8 提到 `C:\resnet18\resnet18_pack`），本機 WSL 不是，`std::chrono` 兩邊都能用。
7. **比重**：Canvas 上 15 pts（原 21）；10/6 課堂說 design spec 佔專題 30%，11/10 改說 final code、presentation、report 比重相同且佔大部分；專題 spec §1 只寫「Grading weights and the late-day policy are announced separately by the instructor.」（`gpu/assignments.md`）。
8. **一組交一份還是每人各交**：原文沒寫。Tier Submissions 是一人交、全組算（L8 [00:11:00]），這份可能也一樣。
9. **頁數上限**：proposal 限 2 頁，design spec 原文沒寫。
10. **Tier 對應**：L8 老師口述（「I believe」）的 tier 和專題 spec 對 T2、T5 的定義不同（`gpu/lectures/2026-11-24/notes.md`「還要釐清的問題」第 3 點）。Design spec 寫 tier 規劃時以 spec 為準比較安全。

## 改版紀錄
| 日期 | 變動 |
|---|---|
| 2026-11-25 | 第一次整理 |
| 2026-12-02 | Canvas 說明文字改了：第 1 項拿掉 pseudocode；baseline 和 NCU 分析限定 T0 starter kit kernel；GPU 計時改成只用 CUDA Event timers；新增「和 Part #3 的計時比對」。due_at 2026-12-05T07:59:59Z → 2026-12-07T07:59:59Z（12/4 → 12/6 11:59 PM PST）。另依晨報更新分數 21 → 15 pts、lock 12/15 → 12/14，補上 L8 筆記的關聯 |

GPU 課禁止用 AI 產生作業解答
