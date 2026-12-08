# Design spec 與實作對照（2026-12-07 4:30 AM PST，engine t5 @ f67616f）

spec 指 `design_spec.md`（12/2 版，Canvas 已交）。「依據」欄是改變的量測來源，細節在 engine repo（`D:\Repos\Au26_GPU_FinalProject_ResNet18`）的 `notes/T4.md`、`notes/T5.md` 和 `meas/`。T4 數字若沒另外註明，都來自 12/7 在 EC2AMAZ-7PFQSTH 上的量測：
- sweep：`meas/t5-aws/20261207T114931Z_EC2AMAZ-7PFQSTH/`
- A/B：`meas/t5-aws/20261207_ab_t5{j,k,l}_t4_*`

A/B 的數字是 interleaved、每輪輪換順序、同一輪內配對比較，b250 steady 是 2+10 passes。

報告和發表還缺哪些 T4 數據，盤點在 engine repo 的 `notes/REPORT_T4_DATA.md`。

## 1. 各 tier 交了什麼

| Tier | Kernel | 交出（Pacific） | engine args, batch | T4 速度 |
|---|---|---|---|---|
| T0 | starter `conv_direct` | 11/22 9:43 PM | fp32, 32 | 18.6（官方） |
| T1 | K1：im2row ＋ 32×32×32 SMEM-tiled SGEMM，fused epilogue | 12/2 9:56 PM | fp32 `--conv tiled`, 100 | 198.5（grader mode，12/7 tier ablation） |
| T2 | K2：implicit GEMM，chunk loader，channel-outer K order | 12/3 11:04 PM | fp32 `--conv implicit`, 100 | 258.9（同上） |
| T3 | K3：K2 ＋ 2-D register tiling（128×128 / 128×64，8×8 per thread） | 12/4 12:19 AM | fp32 `--conv regtile`, 100 | 1,049.4（官方）；1,068.8（12/5 自己的 sweep，steady） |
| T4 | K4：fp16 `mma.sync.m16n8k8` implicit GEMM，XOR swizzle，fp32 accumulate | 12/5 4:00 PM | fp16 `--conv tc --dbuf off`, 250 | 3,876.0（grader mode） |
| T5（已交） | T4 ＋ fusion（stem＋maxpool、head、patch kernel、staged epilogue …） | 12/6 3:22 AM（attempt 6） | fp16，不帶 args，250 | 5,771.2（grader mode） |
| T5（重交） | 見第 2 節 | 12/7 5:05 AM（attempt 7，f67616f） | fp16，不帶 args，250 | **6,705.8**（grader mode） |

- 官方數字來自 leaderboard。board 最後更新是 12/4 10:25 PM PST，T4 和 T5 還沒評分。
- T1、T2 和 T3 在同一輪評分，board 只留每隊最好的一筆，所以 T1、T2 沒有官方數字。
- T1、T2 的數字來自 12/7 晚上的 tier ablation：所有 tier 在同一台 instance（EC2AMAZ-1OCTK6A）上，用 grader 方式量 4 rounds（`meas/t5-aws/20261207_ab_t5r_t4_b250_grader/`）。
  - 同一次量測的其他 tier：T0 18.6、T3 1,065.5、T4 3,792.5、T5 已交 5,584.2、f67616f 6,652.2。
  - T0 和 T3 和 board 相符。早上用 nsys GPU 時間估的 T1 約 198、T2 約 261（`meas/t5-aws/20261207_nsys_tiers/`）也相符。

## 2. 對照表

