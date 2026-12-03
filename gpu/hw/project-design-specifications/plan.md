# Design Spec 工作規劃（Project-Team-13）

> 2026-12-02 整理。作業摘要在 [README.md](README.md)（排程維護），英文草稿在 [design_spec.md](design_spec.md)，shape class 的數字由 [shape_table.py](shape_table.py) 算出（`python shape_table.py [--batch 32]`）。這份是給組內用的規劃，不用交。

## 1. 要交什麼

| 項目 | 內容 |
|---|---|
| 截止 | **12/6（日）11:59 PM PST**（Canvas `due_at` 2026-12-07T07:59:59Z）。Canvas lock 2026-12-15T07:59:59Z = **12/14（一）11:59 PM PST**。可以用 late day（spec §1 沒標 *） |
| 分數 | 15 pts。Canvas 上**沒有 rubric**（2026-12-02 用 API 查過 `rubric: null`） |
| 誰交 | Canvas 是 **group assignment**（`group_category_id` 245320，`grade_group_students_individually: false`）：一個人交，全組同分。可以重交（`allowed_attempts: -1`） |
| 格式 | **PDF 或 Word Docx**。Canvas 也開了 text entry，但原文指定 PDF／Docx，交檔案 |
| 頁數 | 沒有上限（proposal 才限 2 頁）。建議 6–10 頁，表格為主 |
| pseudocode | **不用**。L9（12/1）老師拿掉了這項要求，但附了**有 extra credit**（`gpu/lectures/2026-12-01/notes.md` 第 1 點，[00:09:04]–[00:10:03]、[00:14:02]）。草稿已附兩段短的 |

### 內容清單（L9 講義 p5 的 Q1–Q4，加上專題 spec §10）

L9 講義 p5 把 Canvas 原文編成 Q1–Q4，所以 Canvas 第 4 項的「Part #3」就是 **Q3（baseline 計時）**。README「還不確定的地方」第 2、3 點已經由 L9 解決。

| Q | 要交的 | 老師 12/1 的說法 | 草稿章節 |
|---|---|---|---|
| Q1 | 每個 kernel variant 的摘要：input data type、GPU memory、架構功能、上課教過的 pattern（naive、SMEM、phased-tiled、privatization、coarsening、register tiling、tensor cores） | 「do the best you can given what you know now」，重點是想清楚設計和測試 | §2 |
| Q2 | Tuning／optimization matrix：grid／block、SMEM／register tile、register 和 SMEM 用量、其他參數（係數放哪、L1／L2） | 同上 | §4 |
| Q3 | **只做 T0 starter** 的 baseline 計時表；CPU reference 版本的時間；host 用 Windows high-performance timer 或 `std::chrono`，量不同 dataset 大小；GPU 用 CUDA Events | 範圍縮小成 T0，之後 final report 拿來和 T1 以上比 | §5 |
| Q4 | Starter 的 `conv_direct.cu`、`conv_im2col.cu` 的 NCU 結果：NCU 給的主要建議和 estimated speedup；**Q4.2：和 Q3 的 host／CUDA Event 時間比，差很多要解釋** | Q4.2 是 12/1 新加的 | §6 |
| spec §10 | 每個要換的 kernel：decomposition（grid／block／tile）、data layout 和 index math、epilogue、**每個 shape class 的 AI 和 roofline 位置**、memory plan、risks＋fallbacks；work breakdown 有變要更新 | `--tier` 是自己宣告的，staff 會拿 design spec 對（spec §8） | §2、§3、§7、§8 |

沒有 rubric，所以每一項都要有明確的小標題，讓助教一眼對得到。

## 2. 現況（12/2）

