# ResNet-18 CUDA Inference Engine: Design Specification

**Project-Team-13**: Chun-Wei (William) Liao, Eric Peng, Miles Chin  
EEP 524 GPU Computing, Autumn 2026. Project design specification, December 2026.

> Where each requirement is answered: Q1 kernel summaries → §2; Q2 tuning/optimization matrix → §4; Q3 baseline
> timing → §5; Q4 Nsight Compute analysis → §6 (timing comparison: §6.4). Project spec §10: decomposition, layout,
> index math and epilogue → §2; arithmetic intensity and roofline per shape class → §3; memory plan → §7; risks and
> fallbacks → §8; work breakdown → §9.

## 1. Status and tier roadmap

Status on 2 Dec: Tier 0 (unmodified starter, FP32, batch 32) is on the leaderboard at 18.6 images/s (0.83% of the
FP32 roofline). The proposal targeted Tier 2 by this date; we have not reached it, so the roadmap below replaces the
proposal's. We run two tracks in parallel: an FP32 GEMM track (T1 → T2 → T3) and an FP16 tensor-core track (T4).
L9 showed that an explicit im2row + FP16 tensor-core GEMM beats a well-tuned FP32 implicit GEMM on every layer of
ResNet-18 on the T4, so T4 is the track we expect to carry our best result.

| Tier | Kernel variant (§2) | Category | Target submission (one per day) |
|---|---|---|---|
| T0 | Starter `conv_direct` (baseline) | FP32 | done, 22 Nov |
| T1 | K1: starter im2row + SMEM-tiled SGEMM, fused bias/ReLU/residual epilogue | FP32 | 6 Dec |
| T2 | K2: implicit GEMM (gather in the tile loader), per-shape launch configs | FP32 | 8 Dec |
| T3 | K3: implicit GEMM + 2-D register tiling, float4 loads, per-shape tiles | FP32 | 10 Dec |
| T4 | K4: FP16 im2row + `mma.sync` m16n8k8 GEMM, FP32 accumulation, FP16 activations | FP16 | 12 Dec, tuned 13–14 Dec |
| T5 (stretch) | Fusions from §2.6 | FP16 | only if T4 is stable by 13 Dec |

Batch size: 64 for T1 and above (stage 4 has only M = 49 rows per image; §3.2), swept over {32, 64, 128} at each tier.

Final submission: one engine carries both paths, selected with `--precision`. The last submission before the
15 Dec 5 PM freeze, which is the graded code, will be the FP16 T4 engine if it passes the gate on the T4 by 14 Dec;
otherwise it will be our best FP32 tier (T3, or T2). Every tier we reach is also submitted on its own (one tier per
zip, one submission per day) and tagged in our private team repository, so the final report's tier → images/s
ablation can be rebuilt from the tags.

## 2. Kernel variants (Q1)

All convolutions are computed as `out[M][N] = A[M][K] · W[N][K]^T` with M = B·H_out·W_out, N = C_out,
K = k·k·C_in. Activations are NHWC, so row m of the output is already the NHWC pixel (b, y, x), and the pack's filters
are stored `[C_out][kh][kw][C_in]`, so W is K-contiguous and needs no transpose (L9 p60). Column k of A is ordered
(kh, kw, c) with c fastest.

### 2.1 Summary

| Variant | Tier | Data types | GPU memory | Architectural features | Class patterns |
|---|---|---|---|---|---|
| K0 `conv_direct` (starter) | T0 | fp32 | global only | none | naive / global memory |
| K0 `conv_im2col` (starter) | ref. | fp32 | global, explicit A buffer | none | naive; explicit GEMM (im2row) |
| K1 tiled SGEMM | T1 | fp32 | global, SMEM tiles (padded), registers | coalesced loads, `__restrict__` read-only path | phased tiling (SMEM), corner turning for the K-major W tile, bank-conflict padding |
| K2 implicit GEMM | T2 | fp32 | global (no A buffer), SMEM, registers | as K1 | phased tiling + on-the-fly gather (implicit GEMM), per-shape launch config |
| K3 register-tiled implicit GEMM | T3 | fp32 | global, SMEM, register tiles (64 accumulators per thread) | `float4` / `LDS.128`, `__launch_bounds__`, template tile sizes | thread coarsening, 2-D register tiling (Boehm K5), padding or XOR swizzle |
| K4 tensor-core GEMM | T4 | fp16 operands, fp32 accumulate, fp16 output | global, SMEM (padded rows), registers (fragments + prefetch) | `mma.sync.m16n8k8` (sm_75), `ldmatrix.x4`, `LDG.128` | tensor cores, warp tiling, register prefetch (double buffering), block rasterization for L2 |
| K5 non-conv | T1+ | fp32 / fp16 | global, SMEM | warp shuffle | privatization / warp reduction (avgpool, top-5), kept from starter until profiling says otherwise |

### 2.2 K1 (T1): im2row + SMEM-tiled SGEMM with fused epilogue

- **Decomposition.** 2-D grid of output tiles, `grid = (ceil(N/BN), ceil(M/BM))`, one block per BM×BN tile,
  one output per thread. Start with BM = BN = 32, BK = 32, 32×32 threads; sweep 16×16 (§4).
