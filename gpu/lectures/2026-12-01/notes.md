# GPU Lecture 9 — 2026-12-01（Turing T4 的 Gen2 Tensor Cores：`mma.sync.m16n8k8`、fragment layout、tag trick；v1–v3 → v5 tensor core GEMM 的 kernel progression；把 GEMM 改成 ResNet-18 專題用的 im2row + tensor core 版本）

> 來源：transcript（Teams 自動逐字稿 `transcript.vtt`，約 00:00:06–03:00:30，約 3 小時；錄影檔 `Weekly Live Lecture-20261201_183100-Meeting Recording.mp4`，SHA-256 已比對）、slides（Au26_GPUCompute_L9_TensorCores-T4_v3_w_notes.pdf，Canvas file 156918683，63 頁，文字在 `slides.txt`；另有不含 notes 的版本 Au26_GPUCompute_L9_TensorCores-T4_v3.pdf，file 156907051）。閱讀章節：Reading Sets 頁面沒有 tensor core 專屬章節；Reading Set #6（PMPP Ch10 reduction、Ch11 scan，11/24 起）是給 L10 的。本講的 tiled GEMM 對應 PMPP 4th ed. Ch5–6（tiling、register/thread coarsening），deep learning 卷積轉 GEMM 對應 Ch16 §16.3–16.4（Reading Set #5）（自行對照；PMPP 4th ed. 沒有專門講 `mma.sync` PTX 的章節）。逐字稿是自動產生，專有名詞可能聽錯。
>
> 常見誤聽對照：Gem / gem kernel → GEMM；West MMA → WMMA；MMMA → MMA；LD matrix / load matrix → `ldmatrix`；insight compute / end site compute / N-Site → Nsight Compute / Nsight；SAS → SASS；M to row / into row / int to row / interrow → im2row；in to call / int to call → im2col；conf kernel → conv kernel；Little Indian → little endian；Rho Major → row major；Call a major → column major；`G&amp;T` → g & t（字幕的 HTML 跳脫，`A&amp;B`、`C&amp;D` 同理）；UN 32 / Uint 4 → `uint32_t` / `uint4`；load regis → `load_regs`；S.A. / SB → `sA` / `sB`；XR Swizzle / X or swizzling → XOR swizzle；FB32 → FP32；Arc 7.5 → sm_75（compute capability 7.5）；dash dash int → `--int`；16 by 18 → 16 by 8；Tse（單獨出現）→ So；EEP. 1A / Yu → step 1A / step 2；Kay → K。
>
> 錄影注意：錄影 18:31:00 開始，[00:00:06] 就開始上課。**這次沒有 pop quiz**（L8 已經是最後一次）。[01:45]–[01:55] 休息 10 分鐘，逐字稿空白。[01:13]–[01:30] 是 Nsight 除錯器現場 demo，[02:21]–[02:29] 和 [02:37]–[02:40] 是 NCU 和程式碼 demo（Visual Studio 一度顯示異常，改用 Notepad 開）。[03:00:30] 結束，比預定晚。

## 重點摘要

1. **Final Project 更新**（[00:03]–[00:14]；講義 p3–p5）
   - **Leaderboard**：已經有 Tier 0、1、2 的提交。有 by-tier 和 combined 兩個排名；老師預期 tier 越高越快（[00:03:05]–[00:05:00]；講義 p3）。
   - T0 的 throughput 照理應該都差不多，但有幾組明顯偏低，老師不確定原因（可能跟跑的機器有關）。不管怎樣，T0 不到 FP32 roofline 上限（超過 2,000 images/s）的 1%，空間很大（[00:05:00]）。
   - 已經有幾組進步超過 10 倍，**目前最快的是一個 T2 提交**。batch size 也是可以調的參數，最佳值可能跟 tier 有關。FP16 提交另外排一類，roofline 用 tensor core 上限算（[00:06:03]–[00:07:07]）。
   - Leaderboard 更新：自動化還沒做好，**至少每週五、週日更新**，希望之後更頻繁（[00:07:07]；講義 p3）。結尾說隔天（12/2）會再重新評分、更新 leaderboard（[02:59:03]）。
   - **發表時段已定案**，每組都有時段（講義 p4，和 sign-up 用的是同一張表）。**12/15（二）開始**；老師建議至少提前 10 分鐘上線測試設備（[00:07:07]–[00:08:00]）。
   - **Proposal 和 HW1–HW4 全部改完了**（[00:08:00]；講義 p3）。
   - **Design Spec 延到週日（12/6）**（[00:10:03]；講義 p3）。TA 反映大家卡在 Q1、Q2，所以：
     - Q1、Q2 就照目前知道的盡量寫，重點是想清楚設計和測試的考量（[00:09:04]；講義 p3）。
     - **拿掉 pseudo code 的要求**。有一組已經提早交而且附了 pseudo code，給了 extra credit；其他人附 pseudo code 也可以加分，但不再是必要（[00:09:04]–[00:10:03]、[00:14:02]）。**這和 L8 口頭說的「附 pseudo code」不同，以本講為準。**
     - **Q3 範圍改成只做 T0 starter 的 baseline**：計時和 profile，之後當作 T1 以上各 tier 的比較基準（[00:10:03]–[00:11:02]；講義 p3）。
     - Q3 GPU 端用 CUDA Event 計時；Q4 用 Nsight Compute。**Q4 新增第 2 小項**：比較 Q3 的計時和 NCU 量到的時間，差很多的話試著解釋原因（[00:12:02]–[00:13:01]；講義 p5）。
   - **T1 以上的提交開放到 12/15 5 PM，這是硬截止**：之後就開始發表，不希望有人拿別組的點子，所以程式碼在那時鎖定，之後只寫分析和 final report（[00:11:02]；講義 p3）。
   - 講義放在 Canvas Files，發表時段表也在講義裡（[00:11:02]）。