| 項目 | spec 寫的 | 實際做的 | 為什麼不同 / 依據 |
|---|---|---|---|
| 時程 | T1 12/6 … T4 tuned 12/12–14，T5 只在 T4 穩定後才做 | T0–T5 在 11/22–12/6 交完。T5 繼續調到 12/7（T4 session 2–7） | 進度比計畫快 |
| 最終 engine | T4 fp16 過 gate 就交 fp16，否則交最好的 fp32 tier | fp16 T5，一個 engine 包含所有路徑（`--conv direct/tiled/implicit/regtile/tc`） | fp16 在 T4 過 gate |
| 預設 batch | 100 | 250（T4、T5 都是） | 12/6 T4 session 2：b250 比 b100 快 0.8%。12/7 早上用 f67616f 量，兩者在誤差內打平（grader 6,706 對 6,724，steady 6,792 對 6,803）；b500 是 6,685。12/7 晚上 grader 18 rounds：b250 比 b100 +1.3%（95% 區間 −3.0 到 +5.6%，11/18 輪勝），不比 b100 差，**維持 250** |
| K1（T1） | 32×32×32，one output per thread，W tile 轉置 ＋ padding | 照 spec | — |
| K2（T2） | implicit gather，16 / 32 tile 依 shape 選 | 照 spec（`--tile`，預設依 shape 查表） | — |
| K3（T3） | 128×128 / 128×64，BK 8，8×8，padding 或 swizzle | 照 spec，用 padding（每列補 4 個 float） | fp16 regtile 在 debug image 4 的 top-5 對調（T4 12/5），所以 fp16 只走 tc |
| K4 tile（stride-2 conv1，"gathering kernel"） | 128×128、128×64，256×64 是候選 | 128×128（N ≥ 128） | T4 engine 時期：256-row tile 在 T4 慢 1.2–2.8% |
| K4 SMEM layout | 80-byte padded rows 或 XOR swizzle | XOR swizzle（chunk q ^ ((r>>1)&3)），不 padding。patch kernel 在寬度 < 32 時改用 t-swizzle（`--patch-tswz-w 32`） | 兩個 stage 只要 32 KB，每個 SM 放得下 2 個 block。t-swizzle：T4 +0.6 到 +0.9%（tswz8 −2.3%） |
| K4 SMEM stages | 1 stage padded、2 stages swizzled 都測 | T4 交的是 `--dbuf off`（1 stage）；T5 預設 2 stages | T4 engine：1 stage 在 T4 快約 3%；T5 kernel 換完後只剩 stride-2 / 1×1 用到 stages，2 stages 快 0.9%（12/6） |
| K order | channel tile outer | 照 spec | `--korder tap` 在 T4 慢 5.9%（12/5 sweep） |
| Raster order | N-tile-major，raster group 1 / 8 / 32 | M-tile-major（`--raster m`）＋ evict-first（`--st-cs`、`--patch-cs`）＋ stride-1 conv 每 2 個 N tile 一組（`--raster-g 2`，12/7 起預設） | T4：`--raster n` −3.4%、`s2` −1.9%、evict-first 關掉 −1.2%；`--raster-g 2` +0.7 到 +0.8% |
| 3×3 stride-1 conv 的輸入 | chunk loader 從 global 讀 | patch kernel：每個 channel group 把輸入 patch 讀進 SMEM 一次，stage 1–4 都用（`--patch-min-h 7`） | 第一版 T4 +4.6%（stage 1–3）；加上 stage 4 ＋ t-swizzle 再 +1.4 到 +1.6%（`pmh14` −3.3%） |
| Stage 1 tile | 128×64（256×64 候選） | patch kernel 256×64，8 warps，每個 warp 64×32（`--patch-bm 256`） | 每個輸出的 W 流量減半；T4：`bm128` −4.0% |
| Stride-2 conv1（gathering kernel） | 共用 chunk loader | FastLoader 每個 pixel 一個 element index ＋ tap mask；MMA 的 ldmatrix 位址只算一次（`tc_tile_at`，542cbe6） | K loop 202 → 156 條指令；T4 上 MMA 那一半值 +0.6%（t5l 拿掉它 −0.61%） |
| Epilogue | 直接從暫存器 store | 經 SMEM staging，16-byte load/store；tile 放得下就一次寫完（57b9b90）；output store 和 skip load 都 evict-first | T4：staging +7.4%（DRAM 讀取 1,711 → 1,071 MB/batch）；one-pass 再 +0.8 到 +2.0%（3050 上反而 −0.7%） |
| Stem | implicit stem（4-channel normalize、kw padded）＋ maxpool 融合（T5） | 一個 kernel（`stem_pool`）：直接讀 uint8 影像並在 kernel 內 normalize（LUT）＋ conv ＋ maxpool；K tile 跳過全為 0 的 column 24–31（`--stem-k24`）；maxpool 直接比 half 的 bit pattern（f362def） | 超出 spec。T4：`--stem-input in4` −2.3%，`--stem-k24 off` −0.7% |
| Downsample | spec T5：「downsample sharing the block input read」 | 1×1 downsample 併進 conv2 當額外 K tile（`--ds-fold`，stage 2–4，預設開）。residual 只 round 一次，**bits 和 T4 engine 不同** | T4：`fold_off` −1.7%。開 ds-fold 後，stage 2 的 conv1＋ds pair launch（`--pair-ds`）就不再用到 |
| avgpool / FC / top-5 | 各一個 kernel；FC 走 K3/K4 GEMM | 一個 head kernel：avgpool（warp shuffle）＋ FC（轉置的 W，每個 logit 一條 fma chain）＋ top-5；每個 block 處理 8 張圖（`--head-images 8`，12/7 起） | T4 b100 nsys：T4 engine 的 fc＋topk＋avgpool 共 3.49 ms/batch，head 只要 0.138 ms |
| Launch 數 | 「fewer launches」 | 每 batch 18 個（stem 1、conv 16、head 1），整個 pass 錄成一個 CUDA graph | T4 engine 每 batch 超過 20 個；`--graph off` −0.3% |
| Per-shape tuning | 只有 tile / K order / raster 列在矩陣裡 | 依 shape 選：`patch_min_h` 7、`patch_tswz_w` 32、`patch_bm` 256、raster m ＋ group 2（stride-1）、ds-fold（stage 2–4）、`pair_min_h`、`cs_max_h` | 每項都在 T4 A/B 過（12/7 sweep 的「Every T5 switch alone」表） |
| 數值 | FP16 gate（§8），per-layer top5 是風險 | check.py `--layers` 4 種模式都 PASS，worst layer 3.17e-3，image 4 的 top-5 margin 1.570e-3（fold off 時是 5.512e-4）。dev gate PASS：logits max err 3.58e-2，top-1 agreement 100% | 想要和 T4 engine 的 bits 一致：`--ds-fold off --avgpool serial` |