- **Loads.** A (M×K) and W (N×K) are both K-contiguous. Each block loads an A tile and a W tile per K step with
  threads adjacent along K, so both global reads coalesce. The W tile is stored transposed, `Ws[k][n]` (HW4 corner
  turning), with one column of padding (`[BK][BN+1]`) so the transposed store is free of bank conflicts.
- **Inner loop.** `acc += As[ty][kk] * Ws[kk][tx]`: `As` is a broadcast within a warp row, `Ws` is contiguous.
- **Bounds.** Zero-fill out-of-range A rows (M tail: the 500-image dev set ends with a batch of 52) and K tails
  (stem K = 147); guard every store.
- **Epilogue (all variants).** In fp32 registers: `v = acc + bias[n]`; if `add_relu`: `v += skip[m][n]`;
  if `relu` or `add_relu`: `v = max(v, 0)`; store `out[m][n]`. The skip index equals the output index because both are
  NHWC with the same shape.
- **im2row.** The starter's `im2col_kernel` already writes the im2row matrix (L8 note: it is im2row, not im2col); T1
  keeps it. 1×1 stride-2 downsample convolutions also go through it at T1.

### 2.3 K2 (T2): implicit GEMM

Same block structure as K1; only the A-tile loader changes. Instead of reading A from a buffer it computes
the gather, so the im2row buffer and its kernel disappear (at batch 64 the stage-1 A matrix is 462 MB per conv in fp32).

Index math for A(m, k), with OHW = H_out·W_out:

```
b  = m / OHW;   r = m % OHW;   oy = r / W_out;   ox = r % W_out      // once per thread per tile row, outside the K loop
kh = k / (k_w*C_in);  kw = (k / C_in) % k_w;   ci = k % C_in
iy = oy*stride - pad + kh;   ix = ox*stride - pad + kw
A(m,k) = (0 <= iy < H && 0 <= ix < W) ? in[((b*H + iy)*W + ix)*C_in + ci] : 0
```

Because C_in is a multiple of BK for every layer except the stem (C_in ∈ {64, 128, 256, 512}), a K slice of width BK
never crosses a (kh, kw) boundary: (kh, kw) and the padding test are computed once per slice, and the BK channels
are contiguous in memory. The stem (C_in = 3, K = 147) takes the general path with a per-element test.

Per-shape launch configurations are chosen at run time from a table keyed by shape class (§4).

### 2.4 K3 (T3): implicit GEMM with 2-D register tiling

The K2 gather loader feeds the Boehm kernel-5 core from L8:

- Block tile BM×BN, K slice BK = 8, thread tile TM×TN = 8×8, `(BM/TM)·(BN/TN)` threads (256 for 128×128).
- Both tiles are stored K-major in SMEM (`As[BK][BM]`, `Ws[BK][BN]`) so the inner loop reads 8 consecutive floats of
  each (vectorised to `LDS.128`); the transposed store is padded or XOR-swizzled (L8 found an 8-way conflict on the
  unpadded K5 B tile).
- Global loads use `float4` along K (C_in is a multiple of 4 everywhere except the stem, which keeps scalar loads).
- Tile sizes are template parameters so that every register-array index is a compile-time constant after unrolling
  (otherwise the arrays spill to local memory, L8 p54); `__launch_bounds__(threads, 2)`.
- Per-shape tiles: 128×64 for N = 64 (stem, stage 1), 128×128 for stages 2–3, and 64×64 or split-K for stage 4,
  where 128×128 gives only 100 blocks at batch 64 (§3.2).

Pseudocode (optional; included for clarity):

```
template <BM, BN, BK=8, TM=8, TN=8>
kernel conv_igemm_rt(params, in, W, bias, skip, out):
  precompute (b, oy, ox) for the A rows this thread loads
  acc[TM][TN] = 0
  for k0 in 0..K step BK:
      As[k][m] = gather_A(m0 + m, k0 + k)          // zero outside image / K tail
      Ws[k][n] = W[n0 + n][k0 + k]                 // zero outside N / K tail
      __syncthreads()
      for kk in 0..BK-1:                           // fully unrolled
          regM[0..TM-1] = As[kk][ty*TM .. ty*TM+TM-1]
          regN[0..TN-1] = Ws[kk][tx*TN .. tx*TN+TN-1]
          acc[i][j] += regM[i] * regN[j]           // TM*TN FMAs, registers only
      __syncthreads()
  epilogue(acc): + bias[n], (+ skip[m][n]), (ReLU), guarded store
```

### 2.5 K4 (T4): FP16 im2row + tensor-core GEMM

Follows the L9 "v5" design for the T4:

- **GEMM.** Block tile 128×128, BK = 32; 8 warps in a 2×4 arrangement, warp tile 64×32; each lane holds
  `acc[4][4][4]` = 64 fp32 accumulators. `mma.sync.aligned.m16n8k8.row.col.f32.f16.f16.f32` (the T4 does not have
  the m16n8k16 fp16 shape). Fragments come from SMEM with `ldmatrix.x4`; SMEM rows are padded to 40 halves (80 B) so
  `ldmatrix` and the `LDS` reads are conflict-free. The next K tile is prefetched into registers (`LDG.128`) while the
  current one is computed, then stored to SMEM (the T4 has no `cp.async`). `__launch_bounds__(256, 2)`.