- 只交了 T0（11/22），leaderboard FP32 Tier 0 第 10 名、18.6 images/s、0.83% roofline。各 tier 第一名：T2 269.6、T1 229.7 images/s（11/28 那輪）。
- Proposal 寫「design spec 時到 T2、freeze 時到 T4」。T2 沒趕上，**草稿裡的 tier 時程要改**。
- **Engine repo（12/2 開）**：private [mileschintw/Au26_GPU_FinalProject_ResNet18](https://github.com/mileschintw/Au26_GPU_FinalProject_ResNet18)，本機 `D:\Repos\Au26_GPU_FinalProject_ResNet18`。`main` 是原封不動的 kit v07（tag `t0`，commit 時間用 T0 打包的 11/22 21:43 PST）；`meas` branch 是量測 patch（不提交）。每交一個 tier 打一個 tag（`t1`、`t2`…）。組員的 GitHub 帳號還沒加。
- **Q3／Q4 已在本機 RTX 3050 量完（12/2 晚上）**，數字已填進草稿 §5、§6。kit v07 和 pack 放在 repo 外的 `D:\resnet18\`（`kit\`、`pack\resnet18_pack\`、`meas\`），兩個 SHA-256 都和 spec 一致，`check.py --layers` PASS。原始資料和表格在 [measurements/](measurements/)；NCU 報告（`.ncu-repz`，68–82 MB）太大，留在 `D:\resnet18\meas\ncu\`，之後放組內 engine repo。
- 量到的重點：starter 只用到 GPU 約 0.5%（44 GFLOP/s）；im2col 路徑比 direct 快 1.32 倍，全部來自 stage 4；stage 4 的 filter 9.4 MB 塞不進 L2（3050 1.5 MB、T4 4 MB），L2 hit 掉到 23%；每個 conv load 都是 16.4 sectors/request（理想 4）；NCU 第一名建議是 UncoalescedGlobalAccess（time-weighted 約 80%）；NCU 和 CUDA Event 差 1.08 倍，完全來自 NCU 把 SM clock 鎖在 1,820 MHz，memory-bound 的 stage 4 不受影響。

## 3. 要做的設計決定（附建議）

前 4 項會影響整份 spec 怎麼寫，要先跟 Chun-Wei、Eric 對過。

| # | 決定 | 建議 | 理由 |
|---|---|---|---|
| D1 | Tier 路線和每天一次的提交排程 | **FP32：T1 → T2 → T3；FP16：T4 另外一條線，兩邊同時做**。建議排程：12/6 T1、12/8 T2、12/10 T3、12/12 T4、12/13–14 tuned 版、12/15 早上最後一筆（5 PM freeze） | L9：explicit im2row＋FP16 tensor core GEMM 會遠遠贏過寫得很好的 FP32 implicit GEMM（[02:51:00]）；老師說講完這些是希望大家做到 T4（[02:59:03]）。每天只能交一次，每包只能放一個 tier（L8 [00:09:01]） |
| D2 | T2／T3 怎麼疊 | T2 = 把 T1 tiled kernel 的 A-tile loader 換成 implicit gather（共用一個 `gather_a()`）；T3 = 把 core 換成 K5 的 2-D register tile，gather 不動 | 每一步只改一個地方，每一步都能單獨過 `check.py --layers`、單獨交 |
| D3 | Batch size | 主力 **64**，每個 tier sweep {32, 64, 128} | Stage 4 每張圖 M = 49；B = 64 時 128×128 tile 有 100 個 block（B = 32 只有 52，1.3 wave，L9 p63）。dev 500 張 = 7×64＋52，最後一批有 M tail |
| D4 | Conv 路徑怎麼選 | 一個 templated GEMM kernel，tile 參數是 template 參數；engine 在 launch 時依 shape class 查表選組態；新路徑用 `--conv igemm`／`--conv tc`，寫進 `submit.py --engine-args` | grader 只傳 `submission.json` 宣告的參數（spec §6）；tile 必須是編譯期常數，否則 register array 會 spill（L8 第 8 點） |
| D5 | FP16 的 K padding 由誰補 0 | im2row 補 A 的 k ≥ K 欄；權重在 engine 初始化時 repack 成 `[Cout][K_pad]`（只有 stem 需要，147 → 160） | L9 p59 要求 2：「decide once」。其他層 K 都是 32 的倍數 |
| D6 | 1×1 s2 downsample | 不做 im2row：A 的第 m 列就是輸入像素 (2y, 2x) 的 Cin 個連續 channel，用 row-address function 直接讀 | L9 p60「is a general im2row even needed?」；省一次寫讀 |
| D7 | 非 conv kernel | 先留 starter 的；T1 之後 profile，佔總時間 > 5% 的才換（avgpool、top-5 用 warp shuffle 是 T5） | Proposal 量到 stem＋downsample＋全部非 conv 才 1.9%；但 conv 變快 50 倍後比例會變大 |
| D8 | Q3／Q4 在哪量、誰量 | **已決定（12/2）：在本機 RTX 3050 量**，表上註明機器和 SM clock；交 T1 時再到 T4 上補跑 §5.1 的 dev 那一列 | 使用者選本機；T4 的數字可以和 leaderboard 的 18.6 images/s 對照 |
| D9 | Per-layer 計時 | 在 executor 加一個只用於量測的 `--layer-times`（每個 op 前後 `cudaEventRecord`），**不放進提交** | Q3 要求 GPU 用 CUDA Events；harness 的 `timing.json` 只有整個 forward 的時間 |

## 4. Q3／Q4 量測步驟

**12/2 實際做法（本機 3050）**：`measure_q3.py`（`--phase gpu|layers|cpu`）跑計時矩陣，同時用 nvidia-smi 記 SM clock；`summarize_q3.py` 產生 `measurements/q3_tables.md`；`ncu_summary.py` 從 NCU 的 raw／details CSV 產生 `measurements/ncu_tables.md`。量測用的 patch（chrono＋每個 op 的 CUDA Event，kernel 不動）在 `measurements/measurement_patch.diff`，只套在 `D:\resnet18\kit\resnet18_project\starter_meas`，不進任何提交。

踩到的坑：
- Canvas 檔案的下載連結綁瀏覽器 session，curl 拿到的是 UW 登入頁；改成在已登入的分頁裡用 Range 分段抓（每段 32 MB）。
- `ncu.bat` 會把 `-k "regex:im2col_kernel|gemm_naive"` 裡的 `|` 當成 pipe；要直接呼叫 `C:\Program Files\NVIDIA Corporation\Nsight Compute 2026.3.1\target\windows-desktop-win7-x64\ncu.exe`。
- `check.py --engine` 要給絕對路徑。

以下是原本寫給 T4 的步驟（到 T4 上補跑時用，PowerShell）：

先 clone 組內 engine repo、`cmake -B build && cmake --build build --config Release -j`，PACK = `C:\resnet18\resnet18_pack`。

1. **整體 GPU 時間（CUDA Events，harness 內建）**：對 {debug 8, dev 500} × batch {8, 32, 64} × `--conv` {direct, im2col}，各跑一次 `engine.exe --pack PACK --set dev --out out\t --batch 64 --conv im2col --iters 3 --warmup 1`，讀 `out\t\timing.json` 的 `median_ms`、`images_per_s`。
2. **Host 時間**：在 `main.cu` 用 `std::chrono::high_resolution_clock` 包三段：(a) 讀 pack＋H2D＋cudaMalloc，(b) `eng.run()`，(c) 整個程式。(b) 減 CUDA Event 時間 ≈ launch／sync overhead；(a) 是 event 不含的部分。
3. **Per-layer（D9）**：`--layer-times` 輸出每個 op 的平均 ms，依 shape class 加總，填 §5 表 5.2。
4. **CPU reference**：`cmake -B build-cpu -DCPU_EMULATION=ON`，debug set batch 1 和 8，`--iters 1 --warmup 0`，用 host 時間（emulation 沒有真的 CUDA Event）。先跑 1 張估時間，dev 500 張大概跑不完就不跑，在表上寫明。
5. **NCU**（debug set、batch 8，**不要用 val**，L7 第 16 點）：
   - `ncu --set full --launch-count 20 -k regex:conv_direct -o t0_direct engine.exe --pack PACK --set debug --out out\n --batch 8 --conv direct --iters 1 --warmup 0`
   - `ncu --set full --launch-count 40 -k regex:"im2col|gemm_naive" -o t0_im2col engine.exe ... --conv im2col ...`
   - 匯出：`ncu -i t0_direct.ncu-rep --page details --csv > t0_direct.csv`（各 section 的值），`ncu -i t0_direct.ncu-rep --page details`（文字版，含 rule 建議和 `Est. Speedup`）。挑最慢的 3 個 shape class 填 §6 表。
   - 另外用 `--clock-control none --cache-control none` 再跑一次，對照 Q4.2。
6. 量完把 `timing.json`、`.ncu-rep`、CSV 放進組內 repo，數字填回草稿的 `TBD`。

### Q4.2（計時差異）預期會看到的原因
- NCU 預設 `--clock-control base`，把 GPU 鎖在 base clock（T4 的 base clock 比 boost 1590 MHz 低很多，實際值用 `nvidia-smi -q -d CLOCK` 確認），kernel duration 會比 CUDA Event 量的長。
- NCU 預設 `--cache-control all`，每個 kernel 前清 L1／L2；starter 的 direct conv 靠 L1／L2 hit（L7 demo：L1 96%、L2 97%），清掉之後會更慢。
- CUDA Event 的區間包含 launch gap 和所有小 kernel（normalize、pool、fc、top-5）；NCU duration 加總不含。
- Host 計時若包含讀檔、H2D、cudaMalloc、context 建立，會比 event 長很多；`timing.json` 只量 compute（spec §6）。
- T4 是 70 W 的卡，長時間跑會降頻（L9 p63）；比較時記下 SM clock。

## 5. 分工建議（照 proposal 的 owner）

| 章節 | Owner | 依據 |
|---|---|---|
| §2 conv kernel（T1–T4）、§4 tuning matrix | Chun-Wei | proposal：conv kernels owner |
| §2 非 conv kernel、executor、memory plan §7 | Eric | proposal：non-conv、executor |
| §3 AI／roofline、§5 Q3、§6 Q4、§8 驗證計畫、交件 | Miles | proposal：profiling、correctness、submit |
| §1 路線圖、§9 分工、校稿 | 三人 | |

## 6. 還沒確定的
1. 最後被評分的 code 是「freeze 前最後一筆」還是各 tier 的提交都算（tier-submissions README 第 3 點）。如果只看最後一筆，12/15 那筆要放 FP32 還是 FP16 版，要先決定。**12/2 已決定**：一個 engine 用 `--precision` 切換；T4 在 12/14 前於 T4 上過 gate 就交 FP16 的 T4，否則交最好的 FP32 tier（T3 或 T2）。分工照 proposal；格式交 PDF（[Project-Team-13_Design_Spec.pdf](Project-Team-13_Design_Spec.pdf)，用 `python build_pdf.py` 從 `design_spec.md` 產生）。
2. FP16 和 FP32 各自的「best valid run」都會上 board（spec §7），但 final code 只有一份，兩條路徑最好在同一個 engine 裡用 `--precision` 切換。
3. 老師 12/1 說 design spec 可以「do the best you can」，代表後面實作偏離 spec 不扣分？沒有明說。spec §8 說 tier 會對照 design spec 驗證，所以 spec 裡要把 T1–T4 都寫到。

## 7. 12/2 晚上兩輪 review 後的變更（已寫進 design_spec.md）

- **第一輪（獨立 reviewer）**：§6.2 改成 stage 1–3 是 L1/TEX-bound（不是 latency-bound）；§6.4 改用同一次執行的數字比較（per-op、整個 pass、host 三者差 < 0.02%，原本的「launch gap 3.4%」是跨次執行的變異）；補 CPU reference 每個 shape class 的時間；統一 go/no-go 為 12/14。
- **第二輪（Fable）**：修正 1×1 s2 的 implicit AI（`shape_table.py` 改成只算讀到的像素，FP32 下限變成 2,232 images/s，和 spec 的 2,231 一致）、two-stage K4 要 XOR swizzle 才放得下 2 blocks/SM、im2row 總成本 1.89 GB／11.8 ms per batch 64。
- **採納的設計建議**：FP16 線從 12/3 開始並行（Eric 先做 standalone GEMM 和 exact-integer 測試）；K2 的 gather 寫成共用的 16-byte chunk loader，K4 的 3×3 和 1×1 直接 implicit、只有 stem 用 explicit im2row；K 走訪順序改 channel-tile 在外、N-major raster；batch 預設 100（stage 4 填充 98%，整除 500），掃 {64, 100, 250, 500}，拿掉 split-K；非 conv kernel 從 T2 起就換；N = 64 加 256×64 tile 候選；T3 降為 FP32 保底、只做一組設定；stem implicit 列為 T5。
- **新時程**：T1 12/6（日）、T2 12/8（二）、T4 第一版 12/10（四，趕 12/11 那輪評分）、T3 12/11（五）、T4 調參 12/12–14、12/15 5 PM 前交最後一筆。
- **實測發現的 FP16 風險**：starter 開 `ENABLE_FP16` 跑 `check.py --layers --precision fp16`，每層誤差都過，但 per-layer `top5` 要求和 reference 完全一致，debug 第 4 張圖 class 663 和 483 只差 1.7e-3 而對調 → FAIL（輸出在 `D:\resnet18\meas\fp16_check_*.txt`）。leaderboard 上還沒有 FP16 的提交。
- **要在 Teams 問助教的兩件事（Miles 負責）**：(1) FP16 的 per-layer `top5` 是否應該完全一致；(2) 還沒交 T3 之前能不能先宣告 T4。

## 8. 繳交紀錄

| 時間（PT） | 內容 |
|---|---|
| 12/2（三）9:29 PM PST（Canvas `submitted_at` 2026-12-03T05:29:54Z） | Attempt 1，online upload，`Project-Team-13_Design_Spec.pdf`（Canvas file 156990622，630,095 bytes，和 commit 686cab9 的 PDF 相同，SHA-256 開頭 `97521ef30da84abe`）。Canvas 提示這次提交算給整個 Project Teams 組（group 1459373「Project Team 13」）；沒有遲交。作業允許無限次重交，lock 12/14 11:59 PM PST |