2. **為什麼有 tensor core、T4 有幾個**（[00:15]–[00:23]；講義 p6–p9）
   - T4（Turing，TU104）是 **Gen2 tensor core**：每個 SM 有 8 個（每個 sub-partition 2 個），全 GPU 共 320 個（[00:15:01]–[00:16:01]；講義 p7）。老師注意到 T4 剛好也對應專題的 **Tier 4（tensor core tier）**，不是故意的（[00:02:08]）。
   - Gen2 的 MMA 指令是 **warp 層級**，只能在一個 SMSP 裡做；Hopper（Gen4）、Blackwell（Gen5）會擴大到更大的範圍，但 MMA 這套 ISA 的基礎概念都一樣，所以值得從頭搞懂（[00:17:04]–[00:18:04]；講義 p7）。
   - Matrix multiply 可能是現在最重要的計算，所以 GPU 長出專用單元。`16×8 · 8×8 = 16×8` 是 128 個 dot product、**1,024 個 multiply-add，一條指令就做完**；一般 FP32 核心一個 clock 只做一個 FMA（[00:19:06]–[00:22:02]；講義 p8–p9）。
   - 講義 p9：T4 tensor core 65 TFLOP/s，FP32 只有 8 TFLOP/s（8×）；第一代 tensor core 是 2017 年的 Volta。「**Reuse is the whole game**」。

3. **Lane 的 g / t 拆法**（[00:23]–[00:26]、[00:49]–[00:59]；講義 p10、p20）
   - Tensor core 指令是 **warp-synchronous**：32 個 lane 一起進、一起出，有點像同步點。Lane 就是 warp 裡的 thread，tensor core 的文件常用 lane 這個詞（[00:23:02]–[00:25:01]）。
   - 把 32 個 lane 排成 8×4：**`g = lane >> 2`（列，0–7）、`t = lane & 3`（欄，0–3）**。例：lane 13 → g=3、t=1；lane 31 → g=7、t=3；lane 4 → g=1、t=0（[00:25:01]、[00:50:05]–[00:58:05]；講義 p20）。
   - 為什麼是 8×4：A 的一列有 8 個數，一個 lane 拿 2 個（一個 register），所以 4 個 lane 分一列（講義 p20）。

4. **`mma.sync.aligned.m16n8k8.row.col.f32.f16.f16.f32` 怎麼讀**（[00:26]–[00:31]；講義 p11–p12）
   - `mma`：matrix multiply-accumulate。`.sync`：整個 warp 一起執行。`.aligned`：輸入有對齊要求。`m16n8k8`：A 16×8、B 8×8、D 16×8。`.row.col`：A row-major、B column-major。最後四個型別依序是 **D、A、B、C**（[00:27:03]–[00:30:06]；講義 p11）。
   - **C 和 D 用同一組 register**，指令把新的乘積加到原本的值上；初值設 0 就是 `D = A·B`（[00:29:01]；講義 p11）。
   - 舊的 **WMMA** 已經過時，因為它把 layout 藏起來，擴展不到新架構；聽到 WMMA 可以直接跳過，用 MMA 語法（[00:26:01]–[00:27:03]）。
   - 講義 p12 寫的是 `m16n8k16`（K=16），老師說本課主要用 K=8 的版本（[00:31:00]）。講義 p12 補充：`.row.col` 是 m16n8k* 唯一合法的組合；lane 若 diverge，結果是 undefined，不是 0。

5. **數值格式：FP16 輸入、FP32 累加**（[00:31]–[00:37]；講義 p13–p14）
   - Turing 支援 FP16（從 Volta 就有）和 INT8/INT4/B1；TF32、BF16、FP64 tensor core 要到 Ampere，FP8 要到 Ada/Hopper。**本課只管 FP16 和 FP32**（[00:31:00]–[00:32:03]；講義 p13）。
   - 累加可以用 FP16 或 FP32，但**通常用 FP32**：兩個 FP16 的乘積在 FP32 是精確的，風險在沿 K 的長串加總（[00:32:03]–[00:33:05]；講義 p13–p14）。
   - **FP16 能精確表示的整數只到 2,048**（FP32 到 2²⁴ = 16,777,216）。測試要用整數值時要注意範圍（[00:34:01]–[00:35:06]；講義 p14）。
   - **Harness 用 −2..2 的整數**：乘積 ≤ 4，最大 K = 4,608 時總和 ≤ 18,432，遠小於 2²⁴，所以每個部分和都精確，tolerance 可以設 0（[00:35:06]；講義 p14、p61）。

