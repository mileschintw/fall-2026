
### direct: per-kernel metrics (debug set, batch 8; NCU default = locked base clock, caches flushed)

| # | Op | Shape class | Kernel | Grid | Regs | NCU ms (default) | NCU ms (no clock/cache ctl) | SM MHz (default / none) | SM % | DRAM % | L1 hit % | L2 hit % | Achieved occ. % | Ld sectors/req | Top stalls (cycles/issue) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | conv1 | 7x7 s2 3->64 | conv_direct_kernel | (25088, 1, 1) | 39 | 8.698 | 8.695 | 1820 / 1820 | 40.1 | 1.63 | 99.8 | 91.5 | 91.9 | 16.5 | lg_throttle 14.1, long_scoreboard 6.9 |
| 1 | l1b0_conv1 | 3x3 s1 64->64 | conv_direct_kernel | (6272, 1, 1) | 39 | 26.313 | 25.192 | 1820 / 1900 | 11.8 | 0.24 | 96.9 | 92.2 | 91.8 | 16.5 | lg_throttle 261.6, long_scoreboard 40.2 |
| 2 | l1b0_conv2 | 3x3 s1 64->64 | conv_direct_kernel | (6272, 1, 1) | 39 | 26.413 | 24.722 | 1820 / 1950 | 11.8 | 0.35 | 96.7 | 98.2 | 91.6 | 16.5 | lg_throttle 258.5, long_scoreboard 40.4 |
| 3 | l1b1_conv1 | 3x3 s1 64->64 | conv_direct_kernel | (6272, 1, 1) | 39 | 26.330 | 24.650 | 1820 / 1950 | 11.8 | 0.23 | 96.8 | 95.0 | 92.1 | 16.5 | lg_throttle 258.1, long_scoreboard 40.2 |
| 4 | l1b1_conv2 | 3x3 s1 64->64 | conv_direct_kernel | (6272, 1, 1) | 39 | 26.288 | 24.328 | 1820 / 1970 | 11.8 | 0.35 | 96.6 | 96.1 | 92.6 | 16.5 | lg_throttle 257.4, long_scoreboard 40.6 |
| 5 | l2b0_conv1 | 3x3 s2 64->128 | conv_direct_kernel | (3136, 1, 1) | 39 | 13.240 | 12.249 | 1820 / 1970 | 11.7 | 0.36 | 92.2 | 99.7 | 97.9 | 16.5 | lg_throttle 279.5, long_scoreboard 43.0 |
| 6 | l2b0_ds | 1x1 s2 64->128 | conv_direct_kernel | (3136, 1, 1) | 39 | 1.493 | 1.383 | 1820 / 1970 | 12.2 | 1.48 | 99.7 | 72.2 | 96.0 | 16.4 | lg_throttle 167.3, long_scoreboard 27.2 |
| 7 | l2b0_conv2 | 3x3 s1 128->128 | conv_direct_kernel | (3136, 1, 1) | 39 | 25.818 | 23.898 | 1820 / 1970 | 11.7 | 0.19 | 89.5 | 100.2 | 97.6 | 16.5 | lg_throttle 306.9, long_scoreboard 55.3 |
| 8 | l2b1_conv1 | 3x3 s1 128->128 | conv_direct_kernel | (3136, 1, 1) | 39 | 25.856 | 23.919 | 1820 / 1970 | 11.7 | 0.14 | 90.2 | 100.0 | 97.7 | 16.5 | lg_throttle 313.0, long_scoreboard 51.2 |
| 9 | l2b1_conv2 | 3x3 s1 128->128 | conv_direct_kernel | (3136, 1, 1) | 39 | 25.804 | 23.865 | 1820 / 1970 | 11.7 | 0.20 | 89.0 | 100.0 | 97.6 | 16.5 | lg_throttle 307.0, long_scoreboard 55.4 |
| 10 | l3b0_conv1 | 3x3 s2 128->256 | conv_direct_kernel | (1568, 1, 1) | 39 | 13.217 | 12.197 | 1820 / 1970 | 11.5 | 0.24 | 78.7 | 99.8 | 96.6 | 16.4 | lg_throttle 308.4, long_scoreboard 57.2 |
| 11 | l3b0_ds | 1x1 s2 128->256 | conv_direct_kernel | (1568, 1, 1) | 39 | 1.494 | 1.381 | 1820 / 1970 | 12.0 | 0.78 | 93.5 | 99.3 | 96.1 | 16.5 | lg_throttle 230.8, long_scoreboard 35.4 |
| 12 | l3b0_conv2 | 3x3 s1 256->256 | conv_direct_kernel | (1568, 1, 1) | 39 | 25.023 | 23.151 | 1820 / 1970 | 11.5 | 18.88 | 77.5 | 83.6 | 96.9 | 16.4 | lg_throttle 316.2, long_scoreboard 72.8 |
| 13 | l3b1_conv1 | 3x3 s1 256->256 | conv_direct_kernel | (1568, 1, 1) | 39 | 24.995 | 23.201 | 1820 / 1970 | 11.5 | 18.87 | 77.0 | 84.4 | 96.9 | 16.4 | lg_throttle 317.2, long_scoreboard 73.7 |
| 14 | l3b1_conv2 | 3x3 s1 256->256 | conv_direct_kernel | (1568, 1, 1) | 39 | 24.900 | 23.062 | 1820 / 1970 | 11.5 | 19.25 | 76.0 | 84.3 | 97.0 | 16.4 | lg_throttle 309.9, long_scoreboard 80.4 |
| 15 | l4b0_conv1 | 3x3 s2 256->512 | conv_direct_kernel | (784, 1, 1) | 39 | 33.684 | 33.804 | 1820 / 1970 | 4.3 | 55.97 | 52.8 | 37.4 | 96.5 | 16.4 | lg_throttle 609.8, long_scoreboard 442.4 |
| 16 | l4b0_ds | 1x1 s2 256->512 | conv_direct_kernel | (784, 1, 1) | 39 | 1.531 | 1.415 | 1820 / 1970 | 11.6 | 0.55 | 85.9 | 99.5 | 93.8 | 16.5 | lg_throttle 275.6, long_scoreboard 43.1 |
| 17 | l4b0_conv2 | 3x3 s1 512->512 | conv_direct_kernel | (784, 1, 1) | 39 | 106.331 | 108.394 | 1820 / 1970 | 2.5 | 43.66 | 47.8 | 23.2 | 97.0 | 16.4 | lg_throttle 1204.1, long_scoreboard 737.1 |
| 18 | l4b1_conv1 | 3x3 s1 512->512 | conv_direct_kernel | (784, 1, 1) | 39 | 106.598 | 108.142 | 1820 / 1970 | 2.4 | 43.51 | 47.7 | 22.9 | 97.0 | 16.4 | lg_throttle 1198.4, long_scoreboard 743.1 |
| 19 | l4b1_conv2 | 3x3 s1 512->512 | conv_direct_kernel | (784, 1, 1) | 39 | 105.011 | 106.971 | 1820 / 1970 | 2.5 | 43.86 | 48.1 | 23.3 | 98.5 | 16.4 | lg_throttle 1186.5, long_scoreboard 731.0 |

