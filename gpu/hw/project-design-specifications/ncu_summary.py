"""Summarise the Nsight Compute reports of the T0 starter kernels (design spec section 6).

Inputs (exported with `ncu -i X.ncu-repz --page raw --csv` and `--page details --csv`):
    <ncu>/t0_{direct,im2col}_full.{raw,details}.csv     --set full, default clock/cache control
    <ncu>/t0_{direct,im2col}_noctl.raw.csv              SpeedOfLight, --clock-control none --cache-control none
    <meas>/lt_dbg_{direct,im2col}.txt                   per-op CUDA events, same set/batch (debug, 8)

    python ncu_summary.py --ncu D:/resnet18/meas/ncu --meas D:/resnet18/meas --pack D:/resnet18/pack/resnet18_pack
"""
import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

STALLS = ["long_scoreboard", "short_scoreboard", "mio_throttle", "lg_throttle", "tex_throttle", "math_pipe_throttle",
          "wait", "not_selected", "barrier", "no_instruction", "branch_resolving", "dispatch_stall", "drain",
          "imc_miss", "membar", "misc", "sleeping"]


def read_raw(path):
    rows = list(csv.reader(path.open(encoding="utf-8-sig")))
    hdr, units = rows[0], rows[1]
    out = []
    for r in rows[2:]:
        d = dict(zip(hdr, r))
        d["_units"] = dict(zip(hdr, units))
        out.append(d)
    return out


def num(d, k):
    v = d.get(k, "").replace(",", "")
    try:
        return float(v)
    except ValueError:
        return float("nan")


def dur_ms(d):
    u = d["_units"].get("gpu__time_duration.sum", "")
    v = num(d, "gpu__time_duration.sum")
    return v * {"ns": 1e-6, "nsecond": 1e-6, "us": 1e-3, "usecond": 1e-3, "ms": 1, "msecond": 1}.get(u, 1e-6)


def details(path):
    sol = defaultdict(dict)
    rules = []
    for r in csv.DictReader(path.open(encoding="utf-8-sig")):
        kid = int(r["ID"])
        if r["Metric Name"]:
            sol[kid][(r["Section Name"], r["Metric Name"])] = r["Metric Value"]
        if r["Rule Name"] and r["Rule Type"] in ("OPT", "WRN"):
            sp = r["Estimated Speedup"].replace(",", "")
            rules.append({"id": kid, "kernel": r["Kernel Name"], "rule": r["Rule Name"], "type": r["Rule Type"],
                          "speedup": float(sp) if sp else None, "speedup_type": r["Estimated Speedup Type"],
                          "desc": r["Rule Description"]})
    return sol, rules


