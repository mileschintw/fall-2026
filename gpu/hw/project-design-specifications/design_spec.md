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
proposal's. L9's ceiling analysis (p57) puts the FP16 tensor-core roofline 2–8× above the FP32 one on every layer of
ResNet-18 (3.9× over all 20 convs), so T4 is the track we expect to carry our best result, and we start it now instead
of after T3:

- **FP32 track (Chun-Wei):** T1 → T2, then a single-configuration T3 as the FP32 fallback. The T2 gather is written as a
  "16-byte chunk loader" (§2.3) that the FP16 kernel reuses.
- **FP16 track (Eric, with Chun-Wei), from 3 Dec:** a standalone tensor-core GEMM with the exact-integer tests of L9
  p61, then the T4 engine path (§2.5).

The leaderboard is regraded at least on Friday and Sunday evenings (L9 p3), and we may submit once per day with one tier
per zip, so the calendar is built around the grading rounds:

| Tier | Kernel variant (§2) | Category | Submit | Graded in round |
|---|---|---|---|---|
| T0 | Starter `conv_direct` (baseline) | FP32 | done, 22 Nov | done |
| T1 | K1: starter im2row + SMEM-tiled SGEMM, fused epilogue | FP32 | Sun 6 Dec | Sun 6 Dec (if in time) or Fri 11 Dec |
| T2 | K2: implicit GEMM, chunk loader, channel-outer K order | FP32 | Tue 8 Dec | Fri 11 Dec |
| T4 (first) | K4: implicit FP16 `mma.sync` GEMM, fp32 accumulation, fp16 activations | FP16 | Thu 10 Dec | Fri 11 Dec: first test of the FP16 gate (§8) |
| T3 | K3: K2 + 2-D register tiling, one tile configuration | FP32 | Fri 11 Dec | Sun 13 Dec |
| T4 (tuned) | K4 + tile shapes, raster order, non-conv kernels, T5 items if stable | FP16 | 12–14 Dec | Sun 13 Dec; go/no-go on 14 Dec |
| final | best valid engine (below) | FP16 or FP32 | Tue 15 Dec, before 5 PM | freeze |

Batch size: **100** by default. It divides the 500-image dev set (no short last batch) and fills stage 4 to 98% of its
last round of blocks (§3.2), against 62% at batch 64. 250 (96%) and 500 (one batch, 96%) are the alternatives; every
tier sweeps {64, 100, 250, 500} on the T4. Batch 500 needs about 5.7 GB of fp32 activations (2.8 GB fp16) plus, on the
explicit T1 path, a 3.7 GB im2row buffer for the stem: fine on the 16 GB T4, too large for our 8 GB development GPU.

Final submission: one engine carries both paths, selected with `--precision`. The last submission before the
15 Dec 5 PM freeze, which is the graded code, will be the FP16 T4 engine if it passes the gate on the T4 by 14 Dec
(the go/no-go date used throughout); otherwise it will be our best FP32 tier (T3, or T2). Every tier we reach is also
submitted on its own and tagged in our private team repository, so the final report's tier → images/s ablation can be
rebuilt from the tags. Two open questions go to the course staff on Teams this week: whether the per-layer `top5`
check is meant to be exact for FP16 runs (§8, our measured risk), and whether T4 may be declared before a T3
submission exists.

## 2. Kernel variants (Q1)

All convolutions are computed as `out[M][N] = A[M][K] · W[N][K]^T` with M = B·H_out·W_out, N = C_out,
K = k·k·C_in. Activations are NHWC, so row m of the output is already the NHWC pixel (b, y, x), and the pack's filters
are stored `[C_out][kh][kw][C_in]`, so W is K-contiguous and needs no transpose (L9 p60).

### 2.1 Summary

| Variant | Tier | Data types | GPU memory | Architectural features | Class patterns |
|---|---|---|---|---|---|
| K0a `conv_direct` (starter) | T0 | fp32 | global only | none | naive / global memory |
| K0b `conv_im2col` (starter) | ref. | fp32 | global, explicit A buffer | none | naive; explicit GEMM (im2row) |
| K1 tiled SGEMM | T1 | fp32 | global, SMEM tiles (padded), registers | coalesced loads, `__restrict__` read-only path | phased tiling (SMEM), corner turning for the K-major W tile, bank-conflict padding |
| K2 implicit GEMM | T2 | fp32 | global (no A buffer), SMEM, registers | `float4` chunk loads | phased tiling + on-the-fly gather (implicit GEMM), per-shape launch config |
| K3 register-tiled implicit GEMM | T3 | fp32 | global, SMEM, register tiles (64 accumulators per thread) | `float4` / `LDS.128`, `__launch_bounds__`, template tile sizes | thread coarsening, 2-D register tiling (Boehm kernel 5), padding or XOR swizzle |
| K4 tensor-core implicit GEMM | T4 | fp16 operands, fp32 accumulate, fp16 output | global (implicit gather; explicit A only for the stem), SMEM (80-byte padded rows or XOR swizzle), registers (fragments + prefetch) | `mma.sync.m16n8k8` (sm_75), `ldmatrix.x4`, `LDG.128` | tensor cores, warp tiling, register prefetch (double buffering), block rasterization for L2 |
| NC non-conv kernels | T2+ | fp32 / fp16 | global, SMEM, registers | warp shuffle | privatization / warp reduction (avgpool, top-5), one thread per output (maxpool), vectorized loads (normalize) |

### 2.2 K1 (T1): im2row + SMEM-tiled SGEMM with fused epilogue

- **Decomposition.** One configuration, no tuning (T1 is a stepping stone): 2-D grid of output tiles,
  `grid = (ceil(M/BM), ceil(N/BN))` with M on `grid.x` (limit 2^31−1; at batch 250 the stem already needs 98,000 row tiles of 32, above the 65,535 limit of `grid.y`),
  BM = BN = BK = 32, one output per thread (1,024 threads).
