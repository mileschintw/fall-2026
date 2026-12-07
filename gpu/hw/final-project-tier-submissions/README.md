# GPU Final Project：Tier Submissions（T0–T5 提交 ZIP）

> 原文：[spec.md](spec.md)（[Canvas assignment 11909772](https://canvas.uw.edu/courses/1917398/assignments/11909772)）。專題正式 spec 是 SharePoint `Final Project - ResNet18/Au26_GPUCompute_ResNet18_FinalProject_Spec.pdf`（11/16 8:53 PM PST 上傳，11/19 10:43 PM PST 更新），11/19 版已存在同資料夾：[PDF](Au26_GPUCompute_ResNet18_FinalProject_Spec.pdf)、[文字版 project_spec.txt](project_spec.txt)（下面寫「spec §N」就是指它）。摘要由排程「作業說明」整理，有疑問以原文為準。

| 項目 | 內容 |
|---|---|
| 截止 | **2026-12-15（二）5:00 PM PST**（Canvas `due_at` 2026-12-16T01:00:00Z，lock 同時，過了就交不了）；`gpu/assignments.md` 一致，也和 L7 講義 p53 的「Leaderboard freeze＋code 12/15 5 PM」相同，**不能用 late day** |
| 分數 | 1 pt（Canvas）；實際分數應在 Final Project 的 code 部分，比重見「還不確定的地方」 |
| 繳交方式 | Canvas online upload，**ZIP**（每個 tier 的 submission package）。spec §8「How to hand in the zip: Use submit.py to create submission ZIP, upload to course Canvas assignment」：leaderboard 由 grader 根據 Canvas 上的 ZIP 產生，**不是另外交到 leaderboard**（為什麼是這個作業，見表格下方） |
| 要交的東西 | 每個 tier（tier0–tier5）各一個 submission ZIP；每次提交都要**註明是哪個 tier**，例如「Tier0」「Tier2」（原文沒指定寫在哪，寫在 submission comment 最保險） |

spec §8 只寫「course Canvas assignment」、§10 寫「the submission channel」，沒點名是哪個 Canvas 作業；對應到這個作業，是因為這個作業的原文寫「from tier0 through tier5」（spec.md）。

## 學習目標
- 把 ResNet-18 forward pass 的 starter engine 一層一層換成更快的 kernel，每完成一個 tier 就提交一次，留下每個最佳化階段的成果（`gpu/lectures/2026-11-17/notes.md` 重點摘要 14）。
- 每個 tier 都先 profile 再最佳化，NCU 數據之後要寫進 design spec 和 final report（`gpu/lectures/2026-11-10/notes.md` [00:39:03]）。

## 要做什麼
原文只講繳交規則（spec.md「Canvas 作業說明」）：

1. 把 final project 每個 tier 的 submission ZIP 交到這個 Canvas 作業，範圍 tier0 到 tier5。
2. 每份提交都寫上它屬於哪個 tier（例如「Tier0」）。
3. 可以交很多次，同一個 tier 也可以交好幾次。
4. **一天只交一次。**

### ZIP 怎麼產生（spec §8「Submitting」）
```
python tools\submit.py --team "name" --members "A, B, C" --category fp32|fp16 --batch 64 --tier 3
       --src starter --outdir submissions [--engine-args "--conv igemm"] [--notes "..."]
```
- `submit.py` 只打包 `CMakeLists.txt`、`src\`、`include\`、`third_party\`（不含 build 資料夾、執行檔、資料），再加一份 `submission.json`（team、members、category、batch、tier、engine 參數、檔案 hash）。grader 只靠這個 zip 就要能 build。
- （推論，spec 沒明說）ZIP 應該不必在 T4 上產生：`submit.py` 只打包原始碼，速度一律由 grader 在 T4 上量。但 L7 口述是「照 Getting Started 在 AWS T4 上跑完就會自動產生 submission zip」（`gpu/lectures/2026-11-17/notes.md` [03:08:02]），所以在 T4 上產生最保險。
- zip 檔名是 team＋tier＋UTC 時間戳（例 `your-team_T2_20261124T031500Z.zip`），**不要改名**。
- leaderboard 是公開網頁，**team name 不能含真名**，整個專題都用同一個名字（spec 原文：「the board tracks each team's best valid run under that name」）。本組 proposal 用的是 `Project Team 13`。
- `--tier` 是自己宣告的，staff 會對照 design spec 和 report 驗證，可能改判。
- grader 只會傳 `--pack --set --out --batch --precision --iters --warmup`，加上 `submission.json` 裡宣告的額外參數（例如 `--conv igemm`）；預設 conv 路徑是 engine 自己決定。

### Grader 流程（spec §8，每一輪都一樣，T0 也是）
解壓 → 禁用 library 的 static scan → cmake build（只 build sm_75）→ debug set per-layer check → dev set（500 張）計時：1 次 warm-up＋3 次計時取中位數，同時用 nvidia-smi 記 SM clock → end-to-end gate。任何一關沒過就不進排名，但會連同原因列在 board 的「invalid submissions」清單（spec §8：兩個 view 都有「a list of invalid submissions with the reason」），team name 一樣公開。每次提交會收到一份短報告（有效的寫測量值；無效的寫哪一關、哪一行失敗）。

Leaderboard：[overall](https://faculty.washington.edu/colinrei/au26-leaderboard/board.html)、[by tier](https://faculty.washington.edu/colinrei/au26-leaderboard/board_by_tier.html)。欄位有 images/s、% roofline、top-1/top-5 err、batch、tier、SM MHz、提交時間（UTC）。spec 寫「Each team is represented by its best valid run」；FP32 和 FP16 兩個 category 可以各佔一席。by-tier view 是不是每個 tier 各留一筆，見「還不確定的地方」第 4 點。

### T0 smoke test（**11/22（日）11:59 PM PST**）
spec §10：把**完全沒改過的 starter** 用 `submit.py` 打包、交到「the submission channel」（也就是這個 Canvas 作業，註明「Tier0」），在 leaderboard 上出現一筆有效的 Tier 0。目的是驗證 toolchain 和繳交流程，不是測 kernel。本組照 proposal：`--category fp32 --batch 32 --tier 0`；proposal 分工表上 `submit.py` 的 owner 是 Miles。

L7 投影片 p56 的「Initial goals（by 22 NOV）」另外列了：starter 在自己的 GPU **和 AWS T4** 上 build 並過 `check.py`、一份最慢 kernel 的 NCU report。這些不是繳交項目：spec §10 對 T0 只要求 smoke-test 提交本身。

### 各 tier 內容（spec §9，正式版本）
| Tier | 內容 | 對應講次 |
|---|---|---|
| T0 Baseline | build starter、過 `check.py`、profile（12 個 shape class 的時間花在哪）、選 batch size；原封不動交上去當 smoke test | L1–L6 |
| T1 Batched GEMM path | NHWC＋batching；im2col＋自己的 SMEM tiled SGEMM；無 bank conflict 的 tile；bias/ReLU fused 進 epilogue | L3–L6，11/10 |
| T2 Implicit GEMM | 拿掉 im2col buffer，gather 放進 tile load；fused residual add；per-shape launch config | L7，11/17 |
| T3 Register tiling | thread coarsening、2-D block/register tile（Boehm kernel 4–5）、`float4` load、per-shape tile 調參 | L8，11/24 |
| T4 Tensor cores | FP16 WMMA／`mma.sync`，FP32 累加；FP16 weight 和 activation；開啟 FP16 category | L9，12/1 |
| T5 Fusion and tuning | stem conv＋maxpool fused；downsample 共用 block input 的讀取；warp-shuffle avgpool 和 top-5；減少 launch；per-shape autotune | L10+，stretch |

spec 原文：「A solid team reaches Tier 3 with good Nsight Compute evidence; Tier 4 separates the top of the board.」by-tier view 依 tier 分組排名（spec §8；L7 [03:11:42]）。T1–Tn 的提交期間是 11/22–12/15。spec §8、§10 寫 freeze 前最後一筆有效提交就是被評分的 final code；L7 口述的說法不一樣，見「還不確定的地方」第 3 點。

## 繳交紀錄
| Tier | 交件時間（Pacific） | 檔案 | 參數 | leaderboard |
|---|---|---|---|---|
| T0 | 11/22（日）9:43 PM PST（Canvas submitted_at 2026-11-23T05:43:59Z；attempt 1；Miles 代表 Project Team 13 交） | [submissions/Project-Team-13_T0_20261123T054313Z.zip](submissions/Project-Team-13_T0_20261123T054313Z.zip)（Canvas file 156598555，159,544 bytes，SHA-256 `FC78218D…6E17A6E`）；kit v07 原封不動的 `starter/`，comment「Tier0 - smoke test (unmodified starter), team Project-Team-13, fp32, batch 32」 | team `Project-Team-13`、fp32、batch 32、tier 0 | 交件時 board 最後更新 11/22 05:14 UTC，還沒出現；其他 6 組 T0 是 16.3–16.4 images/s、top-1/top-5 err 19.20%/3.20% |
| T1 | 12/2（三）9:56 PM PST（Canvas submitted_at 2026-12-03T05:56:48Z；attempt 2；Project Team 13 小組提交；late false） | [submissions/Project-Team-13_T1_20261203T055511Z.zip](submissions/Project-Team-13_T1_20261203T055511Z.zip)（Canvas file 156992178，162,020 bytes，SHA-256 `0e3f9605…6b2252e9`）；engine repo `t1` tag（commit c589d65 的 `starter/`）；comment「Tier1 - im2row + SMEM-tiled SGEMM with fused bias/residual/ReLU epilogue, team Project-Team-13, fp32, batch 100, engine args --conv tiled」 | team `Project-Team-13`、fp32、batch 100、tier 1、`--engine-args "--conv tiled"` | 待評分。本機 RTX 3050：dev 158.9 images/s（T0 direct 12.0），zip 解壓後只 build sm_75 跑 `check.py` debug `--layers` 和 dev gate 都 PASS；細節見 engine repo `notes/T1.md` |
| T2 | 12/3（四）11:04 PM PST（Canvas submitted_at 2026-12-04T07:04:52Z；attempt 3；Project Team 13 小組提交；late false） | [submissions/Project-Team-13_T2_20261204T070317Z.zip](submissions/Project-Team-13_T2_20261204T070317Z.zip)（Canvas file 157054442，166,822 bytes，SHA-256 `e7ed9aca…1556e80a`）；engine repo `t2` tag（commit dcc29f0 的 `starter/`）；comment「Tier2 - implicit GEMM (on-the-fly NHWC gather with 16-byte chunk loads, no im2row buffer) + fused bias/residual/ReLU epilogue, team Project-Team-13, fp32, batch 100, engine args --conv implicit」 | team `Project-Team-13`、fp32、batch 100、tier 2、`--engine-args "--conv implicit"` | 待評分。本機 RTX 3050：dev 241.9 images/s（T1 158.7，1.52 倍），zip 解壓後只 build sm_75 跑 `check.py` debug `--layers` 和 dev gate 都 PASS（240.7 images/s）；細節見 engine repo `notes/T2.md` |
| T3 | 12/4（五）12:19 AM PST（Canvas submitted_at 2026-12-04T08:19:35Z；attempt 4；Project Team 13 小組提交；late false） | [submissions/Project-Team-13_T3_20261204T081808Z.zip](submissions/Project-Team-13_T3_20261204T081808Z.zip)（Canvas file 157058289，173,414 bytes，SHA-256 `45ecf8c8…bf859b67`）；engine repo `t3` tag（commit 7b5af06 的 `starter/`）；comment「Tier3 - implicit GEMM with 2-D register tiling (128x128 / 128x64 block tiles, 8x8 outputs per thread, double-buffered SMEM, 16-byte chunk gather) + fused bias/residual/ReLU epilogue, team Project-Team-13, fp32, batch 100, engine args --conv regtile」 | team `Project-Team-13`、fp32、batch 100、tier 3、`--engine-args "--conv regtile"` | 待評分。本機 RTX 3050：dev 1,305.9 images/s（T2 241.9，5.40 倍），zip 解壓後只 build sm_75 跑 `check.py` debug `--layers` 和 dev gate 都 PASS（1,307.8 images/s）；spec 原排 12/11 交，提早一週；細節見 engine repo `notes/T3.md` |
| T4 | 12/5（六）4:00 PM PST（Canvas submitted_at 2026-12-06T00:00:43Z；attempt 5；Project Team 13 小組提交；late false） | [submissions/Project-Team-13_T4_20261205T235745Z.zip](submissions/Project-Team-13_T4_20261205T235745Z.zip)（Canvas file 157131892，179,837 bytes，SHA-256 `3a0c1edb…7a505a93`）；engine repo `t4` tag（commit 8a82e27，code 是 cf0345a 的 `starter/`）；comment「Tier4 - FP16 tensor-core implicit GEMM (mma.sync m16n8k8 f16->f32 with ldmatrix, 128x128 / 128x64 block tiles, XOR-swizzled SMEM, one SMEM stage, 16-byte chunk gather, implicit stem) + fused bias/residual/ReLU epilogue, fp16 weights and activations, fp32 accumulation and logits, team Project-Team-13, fp16, batch 250, engine args --conv tc --dbuf off」 | team `Project-Team-13`、fp16、batch 250、tier 4、`--engine-args "--conv tc --dbuf off"` | 待評分（FP16 第一筆，也是第一次看 grader 對逐層 `top5` 的判定）。課程 T4（12/4 sweep）：batch 250＋1 stage 交錯 A/B 4 輪平均 3,840.0 images/s（grader 模式）；本機 RTX 3050：zip 解壓後只 build sm_75，`check.py` debug `--layers`（帶參數和不帶參數）和 dev gate 都 PASS（3,435.1 images/s）；fp16 不帶參數時預設也走 tc 1 stage（cf0345a）；細節見 engine repo `notes/T4.md`「Submitting」 |
| T5 | 12/6（日）3:22 AM PST（Canvas submitted_at 2026-12-06T11:22:12Z；attempt 6；Project Team 13 小組提交；late false） | [submissions/Project-Team-13_T5_20261206T112029Z.zip](submissions/Project-Team-13_T5_20261206T112029Z.zip)（Canvas file 157145889，195,471 bytes，SHA-256 `5acdf869…9fcb6903`）；engine repo `t5` branch commit 961dcf3 的 `starter/`（engine code 是 78f3845）；comment「Tier5 - fusion and tuning on the Tier4 FP16 tensor-core engine: stem conv + maxpool fused in one kernel, conv epilogue staged through shared memory (16-byte coalesced loads and stores), 3x3 stride-1 convs read their input from a shared-memory patch (no A tile), warp-shuffle top-5, tiled fc, vectorized normalize, per-shape kernel choice (patch for stages 1-3, two SMEM stages elsewhere); outputs bit-identical to our Tier4 submission; team Project-Team-13, fp16, batch 250, no extra engine args」 | team `Project-Team-13`、fp16、batch 250、tier 5、沒有 `--engine-args` | 待評分。課程 T4（12/6 3:12 AM PST 的 sweep，commit 78f3845）：輸出和交出去的 T4 engine 完全 bit-identical（9 項 SHA-256 比對），grader 模式 batch 250 是 5,527.4 images/s（T4 engine 3,649.0，+51.5%）；本機 RTX 3050：zip 解壓後只 build sm_75，`check.py` debug `--layers` 和 dev gate 都 PASS（4,341.0 images/s），logits 和 T4 engine 相同。spec §9 的五個 T5 項目沒有全做：stem conv＋maxpool fused、warp-shuffle top-5、per-shape 選 kernel 有做；downsample 共用 block input、warp-shuffle avgpool（fused head）、launch 數只從 25 降到 24，staff 可能改判成 T4；細節見 engine repo `notes/T5.md` |
| T5（重交） | 12/7（一）5:05 AM PST（Canvas submitted_at 2026-12-07T13:05:11Z；attempt 7；Project Team 13 小組提交；late false；comment 13:05:27Z） | [submissions/Project-Team-13_T5_20261207T130319Z.zip](submissions/Project-Team-13_T5_20261207T130319Z.zip)（Canvas file 157193950，219,473 bytes，SHA-256 `5838ebe7…4669f993`）；engine repo `t5` branch commit b7013a1 的 `starter/`（engine code 是 f67616f）；comment「Tier5 - fusion and tuning on the Tier4 FP16 tensor-core engine (resubmission, replaces our Tier5 of Dec 6): stem reads the uint8 image, normalizes in-kernel and fuses conv + maxpool in one kernel; 1x1 downsample folded into conv2 as extra K tiles (stages 2-4); one head kernel with warp-shuffle avgpool + fc + top-5; 3x3 stride-1 convs read their input from a shared-memory patch (all stages, 256x64 tiles in stage 1); conv epilogue staged through shared memory in one pass (16-byte coalesced loads and stores, evict-first stores); per-shape kernel choice and raster order; 18 launches per batch, captured as one CUDA graph per pass; passes the FP16 gate (not bit-identical to Tier4: the residual is rounded once); team Project-Team-13, fp16, batch 250, no extra engine args」 | team `Project-Team-13`、fp16、batch 250、tier 5、沒有 `--engine-args` | 待評分。取代 12/6 的 T5。課程 T4（12/7 session 7 的 sweep，commit f67616f）：grader 模式 batch 250 是 6,705.8 images/s（12/6 交的 T5 是 5,771.2，+16.2%；T4 engine +73.0%），dev gate PASS（top-1 agreement 100%）。輸出不再和 T4 engine bit-identical（`--ds-fold` 讓 residual 只 round 一次），gate 允許。batch 維持 250：同一次 sweep 的 grader 模式 b100 是 6,723.9，差 0.3%，在誤差內。本機 RTX 3050：zip 解壓後只 build sm_75（11 個 ELF 都是 sm_75），`check.py` debug `--layers` 和 dev gate 都 PASS（4,719.4 images/s），logits 和 top-5 和 f67616f 的 build-t5 相同；forbidden-name scan 只找到 starter 原本的 `torch_name` 和 README。spec §9 的五個 T5 項目都做了（downsample 併進 conv2、fused head、每 batch 18 個 launch＋CUDA graph）；細節見 engine repo `notes/T5.md`「Resubmitted」 |

## 注意事項
- 每份提交都要標 tier（spec.md）。
- **一天最多交一次**，同一個 tier 也一樣算（spec.md「Only one submission per day please!」）。最後幾天要排好，不能 12/15 下午一次交好幾個 tier。
- 截止 12/15 5:00 PM，lock 同時；講義 p53 標 *，**不能用 late day**（`gpu/lectures/2026-11-17/notes.md` 重點摘要 14）。注意是下午 5 點，不是晚上 11:59。
- 正確性 gate（spec §7）：debug set per-layer max|err|/max|ref| ≤ 0.001（FP16 ≤ 0.02）；top-1 和 reference 一致 ≥ 99.5%；top-1/top-5 error 在 reference（dev：19.20% / 3.20%）±0.5 pp 以內；`top5.bin` 和自己的 logits 100% 一致（同分取 class index 小的）；logits 全部是有限值。任一項沒過就不進排名（會列在 invalid 清單）。
- 禁用 library（spec §8「Rules」）：cublas、cudnn、cutlass、cub/、thrust、torch、onnxruntime、nvinfer、tensorrt、任何 framework 或 vendor inference library、任何預先算好的輸出。**scan 是不分大小寫的逐行純文字搜尋**，註解和字串裡出現也會被拒，原始碼和 CMake 檔裡完全不要寫這些字（連「faster than ...」這種註解都不行）。
- Grader 只 build sm_75：T4 沒有的指令（`cp.async`、bf16、FP16 `m16n8k16` MMA shape、wgmma、thread-block cluster）在自己的 GPU 上能跑也會組譯失敗。`CMAKE_CUDA_ARCHITECTURES` 一定要保留 75。spec §6 的例子是 `"75;89"`；本組的 RTX 3050 是 sm_86，所以用 `"75;86"`。
- AWS T4 instance 上的檔案不保證留到下次：engine 放在組內 private Git repo，每次開 session 先 clone，登出前 commit＋push（spec §6）。pack 已預裝在 `C:\resnet18\resnet18_pack`。
- 開發用 dev（500 張），val 全集只在最後提交時跑；data pack 先用 SHA-256 驗證（`gpu/lectures/2026-11-17/notes.md` 重點摘要 15，[03:15:02]）。
- Starter kit 已更新到 **`resnet18_student_kit_v07.zip`**（Canvas file 156502277，11/19 10:41 PM PST），做 T0 前改用新版（`digests/2026-11-20.md`）。

## 和上課內容的關聯
- **專題時程、tier 表、starter kit 導覽**：L7（11/17）[`gpu/lectures/2026-11-17/notes.md`](../../lectures/2026-11-17/notes.md) 重點摘要 14–16（講義 p53–p57）。
- **專題背景、正確性 gate、不能用 library**：L6（11/10）[`gpu/lectures/2026-11-10/notes.md`](../../lectures/2026-11-10/notes.md) 重點摘要第 2 點。
- **T1**：HW3 tiled MMULT（[../hw3/README.md](../hw3/README.md)）、HW4 coalesced corner turning（[../assignment-4-memory-access-patterns-mmul/README.md](../assignment-4-memory-access-patterns-mmul/README.md)）、L6 bank conflict。
- **T2**：L7 conv → GEMM、implicit GEMM（L7 notes）；E3 `sgemm_tiled` 的兩層 tiling 也是 T3 的起點（L7 notes 第 81 行附近，講義 p30–p31）。
- **T3／T4**：L8（11/24）、L9（12/1），筆記還沒有。
- **Profiling**：L5（10/27）analysis-driven optimization、roofline（[`gpu/lectures/2026-10-27/notes.md`](../../lectures/2026-10-27/notes.md)）；L7 notes 重點摘要 16 NCU profiling 訣竅。
- Proposal 的 tier 規劃：[../final-project-proposal/README.md](../final-project-proposal/README.md)。

## 還不確定的地方
1. **「一天一次」怎麼算**：是全隊一天一次還是每人一天一次、同一天交兩個不同 tier 算不算違規，原文沒說。另外原文沒說是一組交一份還是每個組員各交（spec 的流程是一隊一個 team name，看起來是一組交一份；建議由一個人交）。
2. **分數**：Canvas 上只有 1 pt；Final Project 各部分比重，10/6 說 proposal 10%／design spec 30%／final 60%，11/10 改說 code、presentation、report 比重相同（`gpu/assignments.md`）。spec §1 也只寫「Grading weights and the late-day policy are announced separately by the instructor.」
3. **各 tier 的 kernel 要不要保留**：Teams 上同學問過 final code 要保留 T0–T3 各 tier 的 kernel 還是只交最後版本，還沒有老師或 TA 回答（`digests/2026-11-18.md`）。spec §8、§10 說「your last valid submission before the freeze is your final project code」，看起來只評最後一筆；但 L7 口述是「whatever your last submission will be, or whatever submissions you made for your various tiers will be used as your final project code」（[03:09:14]–[03:09:23]），兩者不一致。（推論）report 要有 tier → images/s 的 ablation table 和每個 tier 的 NCU 報告（spec §10），所以各 tier 的版本最好在 Git 裡留著（例如打 tag），但這不是老師的回答。
4. **leaderboard 每隊每個 tier 是否各一筆**：L7 口述「a team can have an entry for each tier」（逐字稿 [03:11:42]，被誤轉成「A-team」；`gpu/lectures/2026-11-17/notes.md` 重點摘要 14）；spec §8 寫「Each team is represented by its best valid run」，by-tier view 是「groups each category by tier」。兩者是否矛盾（by-tier view 只顯示最佳那筆所在的 tier，還是每個 tier 各顯示一筆），spec 沒講清楚。CLAUDE.md 的可信度順序沒有涵蓋專題 spec PDF：口述（11/17，老師當時說細節「haven't finalized」，[03:08:18]）比較早，spec（11/19）比較新，以 board 實際顯示為準。
5. **評分多久跑一輪**：spec 說「After each grading round」，沒寫一輪的頻率，所以 T0 交了之後不一定當晚就會出現在 board 上。
6. **Kit 版本**：spec 是從「MASTER kit v09」產生的；Canvas 上的 student kit 最新記錄是 v07（11/19）。兩邊的版本號不一樣，交之前先看 Canvas Files 有沒有更新的版本。

## 改版紀錄
| 日期 | 變動 |
|---|---|
| 2026-11-20 | 第一次整理 |
| 2026-11-22 | 從 SharePoint 存入專題 spec PDF（＋文字版）；確認 T0 和各 tier 都是 `submit.py` → Canvas 這個作業；tier 表換成 spec §9；補上 submit.py 用法、grader 流程、gate 門檻、禁用字 scan、sm_75 限制 |
| 2026-11-22 | 依 review 修正。解決並移出「還不確定」的 3 項：(a) T0 也交這個作業，11/22 11:59 PM PST 截止（spec §1、§8、§10＋spec.md「from tier0 through tier5」）；(b) ZIP 和 leaderboard 是同一套，grader 根據 Canvas 上的 ZIP 評分、更新 board，之前「交到 leaderboard，不是 Canvas」是錯的；(c) spec PDF 已存進 repo。另外把推論改標成推論，新增「每隊每個 tier 是否各一筆」，arch 例子註明 sm_86 |
| 2026-11-22 | 第二次 review 修正：invalid 提交會公開列出（不是「不上榜」）；「只評最後一筆」補上 L7 口述的不同說法；口述 vs spec 不再套可信度規則，改以 board 實際顯示為準；時間戳改成 [03:11:42] |
| 2026-11-22 | T0 已交（新增「繳交紀錄」，zip 存在 `submissions/`） |

GPU 課禁止用 AI 產生作業解答
