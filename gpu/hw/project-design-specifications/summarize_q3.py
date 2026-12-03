"""Turn the measure_q3.py JSON (and NCU CSV exports) into the Markdown tables of design spec sections 5-6.

    python summarize_q3.py --meas measurements --pack D:/resnet18/pack/resnet18_pack > measurements/tables.md
"""
import argparse
import csv
import json
import statistics
from collections import OrderedDict
from pathlib import Path


def op_classes(manifest):
    cls = {}
    for op in manifest["ops"]:
        if op["type"] == "conv":
            cls[op["name"]] = f"{op['k']}x{op['k']} s{op['stride']} {op['cin']}->{op['cout']}"
        else:
            cls[op["name"]] = "non-conv (" + op["type"] + ")"
    return cls


ORDER = ["3x3 s1 512->512", "3x3 s1 64->64", "3x3 s1 128->128", "3x3 s1 256->256", "3x3 s2 64->128",
         "3x3 s2 128->256", "3x3 s2 256->512", "7x7 s2 3->64", "1x1 s2 64->128", "1x1 s2 128->256",
         "1x1 s2 256->512"]


def by_class(layers, cls):
    agg = OrderedDict((k, [0.0, 0]) for k in ORDER)
    other = [0.0, 0]
    for x in layers:
        c = cls[x["name"]]
        if c in agg:
            agg[c][0] += x["ms"]
            agg[c][1] += 1
        else:
            other[0] += x["ms"]
            other[1] += 1
    agg["non-conv ops (normalize, maxpool, avgpool, fc, top-5)"] = other
    return agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meas", required=True)
    ap.add_argument("--pack", required=True)
    a = ap.parse_args()
    meas = Path(a.meas)
    cls = op_classes(json.loads((Path(a.pack) / "manifest.json").read_text()))

    g = json.loads((meas / "q3_gpu.json").read_text())
    print("## 5.1 End-to-end (CUDA events from the pristine build; host timers from the measurement build)\n")
    print("| Set (images) | Batch | Conv | CUDA-event median ms (3 timed) | images/s | Host ms per timed iter (median) | "
          "Host engine init ms | Host load_images ms | Host main total ms (1 warm-up + 3 timed) | SM MHz (mean) |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    pristine = {(r["set"], r["batch"], r["conv"]): r for r in g if r["build"] == "pristine"}
    for r in g:
        if r["build"] != "meas":
            continue
        p = pristine[(r["set"], r["batch"], r["conv"])]
        tj = p["timing_json"]
        m = r["meas"]
        host_it = statistics.median(i["host_ms"] for i in m["iters"] if i["kind"] == "timed")
        print(f"| {r['set']} ({tj['images']}) | {r['batch']} | {r['conv']} | {tj['median_ms']:,.1f} | "
              f"{tj['images_per_s']:.2f} | {host_it:,.1f} | {m['engine_init']:.0f} | {m['load_images']:.0f} | "
              f"{m['main_total']:,.0f} | {p.get('sm_mhz_mean', 0):.0f} |")

    cpu_f = meas / "q3_cpu.json"
    if cpu_f.exists():
        print("\n## 5.1b CPU reference (CPU_EMULATION build, debug set, 1 timed pass, std::chrono)\n")
        print("| Batch | Conv | ms per pass (8 images) | ms per image | images/s | GPU (same set/batch) ms | GPU speedup |")
        print("|---|---|---|---|---|---|---|")
        gpu_dbg = {r["conv"]: r["timing_json"]["median_ms"] for r in g if r["build"] == "pristine" and r["set"] == "debug"}
        for r in json.loads(cpu_f.read_text()):
            ms = r["timing_json"]["median_ms"]
            gm = gpu_dbg.get(r["conv"]) if r["batch"] == 8 else None
            print(f"| {r['batch']} | {r['conv']} | {ms:,.0f} | {ms / 8:,.0f} | {8000 / ms:.3f} | "
                  f"{f'{gm:,.1f}' if gm else '—'} | {f'{ms / gm:,.0f}x' if gm else '—'} |")

    lay = json.loads((meas / "q3_layers.json").read_text())
    print("\n## 5.2 Per shape class (per-op CUDA events, dev set, ms per pass over 500 images)\n")
    cols = [(r["batch"], r["conv"], by_class(r["meas"]["layers"], cls)) for r in lay]
    print("| Shape class | Convs | " + " | ".join(f"b{b} {c} ms (share)" for b, c, _ in cols) + " |")
    print("|---|---|" + "---|" * len(cols))
    for k in cols[0][2]:
        n = cols[0][2][k][1]
        cells = []
        for _, _, agg in cols:
            tot = sum(v[0] for v in agg.values())
            cells.append(f"{agg[k][0]:,.0f} ({100 * agg[k][0] / tot:.1f}%)")
        print(f"| {k} | {n} | " + " | ".join(cells) + " |")
    print("| total | | " + " | ".join(f"{sum(v[0] for v in agg.values()):,.0f}" for _, _, agg in cols) + " |")

    dbg = meas / "q3_layers_debug.json"
    if dbg.exists():
        print("\n## Per-op CUDA events, debug set batch 8 (for the NCU comparison)\n")
        for r in json.loads(dbg.read_text()):
            print(r["conv"], {x["name"]: round(x["ms"], 3) for x in r["meas"]["layers"]})

    for csvf in sorted(meas.glob("ncu_*.csv")):
        print(f"\n## {csvf.name}\n")
        rows = list(csv.DictReader(csvf.open(encoding="utf-8")))
        print(f"{len(rows)} rows")


if __name__ == "__main__":
    main()
