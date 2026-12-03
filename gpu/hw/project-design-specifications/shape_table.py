"""Shape-class tables for the GPU final-project design spec (ResNet-18 on a T4).

Prints Markdown tables: per shape class GEMM size, FLOPs, arithmetic intensity (compulsory traffic for
implicit GEMM, operand traffic for explicit im2row), roofline position on the T4 for FP32 and FP16, and
blocks / waves for candidate tile shapes. All inputs come from the project spec (sections 2-3); nothing
here is measured.

    python shape_table.py            # batch 64
    python shape_table.py --batch 32
"""
import argparse
import math

FP32_PEAK = 8.1e12      # FLOP/s, spec section 3
FP16_TC_PEAK = 65e12    # FLOP/s, tensor cores, spec section 3
DRAM_BW = 320e9         # B/s, spec section 3
SMS = 40

# (name, k, stride, cin, cout, in_hw, out_hw, has_skip), from the spec's op list
CONVS = [
    ("conv1", 7, 2, 3, 64, 224, 112, False),
    ("l1b0_conv1", 3, 1, 64, 64, 56, 56, False),
    ("l1b0_conv2", 3, 1, 64, 64, 56, 56, True),
    ("l1b1_conv1", 3, 1, 64, 64, 56, 56, False),
    ("l1b1_conv2", 3, 1, 64, 64, 56, 56, True),
    ("l2b0_conv1", 3, 2, 64, 128, 56, 28, False),
    ("l2b0_ds", 1, 2, 64, 128, 56, 28, False),
    ("l2b0_conv2", 3, 1, 128, 128, 28, 28, True),
    ("l2b1_conv1", 3, 1, 128, 128, 28, 28, False),
    ("l2b1_conv2", 3, 1, 128, 128, 28, 28, True),
    ("l3b0_conv1", 3, 2, 128, 256, 28, 14, False),
    ("l3b0_ds", 1, 2, 128, 256, 28, 14, False),
    ("l3b0_conv2", 3, 1, 256, 256, 14, 14, True),
    ("l3b1_conv1", 3, 1, 256, 256, 14, 14, False),
    ("l3b1_conv2", 3, 1, 256, 256, 14, 14, True),
    ("l4b0_conv1", 3, 2, 256, 512, 14, 7, False),
    ("l4b0_ds", 1, 2, 256, 512, 14, 7, False),
    ("l4b0_conv2", 3, 1, 512, 512, 7, 7, True),
    ("l4b1_conv1", 3, 1, 512, 512, 7, 7, False),
    ("l4b1_conv2", 3, 1, 512, 512, 7, 7, True),
]


def class_key(c):
    _, k, s, cin, cout, *_ = c
    return f"{k}x{k} s{s} {cin}->{cout}"


def conv_stats(c, B, eb):
    """eb = bytes per element. Returns dict for one conv at batch B."""
    _, k, s, cin, cout, ihw, ohw, skip = c
    M, N, K = B * ohw * ohw, cout, k * k * cin
    flop = 2 * M * N * K
    x_in = B * ihw * ihw * cin * eb
    if k < s:                                      # 1x1 stride 2 reads only every s-th pixel in each direction
        x_in = M * cin * eb
    w = N * K * eb
    out = M * N * eb
    sk = out if skip else 0
    implicit = x_in + w + out + sk                 # each tensor touched once (ideal cache reuse)
    a_mat = M * K * eb
    explicit_gemm = a_mat + w + out + sk           # what the GEMM kernel itself moves
    explicit_total = x_in + 2 * a_mat + w + out + sk  # transform reads x, writes A; GEMM reads A
    return dict(M=M, N=N, K=K, flop=flop, implicit=implicit, explicit_gemm=explicit_gemm,
                explicit_total=explicit_total, a_mat=a_mat)