- **Second tile shape.** 128×64 for N = 64 (stem, stage 1), so half of every tile is not wasted (L9 p59 req. 4).
- **Tails.** M and N predication: zero-fill in the staging, guard every store (L9 p59 req. 1; the FC layer has N = 1000).
- **K padding contract.** K_pad = ceil(K/32)·32. The im2row writer zero-fills columns k ≥ K; the stem's weights are
  repacked once at engine start to `[64][160]` with zeros (only the stem has K % 32 ≠ 0).
- **im2row (fp16).** One thread writes one 16-byte chunk (8 channels) of A; row m, chunk c maps to a contiguous
  8-channel read of the NHWC input, so reads and writes both coalesce. The stem (C_in = 3) uses a scalar path.
  1×1 stride-2 downsample convolutions skip im2row: the GEMM reads A row m directly at input pixel (2y, 2x).
- **Epilogue.** `relu?(acc + bias[n] + residual?[m][n])` in fp32, converted with `__float2half`, stored as fp16 NHWC.
- **Data.** FP16 weights from `weights_fp16.bin`; all activations fp16; logits fp32 (FC accumulates in fp32).

### 2.6 K5: non-convolution kernels and Tier 5 items

The starter's normalize, maxpool, avgpool, FC and top-5 kernels stay until a per-layer profile shows one above 5% of the
forward time. At T0 the non-conv ops are 0.1% of the forward time (§5.2), but that share grows as the convs speed
up: with convs 100× faster they would be about 8%. Planned replacements, in order: FC through the K3/K4 GEMM
(N = 1000 tail); avgpool as one warp per (image, 32-channel group) with a shuffle reduction; top-5 as one warp per image;
Tier 5 stretch items: stem conv + maxpool fusion, normalisation folded into the stem's im2row read, and fewer launches.

## 3. Arithmetic intensity and roofline position per shape class

T4 figures from the project spec: 8.1 TFLOP/s FP32, 65 TFLOP/s FP16 tensor core, 320 GB/s DRAM, so the ridge points are
25.3 FLOP/B (FP32) and 203 FLOP/B (FP16 tensor core). Produced by `shape_table.py` (batch 64).

### 3.1 Per shape class

"Implicit" counts each tensor once (input, weights, output, skip): the traffic floor of an implicit GEMM with perfect
reuse. "Explicit GEMM" counts what the GEMM kernel of an explicit im2row path reads and writes (A matrix, weights,
output, skip); the im2row kernel adds another write and read of A.

| Shape class | Convs | M (B=64) | N | K | GFLOP | AI implicit fp32 | AI explicit fp32 | Bound fp32 (impl. / expl.) | AI explicit fp16 | Bound fp16 TC |
|---|---|---|---|---|---|---|---|---|---|---|
| 7×7 s2 3→64 | 1 | 802,816 | 64 | 147 | 15.1 | 62 | 22 | compute / ridge | 45 | memory |
| 3×3 s1 64→64 | 4 | 200,704 | 64 | 576 | 59.2 | 115 | 27 | compute / ridge | 55 | memory |
| 3×3 s2 64→128 | 1 | 50,176 | 128 | 576 | 7.4 | 96 | 52 | compute | 105 | memory |
| 1×1 s2 64→128 | 1 | 50,176 | 128 | 64 | 0.8 | 11 | 21 | memory / ridge | 43 | memory |
| 3×3 s1 128→128 | 3 | 50,176 | 128 | 1152 | 44.4 | 214 | 54 | compute | 108 | memory |
| 3×3 s2 128→256 | 1 | 12,544 | 256 | 1152 | 7.4 | 186 | 103 | compute | 206 | ridge |
| 1×1 s2 128→256 | 1 | 12,544 | 256 | 128 | 0.8 | 21 | 42 | ridge / compute | 85 | memory |
| 3×3 s1 256→256 | 3 | 12,544 | 256 | 2304 | 44.4 | 404 | 106 | compute | 212 | ridge |
| 3×3 s2 256→512 | 1 | 3,136 | 512 | 2304 | 7.4 | 308 | 185 | compute | 370 | compute |
| 1×1 s2 256→512 | 1 | 3,136 | 512 | 256 | 0.8 | 42 | 81 | compute | 162 | memory |
| 3×3 s1 512→512 | 3 | 3,136 | 512 | 4608 | 44.4 | 557 | 190 | compute | 380 | compute |
| FC 512→1000 | 1 | 64 | 1000 | 512 | 0.07 | 27 | 27 | ridge | 54 | memory |

All 20 convolutions: 232 GFLOP per batch of 64 (3.63 GFLOP per image). The FP32 roofline floor is 28.8 ms per batch,
2,221 images/s for the convolutions alone (the spec quotes 2,231 for the whole network at peak).

What we predict from this table:

- **FP32, implicit (K2/K3).** With ideal reuse every 3×3 conv is compute-bound. In practice the kernel's traffic is
  set by the block tile: a BM×BN tile loads (BM+BN)·BK words per 2·BM·BN·BK FLOPs, i.e. BM·BN / (2(BM+BN)) FLOP/B
  from L2/DRAM. That is 32 for 128×128 (above the 25.3 ridge), 21.3 for 128×64 and 16 for 64×64 (below it). So the
  N = 64 layers (stem, stage 1, 32% of all FLOPs) and any layer that falls back to 64×64 tiles depend on L2 hits; with
  K3 we expect stages 2–4 near the compute roof and limited by FMA issue and SMEM bandwidth (MIO throttle) rather
  than DRAM.