- **Loads.** A (M×K) and W (N×K) are both K-contiguous. Each block loads an A tile and a W tile per K step with
  threads adjacent along K, so both global reads coalesce. The W tile is stored transposed, `Ws[k][n]` (HW4 corner
  turning), with one column of padding (`[BK][BN+1]`) so the transposed store is free of bank conflicts.
- **Inner loop.** `acc += As[ty][kk] * Ws[kk][tx]`: `As` is a broadcast within a warp row, `Ws` is contiguous.
- **Bounds.** Zero-fill out-of-range A rows and K tails (stem K = 147); guard every store.
- **Epilogue (all variants).** In fp32 registers: `v = acc + bias[n]`; if `add_relu`: `v += skip[m][n]`;
  if `relu` or `add_relu`: `v = max(v, 0)`; store `out[m][n]`. The skip index equals the output index because both are
  NHWC with the same shape.
- **im2row.** The starter's `im2col_kernel` already writes the im2row matrix (L8: it is im2row, not im2col); T1 keeps
  it for every conv.

### 2.3 K2 (T2): implicit GEMM with a chunk loader and channel-outer K order

Same block structure as K1; only the A-tile loader changes. Instead of reading A from a buffer it gathers from the NHWC
input, so the im2row buffer and its kernel disappear (at batch 64 the stage-1 A matrix is 462 MB per conv in fp32).

**K order.** We walk K as (channel tile, kh, kw) with the channel tile outermost, instead of the (kh, kw, c) column
order of an explicit A. For K-tile t, with BK channels per tile:

```
// per K-tile t (BK channels), all layers except the stem (C_in % BK == 0):
ct = t / (k*k);   tap = t % (k*k);   kh = tap / k;   kw = tap % k;   c0 = ct * BK
// per A row m, computed once per thread outside the K loop:
b = m / (H_out*W_out);   r = m % (H_out*W_out);   oy = r / W_out;   ox = r % W_out
iy = oy*stride - pad + kh;   ix = ox*stride - pad + kw
A tile row m  = (0 <= iy < H && 0 <= ix < W) ? in[((b*H + iy)*W + ix)*C_in + c0 .. +BK) : zeros
W tile row n  = w[((n*k + kh)*k + kw)*C_in + c0 .. +BK)
```

Both operands stay contiguous BK-element runs, so no weight repacking is needed; only the order of the K loop changes.
With the channel tile outside, the k·k taps that reuse the same input rows run back to back, so their reads hit in L1/L2
instead of returning after C_in/BK K-tiles (the order matters most in stages 3–4, where C_in/BK is 8–16; §4 measures
both orders). Out-of-image taps are **zero-filled, not skipped**, so every block advances through W in lockstep (see
§6.2 finding 3 for why skipping may hurt L2 reuse). The stem (C_in = 3, K = 147) uses the general per-element path.

**Chunk loader.** The gather is one function, `load_chunk(m, t, j)`, that returns one 16-byte chunk of the A tile
(4 floats in K2/K3, 8 halves in K4) with zero fill. K2, K3 and K4 share it, so the T4 work starts from a tested loader.

Per-shape launch configurations are chosen at run time from a table keyed by shape class (§4).

### 2.4 K3 (T3): implicit GEMM with 2-D register tiling (FP32 fallback)

The K2 chunk loader feeds the Boehm kernel 5 core from L8. Because K3 is now the FP32 fallback rather than the main
track, it ships with one configuration per N class and no sweep:

- Block tile 128×128 (128×64 for N = 64), BK = 8, thread tile TM×TN = 8×8, `(BM/TM)·(BN/TN)` threads (256 for
  128×128).
- Both tiles are stored K-major in SMEM (`As[BK][BM]`, `Ws[BK][BN]`) so the inner loop reads 8 consecutive floats of
  each (vectorised to `LDS.128`); the transposed store is padded or XOR-swizzled (L8 found an 8-way conflict on the
  unpadded B tile of Boehm kernel 5).
- Tile sizes are template parameters so that every register-array index is a compile-time constant after unrolling
  (otherwise the arrays spill to local memory, L8 p54); `__launch_bounds__(256, 2)` caps a thread at 128 registers.

Pseudocode (optional; included for clarity):

```
template <BM, BN, BK=8, TM=8, TN=8>
kernel conv_igemm_rt(params, in, W, bias, skip, out):
  precompute (b, oy, ox) for the A rows this thread loads
  acc[TM][TN] = 0
  for t in 0 .. K/BK-1:                            // channel tile outer, (kh, kw) inner
      As[k][m] = load_chunk(m0 + m, t, k)          // zero outside image / tails
      Ws[k][n] = W[n0 + n][tap(t)][c0(t) + k]      // zero outside N
      __syncthreads()
      for kk in 0..BK-1:                           // fully unrolled
          regM[0..TM-1] = As[kk][ty*TM .. ty*TM+TM-1]
          regN[0..TN-1] = Ws[kk][tx*TN .. tx*TN+TN-1]
          acc[i][j] += regM[i] * regN[j]           // TM*TN FMAs, registers only
      __syncthreads()
  epilogue(acc): + bias[n], (+ skip[m][n]), (ReLU), guarded store
```

### 2.5 K4 (T4): FP16 tensor-core implicit GEMM

Follows the L9 "v5" GEMM design for the T4, fed by the chunk loader instead of an im2row buffer:

- **A operand.** Every conv except the stem uses the implicit gather of §2.3 with 16-byte chunks of 8 halves
  (C_in ≥ 64 is a multiple of the BK = 32 channel tile, so a chunk never crosses a tap). The 1×1 stride-2 convs read
  input pixel (2y, 2x) through the same loader. The stem keeps an explicit fp16 im2row with K padded to 160 (zero-filled
  columns; its weights are repacked once at start to `[64][160]`).
- **Bring-up order.** First, the GEMM runs on an explicit A written by the starter's `im2col_kernel<half>` for the layers
  with K % 32 = 0, to pass the gate with a known-good operand; then the loader is swapped for the chunk gather.
