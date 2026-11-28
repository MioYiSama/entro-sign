import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np


def percentiles(values: list[float], points: list[int]) -> str:
    if not values:
        return "-"
    return " / ".join(f"{v:.2f}" for v in np.percentile(values, points))


def share(values: list[bool]) -> str:
    return f"{sum(values) / len(values):.1%}" if values else "-"


def scans_report(scans: list[dict]) -> None:
    if not scans:
        print("no scan samples")
        return
    measured = [s for s in scans if "kbits" in s and "symbol_px" in s]
    print("Scans by symbol width (px)")
    print("width  count  accepted  p10 / median / p90 kbits  at 32 / 40 / 48 / 56 / 64")
    bounds = [0, 350, 450, 550, 700, 900, float("inf")]
    labels = ["<350", "350-450", "450-550", "550-700", "700-900", ">=900"]
    for label, low, high in zip(labels, bounds, bounds[1:]):
        group = [s for s in measured if low <= s["symbol_px"] < high]
        values = [s["kbits"] for s in group]
        alternatives = " / ".join(share([v >= t for v in values]) for t in (32, 40, 48, 56, 64))
        print(f"{label}  {len(group)}  {share([s['outcome'] == 'accepted' for s in group])}  {percentiles(values, [10, 50, 90])}  {alternatives}")
    print("Scan outcomes")
    for outcome, count in sorted(Counter(s["outcome"] for s in scans).items()):
        print(f"{outcome}  {count}")
    expired = [s["slot_age_s"] for s in scans if s["outcome"] == "expired" and "slot_age_s" in s]
    print(f"expired median slot age (s): {percentiles(expired, [50])}")
    print("By device: count  accepted  median kbits")
    for family in ("iPhone", "Android", "other"):
        def device(s: dict) -> str:
            ua = s.get("user_agent") or ""
            return "iPhone" if "iPhone" in ua else "Android" if "Android" in ua else "other"
        group = [s for s in measured if device(s) == family]
        print(f"{family}  {len(group)}  {share([s['outcome'] == 'accepted' for s in group])}  {percentiles([s['kbits'] for s in group], [50])}")


def face_report(faces: list[dict]) -> None:
    if not faces:
        print("no face samples")
        return
    print("Face: step  count  yaw p5 / median / p95  pass share")
    for step in ("center", "left", "right"):
        entries = [(yaw, s["thresholds"]) for s in faces for name, yaw in s["poses"] if name == step and math.isfinite(yaw)]
        values = [yaw for yaw, _ in entries]
        passed = [abs(yaw) <= t["center_max_yaw"] if step == "center" else
                  (1 if step == "left" else -1) * yaw >= t["turn_min_yaw"] for yaw, t in entries]
        print(f"{step}  {len(values)}  {percentiles(values, [5, 50, 95])}  {share(passed)}")
    consistency = [v for s in faces for v in s["consistency"] if math.isfinite(v)]
    similarities = [s["similarity"] for s in faces if s["purpose"] == "verify" and s["similarity"] is not None and math.isfinite(s["similarity"])]
    print(f"consistency p5 / median: {percentiles(consistency, [5, 50])}; threshold: {faces[-1]['thresholds']['consistency']}")
    print(f"verify similarity p5 / median: {percentiles(similarities, [5, 50])}; threshold: {faces[-1]['thresholds']['match']}")


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/calibration/samples.jsonl")
    with path.open(encoding="utf-8") as f:
        samples = [json.loads(line) for line in f if line.strip()]
    scans_report([s for s in samples if s["kind"] == "scan"])
    face_report([s for s in samples if s["kind"] == "face"])


if __name__ == "__main__":
    main()