- **FP32, explicit (K1).** The A matrix makes the stem and stage 1 sit at the ridge (AI 22–27) and adds an im2row
  kernel that does no FMAs at all (it does not appear on the roofline; L7 demo). K1 with one output per thread has a
  block-tile AI of 8 FLOP/B (32×32), so we expect K1 to be memory/SMEM-bound everywhere.
- **FP16 tensor cores (K4).** Against the 203 FLOP/B ridge only stage 4 is clearly compute-bound; stage 3 sits at the
  ridge, and the stem, stage 1, stage 2 and the 1×1 convs stay bandwidth-bound. FP16 therefore gains about 2× on the
  stem and stage 1 (half the bytes), about 4× in stage 2 and up to 8× in stages 3–4 (L9 p57: 3.9× over all 20 convs).

### 3.2 Occupancy of the device (blocks per conv)

At batch 64, from `shape_table.py`:

| Shape class | M | N | 128×128 | 128×64 | 64×64 |
|---|---|---|---|---|---|
| stem / stage 1 (N = 64) | 802,816 / 200,704 | 64 | — | 6,272 / 1,568 | 12,544 / 3,136 |
| stage 2 (N = 128) | 50,176 | 128 | 392 | 784 | 1,568 |
| stage 3 (N = 256) | 12,544 | 256 | 196 | 392 | 784 |
| stage 4 (N = 512) | 3,136 | 512 | 100 | 200 | 392 |

With 2 resident blocks per SM on 40 SMs (80 slots), stage 4 at 128×128 has 100 blocks = 1.25 rounds, and at batch 32
only 52 blocks (less than one full round), which is why we use batch 64, a smaller tile, or split-K there. Stage 4's
M = 3,136 also leaves an M tail of 64 for 128-row tiles.

## 4. Tuning / optimization matrix (Q2)

Each row is swept on the T4 with `check.py --layers` passing first; the per-layer CUDA-event time and the NCU metrics in
the last column decide the winner per shape class.

| Kernel | Parameter | Values to evaluate | Expected effect / what we watch |
|---|---|---|---|
| all | batch size | 32, 64, 128 | waves in stage 4; memory (§7); images/s |
| K1 | block tile BM×BN (= threads) | 16×16, 32×32 | SMEM (BM·BK + BK·(BN+1))·4 B; occupancy; sectors/request |
| K1 | BK | 16, 32 | sync count vs SMEM size |
| K1 | W-tile padding | 0, +1 column | `l1tex__data_bank_conflicts_pipe_lsu_mem_shared.sum` |
| K2 | per-shape launch config | K1 tiles per class | per-class time |
| K2 | gather path | general vs (kh, kw)-per-slice fast path | instruction count, long-scoreboard stalls |
| K3 | block tile BM×BN | 128×128, 128×64, 64×128, 64×64 | waves (§3.2), block-tile AI, achieved occupancy |
| K3 | BK | 8, 16 | SMEM 2·BK·(BM+BN)·4 B = 8 KB (128×128, BK = 8) to 16 KB; syncs per FLOP |
| K3 | thread tile TM×TN | 8×8, 8×4, 4×4 | registers/thread (`ptxas -v`; K5 used ~128), spills (LDL/STL in SASS), ILP vs occupancy |
| K3 | threads per block | 64, 128, 256 | `__launch_bounds__(t, 2)`; 2 blocks/SM needs ≤ 128 regs at 256 threads (64K regs/SM) |
| K3 | global load width | scalar, `float4` | sectors/request (4 ideal), LSU instructions |
| K3 | SMEM layout | padded, XOR swizzle | bank conflicts on the transposed store and `LDS.128` reads; MIO throttle |
| K3 | split-K (stage 4) | 1, 2, 4 | blocks ≥ 2 per SM; extra reduction pass |
| K4 | block tile | 128×128, 128×64 (N = 64), 64×128 | tensor-pipe active %, waves |
| K4 | SMEM stages | 1, 2 (2 × 16 KB) | barrier stalls; registers (v5 128, 2-stage 214 per L9) |
| K4 | SMEM padding vs swizzle | PAD = 8 halves, XOR swizzle | shared store conflicts (L9 measured 8.65 M on the padded store) |
| K4 | raster group | 1, 8, 32 | L2 hit rate (T4 L2 = 4 MB) |
| K4 | im2row thread mapping | 1 chunk/thread, 2 chunks/thread | DRAM throughput of the im2row kernel |
| all | coefficient storage | bias via read-only global (`__ldg`), SMEM-staged per block, `__constant__` | `__constant__` serialises when a warp reads different n, so we expect read-only global or SMEM to win |
| all | L1 / SMEM carveout | 32 KB / 64 KB shared (Turing 96 KB unified) | L1 hit rate of the gather vs SMEM per block |
| K5 | avgpool / top-5 | starter vs warp-shuffle | only if > 5% of forward time |

## 5. Baseline timing of the T0 starter (Q3)