6. **FP16 打包與 inline PTX 語法**（[00:36]–[00:44]；講義 p15–p16）
   - `<cuda_fp16.h>` 提供 `__half`、`__half2` 和轉換函式。`pack_half2` 把 `__half2` 用 `reinterpret_cast` 當成一個 `uint32_t`，**兩個相鄰的 FP16 塞進一個 32-bit register**（[00:36:03]–[00:38:06]；講義 p15）。
   - PTX 指令要用 **`asm volatile("..." : outputs : inputs : clobbers)`** 包起來。`%0 %1 …` 依序編號，先 output 再 input；同一個編號可以重複用（[00:39:00]–[00:41:08]；講義 p16）。
   - Constraint：`"f"` FP32 register、`"r"` 32-bit integer register、`"l"` 64-bit、`"n"` 編譯期常數；**`+` 是可讀可寫、`=` 是只寫**、沒有符號是唯讀（[00:41:08]–[00:42:00]；講義 p16）。
   - MMA 呼叫：`{%0..%3}` 是 D，`{%4,%5}` 是 A、`{%6}` 是 B，C 再寫一次 `{%0..%3}`（C = D）。D 都是 `"+f"`；A、B 是 `"r"`，因為是打包過的 FP16 pair（[00:40:03]–[00:43:01]）。
   - **不用自己寫**：老師會給能跑的範例程式，直接複製這些 wrapper（[00:44:05]）。
   - 講義 p16「三個會編譯過的錯誤」：`.shared` 指令拿到 generic pointer（要用 `__cvta_generic_to_shared` 轉）；該用 `"f"` 卻寫 `"r"`，bits 被當整數傳；沒加 `volatile` 而 output 沒被用到，整條指令被刪掉。

7. **Fragment layout：每個 lane 拿哪幾個數**（[00:44]–[01:06]；講義 p17–p23、p29）
   - **Fragment**：一個 lane 為一條 MMA 指令放在自己 register 裡的那一小塊 operand（[00:44:05]–[00:45:00]；講義 p17）。
   - 每個 lane 的 register 數：A（16×8 = 128 個）÷ 32 = 4 個 FP16 = **2 個 register**；B（8×8 = 64）÷ 32 = 2 個 FP16 = **1 個 register**；D（16×8 FP32）= **4 個 register**。共 7 個 register 換 1,024 個 multiply-add，一般核心是讀 3 個 register 換 1 個（[00:54:02]–[00:56:00]；講義 p19）。
   - **A**：`a[0] = {A[g][2t], A[g][2t+1]}`、`a[1] = {A[g+8][2t], A[g+8][2t+1]}`。lane 13 拿 A[3][2]、A[3][3]、A[11][2]、A[11][3]（[00:46:02]–[01:00:04]；講義 p21）。
   - **B 的角色對調**：g 選欄、t 選一對列，`b = {B[2t][g], B[2t+1][g]}`；lane 13 拿 B[2][3]、B[3][3]（講義 p22）。
   - **B 以 `Bt`（column-major）存**，讓 K 成為連續的那一維，一個 lane 的兩個 B 值才能一次 32-bit 讀進來。`.row.col` 的意思就是兩個 operand 都是 K 連續（[01:01:01]–[01:06:04]、[01:58:00]–[02:00:01]；講義 p22、p36）。老師在 [01:03:04] 說到一半更正自己：投影片左邊的彩色表是 B 本身，存進記憶體時是整個轉置。講義 p36 補充：**沒有任何一步真的做轉置**，host 直接把資料填成 `Bt[n][k]`；這和 `nn.Linear` 權重 `[out, in]` 的 layout 一樣，cuBLAS 叫它 TN GEMM。
   - **D 回來的 layout 跟 A 一樣**：`d[0],d[1] = D[g][2t..2t+1]`、`d[2],d[3] = D[g+8][2t..2t+1]`。所以一個 GEMM 的輸出可以直接當下一個的 A，不用經過 shared memory（[01:34:03]；講義 p23、p29）。講義 p23 說這就是 FlashAttention `softmax(QKᵀ)·V` 在 register 層級的技巧。
   - 講義 p23：形狀的由來是「K × 元素寬度 = 固定 bit 數」，所以每種 dtype 的 fragment 都是 A 2 或 4 個 register、B 1 或 2 個、C/D 固定 4 個。

