## 5.1 End-to-end (CUDA events from the pristine build; host timers from the measurement build)

| Set (images) | Batch | Conv | CUDA-event median ms (3 timed) | images/s | Host ms per timed iter (median) | Host engine init ms | Host load_images ms | Host main total ms (1 warm-up + 3 timed) | SM MHz (mean) |
|---|---|---|---|---|---|---|---|---|---|
| debug (8) | 8 | direct | 633.1 | 12.64 | 632.2 | 115 | 1 | 2,652 | 1965 |
| debug (8) | 8 | im2col | 454.3 | 17.61 | 448.4 | 122 | 1 | 1,918 | 1961 |
| dev (500) | 32 | direct | 41,643.0 | 12.01 | 41,633.1 | 162 | 70 | 166,794 | 1956 |
| dev (500) | 32 | im2col | 31,661.9 | 15.79 | 31,664.5 | 130 | 68 | 127,188 | 1957 |
| dev (500) | 64 | direct | 42,032.1 | 11.90 | 42,035.1 | 132 | 72 | 168,338 | 1951 |
| dev (500) | 64 | im2col | 33,421.2 | 14.96 | 33,492.1 | 173 | 72 | 134,123 | 1950 |

## 5.1b CPU reference (CPU_EMULATION build, debug set, 1 timed pass, std::chrono)

| Batch | Conv | ms per pass (8 images) | ms per image | images/s | GPU (same set/batch) ms | GPU speedup |
|---|---|---|---|---|---|---|
| 1 | direct | 6,470 | 809 | 1.236 | — | — |
| 1 | im2col | 8,559 | 1,070 | 0.935 | — | — |
| 8 | direct | 6,768 | 846 | 1.182 | 633.1 | 11x |
| 8 | im2col | 8,655 | 1,082 | 0.924 | 454.3 | 19x |

## 5.2 Per shape class (per-op CUDA events, dev set, ms per pass over 500 images)

| Shape class | Convs | b32 direct ms (share) | b32 im2col ms (share) | b64 direct ms (share) | b64 im2col ms (share) |
|---|---|---|---|---|---|
| 3x3 s1 512->512 | 3 | 21,971 (52.7%) | 13,382 (41.1%) | 22,287 (53.0%) | 14,326 (42.8%) |
| 3x3 s1 64->64 | 4 | 6,150 (14.7%) | 6,506 (20.0%) | 6,146 (14.6%) | 6,505 (19.4%) |
| 3x3 s1 128->128 | 3 | 4,521 (10.8%) | 4,807 (14.8%) | 4,518 (10.7%) | 4,806 (14.3%) |
| 3x3 s1 256->256 | 3 | 4,357 (10.4%) | 4,660 (14.3%) | 4,350 (10.3%) | 4,652 (13.9%) |
| 3x3 s2 64->128 | 1 | 772 (1.9%) | 802 (2.5%) | 772 (1.8%) | 802 (2.4%) |
| 3x3 s2 128->256 | 1 | 768 (1.8%) | 777 (2.4%) | 767 (1.8%) | 776 (2.3%) |
| 3x3 s2 256->512 | 1 | 2,361 (5.7%) | 774 (2.4%) | 2,406 (5.7%) | 774 (2.3%) |
| 7x7 s2 3->64 | 1 | 508 (1.2%) | 576 (1.8%) | 508 (1.2%) | 575 (1.7%) |
| 1x1 s2 64->128 | 1 | 87 (0.2%) | 89 (0.3%) | 87 (0.2%) | 89 (0.3%) |
| 1x1 s2 128->256 | 1 | 87 (0.2%) | 87 (0.3%) | 87 (0.2%) | 87 (0.3%) |
| 1x1 s2 256->512 | 1 | 88 (0.2%) | 86 (0.3%) | 88 (0.2%) | 86 (0.3%) |
| non-conv ops (normalize, maxpool, avgpool, fc, top-5) | 5 | 38 (0.1%) | 38 (0.1%) | 31 (0.1%) | 31 (0.1%) |
| total | | 41,708 | 32,583 | 42,046 | 33,508 |