**Setup.** NVIDIA GeForce RTX 3050 (8 GB, sm_86, 20 SMs, driver 617.42), Intel Core i5-12600K, Windows 11, Visual Studio
2026 + CUDA 13.4, starter built unmodified from kit v07 for sm_75 + sm_86, Release. Pack verified (SHA-256 of the zip and of
`checksums.sha256` match the spec); both builds pass `check.py --layers` on the debug set. All numbers below are from our
RTX 3050; the course T4 figure for the same starter is 18.6 images/s (our leaderboard entry, dev set, batch 32,
SM 1567 MHz).

**Method.**

- *GPU device time (CUDA events):* the harness's `timing.json`, one CUDA event pair around the whole forward pass of the
  set (compute only: first normalize to last top-k, all batches), 1 warm-up + 3 timed passes, median reported.
- *Per-layer GPU time (CUDA events):* a measurement-only copy of the starter (kernels untouched; branch `meas` of our
  team repository, never submitted) records an event pair around every op of every batch when `MEAS_LAYER_TIMES=1`
  is set.
- *Host time:* the same copy wraps engine construction (CUDA context, weight upload, allocation), `load_images`
  (file read + H2D), each timed iteration and the whole `main` with `std::chrono::high_resolution_clock`.
- *CPU reference:* the starter built with `-DCPU_EMULATION=ON`, which runs the same kernels serially on the CPU; timed
  with the same code (in emulation the event calls are `steady_clock` time stamps).
- The SM clock was sampled with `nvidia-smi` every 250 ms during each run.

### 5.1 End-to-end, T0 starter (RTX 3050)

| Set (images) | Batch | Conv path | CUDA-event median (ms) | images/s | Host ms per timed pass | Host: engine init (ms) | Host: load_images (ms) | Host: whole process, 1+3 passes (ms) | SM MHz |
|---|---|---|---|---|---|---|---|---|---|
| debug (8) | 8 | direct | 633.1 | 12.64 | 632.2 | 115 | 1 | 2,652 | 1965 |
| debug (8) | 8 | im2col | 454.3 | 17.61 | 448.4 | 122 | 1 | 1,918 | 1961 |
| dev (500) | 32 | direct | 41,643 | 12.01 | 41,633 | 162 | 70 | 166,794 | 1956 |
| dev (500) | 32 | im2col | 31,662 | 15.79 | 31,665 | 130 | 68 | 127,188 | 1957 |
| dev (500) | 64 | direct | 42,032 | 11.90 | 42,035 | 132 | 72 | 168,338 | 1951 |
| dev (500) | 64 | im2col | 33,421 | 14.96 | 33,492 | 173 | 72 | 134,123 | 1950 |

CPU reference (CPU_EMULATION build, debug set, one pass, `std::chrono`):

| Batch | Conv path | ms per pass (8 images) | ms per image | images/s | GPU starter, same set and batch (ms) | GPU / CPU speedup |
|---|---|---|---|---|---|---|
| 1 | direct | 6,470 | 809 | 1.24 | — | — |
| 1 | im2col | 8,559 | 1,070 | 0.93 | — | — |
| 8 | direct | 6,768 | 846 | 1.18 | 633.1 | 11× |
| 8 | im2col | 8,655 | 1,082 | 0.92 | 454.3 | 19× |

What the baseline shows:

- **The starter uses about 0.5% of the GPU.** 12.0 images/s × 3.63 GFLOP is 44 GFLOP/s, and the serial CPU reference
  (one core, about 4.5 GFLOP/s) is only 11× slower than the GPU direct path.
- **Batch size does not help the starter** (12.0 vs 11.9 images/s direct, 15.8 vs 15.0 im2col at batch 32 vs 64): every
  kernel already launches thousands of blocks, so a larger batch only adds work.
- **The explicit im2col path is 1.32× faster than direct**, and the whole gain is in stage 4 (next table); on the other
  3×3 layers im2col is 1–7% slower and on the stem 13% slower, because of the extra transform kernel.
- **Host vs CUDA events:** per timed pass the host timer and the events agree within 0.2% (the pass ends in
  `cudaEventSynchronize`, so the host waits for the GPU). What the events leave out by design is set-up: 115–175 ms of
  engine construction (CUDA context, 46.7 MB of weights uploaded, buffers allocated) and 70 ms of `load_images` for the
  dev set (75 MB read and copied). Output writing costs 1–3 ms.

### 5.2 Per shape class (per-op CUDA events, dev set, ms per pass over 500 images)

| Shape class | Convs | b32 direct (share) | b32 im2col (share) | b64 direct (share) | b64 im2col (share) |
|---|---|---|---|---|---|
| 3×3 s1 512→512 | 3 | 21,971 (52.7%) | 13,382 (41.1%) | 22,287 (53.0%) | 14,326 (42.8%) |
| 3×3 s1 64→64 | 4 | 6,150 (14.7%) | 6,506 (20.0%) | 6,146 (14.6%) | 6,505 (19.4%) |
| 3×3 s1 128→128 | 3 | 4,521 (10.8%) | 4,807 (14.8%) | 4,518 (10.7%) | 4,806 (14.3%) |
| 3×3 s1 256→256 | 3 | 4,357 (10.4%) | 4,660 (14.3%) | 4,350 (10.3%) | 4,652 (13.9%) |
| 3×3 s2 64→128 | 1 | 772 (1.9%) | 802 (2.5%) | 772 (1.8%) | 802 (2.4%) |
| 3×3 s2 128→256 | 1 | 768 (1.8%) | 777 (2.4%) | 767 (1.8%) | 776 (2.3%) |
| 3×3 s2 256→512 | 1 | 2,361 (5.7%) | 774 (2.4%) | 2,406 (5.7%) | 774 (2.3%) |
| 7×7 s2 3→64 (stem) | 1 | 508 (1.2%) | 576 (1.8%) | 508 (1.2%) | 575 (1.7%) |
| 1×1 s2 downsample | 3 | 262 (0.6%) | 262 (0.8%) | 262 (0.6%) | 262 (0.8%) |
| non-conv ops (normalize, maxpool, avgpool, FC, top-5) | 5 | 38 (0.1%) | 38 (0.1%) | 31 (0.1%) | 31 (0.1%) |
| **total** | | **41,708** | **32,583** | **42,046** | **33,508** |