- **Main loop.** BK = 32; `mma.sync.aligned.m16n8k8.row.col.f32.f16.f16.f32` (the T4 does not have the m16n8k16 fp16
  shape); fragments from SMEM with `ldmatrix.x4`. SMEM rows are padded to 40 halves (80 B), which makes the `ldmatrix`
  loads conflict-free; the `STS.128` stores that fill SMEM keep a 2-way conflict (L9 p52). The next K tile is prefetched
  into registers (`LDG.128`) while the current one is computed, then stored to SMEM (the T4 has no `cp.async`).
- **Tile shapes.** Three shapes, all with 32-wide K steps (table below).
- **Second SMEM stage.** A second stage adds SMEM, not registers. With our 80-byte padded rows a two-stage 128×128 block
  needs 40 KB, so only one block fits in the T4's 64 KB of shared memory per SM; the two-stage variant therefore needs the
  XOR swizzle instead of padding (2 × 16 KB = 32 KB, 2 blocks per SM). L9's revised kernel (214 registers per thread)
  gets 2 blocks per SM a different way: 4 warps with 64×64 warp tiles (128 accumulators), i.e. 128-thread blocks.
- **Raster order.** Blocks are numbered N-tile-major so that blocks running at the same time share one N tile of W.
  In stage 4 the fp16 filter of one conv is 4.7 MB, more than the T4's 4 MB L2, while one 128-wide N tile is 1.18 MB.
- **Tails.** M and N predication: zero-fill in the staging, guard every store (L9 p59 req. 1; the FC layer has N = 1000).
- **Epilogue.** `relu?(acc + bias[n] + residual?[m][n])` in fp32, converted with `__float2half`, stored as fp16 NHWC.
- **Data.** FP16 weights from `weights_fp16.bin`; all activations fp16; logits fp32 (FC accumulates in fp32).

| Tile | Warps (layout) | Warp tile | Threads | Launch bounds | SMEM per stage (padded) | Used for |
|---|---|---|---|---|---|---|
| 128×128 | 8 (2×4) | 64×32, 64 fp32 acc per lane | 256 | `(256, 2)`: ≤ 128 registers | 20 KB | N ≥ 128 |
| 128×64 | 4 (2×2) | 64×32 | 128 | `(128, 4)` | 15 KB | N = 64 (stem, stage 1) |
| 256×64 | 8 (4×2) | 64×32 | 256 | `(256, 2)` | 25 KB | N = 64, candidate (higher block-tile AI, §3.1) |

L9's v5 reports 128 registers, 0 spills and 2 blocks per SM for the 128×128 shape (p50).

### 2.6 NC: non-convolution kernels and Tier 5 items

The non-conv ops are replaced from T2 on instead of waiting for them to show up: on the 3050 they cost 38 ms per dev
pass (top-5 13.0, maxpool 11.5, FC 7.8, normalize 5.7, avgpool 0.3 ms), only 0.1% at T0, but next to convs running at
3,000 images/s (167 ms per pass) they would be 19% of the time. Each is a short kernel off the critical path:

- top-5: one warp per image, each lane keeps a sorted top-5 of its stride of the 1,000 logits, then a warp-shuffle merge
  with the lowest-index tie rule.
- FC: through the K3/K4 GEMM (M = batch, N = 1000 tail).
- maxpool: one thread per output channel group with `float4` / 8-half loads along C.
- normalize: one thread per pixel, writing the 3 channels (or 4 with a zero channel for the implicit stem below).
- avgpool: one warp per (image, 32-channel group) with a shuffle reduction.