### direct: NCU rules (OPT/WRN), estimated speedup over the 20 kernels

| Kernel | Rule | Type | Kernels flagged | Est. speedup % (min–max) | Time-weighted mean % | Example message |
|---|---|---|---|---|---|---|
| conv_direct_kernel | HighPipeUtilization | OPT | 19 | 97.4–99.8 | 99.4 | All compute pipelines are under-utilized. Either this workload is very small or it doesn't issue enough warps per scheduler. Check the Launch Statistics and Scheduler Statistics sections for further details. |
| conv_direct_kernel | UncoalescedGlobalAccess | OPT | 20 | 29.6–86.5 | 78.6 | This workload has uncoalesced global accesses resulting in a total of 662437888 excessive sectors (85% of the total 780780544 sectors). Check the L2 Theoretical Sectors Global Excessive table for the primary source locations. The CUDA Programming Guide (https: |
| conv_direct_kernel | CPIStall | OPT | 24 | 2.3–56.5 | 34.3 | On average, each warp of this workload spends 1198.4 cycles being stalled waiting for the L1 instruction queue for local and global (LG) memory operations to be not full. Typically, this stall occurs only when executing local or global memory instructions extr |
| conv_direct_kernel | MemoryCacheAccessPattern | OPT | 20 | 18.4–85.3 | 48.6 | The memory access pattern for global loads from L1TEX might not be optimal. On average, only 4.0 of the 32 bytes transmitted per sector are utilized by each thread. This could possibly be caused by a stride between threads. Check the Source Counters section fo |
| conv_direct_kernel | IssueSlotUtilization | OPT | 20 | 2.3–59.9 | 32.3 | Every scheduler is capable of issuing one instruction per cycle, but for this workload each scheduler only issues an instruction every 167.3 cycles. This might leave hardware resources underutilized and may lead to less optimal performance. Out of the maximum  |
| conv_direct_kernel | WorkloadImbalance | OPT | 2 | 5.5–6.1 | 6.0 | One or more L2 Slices have a much higher number of active cycles than the average number of active cycles. Maximum instance value is 17.35% above the average, while the minimum instance value is 3.91% below the average. |
| conv_direct_kernel | SOLBottleneck | OPT | 5 | — | nan | This workload exhibits low compute throughput and memory bandwidth utilization relative to the peak performance of this device. Achieved compute throughput and/or memory bandwidth below 60.0% of peak typically indicate latency issues. Look at Scheduler Statist |

### direct: NCU vs CUDA events per conv op (debug set, batch 8)

| Op | Shape class | CUDA events ms | NCU default ms | NCU no-ctl ms | default / events | no-ctl / events |
|---|---|---|---|---|---|---|
| conv1 | 7x7 s2 3->64 | 8.036 | 8.698 | 8.695 | 1.08 | 1.08 |
| l1b0_conv1 | 3x3 s1 64->64 | 24.326 | 26.313 | 25.192 | 1.08 | 1.04 |
| l1b0_conv2 | 3x3 s1 64->64 | 24.395 | 26.413 | 24.722 | 1.08 | 1.01 |
| l1b1_conv1 | 3x3 s1 64->64 | 24.336 | 26.330 | 24.650 | 1.08 | 1.01 |
| l1b1_conv2 | 3x3 s1 64->64 | 24.294 | 26.288 | 24.328 | 1.08 | 1.00 |
| l2b0_conv1 | 3x3 s2 64->128 | 12.233 | 13.240 | 12.249 | 1.08 | 1.00 |
| l2b0_ds | 1x1 s2 64->128 | 1.381 | 1.493 | 1.383 | 1.08 | 1.00 |
| l2b0_conv2 | 3x3 s1 128->128 | 23.849 | 25.818 | 23.898 | 1.08 | 1.00 |
| l2b1_conv1 | 3x3 s1 128->128 | 23.903 | 25.856 | 23.919 | 1.08 | 1.00 |
| l2b1_conv2 | 3x3 s1 128->128 | 23.835 | 25.804 | 23.865 | 1.08 | 1.00 |
| l3b0_conv1 | 3x3 s2 128->256 | 12.193 | 13.217 | 12.197 | 1.08 | 1.00 |
| l3b0_ds | 1x1 s2 128->256 | 1.382 | 1.494 | 1.381 | 1.08 | 1.00 |
| l3b0_conv2 | 3x3 s1 256->256 | 23.065 | 25.023 | 23.151 | 1.08 | 1.00 |
| l3b1_conv1 | 3x3 s1 256->256 | 23.134 | 24.995 | 23.201 | 1.08 | 1.00 |
| l3b1_conv2 | 3x3 s1 256->256 | 23.089 | 24.900 | 23.062 | 1.08 | 1.00 |
| l4b0_conv1 | 3x3 s2 256->512 | 33.256 | 33.684 | 33.804 | 1.01 | 1.02 |
| l4b0_ds | 1x1 s2 256->512 | 1.417 | 1.531 | 1.415 | 1.08 | 1.00 |
| l4b0_conv2 | 3x3 s1 512->512 | 106.491 | 106.331 | 108.394 | 1.00 | 1.02 |
| l4b1_conv1 | 3x3 s1 512->512 | 109.010 | 106.598 | 108.142 | 0.98 | 0.99 |
| l4b1_conv2 | 3x3 s1 512->512 | 107.246 | 105.011 | 106.971 | 0.98 | 1.00 |
| all 20 convs | | 630.9 | 649.0 | 634.6 | 1.03 | 1.01 |

Non-conv ops (CUDA events): 1.13 ms; whole forward by per-op events: 632.0 ms

### im2col: per-kernel metrics (debug set, batch 8; NCU default = locked base clock, caches flushed)

| # | Op | Shape class | Kernel | Grid | Regs | NCU ms (default) | NCU ms (no clock/cache ctl) | SM MHz (default / none) | SM % | DRAM % | L1 hit % | L2 hit % | Achieved occ. % | Ld sectors/req | Top stalls (cycles/issue) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | conv1 | 7x7 s2 3->64 | im2col_kernel | (57624, 1, 1) | 30 | 0.996 | 0.997 | 1820 / 1820 | 80.7 | 29.44 | 31.6 | 95.3 | 89.1 | 5.9 | wait 3.6, not_selected 3.2 |
| 1 | conv1 | 7x7 s2 3->64 | gemm_naive_epilogue_kernel | (25088, 1, 1) | 25 | 8.852 | 8.857 | 1820 / 1820 | 37.0 | 4.42 | 99.7 | 32.7 | 97.7 | 16.5 | lg_throttle 54.5, long_scoreboard 10.4 |
| 2 | l1b0_conv1 | 3x3 s1 64->64 | im2col_kernel | (56448, 1, 1) | 30 | 0.969 | 0.969 | 1820 / 1820 | 81.1 | 30.50 | 8.8 | 93.8 | 89.0 | 4.0 | wait 3.6, not_selected 3.3 |
| 3 | l1b0_conv1 | 3x3 s1 64->64 | gemm_naive_epilogue_kernel | (6272, 1, 1) | 25 | 26.863 | 26.880 | 1820 / 1820 | 11.8 | 1.12 | 97.4 | 92.9 | 99.2 | 16.5 | lg_throttle 212.2, long_scoreboard 32.2 |
| 4 | l1b0_conv2 | 3x3 s1 64->64 | im2col_kernel | (56448, 1, 1) | 30 | 0.969 | 0.905 | 1820 / 1950 | 81.1 | 30.47 | 8.8 | 93.9 | 89.0 | 4.0 | wait 3.6, not_selected 3.3 |
| 5 | l1b0_conv2 | 3x3 s1 64->64 | gemm_naive_epilogue_kernel | (6272, 1, 1) | 25 | 26.942 | 25.149 | 1820 / 1950 | 11.8 | 1.23 | 97.3 | 92.2 | 99.2 | 16.5 | lg_throttle 212.7, long_scoreboard 32.2 |
| 6 | l1b1_conv1 | 3x3 s1 64->64 | im2col_kernel | (56448, 1, 1) | 30 | 0.969 | 0.898 | 1820 / 1970 | 81.1 | 30.47 | 8.7 | 93.8 | 89.0 | 4.0 | wait 3.6, not_selected 3.3 |
| 7 | l1b1_conv1 | 3x3 s1 64->64 | gemm_naive_epilogue_kernel | (6272, 1, 1) | 25 | 26.883 | 24.832 | 1820 / 1970 | 11.8 | 1.12 | 97.3 | 93.0 | 99.2 | 16.5 | lg_throttle 212.7, long_scoreboard 32.0 |
| 8 | l1b1_conv2 | 3x3 s1 64->64 | im2col_kernel | (56448, 1, 1) | 30 | 0.969 | 0.897 | 1820 / 1970 | 81.1 | 30.47 | 8.7 | 93.8 | 89.0 | 4.0 | wait 3.6, not_selected 3.3 |
| 9 | l1b1_conv2 | 3x3 s1 64->64 | gemm_naive_epilogue_kernel | (6272, 1, 1) | 25 | 26.838 | 24.785 | 1820 / 1970 | 11.9 | 1.23 | 97.4 | 92.0 | 99.2 | 16.5 | lg_throttle 211.5, long_scoreboard 32.5 |
| 10 | l2b0_conv1 | 3x3 s2 64->128 | im2col_kernel | (14112, 1, 1) | 30 | 0.248 | 0.230 | 1820 / 1970 | 79.3 | 38.74 | 1.7 | 77.1 | 88.1 | 4.0 | wait 3.6, not_selected 3.0 |
| 11 | l2b0_conv1 | 3x3 s2 64->128 | gemm_naive_epilogue_kernel | (3136, 1, 1) | 25 | 13.490 | 12.462 | 1820 / 1970 | 11.8 | 0.63 | 93.5 | 98.6 | 98.5 | 16.5 | lg_throttle 209.2, long_scoreboard 34.3 |
| 12 | l2b0_ds | 1x1 s2 64->128 | im2col_kernel | (1568, 1, 1) | 30 | 0.030 | 0.028 | 1800 / 1950 | 73.7 | 48.78 | 0.0 | 50.2 | 89.9 | 4.0 | wait 3.5, not_selected 2.9 |
| 13 | l2b0_ds | 1x1 s2 64->128 | gemm_naive_epilogue_kernel | (3136, 1, 1) | 25 | 1.492 | 1.379 | 1820 / 1970 | 12.1 | 1.49 | 99.7 | 72.1 | 96.0 | 16.4 | lg_throttle 170.6, long_scoreboard 20.2 |
| 14 | l2b0_conv2 | 3x3 s1 128->128 | im2col_kernel | (28224, 1, 1) | 30 | 0.483 | 0.447 | 1820 / 1970 | 81.2 | 30.56 | 8.4 | 93.6 | 90.2 | 4.0 | wait 3.6, not_selected 3.4 |
| 15 | l2b0_conv2 | 3x3 s1 128->128 | gemm_naive_epilogue_kernel | (3136, 1, 1) | 25 | 26.946 | 24.895 | 1820 / 1970 | 11.8 | 0.63 | 93.0 | 98.5 | 98.6 | 16.5 | lg_throttle 210.8, long_scoreboard 36.2 |
| 16 | l2b1_conv1 | 3x3 s1 128->128 | im2col_kernel | (28224, 1, 1) | 30 | 0.483 | 0.447 | 1820 / 1970 | 81.2 | 30.53 | 8.4 | 93.8 | 90.2 | 4.0 | wait 3.6, not_selected 3.4 |
| 17 | l2b1_conv1 | 3x3 s1 128->128 | gemm_naive_epilogue_kernel | (3136, 1, 1) | 25 | 26.986 | 24.926 | 1820 / 1970 | 11.8 | 0.57 | 93.2 | 98.6 | 98.6 | 16.5 | lg_throttle 212.0, long_scoreboard 35.5 |
| 18 | l2b1_conv2 | 3x3 s1 128->128 | im2col_kernel | (28224, 1, 1) | 30 | 0.483 | 0.447 | 1820 / 1970 | 81.2 | 30.56 | 8.4 | 93.9 | 90.2 | 4.0 | wait 3.6, not_selected 3.4 |
| 19 | l2b1_conv2 | 3x3 s1 128->128 | gemm_naive_epilogue_kernel | (3136, 1, 1) | 25 | 26.943 | 24.886 | 1820 / 1970 | 11.8 | 0.63 | 92.9 | 98.5 | 98.6 | 16.5 | lg_throttle 210.5, long_scoreboard 36.3 |
| 20 | l3b0_conv1 | 3x3 s2 128->256 | im2col_kernel | (7056, 1, 1) | 30 | 0.124 | 0.115 | 1820 / 1960 | 79.0 | 38.48 | 1.6 | 76.7 | 89.6 | 4.0 | wait 3.6, not_selected 3.1 |
| 21 | l3b0_conv1 | 3x3 s2 128->256 | gemm_naive_epilogue_kernel | (1568, 1, 1) | 25 | 13.228 | 12.235 | 1820 / 1970 | 12.0 | 0.39 | 78.4 | 99.7 | 97.6 | 16.2 | lg_throttle 135.7, long_scoreboard 104.0 |
| 22 | l3b0_ds | 1x1 s2 128->256 | im2col_kernel | (784, 1, 1) | 30 | 0.016 | 0.015 | 1790 / 1940 | 68.6 | 44.34 | 0.0 | 50.4 | 87.9 | 4.0 | wait 3.5, not_selected 3.0 |
| 23 | l3b0_ds | 1x1 s2 128->256 | gemm_naive_epilogue_kernel | (1568, 1, 1) | 25 | 1.486 | 1.373 | 1820 / 1970 | 12.0 | 0.79 | 93.3 | 99.3 | 96.1 | 16.5 | lg_throttle 185.3, long_scoreboard 27.7 |
| 24 | l3b0_conv2 | 3x3 s1 256->256 | im2col_kernel | (14112, 1, 1) | 30 | 0.241 | 0.223 | 1820 / 1970 | 81.1 | 30.56 | 7.8 | 93.6 | 91.3 | 4.0 | wait 3.6, not_selected 3.6 |
| 25 | l3b0_conv2 | 3x3 s1 256->256 | gemm_naive_epilogue_kernel | (1568, 1, 1) | 25 | 26.426 | 24.416 | 1820 / 1970 | 12.0 | 3.37 | 78.4 | 97.1 | 97.8 | 16.3 | lg_throttle 136.1, long_scoreboard 105.7 |
| 26 | l3b1_conv1 | 3x3 s1 256->256 | im2col_kernel | (14112, 1, 1) | 30 | 0.241 | 0.223 | 1820 / 1970 | 81.1 | 30.53 | 7.7 | 93.8 | 91.3 | 4.0 | wait 3.6, not_selected 3.6 |
| 27 | l3b1_conv1 | 3x3 s1 256->256 | gemm_naive_epilogue_kernel | (1568, 1, 1) | 25 | 26.469 | 24.449 | 1820 / 1970 | 12.0 | 3.34 | 78.5 | 97.1 | 97.8 | 16.3 | lg_throttle 137.1, long_scoreboard 104.3 |
| 28 | l3b1_conv2 | 3x3 s1 256->256 | im2col_kernel | (14112, 1, 1) | 30 | 0.241 | 0.223 | 1820 / 1970 | 81.1 | 30.66 | 7.6 | 93.2 | 91.3 | 4.0 | wait 3.6, not_selected 3.6 |
| 29 | l3b1_conv2 | 3x3 s1 256->256 | gemm_naive_epilogue_kernel | (1568, 1, 1) | 25 | 26.425 | 24.416 | 1820 / 1970 | 12.0 | 3.35 | 77.8 | 97.4 | 97.8 | 16.3 | lg_throttle 131.1, long_scoreboard 110.6 |
| 30 | l4b0_conv1 | 3x3 s2 256->512 | im2col_kernel | (3528, 1, 1) | 30 | 0.063 | 0.058 | 1800 / 1960 | 77.8 | 37.66 | 1.5 | 76.1 | 90.6 | 4.0 | wait 3.6, not_selected 3.2 |
| 31 | l4b0_conv1 | 3x3 s2 256->512 | gemm_naive_epilogue_kernel | (784, 1, 1) | 25 | 13.383 | 12.364 | 1820 / 1970 | 11.9 | 6.58 | 78.1 | 94.6 | 95.8 | 16.3 | lg_throttle 126.4, long_scoreboard 110.4 |
| 32 | l4b0_ds | 1x1 s2 256->512 | im2col_kernel | (392, 1, 1) | 30 | 0.010 | 0.009 | 1790 / 1940 | 60.3 | 37.41 | 0.0 | 50.5 | 86.0 | 4.0 | wait 3.5, not_selected 3.0 |
| 33 | l4b0_ds | 1x1 s2 256->512 | gemm_naive_epilogue_kernel | (784, 1, 1) | 25 | 1.489 | 1.375 | 1820 / 1970 | 11.9 | 0.57 | 76.5 | 99.7 | 95.0 | 16.4 | long_scoreboard 119.4, lg_throttle 103.0 |
| 34 | l4b0_conv2 | 3x3 s1 512->512 | im2col_kernel | (7056, 1, 1) | 30 | 0.121 | 0.112 | 1810 / 1960 | 80.5 | 30.26 | 6.8 | 93.3 | 91.0 | 4.0 | wait 3.6, not_selected 3.6 |
| 35 | l4b0_conv2 | 3x3 s1 512->512 | gemm_naive_epilogue_kernel | (784, 1, 1) | 25 | 27.846 | 33.852 | 1820 / 1970 | 11.9 | 31.55 | 76.2 | 71.4 | 96.6 | 16.3 | lg_throttle 121.9, long_scoreboard 121.3 |
| 36 | l4b1_conv1 | 3x3 s1 512->512 | im2col_kernel | (7056, 1, 1) | 30 | 0.121 | 0.112 | 1810 / 1970 | 80.5 | 30.41 | 6.9 | 92.9 | 91.1 | 4.0 | wait 3.6, not_selected 3.6 |
| 37 | l4b1_conv1 | 3x3 s1 512->512 | gemm_naive_epilogue_kernel | (784, 1, 1) | 25 | 27.540 | 35.651 | 1820 / 1970 | 11.7 | 30.52 | 75.7 | 54.2 | 80.2 | 16.3 | lg_throttle 243.0, long_scoreboard 196.6 |
| 38 | l4b1_conv2 | 3x3 s1 512->512 | im2col_kernel | (7056, 1, 1) | 30 | 0.121 | 0.111 | 1810 / 1960 | 80.5 | 30.39 | 6.8 | 93.6 | 91.0 | 4.0 | wait 3.6, not_selected 3.6 |
| 39 | l4b1_conv2 | 3x3 s1 512->512 | gemm_naive_epilogue_kernel | (784, 1, 1) | 25 | 36.026 | 52.386 | 1820 / 1970 | 9.9 | 36.92 | 75.8 | 76.3 | 65.6 | 16.3 | long_scoreboard 185.5, lg_throttle 116.2 |

### im2col: NCU rules (OPT/WRN), estimated speedup over the 40 kernels

| Kernel | Rule | Type | Kernels flagged | Est. speedup % (min–max) | Time-weighted mean % | Example message |
|---|---|---|---|---|---|---|
| gemm_naive_epilogue_kernel | HighPipeUtilization | OPT | 20 | 91.3–98.1 | 97.6 | All compute pipelines are under-utilized. Either this workload is very small or it doesn't issue enough warps per scheduler. Check the Launch Statistics and Scheduler Statistics sections for further details. |
| gemm_naive_epilogue_kernel | MemoryCacheAccessPattern | OPT | 20 | 32.3–86.8 | 83.2 | The memory access pattern for global loads from L1TEX might not be optimal. On average, only 4.0 of the 32 bytes transmitted per sector are utilized by each thread. This could possibly be caused by a stride between threads. Check the Source Counters section fo |
| gemm_naive_epilogue_kernel | UncoalescedGlobalAccess | OPT | 20 | 36.1–97.8 | 79.5 | This workload has uncoalesced global accesses resulting in a total of 809238528 excessive sectors (85% of the total 953820672 sectors). Check the L2 Theoretical Sectors Global Excessive table for the primary source locations. The CUDA Programming Guide (https: |
| gemm_naive_epilogue_kernel | CPIStall | OPT | 29 | 0.8–63.0 | 4.8 | On average, each warp of this workload spends 185.5 cycles being stalled waiting for a scoreboard dependency on a L1TEX (local, global, surface, texture) operation. Find the instruction producing the data being waited upon to identify the culprit. To reduce th |
| gemm_naive_epilogue_kernel | IssueSlotUtilization | OPT | 20 | 0.8–63.0 | 4.9 | Every scheduler is capable of issuing one instruction per cycle, but for this workload each scheduler only issues an instruction every 39.9 cycles. This might leave hardware resources underutilized and may lead to less optimal performance. Out of the maximum o |
| gemm_naive_epilogue_kernel | AchievedOccupancy | OPT | 2 | 2.9–18.2 | 11.5 | The difference between calculated theoretical (100.0%) and measured achieved occupancy (65.6%) can be the result of warp scheduling overheads or workload imbalances during the kernel execution. Load imbalances can occur between warps within a block as well as  |
| im2col_kernel | AchievedOccupancy | OPT | 10 | 10.1–14.0 | 11.0 | The difference between calculated theoretical (100.0%) and measured achieved occupancy (89.1%) can be the result of warp scheduling overheads or workload imbalances during the kernel execution. Load imbalances can occur between warps within a block as well as  |
| im2col_kernel | WorkloadImbalance | OPT | 12 | 5.1–6.0 | 5.4 | One or more L2 Slices have a much higher number of active cycles than the average number of active cycles. Maximum instance value is 6.74% above the average, while the minimum instance value is 1.10% below the average. |
| im2col_kernel | UncoalescedGlobalAccess | OPT | 1 | 18.4–18.4 | 18.4 | This workload has uncoalesced global accesses resulting in a total of 971408 excessive sectors (21% of the total 4639408 sectors). Check the L2 Theoretical Sectors Global Excessive table for the primary source locations. The CUDA Programming Guide (https://doc |
| gemm_naive_epilogue_kernel | WorkloadImbalance | OPT | 1 | 5.7–5.7 | 5.7 | One or more L2 Slices have a much higher number of active cycles than the average number of active cycles. Maximum instance value is 13.31% above the average, while the minimum instance value is 6.90% below the average. |
| im2col_kernel | MemoryCacheAccessPattern | OPT | 1 | 4.9–4.9 | 4.9 | The memory access pattern for global loads from L1TEX might not be optimal. On average, only 20.8 of the 32 bytes transmitted per sector are utilized by each thread. This could possibly be caused by a stride between threads. Check the Source Counters section f |
| im2col_kernel | LaunchConfiguration | OPT | 1 | 25.0–25.0 | 25.0 | A wave of thread blocks is defined as the maximum number of blocks that can be executed in parallel on the target GPU. The number of blocks in a wave depends on the number of multiprocessors and the theoretical occupancy of the kernel. This kernel launch resul |
| gemm_naive_epilogue_kernel | SOLBottleneck | OPT | 1 | — | nan | This workload exhibits low compute throughput and memory bandwidth utilization relative to the peak performance of this device. Achieved compute throughput and/or memory bandwidth below 60.0% of peak typically indicate latency issues. Look at Scheduler Statist |
| im2col_kernel | SOLBottleneck | OPT | 6 | — | nan | Compute is more heavily utilized than Memory: Look at the Compute Workload Analysis section to see what the compute pipelines are spending their time doing. Also, consider whether any computation is redundant and could be reduced or moved to look-up tables. |
| im2col_kernel | PMSamplingData | WRN | 1 | — | nan | Sampling interval is larger than 10% of the workload duration, which likely results in very few collected samples. |

### im2col: NCU vs CUDA events per conv op (debug set, batch 8)

| Op | Shape class | CUDA events ms | NCU default ms | NCU no-ctl ms | default / events | no-ctl / events |
|---|---|---|---|---|---|---|
| conv1 | 7x7 s2 3->64 | 9.121 | 9.848 | 9.854 | 1.08 | 1.08 |
| l1b0_conv1 | 3x3 s1 64->64 | 25.792 | 27.831 | 27.850 | 1.08 | 1.08 |
| l1b0_conv2 | 3x3 s1 64->64 | 25.897 | 27.911 | 26.054 | 1.08 | 1.01 |
| l1b1_conv1 | 3x3 s1 64->64 | 25.832 | 27.852 | 25.730 | 1.08 | 1.00 |
| l1b1_conv2 | 3x3 s1 64->64 | 25.788 | 27.807 | 25.681 | 1.08 | 1.00 |
| l2b0_conv1 | 3x3 s2 64->128 | 12.738 | 13.738 | 12.692 | 1.08 | 1.00 |
| l2b0_ds | 1x1 s2 64->128 | 1.415 | 1.523 | 1.407 | 1.08 | 0.99 |
| l2b0_conv2 | 3x3 s1 128->128 | 25.439 | 27.429 | 25.342 | 1.08 | 1.00 |
| l2b1_conv1 | 3x3 s1 128->128 | 25.470 | 27.469 | 25.373 | 1.08 | 1.00 |
| l2b1_conv2 | 3x3 s1 128->128 | 25.428 | 27.425 | 25.332 | 1.08 | 1.00 |
| l3b0_conv1 | 3x3 s2 128->256 | 12.386 | 13.352 | 12.350 | 1.08 | 1.00 |
| l3b0_ds | 1x1 s2 128->256 | 1.396 | 1.503 | 1.388 | 1.08 | 0.99 |
| l3b0_conv2 | 3x3 s1 256->256 | 24.714 | 26.667 | 24.639 | 1.08 | 1.00 |
| l3b1_conv1 | 3x3 s1 256->256 | 24.708 | 26.710 | 24.672 | 1.08 | 1.00 |
| l3b1_conv2 | 3x3 s1 256->256 | 24.720 | 26.667 | 24.638 | 1.08 | 1.00 |
| l4b0_conv1 | 3x3 s2 256->512 | 12.462 | 13.446 | 12.423 | 1.08 | 1.00 |
| l4b0_ds | 1x1 s2 256->512 | 1.392 | 1.498 | 1.384 | 1.08 | 0.99 |
| l4b0_conv2 | 3x3 s1 512->512 | 52.954 | 27.967 | 33.963 | 0.53 | 0.64 |
| l4b1_conv1 | 3x3 s1 512->512 | 35.610 | 27.660 | 35.763 | 0.78 | 1.00 |
| l4b1_conv2 | 3x3 s1 512->512 | 38.570 | 36.147 | 52.497 | 0.94 | 1.36 |
| all 20 convs | | 431.8 | 420.5 | 429.0 | 0.97 | 0.99 |

Non-conv ops (CUDA events): 1.14 ms; whole forward by per-op events: 433.0 ms