Every full 3×3 conv does the same 115.6 MMAC per image, yet a stage-4 conv takes about 7.3 s per pass in the direct path
against 1.5 s in stages 1–3 (5×). §6 shows why: stage 4's 9.4 MB filter does not stay in L2. The top three targets for
T1 are therefore stage 4, stage 1 and stage 2; the non-conv ops are 0.1% and stay as they are until the convs are
two orders of magnitude faster.

## 6. Nsight Compute analysis of the T0 starter kernels (Q4)

**Setup.** Nsight Compute 2026.3.1 CLI, `--set full --import-source yes`, debug set at batch 8 (one forward pass:
`--launch-count 20 -k regex:conv_direct` and `--launch-count 40 -k "regex:im2col_kernel|gemm_naive"`), default
`--clock-control base --cache-control all`. A second pass with `--clock-control none --cache-control none`
(Speed-of-Light section only) is used for §6.4. The tables below select representative layers; the full per-launch
tables (60 launches) and the four `.ncu-repz` reports are kept with our measurement data.

### 6.1 What the starter kernels do

- `conv_direct_kernel`: one thread per output element, C_out fastest. Each thread loops over k·k·C_in and reads both
  the input pixel and its filter row from global memory. The 32 threads of a warp read the same input value (broadcast)
  but 32 different filter rows, k·k·C_in floats apart, so every weight load touches 32 sectors for 32 useful floats.
- `im2col_kernel` (really im2row, L8): one thread per element of A[M][K]; no FMAs; 64-bit division and modulo to
  decode (m, kh, kw, ci).
- `gemm_naive_epilogue_kernel`: MMULT v0 from L3: one thread per output, N fastest; each thread reads a full row of A
  (broadcast within the warp) and a full row of W (32 different rows per warp, the same uncoalesced pattern as above).

### 6.2 Measured metrics (selected layers; RTX 3050, NCU default settings)

| Kernel, layer | Duration (ms) | SM % peak | DRAM % peak | L1 hit % | L2 hit % | Achieved occupancy % | Global-load sectors/request | Top stalls (cycles per issued instr.) |
|---|---|---|---|---|---|---|---|---|
| conv_direct, stem 7×7 s2 | 8.70 | 40.1 | 1.6 | 99.8 | 91.5 | 91.9 | 16.5 | lg_throttle 14.1, long_scoreboard 6.9 |
| conv_direct, 3×3 s1 64→64 | 26.3 | 11.8 | 0.2 | 96.9 | 92.2 | 91.8 | 16.5 | lg_throttle 262, long_scoreboard 40 |
| conv_direct, 3×3 s1 128→128 | 25.8 | 11.7 | 0.2 | 89.5 | 100 | 97.6 | 16.5 | lg_throttle 307, long_scoreboard 55 |
| conv_direct, 3×3 s1 256→256 | 25.0 | 11.5 | 18.9 | 77.5 | 83.6 | 96.9 | 16.4 | lg_throttle 316, long_scoreboard 73 |
| conv_direct, 3×3 s1 512→512 | 106.3 | 2.5 | 43.7 | 47.8 | 23.2 | 97.0 | 16.4 | lg_throttle 1204, long_scoreboard 737 |
| im2col_kernel, 3×3 s1 64→64 | 0.97 | 81.1 | 30.5 | 8.8 | 93.8 | 89.0 | 4.0 | wait 3.6, not_selected 3.3 |
| gemm_naive, 3×3 s1 64→64 | 26.9 | 11.8 | 1.1 | 97.4 | 92.9 | 99.2 | 16.5 | lg_throttle 212, long_scoreboard 32 |
| gemm_naive, 3×3 s1 512→512 | 27.5–36.0 | 9.9–11.9 | 30.5–36.9 | 75.8 | 54–76 | 65.6–96.6 | 16.3 | lg_throttle 116–243, long_scoreboard 121–197 |

Findings:

1. **Every conv load is uncoalesced**: 16.4–16.5 sectors per request against the ideal 4, in both `conv_direct` and
   `gemm_naive`, at every layer. NCU's source counters attribute 85% of all L2 sectors to the excess.
2. **Latency-bound, not bandwidth-bound**: in stages 1–3 SM throughput is about 12% and DRAM below 20% while occupancy
   is over 90%; warps wait on the load/store queue (`lg_throttle`, 200–300 cycles per instruction) and then on the
   loads themselves (`long_scoreboard`). Occupancy is not the problem; the instruction mix is.