8. **Little endian：記憶體和 register 看起來是反的**（[01:06]–[01:17]；講義 p24）
   - 記憶體裡位址往右增加，每個 FP16 內部是低 byte 在前（little endian）；放進 register 後，register 畫法是高 bit 在左，所以**整個值的順序看起來對調**，但 byte 本身沒有搬動（[01:07:08]–[01:09:01]；講義 p24）。老師也說這「incredibly mind warping」。
   - 規則：**較小的 index 放低 16 bits，較大的放高 16 bits**。「相信規則，不要相信圖」（講義 p24）。
   - 現場用 Nsight debugger 的 Memory 視窗示範：`F2 → half` 顯示為 0x1122，在記憶體裡是 `22 11`；打包成 `__half2` 後是 `22 11 44 33`（[01:09:01]–[01:17:02]；講義 p15）。

9. **Tag trick：讓 hex 直接顯示座標**（[01:17]–[01:31]；講義 p25–p30、p39）
   - FP16 在 [1024, 2048) 之間 exponent 固定，低 10 bits 就是 offset。設 **`A[r][c] = 1024 + 16r + c` → hex `0x64rc`**、**`B[k][n] = 1536 + 16k + n` → `0x66kn`**，hex 數字直接就是列和欄（[01:17:02]–[01:20:08]；講義 p25）。
   - Lane 5（g=1、t=1）：`a[0] = 0x6413 6412`、`a[1] = 0x6493 6492`、`b = 0x6631 6621`（register 裡高半在左，所以看起來是反的）（[01:20:08]–[01:23:01]；講義 p25、p30）。
   - 現場 demo：Nsight 的 Lanes 視窗切到 lane 5，Registers 視窗看到 R29 = `66316621`（B）；**但 A 的值找不到**，老師一時想不起原因，說之後會貼到 Teams（[01:24:02]–[01:28:06]）。程式跑完的 debug 輸出和投影片一致（[01:29:00]–[01:30:02]）。
   - 延伸練習：把 B 設成 identity matrix（`-DB_IDENTITY=1`），D 就等於 A，可以在 breakpoint 2 看到 lane 5 的 `d = {1042, 1043, 1170, 1171}`（[01:30:02]；講義 p29）。
   - 講義 p26：自己預測 lane 13 的三個 register，再跑 `./tc_singlewarp_v1` 對答案（答案在講義 p30：`0x64336432`、`0x64B364B2`、`0x66336623`）。
   - SASS 裡 MMA 編成 **`HMMA.1688.F32`**（H = half）（[01:35:03]；講義 p30）。
   - Visual Studio 小技巧：有多個 project 時，粗體的那個是 startup project，要右鍵「Set as Startup Project」，debugger 才會跑對的（[01:14:03]）。

10. **擴大規模：step 1A、1B、2**（[01:32]–[01:44]；講義 p31–p33）
    - **Step 1A**：沿 K 每次走 8，重複呼叫 MMA，因為 C = D，結果會一直累加進同一組 `d[]`（[01:32:03]–[01:38:00]；講義 p31）。
    - **Step 1B**：一個 warp 負責多個 16×8 輸出 tile，例如同一組 `a` 配 `b0`、`b1` 呼叫兩次，做出 16×16（[01:38:00]–[01:40:04]；講義 p31）。
    - **Step 2**：4 個 warp 排成 2×2 共用一個 32×32 block，A、B tile 放 shared memory。warp 0、1 共用 A 的列，warp 0、2 共用 B 的欄，**global memory 搬運量減半**（[01:40:04]–[01:41:02]；講義 p32）。
    - 層級：block of D（一組 warp + 一塊 shared memory）→ warp tile（幾個 16×8，accumulator 在 register）→ instruction tile（16×8×8，一條 MMA）（[01:42:00]–[01:43:02]；講義 p33）。