def bound(ai, ridge):
    if ai < 0.8 * ridge:
        return "memory"
    if ai > 1.25 * ridge:
        return "compute"
    return "ridge"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, default=64)
    B = ap.parse_args().batch
    r32, r16 = FP32_PEAK / DRAM_BW, FP16_TC_PEAK / DRAM_BW

    classes = {}
    for c in CONVS:
        classes.setdefault(class_key(c), []).append(c)

    print(f"# Shape classes at batch {B} (T4: FP32 ridge {r32:.1f} FLOP/B, FP16 tensor-core ridge {r16:.0f} FLOP/B)\n")
    print("| class | convs | M | N | K | GFLOP (all convs) | AI implicit fp32 | AI explicit GEMM fp32 | "
          "AI implicit fp16 | AI explicit GEMM fp16 | FP32 bound (implicit / explicit) | FP16 TC bound (explicit) | "
          "im2row A per conv (fp32 MB) | floor time fp32 implicit (ms) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    tot_flop = 0
    tot_floor = 0
    for key, cs in classes.items():
        s32 = [conv_stats(c, B, 4) for c in cs]
        s16 = [conv_stats(c, B, 2) for c in cs]
        flop = sum(x["flop"] for x in s32)
        ai = lambda ss, f: flop / sum(x[f] for x in ss)
        a32i, a32e, a16i, a16e = ai(s32, "implicit"), ai(s32, "explicit_gemm"), ai(s16, "implicit"), ai(s16, "explicit_gemm")
        floor = max(flop / FP32_PEAK, sum(x["implicit"] for x in s32) / DRAM_BW) * 1e3
        tot_flop += flop
        tot_floor += floor
        Ks = sorted({x["K"] for x in s32})
        print(f"| {key} | {len(cs)} | {s32[0]['M']:,} | {s32[0]['N']} | {'/'.join(map(str, Ks))} | {flop / 1e9:.1f} | "
              f"{a32i:.0f} | {a32e:.0f} | {a16i:.0f} | {a16e:.0f} | {bound(a32i, r32)} / {bound(a32e, r32)} | "
              f"{bound(a16e, r16)} | {s32[0]['a_mat'] / 1e6:.0f} | {floor:.2f} |")
    # fc
    M, N, K = B, 1000, 512
    flop = 2 * M * N * K
    b32 = (M * K + N * K + M * N) * 4
    print(f"| fc 512->1000 | 1 | {M} | {N} | {K} | {flop / 1e9:.2f} | {flop / b32:.0f} | {flop / b32:.0f} | "
          f"{2 * flop / b32:.0f} | {2 * flop / b32:.0f} | {bound(flop / b32, r32)} | {bound(2 * flop / b32, r16)} | - | "
          f"{max(flop / FP32_PEAK, b32 / DRAM_BW) * 1e3:.3f} |")
    print(f"\nAll 20 convs: {tot_flop / 1e9:.1f} GFLOP per batch of {B} "
          f"({tot_flop / B / 1e9:.2f} GFLOP/image); FP32 roofline floor {tot_floor:.1f} ms per batch "
          f"= {B / tot_floor * 1e3:,.0f} images/s for the convs alone.\n")

    tiles = [(128, 128), (128, 64), (64, 64), (64, 32)]
    print(f"# Blocks per conv for candidate block tiles at batch {B} ({SMS} SMs; waves = blocks / (SMs x blocks per SM))\n")
    print("| class | M | N | " + " | ".join(f"{bm}x{bn} blocks" for bm, bn in tiles) + " | M tail @128 | K % 8 | K % 32 |")
    print("|---|---|---|" + "---|" * len(tiles) + "---|---|---|")
    for key, cs in classes.items():
        st = conv_stats(cs[0], B, 4)
        M, N, K = st["M"], st["N"], st["K"]
        blocks = [math.ceil(M / bm) * math.ceil(N / bn) for bm, bn in tiles]
        print(f"| {key} | {M:,} | {N} | " + " | ".join(f"{b:,}" for b in blocks) +
              f" | {M % 128} | {K % 8} | {K % 32} |")

    print("\n# Block-tile arithmetic intensity (global -> SMEM traffic, FP32): BM*BN / (2*(BM+BN)) FLOP/B\n")
    print("| BM x BN | FP32 FLOP/B | FP16 FLOP/B |")
    print("|---|---|---|")
    for bm, bn in tiles:
        a = bm * bn / (2 * (bm + bn))
        print(f"| {bm}x{bn} | {a:.1f} | {2 * a:.1f} |")


if __name__ == "__main__":
    main()