3. **Stage 4 is the cache cliff** that the proposal suspected: in the 512→512 conv the L2 hit rate falls to 23% and DRAM
   rises to 44%, versus 84–100% L2 hits in stages 1–3. A stage-4 filter is 9.4 MB, larger than the L2 (1.5 MB on our 3050,
   4 MB on the T4), so the direct kernel keeps re-reading it from DRAM. `gemm_naive` reads the same
   filters but runs 3–4× faster in stage 4 (L2 hits 54–76%); its run-to-run time varies by ±30% there, which marks a
   kernel limited by DRAM/L2 behaviour. Pinning down why its reuse is better is a source-view task for T1.
4. **The im2col transform is bound by integer index math, not memory**: SM throughput 81%, DRAM 30%, loads perfectly
   coalesced (4.0 sectors/request). It is 1–4% of the conv time, and T2 removes it.

### 6.3 Nsight Compute guidance and estimated speedups

Rules NCU raised (OPT), over all profiled launches; "time-weighted" weights each kernel's estimate by its duration.
The estimates overlap (several rules describe the same root cause), so they are not additive.

| Rank | Kernel | NCU rule (what it says) | Kernels flagged | Est. speedup, range | Time-weighted | Our fix (tier) |
|---|---|---|---|---|---|---|
| 1 | conv_direct | UncoalescedGlobalAccess: 85% of the 781 M sectors are excess | 20/20 | 30–87% | 79% | load W along K with adjacent threads into SMEM tiles (T1); implicit gather (T2) |
| 2 | gemm_naive | UncoalescedGlobalAccess: 85% of the 954 M sectors are excess | 20/20 | 36–98% | 80% | SMEM-tiled SGEMM, W tile loaded along K and stored transposed (T1) |
| 3 | gemm_naive | MemoryCacheAccessPattern: only 4.0 of 32 bytes per sector used per thread | 20/20 | 32–87% | 83% | same root cause as rank 2 (T1) |
| 4 | conv_direct | MemoryCacheAccessPattern: 4.0 of 32 bytes per sector used | 20/20 | 18–85% | 49% | same root cause as rank 1 |
| 5 | both | HighPipeUtilization: all compute pipelines under-utilized | 39/40 | 91–100% | 97–99% | symptom of 1–4; register tiling raises FMAs per load (T3), tensor cores (T4) |
| 6 | conv_direct | CPIStall: up to 1,198 cycles per warp waiting on the LG queue | 20/20 | 2–57% | 34% | fewer, wider loads (`float4`, T3) |
| 7 | conv_direct | IssueSlotUtilization: one issue every 167 cycles per scheduler | 20/20 | 2–60% | 32% | follows from 1 and 6 |
| 8 | im2col_kernel | AchievedOccupancy (89% of 100% theoretical) | 10/20 | 10–14% | 11% | none; kernel is removed at T2 |

We start where NCU points first: coalescing the filter reads through SMEM tiles (ranks 1–4) is the whole of T1. NCU's
bank-conflict warnings will be checked in the SASS view (L1 Wavefronts Shared Excessive = 0) before we act on them
(L8).

### 6.4 NCU times vs CUDA events and host timers (Q4.2)

Per conv op, debug set, batch 8; CUDA events from the measurement build (§5), NCU durations summed per op:

| Path | 20 convs, CUDA events (ms) | NCU default (ms) | NCU, no clock/cache control (ms) | Host timer, whole pass (ms) | NCU default / events |
|---|---|---|---|---|---|
| direct | 630.9 | 649.0 | 634.6 | 632.2 | 1.03 |
| im2col | 431.8 | 420.5 | 429.0 | 448.4 | 0.97 |

| Layer group | NCU default / events | NCU no-control / events | Explanation |
|---|---|---|---|
| all layers except stage 4 (both paths) | 1.08 | 1.00 | NCU locks the SM clock at 1,820 MHz (base); the event runs boost to 1,950–1,970 MHz; 1,970 / 1,820 = 1.08 |
| direct, stage 4 (3×3 512→512 and s2 256→512) | 0.98–1.01 | 0.99–1.02 | memory-bound (DRAM 44–56%), so a lower SM clock does not slow it |
| gemm_naive, stage 4 | 0.53–0.94 | 0.64–1.36 | run-to-run variation of ±30% in this DRAM/L2-sensitive kernel, in NCU and in the event runs alike |
| first kernel of the no-control run | — | 1.08 | the GPU had not boosted yet (1,820 MHz) |

Conclusions: (1) the only systematic deviation is NCU's clock lock, which inflates compute- or latency-bound kernels by
the boost/base ratio (8% here) and leaves memory-bound kernels unchanged; that difference is itself a cheap
roofline-side test of whether a kernel is memory-bound. (2) Flushing the caches before each kernel had no visible
effect, because every starter kernel re-reads its inputs thousands of times. (3) The host timer around a whole pass
equals the whole-pass CUDA event time within 0.2% (§5.1); the per-op event sum is 0.03% (direct) to 3.4% (im2col, 40
launches) lower than the whole pass, the difference being launch gaps between kernels. The large host-only costs are
set-up, which the scored region excludes on purpose. (4) Comparing machines needs the clock: the T4's leaderboard run reports
1,567 MHz, and the T4 throttles under sustained load (70 W cap), so §5's 3050 numbers are a baseline for relative
speedups, not a T4 prediction. We will repeat §5.1's dev-set row on the T4 when we submit T1.