11. **Kernel progression v1–v3**（[01:55]–[02:30]；講義 p35–p48）
    - 講義寫「Five kernels」，**老師說實際只講四個：v4（register double buffering）併進 v5**（[01:44:00]、[01:55:11]–[01:57:06]；講義 p35）。
    - **v1**：每個 warp 一個 16×8 輸出 tile，fragment 從 global 直接手動載入，沿 K 迴圈。**K 必須是 8 的倍數、列方向是 16 的倍數，沒有 bounds check**（[02:00:01]–[02:03:02]；講義 p37–p38）。講義 p38 有「故意弄壞」的測試：拿掉 `a[1]` 的 `+8` → 第 8–15 列錯；A 和 B 都把 pair 順序對調 → 又會過（看的是一致性，不是順序）。
    - `--probe` 選項會印出每個 lane 的 fragment，可以拿來驗證（[02:04:02]–[02:05:02]；講義 p39）。
    - **v2**：每個 block 4 個 warp（128 threads）、32×32 tile，A、B 先合作搬進 shared memory。用 **`uint4` 向量化載入，編成 `LDG.128` / `STS.128`，一條指令搬 16 bytes**。每個 K-step 兩次 `__syncthreads()`（[02:06:04]–[02:09:01]；講義 p40–p41）。
    - **v2 的 padding**：`LDS = BK + PAD = 32 + 8 = 40` halves（80 bytes）。不加 padding（64 B 一列）會有 **4-way bank conflict**；80 B 時 `20g mod 32` 剛好錯開到 32 個不同 bank。可以把 PAD 改 0 自己用 NCU 量（[02:11:00]–[02:14:05]；講義 p41–p42）。
    - **v3**：**`ldmatrix`** 取代手動載入，一條指令從 shared memory 填好整個 fragment，不用自己算索引。`ldmatrix.x2` 一次載兩個 8×8（A 的上下半，或 B 的兩個 n8 tile）。SASS 從 4 個 `LDS.32` 變成 2 個 `LDSM.x2`（[02:14:05]–[02:20:03]；講義 p43–p45）。
    - ldmatrix 的 bank 規則：每 8 個 lane 一個 phase，`⌊addr/16⌋ mod 8` 要剛好是 0..7 的排列。80 B 的列寬一樣能過；**row stride 是 128 B 倍數會完全衝突（8-way）**（講義 p46）。**更好的做法是 XOR swizzle**，不用 padding、省下 shared memory，是 production 的做法（[02:20:03]–[02:21:01]；講義 p46）。
    - NCU 比較：**v2 比 v1 快三倍多**，v3 再更快，v1→v3 合計將近 4 倍（[02:21:01]–[02:22:06]、[02:29:05]）。講義 p48 的 sm_89 參考值：v1 1.85 ms、v2 0.63 ms、v3 0.53 ms（1024³）。
    - **v3 仍有的問題**：stall 主要是 barrier（無法避免）和 **MIO throttle**（shared memory 存取）。Shared **load** 因為 padding 沒有 conflict，但 **store（`STS.128`，global → shared）還有 bank conflict**，padding 只修好一種存取模式（[02:22:06]–[02:28:05]；講義 p52）。老師建議自己用 source correlation 追是哪個索引造成的（[02:28:05]–[02:29:05]）。
    - NCU 小技巧：編譯時開「Interleave source in PTX」，在別台機器 profile 也能看到 source 對照（[02:26:03]–[02:27:01]）。
    - 講義 p47：v3 的問題是**負責計算的 warp 也負責載入**，載入後馬上要用（存 shared），所以立刻 stall，算的時候也沒有東西在路上。Turing 的解法是 register double buffering（v4）；Ampere 有 `cp.async`。

12. **v5：T4 上的 production 規模 tensor core GEMM（`gemm_turing`，`tc_gemm_v4.cu`）**（[02:30]–[02:51]；講義 p49–p54）
    - **Block tile 128×128、BK = 32；8 個 warp 排成 2×4，每個 warp 64×32**；accumulator `acc[4][4][4]` = 每個 lane 64 個 FP32（[02:30:02]–[02:31:04]、[02:40:02]；講義 p50）。
    - **Prefetch**：先把下一個 tile 從 global 讀進 register（`load_regs`），在 MMA 計算的同時讓 LDG 在路上；算完再存進 shared memory（`store_smem`）。Turing 沒辦法 global 直接到 shared，要先經過 register（[02:31:04]–[02:32:01]、[02:42:06]–[02:44:03]；講義 p50–p51）。
    - `load_regs`、`store_smem` 是 **capture-by-reference 的 inline lambda**，會在原地展開，沒有函式呼叫的成本。更重要的是 register array 的索引都維持編譯期常數，**否則會 spill 到 local memory（實際在 global），效能全毀**（[02:33:00]–[02:34:03]、[02:41:02]–[02:42:06]）。
    - 改用 **`ldmatrix.x4`**，一次載 4 個 8×8 tile，指令數再減半；每個 k8 是 3 個 `ldmatrix.x4` + 16 個 MMA（[02:36:03]、[02:44:03]；講義 p50–p51）。
    - 所有迴圈都加 **`#pragma unroll`**，完全展開後編譯器能重新排序、交錯指令（[02:37:00]）。內層 compute 迴圈完全只用 register，沒有任何記憶體存取（[02:44:03]–[02:45:02]）。
    - 64 個 accumulator register 很吃 register，用 **`__launch_bounds__`** 確保能跑足夠的 block（[02:40:02]–[02:41:02]）。講義 p50：128 registers、0 spill、每個 SM 2 個 block。
    - 最後的 `__syncthreads()` 不能忘，確保算完才覆寫。真正的 GEMM 有算 alpha/beta 的 **epilogue；ResNet 可能用不到**（[02:46:02]）。
    - **還沒有 bounds check**，padding 造成的 store bank conflict 也還沒修（[02:47:01]、[02:51:00]）。
    - **Raster grouping**：調整 block 的執行順序，讓同時在跑的 block 共用 L2。`raster group size` 可設 1、8、32。**8192³ 時 group = 1 的 L2 hit rate 50%，改成 8 變 91%**；1024³ 時 group = 1 就有 97.3%，因為資料塞得進 L2。T4 的 L2 只有 4 MB，最佳值跟資料大小和 L2 大小都有關，要自己 tune（[02:47:01]–[02:51:00]；講義 p53）。
    - 講義 p53–p54 的量測（4096×4096×2048）：自然順序 4.69 ms / 14.6 TFLOP/s → grouped raster 3.57 ms / 19.2 TFLOP/s；stall 是 **mio_throttle 41.7%**、barrier 17.6%；tensor pipe active 44.7%；DRAM 66%；L2 hit 81.6%；shared store conflict 8.65 M。診斷是**被 shared memory 指令佇列卡住**。下一步三個改進：用 swizzle 取代 padding、加第二個 shared memory stage 減少 barrier、加大 warp tile 減少每個 MMA 的 ldmatrix。
    - 講義 p63：改良版 `gemm_turing2` 用 2 stage × 16 KB shared memory、214 registers/thread（0 spill）。T4 是 **70 W** 的卡，連續跑時 clock 會降（Kernel 1 1335 MHz、改良版 810 MHz，wall time 一樣，但每個 cycle 的工作量是 1.67×）；比較成績前要看 leaderboard 記錄的實際 SM clock。