## 3. 試過但沒採用（都在 T4 上決定）

| 項目 | T4 結果 | 處置 |
|---|---|---|
| stage 1 skip prefetch（000d67e）、4 個 patch load 同時在飛（09ca763） | 3050 上合計 +2.3%；T4 t5j 每一步 −0.13 到 −0.68% | 12/7 revert（92b3596）：b250 +0.31%、b100 +0.46% |
| `--patch-wdbuf`（patch kernel 的 W 用 2 stages） | −1.6% | option，預設關 |
| `--patch-n64`（Fable N2：stage 2–3 block-1 用 256×64） | −0.7% | option，預設關 |
| `--s2-taps 021`（Fable N4：stride-2 改 tap 順序） | 持平，而且 bits 不同 | option，預設關 |
| `--bias-init`（Fable N5） | 3050 上指令 +17.6 M，image 4 的 top-5 對調 | 放棄，沒 commit |
| N1 延伸（n1c、n1d）、8 個 patch load（pu8s1）、所有 skip prefetch（pfall）、3-D stem grid（grid3d） | −2.3%、−0.6%、−0.5%、−3.9%、持平 | 只保留成 `refs/exp/*` |
| two-pass epilogue（epi2） | 3050 上就輸 | 放棄 |
| whole-block fusion（stage 1 conv1＋conv2） | 用 T4 NCU 估算：stage 1 不受 DRAM 限制，halo 重算抵銷 DRAM 的節省，最多 1% | 沒做 |

3050 的 A/B 不能預測 T4 的結果，T4 有 70 W power cap。今天看到兩個方向相反的例子：
- one-pass epilogue：3050 −0.7%，T4 +0.8 到 +2.0%。
- t5j 那 4 步：3050 +2.5%，T4 −0.9%。

NCU 會固定時脈、每個 kernel 之間清空 cache，所以它的計時也不能代表 T4 實際跑的情況。以 T4 A/B 為準。

## 4. 速度（T4，12/7 sweep，5 rounds，grader mode）

| engine | b250 | b100 | 對 T4 engine | FP16 roofline（17,906） |
|---|---|---|---|---|
| T4 engine（declared args） | 3,876.0 | 3,888.6 | | 21.6% |
| T5 已交（t5sub） | 5,771.2 | 5,835.8 | +48.9% | 32.2% |
| **T5 f67616f** | **6,705.8** | 6,723.9 | **+73.0%** | **37.5%** |

- f67616f 對已交的 T5：b250 grader +16.2%，steady +16.9%。
- 不同 instance 之間差距約 10%：t5sub 的 b100 grader 在 T8G7N2G 是 5,335，在 GBE55RM 是 5,902。
- 12/7 晚上在另一台 instance（EC2AMAZ-1OCTK6A）上，所有 tier 一起量（grader，4 rounds）。f67616f 是 6,652.2，是 T0 的 358 倍。每一步都 4 輪全勝，和前一個 tier 比：

  | 步驟 | T0→T1 | T1→T2 | T2→T3 | T3→T4 | T4→T5 已交 | T5 已交→f67616f |
  |---|---|---|---|---|---|---|
  | 變化 | +967% | +30.4% | +312% | +256% | +47% | +19.4% |

- 同一台 instance 上，每個 tier 第一個 batch 的 Nsight Compute 也量了（`meas/t5-aws/20261207_ncu_tiers/`）。
  - 卡住 conv 的地方一路換：T0 是 L1 延遲，T1、T2 是 L1 和 LSU，T3 是 FMA，T4 以後是 L1/shared 加 tensor pipe。
  - f67616f 的 kernel 加總是 tensor-core 上限的 56%。

## 和 12/6 版的差別

- **改了**：
  - batch 的依據
  - raster：加上 group 2
  - patch kernel：擴到 stage 4，加上 t-swizzle 和 256×64
  - downsample：pair → ds-fold
  - head：每個 block 8 張
  - launch 數：20 → 18
  - gathering kernel
  - stem：k24 和 maxpool
- **新增**：第 1 節（各 tier）、第 3 節（沒採用的項目）、第 4 節（速度）。