def short_kernel(name):
    return name.split("(")[0].replace("void ", "").replace("<float>", "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ncu", required=True)
    ap.add_argument("--meas", required=True)
    ap.add_argument("--pack", required=True)
    a = ap.parse_args()
    ncu, meas = Path(a.ncu), Path(a.meas)
    manifest = json.loads((Path(a.pack) / "manifest.json").read_text())
    convs = [op for op in manifest["ops"] if op["type"] == "conv"]
    cls = {op["name"]: f"{op['k']}x{op['k']} s{op['stride']} {op['cin']}->{op['cout']}" for op in convs}

    for mode in ("direct", "im2col"):
        full = read_raw(ncu / f"t0_{mode}_full.raw.csv")
        noctl = read_raw(ncu / f"t0_{mode}_noctl.raw.csv")
        sol, rules = details(ncu / f"t0_{mode}_full.details.csv")
        sol2, _ = details(ncu / f"t0_{mode}_noctl.details.csv")
        per = 1 if mode == "direct" else 2
        ev = {}
        txt = meas / f"lt_dbg_{mode}.txt"
        if txt.exists():
            for line in txt.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                m = re.match(r"MEAS_LAYER,\d+,([^,]+),([\d.]+)", line.strip())
                if m:
                    ev[m[1]] = float(m[2])

        print(f"\n### {mode}: per-kernel metrics (debug set, batch 8; NCU default = locked base clock, caches flushed)\n")
        print("| # | Op | Shape class | Kernel | Grid | Regs | NCU ms (default) | NCU ms (no clock/cache ctl) | SM MHz (default / none) | "
              "SM % | DRAM % | L1 hit % | L2 hit % | Achieved occ. % | Ld sectors/req | Top stalls (cycles/issue) |")
        print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        tot = {"ncu": 0.0, "noctl": 0.0}
        by_op = defaultdict(lambda: [0.0, 0.0])
        for i, d in enumerate(full):
            op = convs[i // per]["name"]
            k = short_kernel(d.get("Kernel Name", ""))
            n2 = noctl[i] if i < len(noctl) else {}
            t1, t2 = dur_ms(d), dur_ms(n2) if n2 else float("nan")
            tot["ncu"] += t1
            tot["noctl"] += t2
            by_op[op][0] += t1
            by_op[op][1] += t2
            st = sorted(((num(d, f"smsp__average_warps_issue_stalled_{s}_per_issue_active.ratio"), s) for s in STALLS),
                        reverse=True)[:2]
            sect = num(d, "l1tex__t_sectors_pipe_lsu_mem_global_op_ld.sum")
            req = num(d, "l1tex__t_requests_pipe_lsu_mem_global_op_ld.sum")
            s = sol[int(d["ID"])]
            def ghz(sd, kid):
                v = sd.get(kid, {}).get(("GPU Speed Of Light Throughput", "SM Frequency"))
                v = v if v is not None else sd.get(kid, {}).get(("GPU Speed Of Light Throughput", "SM Frequency"))
                try:
                    return float(v.replace(",", "")) * 1e3
                except (AttributeError, ValueError):
                    return float("nan")
            f1 = ghz(sol, int(d["ID"]))
            f2 = ghz(sol2, int(n2["ID"])) if n2 else float("nan")
            print(f"| {d['ID']} | {op} | {cls[op]} | {k} | {d.get('Grid Size', '')} | {num(d, 'launch__registers_per_thread'):.0f} | "
                  f"{t1:.3f} | {t2:.3f} | {f1:.0f} / {f2:.0f} | "
                  f"{num(d, 'sm__throughput.avg.pct_of_peak_sustained_elapsed'):.1f} | "
                  f"{s.get(('GPU Speed Of Light Throughput', 'DRAM Throughput'), '?')} | "
                  f"{num(d, 'l1tex__t_sector_hit_rate.pct'):.1f} | {num(d, 'lts__t_sector_hit_rate.pct'):.1f} | "
                  f"{num(d, 'sm__warps_active.avg.pct_of_peak_sustained_active'):.1f} | "
                  f"{(sect / req if req else float('nan')):.1f} | "
                  f"{', '.join(f'{n} {v:.1f}' for v, n in st)} |")

        print(f"\n### {mode}: NCU rules (OPT/WRN), estimated speedup over the {len(full)} kernels\n")
        print("| Kernel | Rule | Type | Kernels flagged | Est. speedup % (min–max) | Time-weighted mean % | Example message |")
        print("|---|---|---|---|---|---|---|")
        durs = {int(d["ID"]): dur_ms(d) for d in full}
        groups = defaultdict(list)
        for r in rules:
            groups[(short_kernel(r["kernel"]), r["rule"], r["type"])].append(r)
        def key(item):
            rs = item[1]
            w = sum(durs[r["id"]] * (r["speedup"] or 0) for r in rs)
            return -w
        for (k, rule, typ), rs in sorted(groups.items(), key=key):
            sps = [r["speedup"] for r in rs if r["speedup"] is not None]
            w = sum(durs[r["id"]] for r in rs if r["speedup"] is not None)
            wm = sum(durs[r["id"]] * r["speedup"] for r in rs if r["speedup"] is not None) / w if w else float("nan")
            ex = max(rs, key=lambda r: durs[r["id"]])["desc"]
            ex = re.sub(r"\s+", " ", ex)[:260]
            rng = f"{min(sps):.1f}–{max(sps):.1f}" if sps else "—"
            print(f"| {k} | {rule} | {typ} | {len(rs)} | {rng} | {wm:.1f} | {ex} |")

        if ev:
            print(f"\n### {mode}: NCU vs CUDA events per conv op (debug set, batch 8)\n")
            print("| Op | Shape class | CUDA events ms | NCU default ms | NCU no-ctl ms | default / events | no-ctl / events |")
            print("|---|---|---|---|---|---|---|")
            se = sd = sn = 0.0
            for op in [c["name"] for c in convs]:
                e = ev.get(op, float("nan"))
                d1, d2 = by_op[op]
                se, sd, sn = se + e, sd + d1, sn + d2
                print(f"| {op} | {cls[op]} | {e:.3f} | {d1:.3f} | {d2:.3f} | {d1 / e:.2f} | {d2 / e:.2f} |")
            print(f"| all 20 convs | | {se:.1f} | {sd:.1f} | {sn:.1f} | {sd / se:.2f} | {sn / se:.2f} |")
            nonconv = sum(v for k2, v in ev.items() if k2 not in cls)
            print(f"\nNon-conv ops (CUDA events): {nonconv:.2f} ms; whole forward by per-op events: {sum(ev.values()):.1f} ms")


if __name__ == "__main__":
    main()