13. **把 v5 改成 ResNet-18 專題用**（[02:51]–[02:59]；講義 p55–p63）
    - **建議先做 explicit im2row + tensor core GEMM**：就算是 explicit GEMM，只要用 FP16 tensor core，也會遠遠贏過寫得很好的 FP32 implicit conv GEMM（[02:51:00]–[02:52:04]）。
    - **用 im2row，不要用 im2col**：im2row 對應 **NHWC**，ResNet 權重本來就是這個 layout，不用轉置；用 im2col 要做一堆額外工作而沒有好處。**Starter 裡那個叫 im2col 的 conv kernel 其實是 im2row**（[02:52:04]–[02:53:02]；講義 p56–p57）。講義 p57 也寫：這裡的 im2row 就是專題「im2col」tier 的 explicit patch matrix。
    - 要自己寫 **im2row 轉換 kernel**，把資料交給 v5 GEMM（[02:53:02]、[02:55:00]–[02:56:05]；講義 p60）。講義 p60 的介面：`A[M][K_pad]` FP16、K 連續；欄 k 的順序是 `(kh, kw, c)`，c 最快；`K_pad = ⌈K/32⌉·32`；超出圖片或 k ≥ K 填 0；權重 `[C_out][kh][kw][C_in]` 本身就是 `Bt`。成本：stem + stage 1 在 batch 64 約 490 MB、約 3 ms，比它們的 GEMM 還久。
    - **哪些層會變快**：stem、L1 是 memory bound，FP16 只因資料量減半快 **2×**；stage 2 約 4×；**stage 3、4 是 compute bound，最多 8×**。20 個 conv 合計 3.9×（[02:53:02]–[02:54:02]；講義 p55、p57）。
    - **建議直接用提供的 FP16 權重**；也可以讀 FP32 權重再轉，但沒必要（[02:54:02]）。講義 p58 說兩種做法應該得到相同的 bits。不是每個地方都要 FP16，講義 p58 有清單。
    - **一定要加 bounds check**：各層的尺寸不會剛好是 tile 的整數倍，但要改的地方不多（[02:56:05]–[02:57:01]）。講義 p55：v5 要求 `M % 128`、`N % 128`、`K % 32` 都是 0，**batch 64 時只有 stage 2、3 符合**；stem 的 K = 147 要補到 160。
    - 講義 p59 的六個要求：任意 M、N；和 im2row 的 K-padding 約定；fused epilogue `relu?(acc + bias[n] + residual?[m][n])` 寫成 FP16 NHWC；N = 64 的層用 128×64 tile；每層至少 2 個 wave（填滿 40 個 SM）；**原始碼不能出現 vendor library 的名字（連註解都不行）**，交之前跑 scan。
    - **Compute Sanitizer**：先跑 `--tool memcheck`，再用 `--tool initcheck` 跑同樣的測試，用來確認 bounds check 和 padding 是對的（[02:57:01]–[02:58:03]；講義 p62）。講義 p62 列了三個要測的 shape：1568×128×64（M tail）、128×1000×512（N tail，FC）、128×64×160（stem 的 K_pad）。
    - **在 T4（sm_75）上 profile 和計分**：在別的 GPU 開發，可能在 T4 上跑不起來或不是最佳（[02:58:03]–[02:59:03]；講義 p63）。用 **`--int` 模式驗證整數精確結果**，範例程式裡有（[02:59:03]）。
    - 講義 p61 的測試原則：整數輸入、0 tolerance（「接近」就是錯）；一次只測一個功能；先過正確性才計時；先 profile 再最佳化。
    - 講義 p63：stage 4 在 batch 32 只有 52 個 block（1.3 wave），batch 64 有 2.5 wave，或用 split-K。H2D 也算在計時裡，batch 要夠大才攤得掉。
    - 老師說這些都講完，是希望大家能做到 **T4**（[02:59:03]）。