## 7. Memory plan

| Buffer | Size (batch 64) | Notes |
|---|---|---|
| Weights + biases | 46.7 MB fp32 / 23.4 MB fp16 | loaded once; read through the read-only path |
| Stem weights, K-padded (K4) | 64 × 160 halves | repacked once at start, zero tail |
| Images (uint8, whole set resident) | 75 MB dev / 591 MB val | as the starter |
| Activations (all manifest tensors) | 726 MB fp32 / 363 MB fp16 | the starter allocates every tensor; buffer reuse is a T5 item |
| im2row A (K1 fp32) | ≤ 472 MB (stem) | removed at T2 |
| im2row A (K4 fp16) | ≤ 257 MB (stem, K_pad 160) | the 1×1 convs skip it |
| Split-K partials (stage 4, optional) | ≤ 2 × 3,136 × 512 × 4 B = 12.8 MB | only if split-K wins |

Per block: K3 128×128/BK 8 uses 8 KB SMEM; K4 uses 2 × 128 × 40 halves = 20 KB per stage (padded), under the 64 KB
per-block limit even with two stages. Registers: about 128 per thread for K3 and K4 single-stage, so 2 blocks of 256
threads per SM.

## 8. Risks and fallbacks

| Risk | Fallback |
|---|---|
| Register spills in K3/K4 (indices not compile-time constants, too large a thread tile) | `ptxas -v` on every build; drop to 8×4 thread tiles or one SMEM stage |
| Tails: stem K = 147, M tail of the last dev batch (52 images), stage 4 M tail of 64, FC N = 1000 | zero-fill + guarded stores from K1 on; exact-integer GEMM tests on 1568×128×64, 128×1000×512, 128×64×160 (L9 p61); `compute-sanitizer --tool memcheck` and `initcheck` |
| FP16 accuracy over 18 layers (gate: per-layer ≤ 0.02, top-1 agreement ≥ 99.5%) | fp32 accumulation and epilogue; if a layer fails, keep that layer in FP32 (still the FP16 category) |
| Instructions the T4 lacks (`cp.async`, m16n8k16 fp16, bf16) | build with `CMAKE_CUDA_ARCHITECTURES` containing 75 always; test on the AWS T4 before every submission |
| Forbidden-name scan rejects a submission | run the same case-insensitive scan on `src/`, `include/`, `CMakeLists.txt` before `submit.py` |
| Stage 4 underfills the GPU | batch 64, 64×64 tiles, or split-K (§3.2) |
| T4 path not ready by 13 Dec | the last submission is the best FP32 tier (T3 or T2) |
| One submission per day; grading rounds are not daily | follow the calendar in §1; never put two tiers in one zip |

## 9. Work breakdown

The owners are unchanged from the proposal. Each kernel has one owner and one reviewer; the reviewer runs
`check.py --layers` and reads the Nsight Compute report before a change is merged.

| Kernel / task | Owner | Reviewer |
|---|---|---|
| Conv GEMM: im2col + tiled SGEMM (T1), implicit GEMM gather (T2) | Chun-Wei | Miles |
| Conv register tiling, `float4`, per-shape tile configs (T3) | Chun-Wei | Eric |
| Tensor-core conv: `mma.sync`, FP16 path, im2row fp16, weight repack (T4) | Chun-Wei + Eric | Miles |
| Fused epilogue: bias, residual add, ReLU | Eric | Chun-Wei |
| Normalize, maxpool, avgpool kernels | Eric | Miles |
| FC layer and top-5 kernels | Eric | Chun-Wei |
| Executor: batching, buffer reuse, launch reduction, fusion (T5) | Eric | Chun-Wei |
| Nsight Compute / nsys profiling, per-layer time breakdown, roofline plots | Miles | Chun-Wei |
| Correctness: per-layer checks, exact-integer GEMM tests, compute-sanitizer, FP16 tolerance tracking | Miles | Eric |
| Build, sm_75 compatibility, forbidden-name scan, `submit.py` | Miles | Eric |
| Per-shape autotuning sweeps (tile size, batch) | Miles | Chun-Wei |
| Proposal, design spec, final report, presentation | all three | — |

Changes since the proposal: the T0 baseline of §5–6 and its measurement-only build are done (Miles); the FP32 track
(T1–T3) and the FP16 track (T4) now run in parallel instead of one after the other (§1); and the team's code lives in
a private repository with one tag per submitted tier.

## 10. Verification plan

1. `check.py --layers` on the debug set before and after every change (per-layer max|err| / max|ref| ≤ 0.001 fp32,
   ≤ 0.02 fp16).
2. Stand-alone GEMM tests in exact-integer mode (inputs in {−2..2}, zero tolerance) on the L9 p61 shapes, one feature
   per test; no timing until they pass.
3. `compute-sanitizer` memcheck, then initcheck on the same shapes (proves the K-padding contract).
4. `check.py --set dev --iters 3 --warmup 1` on the T4 for the number we submit; record the SM clock.
5. NCU on the top three shape classes at every tier, with the §4 metrics, for the final report's ablation table.
