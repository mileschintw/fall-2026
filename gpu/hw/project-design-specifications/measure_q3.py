"""Q3 baseline timing of the unmodified T0 starter (design spec section 5).

Runs the starter engine over a matrix of (set, batch, conv path), parses timing.json (CUDA events, compute only)
and the MEAS lines printed by the measurement-only build (std::chrono host timers, per-op CUDA events), and samples
the SM clock with nvidia-smi during each run. Writes everything to one JSON file.

    python measure_q3.py --kit D:/resnet18/kit/resnet18_project --pack D:/resnet18/pack/resnet18_pack \
        --out D:/resnet18/meas --phase gpu|layers|cpu

The kit must contain starter/build/Release/engine.exe (pristine) and starter_meas/build[-cpu]/Release/engine.exe
(the measurement patch: chrono around engine phases, MEAS_LAYER_TIMES=1 for per-op events).
"""
import argparse
import json
import os
import re
import statistics
import subprocess
import time
from pathlib import Path


def run(cmd, env=None, smi=True):
    sampler = None
    smi_file = None
    if smi:
        smi_file = Path(os.environ.get("TEMP", ".")) / f"smi_{os.getpid()}_{time.time_ns()}.csv"
        sampler = subprocess.Popen(["nvidia-smi", "--query-gpu=clocks.sm,power.draw,temperature.gpu",
                                    "--format=csv,noheader,nounits", "-lms", "250"],
                                   stdout=open(smi_file, "w"), stderr=subprocess.DEVNULL)
    t0 = time.perf_counter()
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    wall = (time.perf_counter() - t0) * 1e3
    clocks = {}
    if sampler:
        sampler.terminate()
        sampler.wait()
        rows = []
        for line in smi_file.read_text().splitlines():
            parts = [x.strip() for x in line.split(",")]
            try:
                rows.append([float(x) for x in parts])
            except ValueError:
                pass
        smi_file.unlink(missing_ok=True)
        if rows:
            busy = [r for r in rows if r[1] > 20] or rows  # samples while the GPU draws power
            clocks = {"sm_mhz_mean": round(statistics.mean(r[0] for r in busy), 0),
                      "sm_mhz_min": min(r[0] for r in busy), "sm_mhz_max": max(r[0] for r in busy),
                      "power_w_mean": round(statistics.mean(r[1] for r in busy), 1),
                      "temp_c_max": max(r[2] for r in busy)}
    if p.returncode:
        raise RuntimeError(f"rc {p.returncode}: {' '.join(map(str, cmd))}\n{p.stdout[-2000:]}\n{p.stderr[-2000:]}")
    return p.stdout, wall, clocks


def parse_meas(stdout):
    out = {"iters": [], "layers": []}
    for line in stdout.splitlines():
        m = re.match(r"MEAS iter (\d+) (\w+) event_ms=([\d.]+) host_ms=([\d.]+)", line)
        if m:
            out["iters"].append({"it": int(m[1]), "kind": m[2], "event_ms": float(m[3]), "host_ms": float(m[4])})
        m = re.match(r"MEAS host_ms (.*)", line)
        if m:
            for k, v in re.findall(r"(\w+)=([\d.]+)", m[1]):
                out[k] = float(v)
        m = re.match(r"MEAS_LAYER,(\d+),([^,]+),([\d.]+)", line)
        if m:
            out["layers"].append({"op": int(m[1]), "name": m[2], "ms": float(m[3])})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kit", required=True)
    ap.add_argument("--pack", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--phase", choices=["gpu", "layers", "cpu"], required=True)
    a = ap.parse_args()
    kit, out = Path(a.kit), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pristine = kit / "starter/build/Release/engine.exe"
    meas = kit / "starter_meas/build/Release/engine.exe"
    cpu = kit / "starter_meas/build-cpu/Release/engine.exe"
    results = []
    res_file = out / f"q3_{a.phase}.json"

    def engine_cmd(exe, set_, batch, conv, iters, warmup, tag):
        return [str(exe), "--pack", a.pack, "--set", set_, "--out", str(out / tag), "--batch", str(batch),
                "--conv", conv, "--iters", str(iters), "--warmup", str(warmup)]

    if a.phase == "gpu":
        # pristine build -> timing.json (the harness's CUDA events); measurement build -> host timers
        matrix = [("debug", 8, c) for c in ("direct", "im2col")] + \
                 [("dev", b, c) for b in (32, 64) for c in ("direct", "im2col")]
        for set_, batch, conv in matrix:
            for exe, kind in ((pristine, "pristine"), (meas, "meas")):
                tag = f"{kind}_{set_}_b{batch}_{conv}"
                stdout, wall, clk = run(engine_cmd(exe, set_, batch, conv, 3, 1, tag))
                tj = json.loads((out / tag / "timing.json").read_text())
                r = {"tag": tag, "build": kind, "set": set_, "batch": batch, "conv": conv, "process_wall_ms": wall,
                     "timing_json": tj, **clk}
                if kind == "meas":
                    r["meas"] = parse_meas(stdout)
                results.append(r)
                print(tag, tj.get("median_ms"), tj.get("images_per_s"), clk.get("sm_mhz_mean"), flush=True)
                res_file.write_text(json.dumps(results, indent=1))
    elif a.phase == "layers":
        env = dict(os.environ, MEAS_LAYER_TIMES="1")
        for batch, conv in ((32, "direct"), (32, "im2col"), (64, "direct"), (64, "im2col")):
            tag = f"layers_dev_b{batch}_{conv}"
            stdout, wall, clk = run(engine_cmd(meas, "dev", batch, conv, 1, 1, tag), env=env)
            r = {"tag": tag, "set": "dev", "batch": batch, "conv": conv, "meas": parse_meas(stdout), **clk}
            results.append(r)
            print(tag, sum(x["ms"] for x in r["meas"]["layers"]), clk.get("sm_mhz_mean"), flush=True)
            res_file.write_text(json.dumps(results, indent=1))
    else:
        env = dict(os.environ, MEAS_LAYER_TIMES="1")
        for batch, conv in ((1, "direct"), (1, "im2col"), (8, "direct"), (8, "im2col")):
            tag = f"cpu_debug_b{batch}_{conv}"
            # --set debug has 8 images; batch 1 runs them one at a time
            stdout, wall, _ = run(engine_cmd(cpu, "debug", batch, conv, 1, 0, tag), env=env, smi=False)
            r = {"tag": tag, "set": "debug", "batch": batch, "conv": conv, "process_wall_ms": wall,
                 "meas": parse_meas(stdout), "timing_json": json.loads((out / tag / "timing.json").read_text())}
            results.append(r)
            print(tag, r["timing_json"].get("median_ms"), flush=True)
            res_file.write_text(json.dumps(results, indent=1))
    print("wrote", res_file)


if __name__ == "__main__":
    main()