## 名詞解釋

- **Tensor core（TC）**：專做小矩陣 `D = A·B + C` 的硬體單元。T4 是 Gen2，每個 SM 8 個、全 GPU 320 個。
- **MMA / `mma.sync`**：matrix multiply-accumulate 的 PTX 指令。warp-synchronous，32 個 lane 一起執行。
- **m16n8k8**：A 16×8、B 8×8、C/D 16×8 的指令形狀；K 是被加總掉的 reduction 維度。
- **WMMA**：舊的 warp matrix API，把 layout 藏起來，已經過時。
- **PTX / inline `asm volatile`**：PTX 是虛擬 GPU ISA；用 `asm volatile` 在 CUDA C++ 裡直接下 PTX 指令。
- **SASS `HMMA.1688.F32`**：`mma.m16n8k8` 在 T4 上編出來的機器指令。
- **Lane / g / t**：lane 就是 warp 裡的 thread；`g = lane >> 2`（列群組）、`t = lane & 3`（組內位置）。
- **Fragment**：一個 lane 為一條 MMA 指令持有的那一小塊 operand。
- **`pack_half2` / `__half2`**：把兩個相鄰 FP16 當成一個 32-bit 值；較小 index 在低 16 bits。
- **`Bt`（column-major B）**：B 以 K 為連續維度存，`Bt[n][k] = B[k][n]`，實際上沒有做轉置。
- **Tag trick**：用 `1024 + 16r + c` 這種值，讓 FP16 的 hex 直接顯示座標，方便在 debugger 看 fragment。
- **`ldmatrix`**：從 shared memory 一條指令載入 1、2 或 4 個 8×8 FP16 矩陣，直接填好 fragment（`.x1/.x2/.x4`；SASS 為 `LDSM`）。
- **Vectorized load（`uint4`）**：一條指令搬 16 bytes（`LDG.128`、`STS.128`）。
- **Padding / XOR swizzle**：在 shared memory 列尾多加 8 halves 錯開 bank；XOR swizzle 不浪費空間，達到同樣效果。
- **Register double buffering / prefetch**：計算這個 tile 時，先把下一個 tile 讀進 register。
- **Raster grouping**：重排 block 的執行順序，讓同時在跑的 block 共用 L2 裡的資料。
- **im2row / im2col**：把卷積展開成 GEMM 的 patch matrix。im2row 每列一個輸出像素、K 連續，對應 NHWC。
- **K_pad**：把 K 補到 32 的倍數，多出來的欄位填 0。
- **Split-K**：把 K 維度分給多個 block 算，增加 block 數。
- **Wave**：GPU 一次能同時跑的 block 數；最後一輪不滿會讓很多 SM 閒著。
- **Compute Sanitizer**：CUDA 內建的檢查工具，有 memcheck、initcheck、racecheck、synccheck。

## 老師強調的地方（附逐字稿時間戳 [hh:mm:ss]）

- [00:02:08] 這是最後一堂能應用在 final project 的新技術內容；L10 還有新東西，但專題用不到。
- [00:08:00] 每組的發表時段已定案，從 12/15 開始，至少提前 10 分鐘上線。
- [00:09:04]–[00:10:03] Design spec 拿掉 pseudo code 要求，延到週日；附了仍可加分。
- [00:10:03] Q3 改成以 T0 starter 建立 baseline，之後當作各 tier 的比較基準。
- [00:11:02] 12/15 5 PM 是硬截止，之後程式碼鎖定，只寫分析和報告。
- [00:12:02]–[00:13:01] Design spec Q4 要比較 CUDA Event 計時和 Nsight Compute 的時間差異，並說明原因。
- [00:18:04] MMA 這套指令在後來的世代仍然適用，值得仔細搞懂。
- [00:26:01] WMMA 已經過時，直接用 MMA 語法。
- [00:33:05] 用 FP32 累加，避免長串 FP16 加總溢位。
- [00:35:06] FP16 精確整數只到 2,048；測試用整數時要留在安全範圍。
- [00:44:05] PTX wrapper 不用自己寫，直接用老師給的範例程式。
- [01:05:03] B 以轉置存放，是為了讓 K 連續、能一次讀兩個值。
- [01:09:01] 記憶體和 register 的順序看起來是反的，老師說「incredibly mind warping」。
- [01:28:06] 除錯器看不到 A 的 register，老師會想起原因後貼到 Teams。
- [01:34:03] 重點是 D 回來的 layout 和 A 一樣，而且 C = D，可以一直累加。
- [01:57:06] Tensor core 太快，資料供應也要更快，否則記憶體會變成瓶頸。
- [01:57:06]–[01:58:00] v5 是 final project ResNet GEMM 建議的起點。
- [02:12:00]–[02:13:00] 把 padding 拿掉自己量，會看到 4-way bank conflict。
- [02:20:03]–[02:21:01] Production 的做法是 XOR swizzle，不用 padding。
- [02:28:05] Padding 只解決了一種存取模式；store 的 bank conflict 留給大家自己追。
- [02:34:03] Register array 的索引不是常數就會 spill 到 local memory，一定要避免。
- [02:44:03]–[02:45:02] 內層 compute 迴圈完全只用 register，才能讓 tensor core 跑到最快。
- [02:50:02]–[02:51:00] Raster group size 要依資料大小和 L2 大小調。
- [02:51:00] 即使是 explicit GEMM，FP16 tensor core 也會遠遠贏過 FP32 implicit GEMM。
- [02:52:04] 強烈建議用 im2row，不要用 im2col；starter 裡的 im2col kernel 其實就是 im2row。
- [02:54:02] 用提供的 FP16 權重，不需要自己轉。
- [02:56:05]–[02:57:01] GEMM 一定要加 bounds check，但要改的地方不多。
- [02:58:03] 一定要在 T4（sm_75）上測試和 profile。
- [02:59:03] 用 `--int` 模式驗證整數精確結果。