Tier 5 stretch items, only if T4 is stable by 12 Dec: an implicit stem (normalize writes 4 channels, kw is padded to 8,
so K = 7·8·4 = 224 = 7 K-tiles of 32, one per kh: 1.5× the stem's FLOPs but no 257 MB A matrix), stem conv + maxpool
fusion, and fewer launches.

## 3. Arithmetic intensity and roofline position per shape class

T4 figures from the project spec: 8.1 TFLOP/s FP32, 65 TFLOP/s FP16 tensor core, 320 GB/s DRAM, so the ridge points are
25.3 FLOP/B (FP32) and 203 FLOP/B (FP16 tensor core). Produced by `shape_table.py` (batch 64).

### 3.1 Per shape class

"Implicit" counts each tensor once (the input pixels the conv actually reads, weights, output, skip): the traffic floor
of an implicit GEMM with perfect reuse. "Explicit GEMM" counts what the GEMM kernel of an explicit im2row path reads and
writes (A matrix, weights, output, skip); the im2row kernel adds another write and read of A. In the bound columns,
"ridge" means an AI within 0.8–1.25× of the ridge point.

| Shape class | Convs | M (B=64) | N | K | GFLOP | AI impl. fp32 | AI expl. fp32 | Bound fp32 (impl. / expl.) | AI impl. fp16 | AI expl. fp16 | Bound fp16 TC (impl. / expl.) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 7×7 s2 3→64 | 1 | 802,816 | 64 | 147 | 15.1 | 62 | 22 | compute / ridge | 124 | 45 | memory / memory |
| 3×3 s1 64→64 | 4 | 200,704 | 64 | 576 | 59.2 | 115 | 27 | compute / ridge | 230 | 55 | ridge / memory |
| 3×3 s2 64→128 | 1 | 50,176 | 128 | 576 | 7.4 | 96 | 52 | compute | 191 | 105 | ridge / memory |
| 1×1 s2 64→128 | 1 | 50,176 | 128 | 64 | 0.8 | 21 | 21 | ridge | 43 | 43 | memory |
| 3×3 s1 128→128 | 3 | 50,176 | 128 | 1152 | 44.4 | 214 | 54 | compute | 428 | 108 | compute / memory |
| 3×3 s2 128→256 | 1 | 12,544 | 256 | 1152 | 7.4 | 186 | 103 | compute | 373 | 206 | compute / ridge |
| 1×1 s2 128→256 | 1 | 12,544 | 256 | 128 | 0.8 | 42 | 42 | compute | 85 | 85 | memory |
| 3×3 s1 256→256 | 3 | 12,544 | 256 | 2304 | 44.4 | 404 | 106 | compute | 808 | 212 | compute / ridge |
| 3×3 s2 256→512 | 1 | 3,136 | 512 | 2304 | 7.4 | 308 | 185 | compute | 617 | 370 | compute |
| 1×1 s2 256→512 | 1 | 3,136 | 512 | 256 | 0.8 | 81 | 81 | compute | 162 | 162 | ridge |
| 3×3 s1 512→512 | 3 | 3,136 | 512 | 4608 | 44.4 | 557 | 190 | compute | 1114 | 380 | compute |
| FC 512→1000 | 1 | 64 | 1000 | 512 | 0.07 | 27 | 27 | ridge | 54 | 54 | memory |

All 20 convolutions: 232 GFLOP per batch of 64 (3.63 GFLOP per image). Taking max(compute time, DRAM time) per class,
the FP32 floor is 28.7 ms per batch, 2,232 images/s for the convolutions alone, which matches the spec's 2,231 for the
whole network. Our FP16 explicit AI for stage 1 (55) is a little lower than L9 p55's 58 because we also count the
residual (skip) read.

What we predict from this table:

- **FP32, implicit (K2/K3).** With ideal reuse every 3×3 conv is compute-bound. In practice the kernel's traffic is
  set by the block tile: a BM×BN tile loads (BM+BN)·BK words per 2·BM·BN·BK FLOPs, i.e. BM·BN / (2(BM+BN)) FLOP/B
  from L2/DRAM. That is 32 for 128×128 (above the 25.3 ridge), 21.3 for 128×64 and 16 for 64×64 (below it). So the
  N = 64 layers (stem, stage 1, 32% of all FLOPs) depend on L2 hits; with K3 we expect stages 2–4 near the compute roof
  and limited by FMA issue and SMEM bandwidth (MIO throttle) rather than DRAM.
- **FP32, explicit (K1).** The A matrix puts the stem and stage 1 at the ridge (AI 22–27) and adds an im2row kernel
  that does no FMAs (it does not appear on the roofline; L7 demo). K1 with one output per thread has a block-tile AI of
  8 FLOP/B (32×32), so we expect K1 to be memory/SMEM-bound everywhere.
- **FP16, implicit vs explicit (K4).** This is why K4 gathers implicitly. With an explicit im2row every layer up to
  stage 2 is bandwidth-bound (AI 45–108 against the 203 ridge), and the A matrices of the 17 convs that need one (all
  but the three 1×1 convs) total 1.89 GB per batch of 64: writing and re-reading them takes about 11.8 ms, which alone
  caps the engine near 5,400 images/s (the five N = 64 convs account for 1.18 GB and 7.4 ms; L9 p60 quotes about 490 MB
  for the stem plus one stage-1 conv). With the implicit gather, stage 1 rises to AI 230 and stage 2 to 428, at or above
  the ridge; only the stem and the 1×1 convs stay at or below the ridge. FP16 then gains about 2× on what stays
  bandwidth-bound (half the bytes) and up to 8× where compute-bound (L9 p57: 3.9× over all 20 convs on ceilings).
- **FP16 block-tile caveat.** An FP16 128×128 tile loads only 64 FLOP/B from L2 (42.7 for 128×64, 51.2 for 256×64),
  well below 203, so even the compute-bound layers reach the tensor-core roof only if the operand tiles are served from
  L2. That is the job of the channel-outer K order (§2.3) and the N-major raster (§2.5); both are measured in §4.

### 3.2 Filling the device (blocks per conv)

At batch 64, from `shape_table.py`:

| Shape class | M | N | 128×128 | 128×64 | 64×64 |
|---|---|---|---|---|---|
| stem / stage 1 (N = 64) | 802,816 / 200,704 | 64 | — | 6,272 / 1,568 | 12,544 / 3,136 |
| stage 2 (N = 128) | 50,176 | 128 | 392 | 784 | 1,568 |
| stage 3 (N = 256) | 12,544 | 256 | 196 | 392 | 784 |
| stage 4 (N = 512) | 3,136 | 512 | 100 | 200 | 392 |

We count a "round" as the blocks the T4 holds at once: 80 for 256-thread blocks at 2 per SM. L9 p63 counts waves as
blocks / 40, so its "2.5 waves" for stage 4 at batch 64 is our 1.25 rounds. A smaller tile does not fix stage 4: a
128×64 block is 4 warps and the SM holds 4 of them (160 slots), so 200 blocks are again 1.25 rounds. What fixes it is
the batch size, because M = 49·B:

| Batch | Stage-4 M | 128×128 blocks | Rounds (blocks / 80) | Last round filled | L9 waves (blocks / 40) | Dev-set batches |
|---|---|---|---|---|---|---|
| 32 | 1,568 | 52 | 0.65 | 65% | 1.3 | 15 + 20 |
| 64 | 3,136 | 100 | 1.25 | 62% | 2.5 | 7 + 52 |
| **100** | 4,900 | 156 | 1.95 | **98%** | 3.9 | 5 |
| 128 | 6,272 | 196 | 2.45 | 82% | 4.9 | 3 + 116 |
| 250 | 12,250 | 384 | 4.80 | 96% | 9.6 | 2 |
| 500 | 24,500 | 768 | 9.60 | 96% | 19.2 | 1 |

Batch 100, 250 and 500 meet L9 p59's "at least 2 waves on every layer" and leave no short last batch, so split-K is not
needed. The M tail of 128-row tiles remains (stage 4 at batch 100: 4,900 = 38·128 + 36), so M predication stays.

## 4. Tuning / optimization matrix (Q2)

Each row is swept on the T4 with `check.py --layers` passing first; the per-layer CUDA-event time and the NCU metrics in
the last column decide the winner per shape class. K1 and K3 ship with one configuration each (§2.2, §2.4); the sweeps
go to K2 and K4.

| Kernel | Parameter | Values to evaluate | Expected effect / what we watch |
|---|---|---|---|
| all | batch size | 64, 100, 250, 500 | stage-4 round fill (§3.2), memory (§7), images/s |
| K1 | — | 32×32×32, one output per thread (fixed) | baseline for the T2 comparison only |
| K2 | block tile BM×BN (= threads) | 16×16, 32×32 | SMEM (BM·BK + BK·(BN+1))·4 B, occupancy, sectors/request |
| K2 | K order | (kh, kw, c) vs channel tile outer | L2 hit rate, DRAM %, long-scoreboard stalls (stages 3–4) |
| K2 | gather path | general vs per-tile (kh, kw) fast path | instruction count, long-scoreboard stalls |
| K3 | (fixed) | 128×128 (128×64 for N = 64), BK = 8, TM×TN = 8×8, 256 threads | registers/thread (`ptxas -v`; Boehm kernel 5 used ~128 in L8), no spills (LDL/STL in SASS) |
| K3 | SMEM layout | padded vs XOR swizzle | bank conflicts on the transposed store and `LDS.128` reads; MIO throttle |
| K4 | block tile per N class | 128×128 (N ≥ 128); 128×64 and 256×64 (N = 64) | tensor-pipe active %, block-tile AI, round fill |
| K4 | SMEM stages × layout × warps | 1 stage padded / 8 warps; 2 stages swizzled / 8 warps (64 acc); 2 stages swizzled / 4 warps with 64×64 warp tiles (128 acc, ~214 registers, L9 p63) | barrier and MIO stalls, achieved occupancy, registers and SMEM per block (§2.5) |
| K4 | SMEM padding vs swizzle | PAD = 8 halves, XOR swizzle | shared store conflicts (L9 measured 8.65 M on the padded store) |
| K4 | K order and raster | (kh, kw, c) vs channel-outer; natural vs N-major raster; raster group 1, 8, 32 | L2 hit rate, DRAM % (T4 L2 = 4 MB) |
| K4 | A operand (bring-up only) | explicit `im2col_kernel<half>` vs implicit chunk loader | correctness first, then DRAM bytes and time per layer |
| all | coefficient storage | bias via read-only global (`__ldg`), SMEM-staged per block, `__constant__` | `__constant__` serialises when a warp reads different n, so we expect read-only global or SMEM to win |
| all | L1 / SMEM carveout | 32 KB / 64 KB shared (Turing 96 KB unified) | L1 hit rate of the gather vs SMEM per block |
| NC | top-5, maxpool, normalize, FC | starter vs §2.6 kernels | per-op CUDA-event time |

## 5. Baseline timing of the T0 starter (Q3)

**Setup.** NVIDIA GeForce RTX 3050 (8 GB, sm_86, 20 SMs, driver 617.42), Intel Core i5-12600K, Windows 11, Visual Studio
2026 + CUDA 13.4, starter built unmodified from student kit v07 for sm_75 + sm_86, Release. Pack verified (SHA-256 of the zip and of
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

| Set (images) | Batch | Conv path | CUDA-event median, pristine build (ms) | images/s | Same run, measurement build: event / host per timed pass (ms) | Host: engine init (ms) | Host: load_images (ms) | Host: whole process, 1+3 passes (ms) | SM MHz |
|---|---|---|---|---|---|---|---|---|---|
| debug (8) | 8 | direct | 633.1 | 12.64 | 632.2 / 632.2 | 115 | 1 | 2,652 | 1965 |
| debug (8) | 8 | im2col | 454.3 | 17.61 | 448.4 / 448.4 | 122 | 1 | 1,918 | 1961 |
| dev (500) | 32 | direct | 41,643 | 12.01 | 41,635 / 41,633 | 162 | 70 | 166,794 | 1956 |
| dev (500) | 32 | im2col | 31,662 | 15.79 | 31,666 / 31,665 | 130 | 68 | 127,188 | 1957 |
| dev (500) | 64 | direct | 42,032 | 11.90 | 42,037 / 42,035 | 132 | 72 | 168,338 | 1951 |
| dev (500) | 64 | im2col | 33,421 | 14.96 | 33,493 / 33,492 | 173 | 72 | 134,123 | 1950 |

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
- **Host vs CUDA events:** within one run, the host timer and the events agree within 0.01% per timed pass (the pass
  ends in `cudaEventSynchronize`, so the host waits for the GPU). Between runs the direct path varies by up to
  1.3%; the im2col path varies by about 5% between runs (454.3, 448.4 and 433.1 ms for the same debug configuration)
  and by 408–456 ms between passes of one run, all of it in the stage-4 `gemm_naive` launches (§6.4). What the events leave out by design is set-up: 115–175 ms of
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
against 1.5 s in stages 1–3 (5×). §6 shows why: stage 4's 9.4 MB filter does not stay in L2.

CPU reference per shape class (CPU_EMULATION build, debug set, batch 8, one pass, per-op timers) next to the GPU starter
on the same set and batch (per-op CUDA events):

| Shape class | Convs | CPU direct (ms) | GPU direct (ms) | CPU / GPU | CPU im2col (ms) | GPU im2col (ms) | CPU / GPU |
|---|---|---|---|---|---|---|---|
| 3×3 s1 512→512 | 3 | 1,017 | 322.8 | 3.2× | 1,353 | 127.1 | 10.6× |
| 3×3 s1 64→64 | 4 | 1,614 | 97.4 | 16.6× | 2,712 | 103.3 | 26.2× |
| 3×3 s1 128→128 | 3 | 1,169 | 71.6 | 16.3× | 1,610 | 76.3 | 21.1× |
| 3×3 s1 256→256 | 3 | 1,100 | 69.3 | 15.9× | 1,427 | 74.1 | 19.3× |
| 3×3 s2 (3 stage-entry convs) | 3 | 589 | 57.7 | 10.2× | 716 | 37.6 | 19.0× |
| 7×7 s2 3→64 (stem) | 1 | 1,119 | 8.0 | 139× | 674 | 9.1 | 74× |
| 1×1 s2 downsample | 3 | 61 | 4.2 | 14.7× | 70 | 4.2 | 16.6× |
| non-conv ops | 5 | 99 | 1.1 | 87× | 94 | 1.1 | 82× |
| **total** | | **6,768** | **632.0** | **10.7×** | **8,655** | **433.0** | **20.0×** |

On the CPU a stage-4 3×3 conv (about 340 ms) is no slower than a stage-1 to stage-3 conv (365–405 ms), as expected for
equal MACs; only the GPU kernels fall off in stage 4, which supports the cache explanation in §6. The stem is the
CPU's slowest layer (C_in = 3 gives a 3-iteration inner loop) and the GPU's best relative case. The top three targets for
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

| Kernel, layer | Duration (ms) | SM % peak | L1/TEX % peak | DRAM % peak | L1 hit % | L2 hit % | Achieved occupancy % | Global-load sectors/request | Top stalls (cycles per issued instr.) |
|---|---|---|---|---|---|---|---|---|---|
| conv_direct, stem 7×7 s2 | 8.70 | 40.1 | 37.2 | 1.6 | 99.8 | 91.5 | 91.9 | 16.5 | lg_throttle 14.1, long_scoreboard 6.9 |
| conv_direct, 3×3 s1 64→64 | 26.3 | 11.8 | 97.3 | 0.2 | 96.9 | 92.2 | 91.8 | 16.5 | lg_throttle 262, long_scoreboard 40 |
| conv_direct, 3×3 s1 128→128 | 25.8 | 11.7 | 97.0 | 0.2 | 89.5 | 100 | 97.6 | 16.5 | lg_throttle 307, long_scoreboard 55 |
| conv_direct, 3×3 s1 256→256 | 25.0 | 11.5 | 95.6 | 18.9 | 77.5 | 83.6 | 96.9 | 16.4 | lg_throttle 316, long_scoreboard 73 |
| conv_direct, 3×3 s1 512→512 | 106.3 | 2.5 | 21.3 | 43.7 | 47.8 | 23.2 | 97.0 | 16.4 | lg_throttle 1204, long_scoreboard 737 |
| im2col_kernel, 3×3 s1 64→64 | 0.97 | 81.1 | 12.2 | 30.5 | 8.8 | 93.8 | 89.0 | 4.0 | wait 3.6, not_selected 3.3 |
| gemm_naive, 3×3 s1 64→64 | 26.9 | 11.8 | 97.6 | 1.1 | 97.4 | 92.9 | 99.2 | 16.5 | lg_throttle 212, long_scoreboard 32 |
| gemm_naive, 3×3 s1 512→512 | 27.5–36.0 | 9.9–11.9 | 51.1–97.8 | 30.5–36.9 | 75.8 | 54–76 | 65.6–96.6 | 16.3 | lg_throttle 116–243, long_scoreboard 121–197 |

Findings:

1. **Every conv load is uncoalesced**: 16.2–16.5 sectors per request against the ideal 4, in both `conv_direct` and
   `gemm_naive`, at every layer. NCU's source counters attribute 85% of all L2 sectors to the excess.
2. **Stages 1–3 are bound by L1/TEX throughput, not by DRAM or latency**: L1/TEX runs at 95–98% of peak while SM
   throughput is about 12% and DRAM below 20%, and NCU's Speed-of-Light rule reports more than 80% of memory
   performance in use for these launches. Each warp-wide load becomes about 16.5 sectors, so the load/store queue
   fills (`lg_throttle`, 130–320 cycles per instruction) even though L1 hits 76–97% of the time. Occupancy (over
   90%) is not the problem; the number of sectors per useful byte is. Only the stem (L1/TEX 37%) and stage 4 (21%) get
   NCU's "latency issues" verdict instead.
3. **Stage 4 is the cache cliff** that the proposal suspected: in the 512→512 conv the L2 hit rate falls to 23% and DRAM
   rises to 44%, versus 84–100% L2 hits in stages 1–3. A stage-4 filter is 9.4 MB, larger than the L2 (1.5 MB on our 3050,
   4 MB on the T4), so the direct kernel keeps re-reading it from DRAM. `gemm_naive` reads the same
   filters but runs 3–4× faster in stage 4 (L2 hits 54–76%); its run-to-run time varies by ±30% there, which marks a
   kernel limited by DRAM/L2 behaviour. Stage-4 `conv_direct` waits on DRAM latency (`long_scoreboard` 737 cycles per
   instruction) rather than on bandwidth. Our hypothesis for the difference, not yet measured: `conv_direct` skips
   out-of-image taps with `continue`, and in a 7×7 image 24 of 49 pixels are on the border, so blocks that run at the
   same time drift apart in how far they have walked through W and need a window of several MB of L2; `gemm_naive`
   multiplies by the zeros that im2row wrote, so all blocks advance through W in lockstep and share it in L2. The same
   pattern shows in stage 3 (DRAM 19% for direct against 3% for `gemm_naive`), and the CPU, which has no such sharing,
   runs stage 4 no slower than stages 1–3 (§5.2). The design consequence is in §2.3: the implicit gather zero-fills
   out-of-image taps instead of skipping them.
4. **The im2col transform is bound by integer index math, not memory**: SM throughput 60–81%, DRAM 29–49%, loads
   coalesced (4.0 sectors/request) except on the stem (C_in = 3: 5.9 sectors/request, which NCU flags). It is 0.4–3.5% of
   each 3×3 conv's time but 10% of the stem's (1.0 of 9.85 ms), and T2 removes it.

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
| 6 | conv_direct | CPIStall: up to 1,198 cycles per warp waiting on the LG queue | 20/20 (24 hits) | 2–57% | 34% | fewer, wider loads (`float4`, T3) |
| 7 | conv_direct | IssueSlotUtilization: one issue every 167 cycles per scheduler | 20/20 | 2–60% | 32% | follows from 1 and 6 |
| 8 | im2col_kernel | AchievedOccupancy (89% of 100% theoretical) | 10/20 | 10–14% | 11% | none; kernel is removed at T2 |
| 9 | im2col_kernel, stem only | LaunchConfiguration (partial last wave); UncoalescedGlobalAccess (21% excess sectors, C_in = 3) | 1/20 | 25%; 18% | — | removed at T2; the FP16 stem gets its own im2row path (§2.5) |

We start where NCU points first: coalescing the filter reads through SMEM tiles (ranks 1–4) is the whole of T1. NCU's
bank-conflict warnings will be checked in the SASS view (L1 Wavefronts Shared Excessive = 0) before we act on them
(L8).

### 6.4 NCU times vs CUDA events and host timers (Q4.2)

Per conv op, debug set, batch 8; CUDA events from the measurement build (§5), NCU durations summed per op:

| Path | 20 convs, per-op CUDA events (ms) | All ops, per-op events (ms) | Whole pass, CUDA events (ms) | Whole pass, host timer (ms) | NCU default (ms) | NCU, no clock/cache control (ms) | NCU default / events |
|---|---|---|---|---|---|---|---|
| direct | 630.9 | 632.0 | 632.1 | 632.1 | 649.0 | 634.6 | 1.03 |
| im2col | 431.8 | 433.0 | 433.1 | 433.1 | 420.5 | 429.0 | 0.97 |

The four event and host columns come from the same run (measurement build, mean of 3 timed passes); the NCU columns are
separate profiling runs of the pristine build.

| Layer group | NCU default / events | NCU no-control / events | Explanation |
|---|---|---|---|
| all other layers (both paths, including the stage-4 1×1 convs and, on the im2col path, the stride-2 stage-4 conv) | 1.08 | 1.00 | NCU locks the SM clock at 1,820 MHz (base); the event runs boost to 1,950–1,970 MHz; 1,970 / 1,820 = 1.08. These kernels are L1/TEX-bound, and L1 runs on the SM clock |
| direct, stage-4 3×3 convs (512→512 and s2 256→512) | 0.98–1.01 | 0.99–1.02 | waits on DRAM (DRAM 44–56%, L2 hits 23–37%), which does not run on the SM clock |
| gemm_naive, stage-4 3×3 s1 512→512 | 0.53–0.94 | 0.64–1.36 | run-to-run variation of ±30% in this DRAM/L2-sensitive kernel, in NCU and in the event runs alike (the im2col path's three timed passes in the same run were 408, 435 and 456 ms) |
| first launches of each no-control run (direct: the stem; im2col: the first three) | — | 1.08 | the GPU had not boosted yet (1,820 MHz) |

Conclusions: (1) the only systematic deviation is NCU's clock lock, which inflates kernels that run on the SM clock
(compute-, L1- or latency-bound) by the boost/base ratio (8% here) and leaves DRAM-bound kernels unchanged; that
difference is itself a cheap test of whether a kernel is DRAM-bound. (2) Flushing the caches before each kernel had no
visible effect, because every starter kernel re-reads its inputs thousands of times. (3) Within one run the host timer,
the whole-pass CUDA events and the sum of per-op events agree within 0.02%: launch gaps are negligible at these kernel
lengths. Differences between runs (up to 6% for the im2col path, all in stage 4) are run-to-run variation, so we compare
only within one run or over medians. The large host-only costs are set-up, which the scored region excludes on purpose.
(4) Comparing machines needs the clock: the T4's leaderboard run reports 1,567 MHz, and the T4 throttles under
sustained load (70 W cap), so §5's 3050 numbers are a baseline for relative speedups, not a T4 prediction. We will
repeat §5.1's dev-set row on the T4 when we submit T1.

## 7. Memory plan

| Buffer | Batch 100 (default) | Batch 500 | Notes |
|---|---|---|---|
| Weights + biases | 46.7 MB fp32 / 23.4 MB fp16 | same | loaded once; read through the read-only path |
| Stem weights, K-padded (K4) | 64 × 160 halves | same | repacked once at start, zero tail |
| Images (uint8, whole set resident) | 75 MB dev / 591 MB val | same | as the starter |
| Activations (all manifest tensors) | 1.13 GB fp32 / 0.57 GB fp16 | 5.67 GB fp32 / 2.84 GB fp16 | the starter allocates every tensor; buffer reuse is not worth the effort at these sizes on a 16 GB T4 |
| im2row A, K1 (fp32, every conv, largest = stem) | 0.74 GB | 3.69 GB | removed at T2 |
| im2row A, K4 (fp16, stem only, K_pad 160) | 0.40 GB | 2.01 GB | the other convs gather implicitly |

The largest configuration (batch 500 on the explicit T1 path) needs about 9.4 GB, within the T4's 16 GB but not our
8 GB development GPU, so batch 500 is only evaluated on the T4.

Per block: K3 128×128 with BK = 8 uses 8 KB of SMEM. K4 uses 20 KB per stage for 128×128, 15 KB for 128×64 and 25 KB for
256×64 (80-byte padded rows). Two padded stages of 128×128 (40 KB) leave room for only one block in the T4's 64 KB of
shared memory per SM, so the two-stage variant uses the XOR swizzle (2 × 16 KB = 32 KB, 2 blocks per SM). Registers:
about 128 per thread for K3 and the 8-warp K4, so 2 blocks of 256 threads per SM; L9's 214-register variant runs 2
blocks of 128 threads.

## 8. Risks and fallbacks

| Risk | Evidence | Fallback / mitigation |
|---|---|---|
| **The FP16 run fails the per-layer `top5` check.** `check.py --layers` requires the dumped top-5 of every debug image to equal the reference exactly, in both precisions (`top5_consistency_min` = 1.0), and the grader runs the per-layer check | Measured: the starter built with `ENABLE_FP16` passes every per-layer tensor (all within the 0.02 tolerance) and the end-to-end gate (top-1 agreement 100%, max logit error 1.6e-2), but fails `top5` on 1 of 8 debug images: in debug image 4 the reference logits of classes 663 and 483 differ by only 1.7e-3, so fp16 rounding swaps ranks 2 and 3. No FP16 run is on the leaderboard yet | ask the course staff on Teams this week whether the per-layer `top5` row is meant to be exact for FP16; submit the first FP16 engine on 10 Dec so the 11 Dec grading round shows the grader's verdict; if it stays exact, the final submission is FP32 (§1) |
| T4 does not pass the gate on the T4 by 14 Dec, for any reason | — | the last submission is the best FP32 tier (T3 or T2) |
| Declaring T4 before T3 is questioned | the tier ladder in spec §9 is ordered; tiers are verified against this document (spec §8) | T3 is still submitted on 11 Dec; ask the staff together with the `top5` question |
| A bug in the shared chunk loader breaks every tier at once | K2, K3 and K4 share it (§2.3) | exact-integer tests of the loader on every shape class, including the stem and 1×1 convs, before any kernel uses it; `check.py --layers` after every change |
| Register spills in K3/K4 (indices not compile-time constants, too large a thread tile) | L8 p54, L9 p50 | `ptxas -v` on every build; drop to one SMEM stage or 8×4 thread tiles |
| Tails: stem K = 147, stage-4 M tail (36 rows at batch 100), FC N = 1000, a short last batch if batch 64 or 128 wins | §3.2 | zero-fill + guarded stores from K1 on; exact-integer GEMM tests on 1568×128×64, 128×1000×512, 128×64×160 (L9 p61); `compute-sanitizer` memcheck and initcheck |
| Cache findings from the 3050 do not carry over to the T4 | the 3050 has a 1.5 MB L2, the T4 4 MB; the T4 throttles at 70 W (810–1335 MHz in L9 p63) | choose tile, K order, raster and batch from full 3-pass dev runs on the T4 with the SM clock recorded |
| Instructions the T4 lacks (`cp.async`, m16n8k16 fp16, bf16) | spec §8 | keep 75 in `CMAKE_CUDA_ARCHITECTURES`; test on the AWS T4 before every submission |
| Forbidden-name scan rejects a submission | spec §8 | run the same case-insensitive scan on `src/`, `include/`, `CMakeLists.txt` before `submit.py` |
| One submission per day; grading rounds are not daily | L8, L9 p3 | follow the calendar in §1; never put two tiers in one zip |

## 9. Work breakdown

The owners are unchanged from the proposal. Each kernel has one owner and one reviewer; the reviewer runs
`check.py --layers` and reads the Nsight Compute report before a change is merged.

| Kernel / task | Owner | Reviewer |
|---|---|---|
| Conv GEMM: im2col + tiled SGEMM (T1), implicit GEMM with the shared chunk loader (T2) | Chun-Wei | Miles |
| Conv register tiling, `float4`, per-shape tile configs (T3, FP32 fallback) | Chun-Wei | Eric |
| Tensor-core conv: `mma.sync`, FP16 path, stem im2row and weight repack (T4) | Chun-Wei + Eric | Miles |
| Fused epilogue: bias, residual add, ReLU | Eric | Chun-Wei |
| Normalize, maxpool, avgpool kernels | Eric | Miles |
| FC layer and top-5 kernels | Eric | Chun-Wei |
| Executor: batching, launch reduction, fusion (T5) | Eric | Chun-Wei |
| Nsight Compute / nsys profiling, per-layer time breakdown, roofline plots | Miles | Chun-Wei |
| Correctness: per-layer checks, exact-integer GEMM and loader tests, compute-sanitizer, FP16 tolerance and `top5` tracking | Miles | Eric |
| Build, sm_75 compatibility, forbidden-name scan, `submit.py` | Miles | Eric |
| Per-shape autotuning sweeps (tile size, K order, raster, batch) | Miles | Chun-Wei |
| Proposal, design spec, final report, presentation | all three | — |

Changes since the proposal: the T0 baseline of §5–6 and its measurement-only build are done (Miles). The two tracks
now run in parallel from 3 Dec: Eric starts the standalone tensor-core GEMM and its exact-integer tests while Chun-Wei
builds T1 and T2, and the T2 chunk loader is the interface the two tracks share. T3 becomes the FP32 fallback with one
configuration. The non-conv kernels are replaced from T2 on instead of on demand. Miles posts the two staff questions
(§1). The team's code lives in a private repository with one tag per submitted tier.

## 10. Verification plan

1. `check.py --layers` on the debug set before and after every change (per-layer max|err| / max|ref| ≤ 0.001 fp32,
   ≤ 0.02 fp16), including the exact per-layer `top5` row for every FP16 build (§8).
2. Stand-alone GEMM and chunk-loader tests in exact-integer mode (inputs in {−2..2}, zero tolerance) on the L9 p61
   shapes and on every shape class, one feature per test; no timing until they pass.
3. `compute-sanitizer` memcheck, then initcheck on the same shapes (proves the K-padding contract), then racecheck and
   synccheck on K4's SMEM staging and prefetch.
4. Production batch against the debug batch: logits of the dev set run at the chosen batch (100, 250 or 500, with any
   short last batch) compared with the same images run at batch 8.
5. `check.py --set dev --iters 3 --warmup 1` on the T4 for every number we compare or submit, with the SM clock
   recorded; tile, K-order, raster and batch choices are made from these runs, not from the 3050.
6. NCU on the top three shape classes at every tier, with the §4 metrics, for the final report's ablation table.