## 和作業 / 考試的關聯

- **GPU Project Design Spec（12/6 日 11:59 PM PST，15 pts，未交）**：本講修改了要求，見重點摘要第 1 點。
  - Q1（每個 kernel 變體的摘要）、Q2（tuning matrix）照目前所知盡量寫；**pseudo code 不再必要**（附了有 extra credit）。
  - Q3：只要做 **T0 starter** 的 baseline 計時，GPU 端用 CUDA Event。
  - Q4：對 `conv_direct.cu`、`conv_im2col.cu` 做 NCU profiling，並**新增「比較 Q3 計時和 NCU 時間差異」**。
  - 如果要在 Q1/Q2 規劃 T4 tier，本講的 v5 設計（128×128×32 tile、8 warp、`ldmatrix.x4`、prefetch、raster group）、六個要求（講義 p59）和測試矩陣（講義 p61）可以直接當內容。
  - `gpu/assignments.md` 已記 12/6、15 pts，和本講一致。
- **Project leaderboard freeze＋code / Final Project Tier Submissions（12/15 二 5:00 PM PST，硬截止）**：老師再次強調之後程式碼鎖定。
- **Project T4（tensor core tier）**：本講就是 T4 的全部內容。建議路線：im2row kernel + v5 GEMM 加上 M/N tail predication、K_pad、fused epilogue（bias/residual/ReLU，FP16 NHWC）、N = 64 用 128×64 tile；用 `--int`、Compute Sanitizer memcheck/initcheck 驗證；在 AWS T4 上 profile。**提醒：本筆記整理的是老師的講解和講義，專題程式要自己寫。**
- **Project 發表（12/15–12/17）**：時段已定案（講義 p4），記得查自己的時段，提前 10 分鐘上線。
- **Project Final Report（12/17 四 11:59 PM PST）**：Design spec 的 T0 baseline 會在 final report 裡拿來和 T1 以上比較（講義 p3）。
- HW1–HW4 和 Proposal 都已經改完（[00:08:00]）。

## 還要釐清的問題

- **範例程式在哪裡**：老師說會給 `tc_singlewarp_v1.cu`、`tc_intro_v2.cu`、`tc_gemm_v4.cu`（講義上的檔名）等範例（[00:44:05]、[01:13:03]、[02:04:02]），但沒說放 Canvas Files 還是 Teams。12/2 晨報只看到 L9 講義，要再查。
- **Debugger 看不到 A register 的原因**：老師說之後會貼在 Teams（[01:28:06]）。
- **發表時段**：講義 p4 是發表時段表（文字擷取不到內容），要打開 PDF 或 sign-up 表確認自己這組的時間。
- **Bounds check 的說法前後不同**：L8 說 final project 可以假設課程給的尺寸、不要求 bounds check（`gpu/lectures/2026-11-24/notes.md` 第 5 點），本講則說 GEMM **一定要加** bounds check（[02:56:05]–[02:57:01]）。差別在 tensor core GEMM 的 tile 是 128×128，ResNet 各層的 M、N 不會剛好整除（講義 p55），所以 T4 要以本講為準。
- **Store bank conflict 的程度**：講義 p52 寫 `STS.128` 是 2-way（實測 8.65 M 次），老師口頭提到「eight-way」（[02:28:05]），逐字稿這段不清楚，以講義為準。
- **v4 是否單獨存在**：講義 p35 列了 v4（register double buffering），但老師說跳過、併進 v5（[01:55:11]）。範例程式裡可能還是有 v4，可以自己比較。
- **「K % 64」**：講義 p55 說 shared harness 要求 `K % 64`，但 v5 本身只要 `K % 32`；用 harness 測 stem（K_pad = 160）時會不會被擋，要看範例程式。
- **Leaderboard 評分機器**：T0 的 throughput 有幾組偏低，老師不確定原因（[00:05:00]）；比較成績時要看 leaderboard 記錄的 SM clock（講義 p63）。
